#!/usr/bin/env python3
"""Reference POSIX host page/checkpoint store and native MCP restart fixture."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MCP = os.environ.get("VLOODX_REGION_MCP", str(ROOT / "build/vloodx-mcp"))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def sync_directory(path):
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic_write(path, raw):
    # Same-directory replacement; readers see either the prior or new file.
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=".pending-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
        sync_directory(path.parent)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def coord(c):
    return ",".join(str(c[k]) for k in ("x", "y", "z"))


class Store:
    def __init__(self, directory):
        self.root = Path(directory)

    def blob(self, text):
        raw = text.encode("utf-8")
        key = digest(raw)
        path = self.root / key
        if path.exists():
            if self.read(key) != text:
                raise ValueError("existing content differs")
        else:
            atomic_write(path, raw)
        return key

    def read(self, key):
        if len(key) != 64 or any(c not in "0123456789abcdef" for c in key):
            raise ValueError("invalid blob key")
        raw = (self.root / key).read_bytes()
        if digest(raw) != key:
            raise ValueError("corrupt blob")
        return raw.decode("utf-8")

    def publish(self, checkpoint, pages):
        # Verify all referenced blobs before replacing the durable root.
        for key in pages.values():
            self.read(key)
        manifest = {"schema_version": 1, "checkpoint": self.blob(checkpoint),
                    "pages": pages}
        atomic_write(self.root / "CURRENT.json", json.dumps(manifest,
                     sort_keys=True, separators=(",", ":")).encode())

    def manifest(self):
        m = json.loads((self.root / "CURRENT.json").read_text())
        if m["schema_version"] != 1:
            raise ValueError("unsupported manifest")
        return m


class Native:
    def __enter__(self):
        self.p = subprocess.Popen([MCP], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True, bufsize=1)
        self.seq = 0
        self.rpc("initialize", {"protocolVersion": "2025-11-25",
                                 "capabilities": {},
                                 "clientInfo": {"name": "durability", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return self

    def send(self, request):
        self.p.stdin.write(json.dumps(request, separators=(",", ":")) + "\n")
        self.p.stdin.flush()

    def rpc(self, method, params):
        self.seq += 1
        self.send({"jsonrpc": "2.0", "id": self.seq, "method": method,
                   "params": params})
        for line in self.p.stdout:
            response = json.loads(line)
            if response.get("id") == self.seq:
                assert "error" not in response, response
                return response["result"]
        raise AssertionError("native MCP terminated")

    def op(self, op, reject=False, **args):
        r = self.rpc("tools/call", {"name": "vloodx_chunks",
                                    "arguments": {"op": op, **args}})
        assert bool(r.get("isError")) == reject, r
        return r.get("structuredContent")

    def checkpoint(self):
        return self.op("checkpoint")["text"]

    def reopen(self, store):
        m = store.manifest()
        # Reject damaged persisted state before mutating a fresh native world.
        for key in m["pages"].values():
            store.read(key)
        self.op("restore_checkpoint", text=store.read(m["checkpoint"]))
        return m

    def __exit__(self, kind, value, tb):
        self.p.stdin.close()
        try:
            self.p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.p.kill()
            self.p.wait()
        if kind is None:
            assert self.p.returncode == 0


def box(x0, x1):
    return {"x0": x0, "y0": 0, "z0": 0, "x1": x1, "y1": 0, "z1": 0}


def stage(store, native, bounds):
    old = store.manifest()
    plan = native.op("prepare_region", bounds=bounds)
    incoming = [store.read(old["pages"][coord(c)]) for c in plan["incoming"]]
    pages = dict(old["pages"])
    # Persist exact native outgoing packets BEFORE making any native change.
    for page in plan["outgoing"]:
        pages[coord(page["coord"])] = store.blob(page["packet"])
    for c in plan["incoming"]:
        del pages[coord(c)]
    request = {"schema_version": 1, "bounds": bounds, "tick": plan["tick"],
               "world_version": plan["world_version"], "token": plan["token"],
               "packets": incoming}
    # Durable intent is informative; CURRENT remains the only recovery root.
    atomic_write(store.root / "PREPARED.json", json.dumps(
        {"base": old["checkpoint"], "token": plan["token"], "pages": pages},
        sort_keys=True, separators=(",", ":")).encode())
    return plan, pages, request


def commit(store, native, prepared, publish=True):
    plan, pages, request = prepared
    result = native.op("switch_region", **request)
    assert result["outgoing"] == plan["outgoing"]
    if publish:
        store.publish(native.checkpoint(), pages)
    return result


def must_fail(fn):
    try:
        fn()
    except (OSError, ValueError, KeyError):
        return
    raise AssertionError("missing/corrupt durable data was accepted")


with tempfile.TemporaryDirectory(prefix="vloodx-durable-") as directory:
    store = Store(directory)
    with Native() as n:
        n.op("create", width=96, depth=16, height=16, max_chunks=3)
        for x, mat in [(1, 8), (17, 4), (33, 4)]:
            n.op("put", x=x, y=1, z=1, material=mat)
        n.op("heat", x=1, y=1, z=1, delta_mj=8000)
        n.op("moisture", x=1, y=1, z=1, amount_mg=100)
        ids = [n.op("inspect", x=x, y=1, z=1)["id"] for x in (1,17,33)]
        initial = n.checkpoint()
        store.publish(initial, {})
        old_manifest = (store.root / "CURRENT.json").read_bytes()
        p = stage(store, n, box(1, 3))
        assert n.checkpoint() == initial
        assert (store.root / "CURRENT.json").read_bytes() == old_manifest
        assert len(p[0]["outgoing"]) == 1
        # Drop before native commit, even though exact packet is durable.
    with Native() as n:
        n.reopen(store)
        assert n.checkpoint() == initial
        assert [n.op("inspect", x=x, y=1, z=1)["id"] for x in (1,17,33)] == ids
        p = stage(store, n, box(1, 3))
        # Drop after native commit but before publishing a new root.
        commit(store, n, p, publish=False)
        assert n.checkpoint() != initial
    with Native() as n:
        n.reopen(store)
        assert n.checkpoint() == initial
        p = stage(store, n, box(1, 3))
        commit(store, n, p)
        committed = n.checkpoint()
        assert committed != initial
    with Native() as n:
        manifest = n.reopen(store)
        assert n.checkpoint() == committed
        page_key = manifest["pages"]["0,0,0"]
        path = store.root / page_key
        original = path.read_bytes()
        path.unlink()
        sync_directory(store.root)
        must_fail(lambda: stage(store, n, box(0,2)))
        assert n.checkpoint() == committed
        atomic_write(path, original + b"corruption")
        must_fail(lambda: stage(store, n, box(0,2)))
        assert n.checkpoint() == committed
        atomic_write(path, original)
        p = stage(store, n, box(0,2))
        # Native rejection is independent of the host's hash checks.
        n.op("switch_region", reject=True, **{**p[2], "packets": ["corrupt"]})
        assert n.checkpoint() == committed
        commit(store, n, p)
        restored = n.checkpoint()
        assert [n.op("inspect", x=x, y=1, z=1)["id"] for x in (1,17,33)] == ids
        t = n.op("thermal_stats")
        assert t["total_heat_mj"] == 8000 and t["total_moisture_mg"] == 100
        assert t["residual_heat_mj"] == t["residual_moisture_mg"] == 0
    with Native() as n:
        n.reopen(store)
        assert n.checkpoint() == restored
        assert not store.manifest()["pages"]
    print("PASS native MCP durable region: fsync/atomic host manifest, pre-commit "
          "and pre-publication restart rollback, missing/corrupt page rejection, "
          "stable identity/thermal ledger, fresh-process restoration; SHA-256",
          digest(restored.encode()))

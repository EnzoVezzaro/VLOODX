#!/usr/bin/env python3
"""External native-client conformance, independent of Matter Lab HTTP/JS.
Runs ordinary material editing, weather and physical cubes; no network server.
Supply a native vloodx-lab binary from the commit under test.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import select
import struct
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]


class Native:
    def __init__(self, binary):
        self.proc = subprocess.Popen([binary], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, text=True, bufsize=1)
        self.sequence = 0
        self.rpc("initialize", {
            "protocolVersion": "2025-11-25", "capabilities": {},
            "clientInfo": {"name": "engine-acceptance", "version": "1"},
        })
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()

    def send(self, message):
        self.proc.stdin.write(json.dumps(message, separators=(",", ":")) + "\n")
        self.proc.stdin.flush()

    def rpc(self, method, params):
        self.sequence += 1
        self.send({"jsonrpc": "2.0", "id": self.sequence, "method": method,
                   "params": params})
        if not select.select([self.proc.stdout], [], [], 30)[0]:
            raise TimeoutError(method)
        response = json.loads(self.proc.stdout.readline())
        assert response["id"] == self.sequence, response
        if "error" in response:
            raise ValueError(response["error"])
        return response["result"]

    def cmd(self, op, **kwargs):
        result = self.rpc("tools/call", {"name": "vloodx_lab",
                                       "arguments": {"op": op, **kwargs}})
        if result.get("isError"):
            raise ValueError(result["content"])
        return result["structuredContent"]

    def reject(self, op, **kwargs):
        try:
            self.cmd(op, **kwargs)
        except ValueError:
            return
        raise AssertionError(f"Accepted invalid operation: {op}")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def state_hash(s):
    # Draw/transport bookkeeping and wall-clock instrumentation are not physical state.
    return digest({k: v for k, v in s.items()
                   if k not in {"step_ns", "surface_ns", "surface_runs", "mesh_tiles"}})


def full_frame(native, turn=0, width=640, height=360, detail=4, base=0):
    return native.cmd("frame", fw=width, fh=height, fit_width=width,
                      fit_height=height, zoom=1000, detail=detail, turn=turn, base=base)


def pixels(frame, previous=None):
    """Independent lossless decoder for RGB24 + face-owner24; no renderer."""
    n = frame["width"] * frame["height"]
    data = bytearray(previous) if frame["delta"] else bytearray(n*8)
    if frame["delta"]:
        assert previous is not None and len(data) == n*8
    chars = frame["pixels"]

    def word(i):
        v = [ord(x)-48 for x in chars[i:i+4]]
        assert len(v) == 4 and all(0 <= x <= 63 for x in v)
        return sum(x << (6*j) for j, x in enumerate(v))

    pos = out = 0
    visible = 0
    while pos < len(chars):
        if frame["delta"] and chars[pos] == "/":
            count = word(pos+1)
            assert count > 0
            out += count
            pos += 5
            assert out <= n
            continue
        length = ord(chars[pos])-47
        assert 1 <= length <= 64 and out+length <= n
        rgb, owner = word(pos+1), word(pos+5)
        data[out*8:(out+length)*8] = struct.pack("<II", rgb, owner)*length
        out += length
        pos += 9
        if owner:
            visible += length
    assert out == n
    if frame["delta"]:
        visible = sum(owner != 0 for _, owner in struct.iter_unpack("<II", data))
    assert visible == frame["visible_pixels"]
    return data


def hbuf(data):
    return hashlib.sha256(data).hexdigest()


def locate(s, material):
    i = 0
    for count, m in zip(s["runs"][::2], s["runs"][1::2]):
        if m == material:
            return {"x": i % s["width"], "y": (i//s["width"]) % s["depth"],
                    "z": i//(s["width"]*s["depth"])}
        i += count
    raise AssertionError(f"No material {material}")


def observable_equivalence(binary):
    # Two simultaneous clients own distinct worlds. Extra presentation reads
    # in client A must neither advance A nor affect B's world or final output.
    with Native(binary) as a, Native(binary) as b:
        s0 = a.cmd("reset", scenario=8, divisions=4)
        u0 = b.cmd("reset", scenario=8, divisions=4)
        assert state_hash(s0) == state_hash(u0)
        water = locate(s0, 3)
        identity = a.cmd("inspect", **water)["id"]
        assert identity == b.cmd("inspect", **water)["id"] and identity > 0
        a.cmd("freeze", **water)
        assert a.cmd("inspect", **water)["id"] == identity
        assert state_hash(b.cmd("snapshot")) == state_hash(u0)
        b.cmd("freeze", **water)
        assert a.cmd("inspect", **water)["mode"] == 3
        a.cmd("melt", **water)
        b.cmd("melt", **water)
        assert a.cmd("inspect", **water)["id"] == identity
        assert a.cmd("inspect", **water)["mode"] == 0
        # Resizing a mixed liquid scene currently rejects explicitly. If future
        # native integration supports it, require a separate conformance gate.
        initial = a.cmd("snapshot")
        if not initial["cube_resize_supported"]:
            a.reject("resize_blocks", edge_dmm=1250)
            assert state_hash(a.cmd("snapshot")) == state_hash(initial)
        a.cmd("weather_start", kind=1)
        b.cmd("weather_start", kind=1)
        start = a.cmd("snapshot")
        before = full_frame(a)
        before_pixels = pixels(before)
        for turn in (1, 2, 3):
            f = full_frame(a, turn=turn)
            assert f["tick"] == start["tick"] and f["visible_pixels"] > 0
        after = full_frame(a)
        assert pixels(after) == before_pixels
        assert state_hash(a.cmd("snapshot")) == state_hash(start)
        assert state_hash(b.cmd("snapshot")) == state_hash(start)
        for _ in range(4):
            a.cmd("step", steps=5, compact=True)
            b.cmd("step", steps=5, compact=True)
        sa = a.cmd("snapshot")
        sb = b.cmd("snapshot")
        assert state_hash(sa) == state_hash(sb)
        assert sa["tick"] == start["tick"] + 20
        assert sa["water_balance_q"] == 0
        # Full and incremental native RGB/owner transport must agree bitwise
        # under real simulation movement, independent of any UI decoder.
        delta = full_frame(a, base=after["serial"])
        unpacked = pixels(delta, before_pixels if delta["delta"] else None)
        fa, fb = full_frame(a), full_frame(b)
        assert fa["tick"] == fb["tick"] == sa["tick"]
        assert fa["width"] == fb["width"] == before["width"]
        assert fa["height"] == fb["height"] == before["height"]
        assert fa["detail"] == fb["detail"] == before["detail"]
        assert fa["scale"] == fb["scale"] == before["scale"]
        assert fa["ox"] == fb["ox"] == before["ox"]
        assert fa["oy"] == fb["oy"] == before["oy"]
        assert unpacked == pixels(fa) == pixels(fb)
        return {"water_id": identity, "water_balance_q": sa["water_balance_q"],
                "ticks": sa["tick"], "snapshot_sha256": state_hash(sa),
                "rgb_owner_sha256": hbuf(unpacked), "received_delta": delta["delta"],
                "frame": [fa["width"], fa["height"], fa["detail"]],
                "client_isolation": True, "observations_read_only": True}


def cubes(binary):
    with Native(binary) as n:
        initial = n.cmd("reset", scenario=14, divisions=4)
        assert initial["cube_resize_supported"]
        wide = n.cmd("resize_blocks", edge_dmm=2500)
        f0 = full_frame(n, width=960, height=540, detail=1)
        # Render owners refer to current native body slots, not identity IDs.
        # Use cubes visible before and after to verify the same slot remains
        # spatially centered while coverage changes; actual stable ID queries
        # are a separate API gate if cube_inspect exists.
        narrow = n.cmd("resize_blocks", edge_dmm=1250)
        f1 = full_frame(n, width=960, height=540, detail=1)
        assert wide["cube_count"] == narrow["cube_count"] == initial["occupied"]
        assert narrow["cube_size_mm"] == 125 and narrow["tick"] == initial["tick"]
        assert (f0["scale"], f0["ox"], f0["oy"]) == (f1["scale"], f1["ox"], f1["oy"])
        assert 0 < f1["visible_pixels"] < f0["visible_pixels"]
        data = pixels(f1)
        owners = {owner >> 2 for _, owner in struct.iter_unpack("<II", data) if owner}
        assert min(owners) >= 1 and max(owners) <= narrow["cube_count"]
        before_reject = state_hash(n.cmd("snapshot"))
        n.reject("resize_blocks", edge_dmm=0)
        assert state_hash(n.cmd("snapshot")) == before_reject
        for _ in range(4):
            s = n.cmd("step", steps=5, compact=True)
        f2 = full_frame(n, width=960, height=540, detail=1)
        assert s["tick"] == narrow["tick"] + 20
        assert s["cube_count"] == narrow["cube_count"]
        assert f2["tick"] == s["tick"] and pixels(f2) != data
        return {"count": narrow["cube_count"], "edge_mm": narrow["cube_size_mm"],
                "frame_pixels_before": f0["visible_pixels"],
                "frame_pixels_after": f1["visible_pixels"],
                "visible_body_slots": len(owners), "fixed_camera": True,
                "invalid_resize_atomic": True, "ticks": s["tick"],
                "rgb_owner_sha256": hbuf(pixels(f2))}



def resolution_independence(binary):
    """Screen samples do not change the metric world or advance its clock."""
    with Native(binary) as low, Native(binary) as high:
        def initialize(n):
            initial = n.cmd("reset", scenario=14, divisions=4)
            assert initial["cube_resize_supported"]
            return n.cmd("resize_blocks", edge_dmm=1250)

        sa, sb = initialize(low), initialize(high)
        assert state_hash(sa) == state_hash(sb)
        assert sa["physics_hz"] > 0
        indices = sorted({0, 1, sa["cube_count"]//4, sa["cube_count"]//2,
                          3*sa["cube_count"]//4, sa["cube_count"]-1})

        def poses(n):
            selected = [n.cmd("cube_inspect", body_index=i) for i in indices]
            assert all(p["index"] == i and p["id"] > 0 and p["edge_mm"] == 125
                       for i,p in zip(indices, selected))
            assert len({p["id"] for p in selected}) == len(indices)
            return selected

        def metric(s):
            return {k: s[k] for k in ("cell_mm", "cube_size_mm", "gravity_mm",
                                       "physics_hz", "cube_count", "tick")}

        def render(n, w, h):
            # The virtual framing stays 1920x1080 with a constant detail
            # request. Only output sampling changes; native LOD may cap
            # detail at low projected pixel size, never physical state.
            f = n.cmd("frame", fw=w, fh=h, fit_width=1920, fit_height=1080,
                      zoom=1000, detail=4, turn=0, base=0)
            assert (f["width"], f["height"]) == (w,h)
            assert f["visible_pixels"] > 0
            return f

        initial_pos = poses(low)
        assert initial_pos == poses(high)
        initial_metric = metric(sa)
        frames = []
        for w,h in ((320,180),(1920,1080),(320,180)):
            f = render(low,w,h)
            assert f["tick"] == initial_metric["tick"]
            assert metric(low.cmd("snapshot")) == initial_metric
            assert state_hash(low.cmd("snapshot")) == state_hash(sa)
            assert poses(low) == initial_pos
            # Compare geometry normalized to the output sample dimension.
            # Both framebuffers have identical aspect ratio/reference fit.
            normalized = (f["scale"]/w, f["ox"]/w, f["oy"]/h)
            if frames:
                assert all(abs(x-y)<1e-10 for x,y in zip(normalized,frames[0][1]))
            frames.append((f, normalized))
        assert pixels(frames[0][0]) == pixels(frames[2][0])
        assert state_hash(high.cmd("snapshot")) == state_hash(sb)
        # Same native timeline with radically different presentation load.
        # Neither process is allowed to use framebuffer cadence as physics dt.
        for _ in range(4):
            sl = low.cmd("step", steps=5, compact=True)
            sh = high.cmd("step", steps=5, compact=True)
            assert render(low,320,180)["tick"] == sl["tick"]
            assert render(high,1920,1080)["tick"] == sh["tick"]
        sl, sh = low.cmd("snapshot"), high.cmd("snapshot")
        assert metric(sl) == metric(sh)
        assert sl["tick"] == sa["tick"] + 20
        assert state_hash(sl) == state_hash(sh)
        end_pos = poses(low)
        assert end_pos == poses(high)
        assert [p["id"] for p in end_pos] == [p["id"] for p in initial_pos]
        assert pixels(render(low,320,180)) == pixels(render(high,320,180))
        return {"frame_samples": [[320,180],[1920,1080],[320,180]],
                "native_metric": initial_metric, "selected_body_ids": [p["id"] for p in initial_pos],
                "selected_poses_unchanged_on_read": True,
                "normalized_camera_invariant": True, "ticks_advanced": sl["tick"]-sa["tick"],
                "native_elapsed_s": (sl["tick"]-sa["tick"])/sl["physics_hz"],
                "final_state_sha256": state_hash(sl), "equal_final_native_poses": True,
                "equal_final_native_pixels_at_matched_size": True,
                "note": "Native tick/Hz is model time, not displayed or recorded wall-clock FPS."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=ROOT/"build"/"vloodx-lab")
    args = parser.parse_args()
    binary = args.binary.resolve()
    assert binary.is_file() and os.access(binary, os.X_OK), binary
    start = time.monotonic()
    result = {"binary_sha256": hbuf(binary.read_bytes()),
              "observational_equivalence": observable_equivalence(binary),
              "independent_cubes": cubes(binary),
              "cross_resolution_physical_invariance": resolution_independence(binary),
              "elapsed_s": round(time.monotonic()-start, 3)}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

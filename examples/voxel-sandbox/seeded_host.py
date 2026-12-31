"""Tidefall's native seeded-world host. Python handles durable page I/O only."""
import ctypes as c
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile

U, H, B, D, N = c.c_uint32, c.c_uint64, c.c_uint8, c.c_double, c.c_size_t
P = c.POINTER
CHECKPOINT_MAX = 48 * 1024 * 1024
PAGE_MAX = 1024 * 1024
MANIFEST_MAX = 96 * 1024 * 1024
REGION_MAX = 16 * 1024 * 1024
WORLD = (131072, 131072, 512)
KEY = re.compile(r"^\d+:\d+:\d+$")
SHA = re.compile(r"^[0-9a-f]{64}$")


def encoded(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


class PublicationUncertain(OSError):
    """Rename succeeded, but durability of the directory entry was not confirmed."""


def bounded_read(path, limit):
    # A concurrent or externally modified file cannot exceed the allocation bound.
    with path.open("rb") as f:
        data = f.read(limit + 1)
    if not 0 < len(data) <= limit:
        raise ValueError("Invalid saved file size")
    return data


def sync_directory(path):
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def durable_replace(path, data):
    """Durable content precedes rename; failure after rename is commit-uncertain."""
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".pending-", delete=False) as f:
        pending = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            pending.unlink(missing_ok=True)
            raise
    try:
        os.replace(pending, path)
        try:
            sync_directory(path.parent)
        except OSError as exc:
            raise PublicationUncertain("File renamed; directory durability not confirmed. Reopen to recover a complete generation.") from exc
    finally:
        pending.unlink(missing_ok=True)


def coordinate_key(coord):
    return ":".join(str(coord[k]) for k in ("x", "y", "z"))


def native_manifest(cp):
    outer = json.loads(cp)
    payload = json.loads(outer["payload"])
    world = json.loads(json.loads(payload["world"])["payload"])
    return payload["recipe"], world["window"], world["pages"]


def window_at(size, cell):
    counts = tuple((n + 15) // 16 for n in size)
    span = (2, 2, 4)
    lo = tuple(max(0, min(counts[i] - min(span[i], counts[i]), cell[i] // 16 - span[i] // 2)) for i in range(3))
    hi = tuple(lo[i] + min(span[i], counts[i]) - 1 for i in range(3))
    return (*lo, *hi)


class SeededWorld:
    def __init__(self, folder, seed=849, size=WORLD, bounds=None, quota=16, recipe_version=2):
        if os.environ.get("TIDE_LOCAL_BUILD") != "1":
            raise RuntimeError("Seeded Tidefall requires the current local Vloodx SDK, not the older pinned release.")
        root = Path(os.environ["TIDE_SDK"]).resolve()
        ext = "dylib" if sys.platform == "darwin" else "so"
        self.lib = c.CDLL(str(root / "lib" / ("libvloodx." + ext)))
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.pages = self.folder / "pages"
        self.pages.mkdir(exist_ok=True)
        self.manifest = self.folder / "world.json"
        self.seed, self.size, self.bounds, self.quota = seed, size, bounds, quota
        self.recipe_version = recipe_version
        self.handle = self.context = 0
        self.page_index = {}
        self.player_state = None
        self._words = (H * 0)()
        self._rgb = bytearray()
        self._rgb_last_camera = None
        self._entered = False
        self._poisoned = False
        self._lock_file = None

        def bind(name, result, *args):
            f = getattr(self.lib, name)
            f.restype, f.argtypes = result, args
            return f

        self.enter = bind("blood_thread_enter", c.c_int32)
        self.leave = bind("blood_thread_leave", None)
        self.genesis_height_native = bind("vloodx_seeded_genesis_height_versioned", H, *([H] * 7))
        self.context_create = bind("vloodx_session_create", H, U, H)
        self.context_destroy = bind("vloodx_session_destroy", U, H)
        self.create = bind("vloodx_session_seeded_create_versioned", H, *([H] * 13))
        self.load = bind("vloodx_session_seeded_load", H, H, c.c_char_p, N)
        self.save_native = bind("vloodx_seeded_checkpoint", H, H, P(B), N)
        self.inspect_native = bind("vloodx_seeded_inspect", U, H, H, H, H, P(H), N)
        self.available_native = bind("vloodx_seeded_availability", U, H, H, H, H)
        self.erase_native = bind("vloodx_seeded_erase", U, H, H, H, H, H)
        self.put_native = bind("vloodx_seeded_put", U, H, H, H, H, U)
        self.step_native = bind("vloodx_seeded_step", U, H)
        self.stats_native = bind("vloodx_seeded_stats", H, H, P(H), N)
        self.plan_native = bind("vloodx_seeded_region_plan", H, H, *([H] * 6), P(B), N)
        self.switch_native = bind("vloodx_seeded_region_switch", H, H, c.c_char_p, N, P(B), N)
        self.render_rgb = bind("vloodx_seeded_perspective_rgb_v1", H, H, U, U, P(D), N, U, P(B), N, P(H), N)
        self.render_rgb_memoized = None
        if hasattr(self.lib, "vloodx_seeded_perspective_rgb_memoized_v1"):
            self.render_rgb_memoized = bind("vloodx_seeded_perspective_rgb_memoized_v1", H, H, U, U, P(D), N, U, P(B), N, P(H), N)
        self.render_quality = bind("vloodx_seeded_perspective_render_quality_v2", H, H, U, U, P(D), N, U, P(H), N, P(H), N)
        self.render_native = bind("vloodx_seeded_perspective_render", H, H, U, U, P(D), N, P(H), N, P(H), N)
        self.player_probe_native = bind("vloodx_seeded_player_probe", U, H, D, D, D)
        self.player_put_native = bind("vloodx_seeded_player_put", U, H, D, D, D, H, H, H, U)
        self.player_step_native = bind("vloodx_seeded_player_step", U, H, P(D), N, D, D, U, U, P(D), N)
        self.pick_native = bind("vloodx_seeded_perspective_pick", U, H, U, U, P(D), N, U, U, P(H), N, P(D), N)

    def genesis_height(self, seed, width, depth, height, x, y):
        return self.genesis_height_native(self.recipe_version,seed,width,depth,height,x,y)

    def _ensure_live(self):
        if self._poisoned or not self.handle:
            raise RuntimeError("Close and reopen the last durable seeded world.")

    def _read_native(self, fn, *args, limit):
        self._ensure_live()
        size = fn(self.handle, *args, None, 0)
        if not 0 < size <= limit:
            raise RuntimeError(fn.__name__)
        out = (B * size)()
        if fn(self.handle, *args, out, size) != size:
            raise RuntimeError("Incomplete native response")
        return bytes(out)

    def checkpoint(self):
        return self._read_native(self.save_native, limit=CHECKPOINT_MAX)

    def _page(self, record):
        if not isinstance(record, dict):
            raise ValueError("Invalid page record")
        sha = record.get("file")
        if not isinstance(sha, str) or not SHA.fullmatch(sha):
            raise ValueError("Invalid page hash")
        path = self.pages / sha
        data = bounded_read(path, PAGE_MAX)
        if digest(data) != sha:
            raise ValueError("Corrupt cold page")
        text = data.decode("utf-8")
        if json.loads(text)["sha256"] != record["native"]:
            raise ValueError("Page reservation mismatch")
        return text

    def _persist_page(self, packet):
        data = packet.encode("utf-8")
        if not 0 < len(data) <= PAGE_MAX:
            raise ValueError("Invalid native page")
        sha = digest(data)
        native_sha = json.loads(packet)["sha256"]
        if not SHA.fullmatch(native_sha):
            raise ValueError("Invalid native page digest")
        record = {"file": sha, "native": native_sha}
        path = self.pages / sha
        if path.exists():
            self._page(record)
            # A previous page rename may have succeeded before an fsync
            # failure. Reconfirm its directory entry before reuse.
            sync_directory(self.pages)
        else:
            durable_replace(path, data)
        return record

    def _validate_pages(self, cp, mapping, verify_contents=False):
        recipe, window, reservations = native_manifest(cp)
        cx, cy = (recipe["width"] + 15) // 16, (recipe["depth"] + 15) // 16
        expected = {}
        for r in reservations:
            key = r["key"]
            name = f"{key % cx}:{key // cx % cy}:{key // (cx * cy)}"
            expected[name] = r["sha256"]
        if not isinstance(mapping, dict) or set(mapping) != set(expected) or any(not KEY.fullmatch(k) for k in mapping):
            raise ValueError("Page manifest disagrees with native reservations")
        for key in expected:
            record = mapping[key]
            if not isinstance(record, dict) or record.get("native") != expected[key] or not SHA.fullmatch(record.get("file", "")):
                raise ValueError("Page is not the reserved native packet")
            if verify_contents:
                self._page(record)
        return recipe, window

    def _commit_manifest(self, mapping):
        cp = self.checkpoint()
        self._validate_pages(cp, mapping)
        data = encoded({"version": 1, "checkpoint": cp.decode("utf-8"), "pages": mapping, "player": self.player_state})
        if not 0 < len(data) <= MANIFEST_MAX:
            raise ValueError("Seeded save exceeds the manifest read bound")
        durable_replace(self.manifest, data)
        self.page_index = mapping

    def __enter__(self):
        self._lock_file = (self.folder / ".lock").open("a+b")
        try:
            fcntl.flock(self._lock_file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self._lock_file.close()
            self._lock_file = None
            raise RuntimeError("Seeded world is already open.")
        try:
            if self.enter() != 0:
                raise RuntimeError("Native thread registration failed")
            self._entered = True
            self.context = self.context_create(1, 262144)
            if not self.context:
                raise RuntimeError("Native context allocation failed")
            if self.manifest.exists():
                data = json.loads(bounded_read(self.manifest, MANIFEST_MAX))
                if data.get("version") != 1:
                    raise ValueError("Unsupported seeded save")
                cp = data["checkpoint"].encode("utf-8")
                if not 0 < len(cp) <= CHECKPOINT_MAX:
                    raise ValueError("Invalid checkpoint size")
                recipe, b = self._validate_pages(cp, data["pages"], verify_contents=True)
                self.handle = self.load(self.context, cp, len(cp))
                self.seed = recipe["seed"]
                self.recipe_version = recipe["version"]
                self.size = tuple(recipe[k] for k in ("width", "depth", "height"))
                self.bounds = tuple(b[k] for k in ("x0", "y0", "z0", "x1", "y1", "z1"))
                self.page_index = data["pages"]
                player = data.get("player")
                if player is not None:
                    if not isinstance(player,list) or len(player)!=8 or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in player) or player[6] not in (0,1) or player[7] not in (0,1):
                        raise ValueError("Invalid saved native player state")
                    self.player_state=tuple(player)
            else:
                if self.bounds is None:
                    x, y = self.size[0] // 2, self.size[1] // 2
                    top = self.genesis_height(self.seed, *self.size, x, y)
                    if not top:
                        raise ValueError("Invalid genesis recipe")
                    self.bounds = window_at(self.size, (x, y, min(top + 6, self.size[2] - 1)))
                self.handle = self.create(self.context, self.recipe_version, self.seed, *self.size, self.quota, *self.bounds)
                if self.handle:
                    self._commit_manifest({})
            if not self.handle:
                raise RuntimeError("Native seeded allocation/load failed")
            return self
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def __exit__(self, *exc):
        try:
            if self.context and not self.context_destroy(self.context):
                raise RuntimeError("Native context release failed")
        finally:
            self.context = self.handle = 0
            if self._entered:
                self.leave()
                self._entered = False
            if self._lock_file is not None:
                self._lock_file.close()
                self._lock_file = None

    def player_probe(self, point):
        self._ensure_live()
        return self.player_probe_native(self.handle,*point)

    def player_step(self, dx, dy, jump=False, sprint=False):
        self._ensure_live()
        if self.player_state is None:
            raise RuntimeError("Missing native player state")
        state=(D*8)(*self.player_state)
        out=(D*8)()
        if not self.player_step_native(self.handle,state,8,dx,dy,int(jump),int(sprint),out,8):
            raise RuntimeError("Native player step rejected")
        self.player_state=tuple(out)
        return self.player_state

    def stats(self):
        self._ensure_live()
        out = (H * 12)()
        if self.stats_native(self.handle, out, 12) != 12:
            raise RuntimeError("Seeded stats failed")
        return tuple(out)

    def inspect(self, point):
        self._ensure_live()
        out = (H * 3)()
        if not self.inspect_native(self.handle, *point, out, 3):
            return None
        return tuple(out)

    def erase(self, point, identity):
        self._ensure_live()
        if not self.erase_native(self.handle, *point, identity):
            return False
        self.save()
        return True

    def put(self, point, material):
        self._ensure_live()
        if not self.put_native(self.handle, *point, material):
            return False
        self.save()
        return True

    def put_walk(self, point, material):
        self._ensure_live()
        if self.player_state is None:
            return False
        if not self.player_put_native(self.handle, *self.player_state[:3], *point, material):
            return False
        self.save()
        return True

    def step(self):
        self._ensure_live()
        if not self.step_native(self.handle):
            raise RuntimeError("Native granular step failed")

    def save(self):
        self._ensure_live()
        try:
            self._commit_manifest(self.page_index.copy())
        except BaseException:
            self._poisoned = True
            raise

    def travel(self, bounds):
        self._ensure_live()
        if bounds == self.bounds:
            return
        plan = json.loads(self._read_native(self.plan_native, *bounds, limit=REGION_MAX))
        staged = self.page_index.copy()
        incoming = []
        for coord in plan["incoming"]:
            key = coordinate_key(coord)
            incoming.append(self._page(staged.pop(key)))
        for page in plan["outgoing"]:
            key = coordinate_key(page["coord"])
            staged[key] = self._persist_page(page["packet"])
        request = encoded({"schema_version": 1, "bounds": plan["bounds"], "world_version": plan["world_version"],
                           "tick": plan["tick"], "token": plan["token"], "packets": incoming})
        need = self.switch_native(self.handle, request, len(request), None, 0)
        if not 0 < need <= REGION_MAX:
            raise RuntimeError("Seeded region preflight rejected")
        out = (B * need)()
        actual = self.switch_native(self.handle, request, len(request), out, need)
        if not 0 < actual <= need:
            raise RuntimeError("Seeded region commit rejected")
        try:
            result = json.loads(bytes(out[:actual]))
            if result["outgoing"] != plan["outgoing"]:
                raise RuntimeError("Native region receipt disagrees with durable preview")
            # Immutable packets are durable. Before rename, the old save
            # remains; after rename an unconfirmed directory fsync makes
            # commit status uncertain. Either complete generation is valid.
            self._commit_manifest(staged)
            self.bounds = bounds
        except BaseException:
            self._poisoned = True
            raise

    def frame(self, width, height, camera, quality=6):
        self._ensure_live()
        n = width * height * 3
        if len(self._rgb) != n:
            self._rgb = bytearray(n)
        pixels = (B * n).from_buffer(self._rgb)
        meta = (H * 6)()
        key = (width, height, quality, tuple(camera))
        # Select only a native entry point. Native checks the exact world
        # version, residency and camera bits; Python never caches pixels.
        renderer = self.render_rgb
        if width == 1920 and height == 1080 and key == self._rgb_last_camera and self.render_rgb_memoized is not None:
            renderer = self.render_rgb_memoized
        if renderer(self.handle, width, height, (D * 12)(*camera), 12, quality, pixels, n, meta, 6) != n:
            raise RuntimeError("Native RGB perspective failed")
        self._rgb_last_camera = key
        return self._rgb, tuple(meta)

    def frame_reference(self, width, height, camera, quality=6):
        self._ensure_live()
        n = width * height * 6
        if len(self._words) != n:
            self._words = (H * n)()
        meta = (H * 6)()
        camera = (D * 12)(*camera)
        if self.render_quality(self.handle, width, height, camera, 12, quality, self._words, n, meta, 6) != n:
            raise RuntimeError("Native perspective failed")
        # Presentation only: copy the native RGB word's bytes. No geometry
        # or lighting is reconstructed by Python.
        words = memoryview(self._words).cast("B")
        count = width * height
        if len(self._rgb) != count * 3:
            self._rgb = bytearray(count * 3)
        for k in range(3):
            self._rgb[k::3] = words[2-k::48]
        return self._rgb, tuple(meta)

    def pick(self, width, height, camera, x, y):
        self._ensure_live()
        meta, geometry = (H * 6)(), (D * 5)()
        if not self.pick_native(self.handle, width, height, (D * 12)(*camera), 12, x, y, meta, 6, geometry, 5):
            raise RuntimeError("Native pick failed")
        return tuple(meta), tuple(geometry)

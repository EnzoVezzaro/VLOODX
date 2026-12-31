"""Tidefall world port v1. Single owner, same thread, one native world."""
import ctypes as c
import os
import json
from pathlib import Path
import sys

ROOT = Path(os.environ["TIDE_SDK"]).resolve()
SIZE = (18, 8, 7)
RELEASE = "v0.8.0" if sys.platform=="darwin" else "v0.8.1"
LOCAL = os.environ.get("TIDE_LOCAL_BUILD") == "1"
if LOCAL:
    RELEASE = "local-abi1"
U, I, H = c.c_uint32, c.c_int32, c.c_uint64


class World:
    def __init__(self, size=SIZE):
        if not LOCAL:
            manifest = json.loads((ROOT/"manifest.json").read_text())
            if "v"+manifest["version"]!=RELEASE or manifest["abi_version"]!=1:
                raise RuntimeError("Expected pinned platform Vloodx ABI 1")
        self.size = size
        self.resident = {}
        self.staging = 0
        ext = "dylib" if sys.platform == "darwin" else "so"
        lib = c.CDLL(str(ROOT / "lib" / ("libvloodx." + ext)))

        def bind(name, result, *args):
            fn = getattr(lib, name)
            fn.restype, fn.argtypes = result, args
            return fn

        self.enter = bind("blood_thread_enter", I)
        self.leave = bind("blood_thread_leave", None)
        self.trap = bind("blood_last_trap_code", I)
        self.version = bind("vloodx_sdk_version", U)
        self.create = bind("vloodx_world_create", H, U, U, U)
        self.destroy = bind("vloodx_world_destroy", U, H)
        self.material = bind("vloodx_world_material", U, H, I, I, I)
        self.identity = bind("vloodx_world_id", H, H, I, I, I)
        self.place = bind("vloodx_world_put", U, H, I, I, I, U)
        self.remove = bind("vloodx_world_erase", U, H, I, I, I)
        self.advance = bind("vloodx_world_step", U, H, U)

        D, N, P = c.c_double, c.c_size_t, c.POINTER
        self.plane = bind("vloodx_world_copy_materials", H, H, P(c.c_uint8), N)
        self.load = bind("vloodx_world_load_checkpoint", H, c.c_char_p, N)
        self.hz = bind("vloodx_world_model_hz", H, H)
        self.time = bind("vloodx_world_tick", H, H)
        self.configure = bind("vloodx_world_configure_grid", U, H, U, U)
        self.save = bind("vloodx_world_save_checkpoint", H, H, P(c.c_uint8), N)
        args = (H, U, U, P(D), N, U)
        self.render = bind("vloodx_world_perspective_render", H, *args, P(H), N, P(H), N)
        self.pick = bind("vloodx_world_perspective_pick", U, *args, U, U, P(H), N, P(D), N)

        self.audit = None
        if LOCAL or RELEASE=="v0.8.1":
            self.audit = bind("vloodx_world_perspective_audit", H, *args,
                              P(H), N, P(H), N, P(H), N, H, P(H), N)

    def checkpoint(self):
        n = self.save(self.handle, None, 0)
        if not 0 < n <= 16777216:
            raise RuntimeError("Unsupported checkpoint")
        buf = (c.c_uint8*n)()
        if self.save(self.handle, buf, n) != n:
            raise RuntimeError("Incomplete checkpoint")
        return bytes(buf)

    def __enter__(self):
        if self.enter() != 0:
            raise RuntimeError("Blood thread registration failed")
        try:
            if self.version() != 1:
                raise RuntimeError("Expected ABI 1")
            self.handle = self.create(*self.size)
            if not self.handle:
                raise RuntimeError("World allocation failed")
            return self
        except BaseException:
            self.leave()
            raise

    def __exit__(self, *exc):
        try:
            if self.staging and self.destroy(self.staging)!=1:
                raise RuntimeError('Staging teardown')
            for handle in self.resident.values():
                if self.destroy(handle)!=1:
                    raise RuntimeError("Resident teardown")
            self.resident.clear()
            self.call(self.destroy)
        finally:
            self.handle = None
            self.leave()

    def call(self, fn, *args):
        if not self.handle or fn(self.handle, *args) != 1:
            raise RuntimeError(fn.__name__)

    def inspect(self, point):
        material = self.material(self.handle, *point)
        if material == 255 or self.trap():
            raise ValueError(point)
        identity = self.identity(self.handle, *point)
        if self.trap() or bool(material) != bool(identity):
            raise RuntimeError("Invalid identity")
        return material, identity

    def put(self, point, material):
        self.call(self.place, *point, material)

    def erase(self, point):
        self.call(self.remove, *point)

    def tick(self):
        self.call(self.advance, 1)

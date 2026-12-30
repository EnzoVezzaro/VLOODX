"""Tidefall world port v1. Single owner, same thread, one native world."""
import ctypes as c
import os
from pathlib import Path
import sys

ROOT = Path(os.environ["TIDE_SDK"]).resolve()
SIZE = (18, 8, 7)
RELEASE = "v0.7.4"
U, I, H = c.c_uint32, c.c_int32, c.c_uint64


class World:
    def __init__(self):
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

    def __enter__(self):
        if self.enter() != 0:
            raise RuntimeError("Blood thread registration failed")
        try:
            if self.version() != 1:
                raise RuntimeError("Expected ABI 1")
            self.handle = self.create(*SIZE)
            if not self.handle:
                raise RuntimeError("World allocation failed")
            return self
        except BaseException:
            self.leave()
            raise

    def __exit__(self, *exc):
        try:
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

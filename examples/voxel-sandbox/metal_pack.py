"""Opt-in presentation only. No alternate renderer or simulation."""
import ctypes as c
from pathlib import Path


class MetalPack:
    def __init__(self, path, pixels):
        self.lib = c.CDLL(str(Path(path).resolve(strict=True)))
        self.lib.blood_thread_leave.restype = None
        self.convert = self.lib.blood_gpu_bgrx
        self.convert.argtypes = [c.c_void_p, c.c_size_t, c.c_void_p, c.c_size_t,
                                 c.POINTER(c.c_uint64), c.c_size_t]
        self.convert.restype = c.c_uint8
        self.data = (c.c_uint32 * pixels)()
        self.gpu_ns = c.c_uint64()

    def __enter__(self):
        if self.lib.blood_thread_enter():
            raise RuntimeError("Metal pack registration failed")
        return self

    def __exit__(self, *exc):
        self.lib.blood_thread_leave()

    def bgrx(self, words):
        code = self.convert(words, c.sizeof(words), self.data, c.sizeof(self.data),
                            c.byref(self.gpu_ns), 1)
        if code or self.lib.blood_last_trap_code():
            raise RuntimeError(f"Metal frame pack failed ({code})")
        return self.data

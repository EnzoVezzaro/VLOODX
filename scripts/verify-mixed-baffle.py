#!/usr/bin/env python3
"""Actual owning mixed rotated boundary through C ABI and fresh MCP hosts."""
import ctypes as C
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LIB = os.environ.get("VLOODX_BAFFLE_SDK", str(ROOT / "build" / ("libvloodx.dylib" if sys.platform == "darwin" else "libvloodx.so")))
MCP = os.environ.get("VLOODX_BAFFLE_MCP", str(ROOT / "build/vloodx-mcp"))
lib = C.CDLL(LIB)
u32, u64, i32, f64 = C.c_uint32, C.c_uint64, C.c_int32, C.c_double
buf = C.POINTER(C.c_uint8)

def bind(name, ret, *args):
    f = getattr(lib, name)
    f.restype, f.argtypes = ret, args
    return f

enter = bind("blood_thread_enter", i32)
leave = bind("blood_thread_leave", None)
create = bind("vloodx_world_create", u64, u32, u32, u32)
destroy = bind("vloodx_world_destroy", u32, u64)
configure = bind("vloodx_world_configure_grid", u32, u64, u32, u32)
put = bind("vloodx_world_put", u32, u64, i32, i32, i32, u32)
migrate = bind("vloodx_world_migrate_mixed", u32, u64, u32)
set_boundary = bind("vloodx_world_mixed_baffle_set", u32, u64, u64, C.POINTER(f64), C.c_size_t)
clear = bind("vloodx_world_mixed_baffle_clear", u32, u64, u64)
boundary = bind("vloodx_world_mixed_baffle_snapshot", u64, u64, buf, C.c_size_t)
save = bind("vloodx_world_save_checkpoint", u64, u64, buf, C.c_size_t)
load = bind("vloodx_world_load_checkpoint", u64, buf, C.c_size_t)
step = bind("vloodx_world_step", u32, u64, u32)
contract = bind("vloodx_world_contract", u64, u64, C.POINTER(u64), C.c_size_t)
render = bind("vloodx_world_render_pixels", u64, u64, u32, u32, u32, u32, u32, i32, i32, u32, C.POINTER(u64), C.c_size_t)
capabilities = bind("vloodx_sdk_capabilities", u64)
query = bind("vloodx_world_geometry_query", u32, u64, *([f64]*7), C.POINTER(u64), C.c_size_t, C.POINTER(f64), C.c_size_t)

def packet(fn, handle):
    n = fn(handle, None, 0)
    assert 0 < n <= 16777216
    out = (C.c_uint8 * n)()
    assert fn(handle, out, n) == n
    return bytes(out)

def render_c(h, turn):
    n = 320 * 240
    out = (u64 * n)()
    assert render(h, 320, 240, turn, 1, 1000, 0, 0, 1, out, n) == n
    return tuple(out)

def decode(f):
    raw = f["pixels"]
    out = []
    for k in range(0, len(raw), 9):
        p = sum((ord(raw[k+1+i])-48) << (6*i) for i in range(8))
        out.extend([p] * (ord(raw[k])-47))
    assert len(out) == f["width"] * f["height"]
    assert sum(p >> 24 != 0 for p in out) == f["visible_pixels"]
    return tuple(out)

class Native:
    def __enter__(self):
        self.p = subprocess.Popen([MCP], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.seq = 0
        self.rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                "clientInfo": {"name": "mixed-baffle", "version": "1"}})
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"})+"\n")
        self.p.stdin.flush()
        return self
    def rpc(self, method, params):
        self.seq += 1
        self.p.stdin.write(json.dumps({"jsonrpc":"2.0","id":self.seq,"method":method,"params":params})+"\n")
        self.p.stdin.flush()
        while True:
            line = self.p.stdout.readline()
            assert line, "native MCP terminated"
            r = json.loads(line)
            if r.get("id") == self.seq:
                assert "error" not in r, r
                return r["result"]
    def op(self, op, reject=False, **kw):
        r = self.rpc("tools/call", {"name":"vloodx_world","arguments":{"op":op,**kw}})
        assert bool(r.get("isError")) == reject, r
        return r.get("structuredContent")
    def checkpoint(self):
        return self.op("checkpoint")["text"].encode()
    def frame(self, turn):
        f = self.op("frame", fw=320, fh=240, turn=turn, detail=1)
        return f, decode(f)
    def __exit__(self, kind, value, tb):
        self.p.stdin.close()
        try:
            self.p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.p.kill()
            self.p.wait()

q = (math.cos(.3), 0., math.sin(.3), 0.)
values = (f64 * 10)(1.5, 1.5, 1.4, .5, .4, .08, *q)
baffle = {"id":1,"position":{"x":1.5,"y":1.5,"z":1.4},
          "half":{"x":.5,"y":.4,"z":.08},
          "rotation":dict(zip("wxyz",q))}
assert enter() == 0
h = restored = 0
try:
    assert capabilities() & (1 << 28)
    h = create(30,30,30)
    assert h
    with Native() as m:
        schema = next(x["inputSchema"] for x in m.rpc("tools/list",{})["tools"] if x["name"] == "vloodx_world")
        assert {"mixed_baffle_set","mixed_baffle_clear","mixed_baffle_snapshot"} <= set(schema["properties"]["op"]["enum"])
        m.op("create",width=30,depth=30,height=30)
        assert set_boundary(h,1,values,10)==0
        m.op("mixed_baffle_set",reject=True,baffle=baffle)
        assert configure(h,1000,9810)==1
        m.op("configure_grid",edge_dmm=1000,gravity_mm=9810)
        # First parcel is behind the baffle along turn-zero camera ray.
        # Boundary geometry ID deliberately equals its matter ID.
        for x,y,z,mat in [(11,11,10,3),(14,12,21,3),(14,17,21,4)]:
            assert put(h,x,y,z,mat)==1
            m.op("put",x=x,y=y,z=z,material=mat)
        assert migrate(h,1000)==1
        m.op("migrate_mixed",edge_dmm=1000)
        before=packet(save,h)
        assert before==m.checkpoint()
        raw_before=render_c(h,0)
        _, plain=m.frame(0)
        assert raw_before==plain
        query_args=(2.15,2.15,2.05,-1.,-1.,-1.,3.)
        meta=(u64*2)(99,99); out=(f64*7)()
        assert query(h,*query_args,meta,2,out,7)==1 and meta[0]==1
        ray=dict(zip(("origin_x_m","origin_y_m","origin_z_m","direction_x","direction_y","direction_z","limit_m"),query_args))
        assert m.op("geometry_query",**ray)["hit"]["id"]==1
        assert set_boundary(h,1,values,9)==0 and packet(save,h)==before
        bad=(f64*10)(*list(values))
        bad[3]=8.0
        assert set_boundary(h,1,bad,10)==0
        m.op("mixed_baffle_set",reject=True,baffle={**baffle,"half":{"x":8,"y":.4,"z":.08}})
        assert packet(save,h)==before==m.checkpoint()
        assert set_boundary(h,1,values,10)==1
        m.op("mixed_baffle_set",baffle=baffle)
        state=json.loads(packet(boundary,h))
        assert state==m.op("mixed_baffle_snapshot") and state["boundary"]==baffle
        probe=(C.c_uint8*1)(0xA5)
        assert boundary(h,probe,1)>1 and probe[0]==0xA5
        c=(u64*8)()
        assert contract(h,c,8)==8 and c[1]&65536 and c[6]==64 and c[7]==256
        committed=packet(save,h)
        assert committed==m.checkpoint()
        meta=(u64*2)(99,99)
        assert query(h,*query_args,meta,2,out,7)==0 and list(meta)==[99,99]
        assert m.op("geometry_query",**ray)=={"hit":None}
        assert set_boundary(h,1,values,10)==0 and clear(h,2)==0
        m.op("mixed_baffle_set",reject=True,baffle=baffle)
        m.op("mixed_baffle_clear",reject=True,id=2)
        assert packet(save,h)==committed==m.checkpoint()
        for turn in range(4):
            raw=render_c(h,turn)
            f,pixels=m.frame(turn)
            assert raw==pixels
            assert f["mixed_owner_ids"]==["1","2","3"]
            assert any(p >> 24 == 0 and p != 0x101b28 for p in raw)
            if turn==0:
                assert any(old>>24 and new>>24==0 and new!=0x101b28 for old,new in zip(raw_before,raw)), "boundary must actually occlude matter"
        assert packet(save,h)==committed==m.checkpoint()
        for _ in range(16):
            assert step(h,5)==1
            m.op("step",steps=5,compact=True)
        assert packet(save,h)==m.checkpoint()
        assert json.loads(packet(boundary,h))==m.op("mixed_baffle_snapshot")
        assert json.loads(packet(boundary,h))["contacts"]>0
        checkpoint=packet(save,h)
    data=(C.c_uint8*len(checkpoint)).from_buffer_copy(checkpoint)
    restored=load(data,len(checkpoint))
    assert restored
    with Native() as m:
        m.op("restore_checkpoint",text=checkpoint.decode())
        assert packet(save,restored)==checkpoint==m.checkpoint()
        assert render_c(restored,1)==m.frame(1)[1]
        for _ in range(4):
            assert step(restored,5)==1
            m.op("step",steps=5,compact=True)
        assert packet(save,restored)==m.checkpoint()
        assert clear(restored,1)==1
        m.op("mixed_baffle_clear",id=1)
        assert json.loads(packet(boundary,restored))==m.op("mixed_baffle_snapshot")=={"boundary":None,"contacts":0}
        assert packet(save,restored)==m.checkpoint()
        print("PASS owning native C/MCP baffle set/reject/clear, actual opaque rotated RGB depth and matter-owner parity, fixed ticks and fresh-process checkpoint SHA-256",hashlib.sha256(packet(save,restored)).hexdigest())
finally:
    if restored: assert destroy(restored)==1
    if h: assert destroy(h)==1
    leave()

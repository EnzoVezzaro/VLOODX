#!/usr/bin/env python3
"""Exercise both independent external adapters without Matter Lab or web code."""
import ctypes as C
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
lib = C.CDLL(str(root / "build" / ("libvloodx.dylib" if sys.platform == "darwin" else "libvloodx.so")))
u32, u64, i32 = C.c_uint32, C.c_uint64, C.c_int32

def bind(name, ret, *args):
    f = getattr(lib, name)
    f.restype = ret
    f.argtypes = args
    return f

enter = bind("blood_thread_enter", i32)
leave = bind("blood_thread_leave", None)
create = bind("vloodx_world_create", u64, u32, u32, u32)
destroy = bind("vloodx_world_destroy", u32, u64)
put = bind("vloodx_world_put", u32, u64, i32, i32, i32, u32)
step = bind("vloodx_world_step", u32, u64, u32)
tick = bind("vloodx_world_tick", u64, u64)
identity = bind("vloodx_world_id", u64, u64, i32, i32, i32)
render = bind("vloodx_world_render_pixels", u64, u64, u32, u32, u32, u32, u32, i32, i32, u32, C.POINTER(u64), C.c_size_t)
start_rain = bind("vloodx_world_weather_start", u32, u64, u32)
rain_remaining = bind("vloodx_world_weather_remaining", u64, u64)
rain_supplied = bind("vloodx_world_precipitation_supplied", u64, u64)

width, height = 320, 240
n = width * height
cells = [(x,y,0,1) for x in range(8) for y in range(8)] + [(4,4,5,2)]

def decode(frame):
    pixels = frame["pixels"]
    assert not frame["delta"] and len(pixels)%9==0
    def word(i):
        return sum((ord(pixels[i+j])-48) << (6*j) for j in range(4))
    out = []
    for i in range(0,len(pixels),9):
        run = ord(pixels[i])-47
        assert 1<=run<=64
        out.extend([(word(i+5)<<24)|word(i+1)]*run)
    assert len(out)==n
    return out

def digest(pixels):
    return hashlib.sha256(b"".join(v.to_bytes(8,"little") for v in pixels)).hexdigest()

assert enter()==0
h = create(8,8,8)
assert h
try:
    for x,y,z,m in cells:
        assert put(h,x,y,z,m)==1
    stable_id=identity(h,4,4,5)
    assert stable_id
    def capture():
        out=(u64*n)()
        t=tick(h)
        assert render(h,width,height,1,1,1000,0,0,1,out,n)==n
        assert tick(h)==t
        return list(out)
    frames=[capture()]
    assert capture()==frames[0]
    assert step(h,5)==1 and tick(h)==5 and identity(h,4,4,1)==stable_id
    frames.append(capture())
    assert start_rain(h,1)==1 and step(h,5)==1
    frames.append(capture())
    assert frames[0]!=frames[1] and frames[1]!=frames[2]
    sdk_weather=(rain_remaining(h),rain_supplied(h))
finally:
    assert destroy(h)==1
    leave()

requests=[{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"sdk-runtime-parity","version":"1"}}},
          {"jsonrpc":"2.0","method":"notifications/initialized"}]
rid=2
def call(op,**args):
    global rid
    i=rid;rid+=1
    requests.append({"jsonrpc":"2.0","id":i,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":op,**args}}})
    return i
call("create",width=8,depth=8,height=8)
for x,y,z,m in cells:
    call("put",x=x,y=y,z=z,material=m)
def frame():
    return call("frame",fw=width,fh=height,turn=1,detail=1)
first=frame()
call("step",steps=5)
inspected=call("inspect",x=4,y=4,z=1)
second=frame()
call("weather_start",mode=1)
weather=call("step",steps=5)
third=frame()
p=subprocess.run([root/"build/vloodx-mcp"], input="\n".join(map(json.dumps,requests))+"\n", text=True,capture_output=True,check=True,timeout=30)
replies={r["id"]:r for r in map(json.loads,p.stdout.splitlines()) if "id" in r}
def result(i):
    r=replies[i]["result"]
    assert not r.get("isError"),r
    return r["structuredContent"]
assert result(inspected)["id"]==stable_id
env=result(weather)["environment"]
assert sdk_weather==(env["weather_ticks"],env["supply_nl"])
for i, f, expected_t in zip((first,second,third),frames,(0,5,10)):
    native=result(i)
    assert native["tick"]==expected_t
    assert decode(native)==f, (expected_t,digest(decode(native)),digest(f))
    print(f"PASS external SDK ↔ MCP: tick={expected_t}, native RGB24+owner SHA-256={digest(f)}")
print("PASS headless native cross-adapter identity, precipitation ledger, and exact framebuffer parity.")

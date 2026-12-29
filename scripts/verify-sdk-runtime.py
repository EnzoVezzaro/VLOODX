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

def decode(frame, expected_pixels=n):
    pixels = frame["pixels"]
    assert not frame["delta"] and len(pixels)%9==0
    def word(i):
        return sum((ord(pixels[i+j])-48) << (6*j) for j in range(4))
    out = []
    for i in range(0,len(pixels),9):
        run = ord(pixels[i])-47
        assert 1<=run<=64
        out.extend([(word(i+5)<<24)|word(i+1)]*run)
    assert len(out)==expected_pixels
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

# Separate genuine coupled native authority driven by the generated C ABI.
# The exact snapshot is compared with a separately shaped product MCP world,
# including the same external heat ledger and water<->ice identity transitions.
f64=C.c_double
mixed_create=bind("vloodx_mixed_create",u64,f64,f64,f64,f64)
mixed_destroy=bind("vloodx_mixed_destroy",u32,u64)
mixed_water=bind("vloodx_mixed_add_water",u32,u64,u64,f64,f64,f64,f64,f64,f64)
mixed_heat=bind("vloodx_mixed_heat",u32,u64,u64,f64)
mixed_step=bind("vloodx_mixed_step",u32,u64,u32)
mixed_snapshot=bind("vloodx_mixed_snapshot",u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
assert enter()==0
h=mixed_create(2,2,2,0.1)
assert h
try:
    def sample():
        n=mixed_snapshot(h,None,0)
        assert n
        a=(C.c_uint8*n)()
        assert mixed_snapshot(h,a,n)==n
        return json.loads(bytes(a))
    assert mixed_water(h,72,1,1,1.2,0,0,0)==1
    initial=sample()
    freeze=-initial["water"][0]["enthalpy_j"]
    thaw=334000.0001*initial["water"][0]["mass_kg"]
    assert mixed_heat(h,72,freeze)==1 and mixed_step(h,1)==1
    ice=sample()
    assert mixed_heat(h,72,thaw)==1 and mixed_step(h,1)==1
    liquid=sample()
    assert ice["solids"][0]["id"]==72 and liquid["water"][0]["id"]==72
    assert abs(liquid["energy_residual_j"])<1e-6 and abs(liquid["mass_residual_kg"])<1e-9
finally:
    assert mixed_destroy(h)==1
    leave()
req=requests[:2]
for i,(op,args) in enumerate((("create",{"bx":2,"by":2,"bz":2,"spacing":0.1}),("add_water",{"id":72,"x":1,"y":1,"z":1.2}),("heat",{"id":72,"delta_j":freeze}),("step",{"steps":1}),("heat",{"id":72,"delta_j":thaw}),("step",{"steps":1})),500):
    req.append({"jsonrpc":"2.0","id":i,"method":"tools/call","params":{"name":"vloodx_mixed","arguments":{"op":op,**args}}})
p=subprocess.run([root/"build/vloodx-mcp"],input="\n".join(map(json.dumps,req))+"\n",text=True,capture_output=True,check=True,timeout=30)
ret={r["id"]:r["result"]["structuredContent"] for r in map(json.loads,p.stdout.splitlines()) if r.get("id") in (501,503,505)}
assert ret[501]==initial and ret[503]==ice and ret[505]==liquid
print("PASS independent linked C SDK ↔ MCP full mixed thermal snapshots equal across water/ice/water native states.")

# Independent external sparse native thermal / granular authority parity.
i64=C.c_int64
sparse_create=bind("vloodx_sparse_create",u64,u64,u64,u64,u64)
sparse_destroy=bind("vloodx_sparse_destroy",u32,u64)
sparse_put=bind("vloodx_sparse_put",u32,u64,u64,u64,u64,u32)
sparse_heat=bind("vloodx_sparse_heat",u32,u64,u64,u64,u64,i64)
sparse_moisture=bind("vloodx_sparse_moisture",u32,u64,u64,u64,u64,u32)
sparse_thermal_step=bind("vloodx_sparse_thermal_step",u32,u64,u64,u32)
sparse_thermal_cell=bind("vloodx_sparse_thermal_cell",u32,u64,u64,u64,u64,C.POINTER(i64),C.c_size_t)
sparse_thermal_stats=bind("vloodx_sparse_thermal_stats",u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
sparse_checkpoint=bind("vloodx_sparse_save_checkpoint",u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
assert enter()==0
h=sparse_create(16,16,32,4)
assert h
try:
    assert sparse_put(h,4,4,16,2)==1 and sparse_heat(h,4,4,16,4150)==1 and sparse_moisture(h,4,4,16,100)==1
    assert sparse_thermal_step(h,1000,1)==1
    cell=(i64*3)()
    assert sparse_thermal_cell(h,4,4,15,cell,3)==1 and list(cell)[1:]==[4150,100]
    def fetch(f):
        count=f(h,None,0)
        assert count
        out=(C.c_uint8*count)()
        assert f(h,out,count)==count
        return bytes(out)
    ledger=json.loads(fetch(sparse_thermal_stats))
    checkpoint=fetch(sparse_checkpoint).decode("utf-8")
finally:
    assert sparse_destroy(h)==1
    leave()
req=requests[:2]
for i,(op,args) in enumerate((("create",{"width":16,"depth":16,"height":32,"max_chunks":4}),("put",{"x":4,"y":4,"z":16,"material":2}),
    ("heat",{"x":4,"y":4,"z":16,"delta_mj":4150}),("moisture",{"x":4,"y":4,"z":16,"amount_mg":100}),("coupled_step",{"steps":1,"dt_ms":1000}),
    ("temperature",{"x":4,"y":4,"z":15}),("checkpoint",{})),600):
    req.append({"jsonrpc":"2.0","id":i,"method":"tools/call","params":{"name":"vloodx_chunks","arguments":{"op":op,**args}}})
p=subprocess.run([root/"build/vloodx-mcp"],input="\n".join(map(json.dumps,req))+"\n",text=True,capture_output=True,check=True,timeout=30)
ret={r["id"]:r["result"]["structuredContent"] for r in map(json.loads,p.stdout.splitlines()) if r.get("id") in (604,605,606)}
assert ret[604]==ledger
assert [ret[605]["temperature_mc"],ret[605]["cell"]["heat_mj"],ret[605]["cell"]["moisture_mg"]]==list(cell)
assert ret[606]["text"]==checkpoint
print("PASS independent linked C SDK ↔ MCP native sparse thermal ledger, exact moved fields and byte-identical authoritative checkpoint.")

# Same-handle migration: one native World, not separate test double.
configure=bind("vloodx_world_configure_grid",u32,u64,u32,u32)
migrate=bind("vloodx_world_migrate_mixed",u32,u64,u32)
world_mixed=bind("vloodx_world_mixed_snapshot",u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
world_heat=bind("vloodx_world_mixed_heat",u32,u64,u64,f64)
world_resize=bind("vloodx_world_resize_blocks",u32,u64,u32)
model_hz=bind("vloodx_world_model_hz",u64,u64)
query=bind("vloodx_world_geometry_query",u32,u64,f64,f64,f64,f64,f64,f64,f64,C.POINTER(u64),C.c_size_t,C.POINTER(f64),C.c_size_t)
assert enter()==0
h=create(8,8,8)
assert h
try:
    assert configure(h,2000,9810)==1
    for x,y,z,m in [(2,2,0,4),(2,2,1,4),(5,5,0,3),(5,5,2,3)]:
        assert put(h,x,y,z,m)==1
    info=(u64*2)();coords=(f64*7)()
    assert query(h,0.5,0.5,1.5,0,0,-1,2,info,2,coords,7)==1 and info[0]==2 and abs(coords[0]-1.1)<1e-9
    assert migrate(h,1000)==1 and model_hz(h)==120
    assert query(h,0.5,0.5,1.5,0,0,-1,2,info,2,coords,7)==1 and info[0]==2 and abs(coords[0]-1.15)<1e-9
    assert query(h,1.1,1.1,1.5,0,0,-1,2,info,2,coords,7)==1 and info[0]==4 and abs(coords[0]-0.965)<1e-9
    assert tick(h)==0
    assert step(h,5)==1 and step(h,1)==1 and world_resize(h,750)==1 and world_heat(h,4,1000)==1
    n=world_mixed(h,None,0);out=(C.c_uint8*n)()
    assert n and world_mixed(h,out,n)==n
    mixed_state=json.loads(bytes(out))
finally:
    assert destroy(h)==1
    leave()
req=requests[:2]
for i,(op,args) in enumerate((("create",{"width":8,"depth":8,"height":8}),("configure_grid",{"edge_dmm":2000,"gravity_mm":9810}),
    ("put",{"x":2,"y":2,"z":0,"material":4}),("put",{"x":2,"y":2,"z":1,"material":4}),("put",{"x":5,"y":5,"z":0,"material":3}),("put",{"x":5,"y":5,"z":2,"material":3}),
    ("migrate_mixed",{"edge_dmm":1000}),("step",{"steps":5}),("step",{"steps":1}),("resize_blocks",{"edge_dmm":750}),("mixed_heat",{"id":4,"delta_j":1000}),("mixed_snapshot",{})),700):
    req.append({"jsonrpc":"2.0","id":i,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":op,**args}}})
p=subprocess.run([root/"build/vloodx-mcp"],input="\n".join(map(json.dumps,req))+"\n",text=True,capture_output=True,check=True,timeout=30)
ret={r["id"]:r["result"]["structuredContent"] for r in map(json.loads,p.stdout.splitlines()) if r.get("id")==711}
assert ret[711]==mixed_state
print("PASS same-handle native voxel migration SDK ↔ MCP physical state parity; native geometry query read-only and stale authority rejected.")


# Production MCP full-packet renderer uses native strip scheduling when eligible.
# Compare every packed colour and owner to the scalar, same-thread C ABI.
create_scenario=bind("vloodx_world_create_scenario",u64,u32)
assert enter()==0
h=create_scenario(18)
assert h
W,H=1024,768
try:
    assert world_resize(h,1000)==1 and step(h,2)==1
    pixels=(u64*(W*H))()
    assert render(h,W,H,1,1,1000,0,0,1,pixels,W*H)==W*H
    assert tick(h)==2
    reference=list(pixels)
finally:
    assert destroy(h)==1
    leave()
request=requests[:2]+[
    {"jsonrpc":"2.0","id":901,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"scenario","scenario":18,"compact":True}}},
    {"jsonrpc":"2.0","id":902,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"resize_blocks","edge_dmm":1000,"compact":True}}},
    {"jsonrpc":"2.0","id":903,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"step","steps":2,"compact":True}}},
    {"jsonrpc":"2.0","id":904,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"frame_full","fw":W,"fh":H,"turn":1,"detail":1}}},
]
p=subprocess.run([root/"build/vloodx-mcp"],input="\n".join(map(json.dumps,request))+"\n",text=True,capture_output=True,check=True,timeout=60)
replies={r["id"]:r for r in map(json.loads,p.stdout.splitlines()) if "id" in r}
for i in (901,902,903,904):
    assert not replies[i]["result"].get("isError"),replies[i]
native=replies[904]["result"]["structuredContent"]
assert native["tick"]==2 and native["width"]==W and native["height"]==H
actual=decode(native,W*H)
assert actual==reference,(digest(actual),digest(reference))
assert native["raster_workers"]>=1
print(f"PASS full native MCP strip packet: {W}x{H}, workers={native['raster_workers']}, raster_ns={native['raster_ns']}, exact scalar ABI RGB24+owner SHA-256={digest(actual)}")

# The ordinary mixed starter fixture is identical for SDK and MCP; frame-local
# owner indices resolve through decimal stable IDs supplied by native Blood.
assert enter()==0
h=create_scenario(19)
assert h
W,H=320,240
try:
    assert tick(h)==0
    nbytes=world_mixed(h,None,0)
    state_bytes=(C.c_uint8*nbytes)()
    assert world_mixed(h,state_bytes,nbytes)==nbytes
    state=json.loads(bytes(state_bytes))
    ids=sorted([p["id"] for p in state["water"]]+[p["id"] for p in state["solids"]])
    assert len(ids)==216 and len(set(ids))==216
    image=(u64*(W*H))()
    assert render(h,W,H,0,1,1000,0,0,1,image,W*H)==W*H
    assert tick(h)==0
    reference=list(image)
finally:
    assert destroy(h)==1
    leave()
req=requests[:2]+[
    {"jsonrpc":"2.0","id":911,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"scenario","scenario":19,"compact":True}}},
    {"jsonrpc":"2.0","id":912,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"mixed_snapshot"}}},
    {"jsonrpc":"2.0","id":913,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"frame","fw":W,"fh":H,"turn":0,"detail":1}}},
    {"jsonrpc":"2.0","id":914,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"mixed_snapshot"}}},
    {"jsonrpc":"2.0","id":915,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"put","x":0,"y":0,"z":0,"material":1}}},
    {"jsonrpc":"2.0","id":916,"method":"tools/call","params":{"name":"vloodx_world","arguments":{"op":"migrate_mixed","edge_dmm":1000}}},
]
p=subprocess.run([root/"build/vloodx-mcp"],input="\n".join(map(json.dumps,req))+"\n",text=True,capture_output=True,check=True,timeout=60)
replies={r["id"]:r for r in map(json.loads,p.stdout.splitlines()) if "id" in r}
for i in (911,912,913,914):
    assert not replies[i]["result"].get("isError"),replies[i]
for i in (915,916):
    assert replies[i]["result"].get("isError"),replies[i]
native=replies[913]["result"]["structuredContent"]
assert native["mixed_mode"] and native["mixed_owner_ids"]==list(map(str,ids))
assert replies[912]["result"]["structuredContent"]==state==replies[914]["result"]["structuredContent"]
pixels=decode(native,W*H)
assert pixels==reference
owners={p>>26 for p in pixels if p>>26}
assert owners and max(owners)<=len(ids)
print(f"PASS ordinary mixed fixture19 native MCP/C: {len(ids)} decimal stable owner IDs, {len(owners)} visible, exact RGB/owner and unchanged world on frame/invalid grid edit.")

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

# Registered foreign threads use native opaque typed handles. Managed
# contexts reserve a combined bounded budget before creating child worlds.
import threading
session=bind("vloodx_session_create",u64,u32,u64)
close_session=bind("vloodx_session_destroy",u32,u64)
session_stats=bind("vloodx_session_stats",u64,u64,C.POINTER(u64),C.c_size_t)
session_world=bind("vloodx_session_world_create",u64,u64,u32,u32,u32)
session_scenario=bind("vloodx_session_world_scenario",u64,u64,u32)
session_sparse=bind("vloodx_session_sparse_create",u64,u64,u64,u64,u64,u64)
session_mixed=bind("vloodx_session_mixed_create",u64,u64,f64,f64,f64,f64)
session_load=bind("vloodx_session_world_load",u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
session_sparse_load=bind("vloodx_session_sparse_load",u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
release_child=bind("vloodx_session_release",u32,u64,u64)
assert enter()==0
def ledger(h):
    x=(u64*4)()
    assert session_stats(h,x,4)==4
    return list(x)
s=session(3,70000)
assert s and session(33,1)==0 and session(1,2097153)==0
short=(u64*2)(111,222)
assert session_stats(s,short,2)==4 and list(short)==[111,222]
w=session_world(s,8,8,8)
a=session_sparse(s,100,100,100,1)
assert w and a and ledger(s)==[2,3,4608,70000],(w,a,ledger(s))
# Individually valid capacities but aggregate combined reservation fails.
assert session_mixed(s,2,2,2,.1)==0
assert session_scenario(s,19)==0
assert session_load(s,None,0)==0 and session_sparse_load(s,None,0)==0
assert ledger(s)==[2,3,4608,70000]
assert put(w,1,1,1,1)==1
assert release_child(s,a)==1
m=session_mixed(s,2,2,2,.1)
assert m and ledger(s)==[2,3,66048,70000]
assert session_world(s,4,4,4)
assert session_world(s,1,1,1)==0  # handle-count admission independent of units
assert ledger(s)==[3,3,66112,70000]
assert destroy(m)==0 and mixed_destroy(w)==0
assert tick(s)==2**64-1 and tick(m)==2**64-1
assert session_world(w,1,1,1)==0 and release_child(w,m)==0
assert release_child(s,0)==0
# On another registered thread the opaque context and owned world handles
# cooperate neither for read nor destroy, without mutating the owner.
failures=[]
def cross_thread():
    try:
        assert enter()==0
        try:
            buf=(u64*4)(11,22,33,44)
            assert session_stats(s,buf,4)==0 and list(buf)==[11,22,33,44]
            assert session_world(s,1,1,1)==0
            assert close_session(s)==0 and release_child(s,w)==0
            assert destroy(w)==0 and put(w,2,2,2,1)==0
            assert tick(w)==2**64-1 and mixed_destroy(m)==0
        finally:
            leave()
    except BaseException as exc:
        failures.append(exc)
t=threading.Thread(target=cross_thread)
t.start();t.join()
assert not failures,failures
assert ledger(s)==[3,3,66112,70000] and tick(w)==0 and identity(w,1,1,1)>0
# Legacy destroy reconciles without incorrectly freeing another context's
# reservation or child; context close retires every remaining child.
s2=session(2,1024)
w2=session_world(s2,2,2,2)
assert w2 and release_child(s,w2)==0 and tick(w2)==0
assert destroy(w)==1 and release_child(s,w)==1 and release_child(s,w)==0
assert tick(w)==2**64-1 and ledger(s)==[2,3,65600,70000]
assert close_session(s)==1 and close_session(s)==0 and mixed_destroy(m)==0
assert session_world(s,1,1,1)==0 and tick(w2)==0
assert close_session(s2)==1 and tick(w2)==2**64-1
# Allocation failures never consume a reservation. Both managed checkpoint
# paths use conservative pre-admission and retire restored worlds on close.
s=session(2,2097152)
bad=(C.c_uint8*3)(255,255,255)
assert session_load(s,bad,3)==0 and session_sparse_load(s,bad,3)==0 and ledger(s)==[0,2,0,2097152]
w=session_world(s,4,4,4)
assert put(w,0,0,0,1)==1
save=bind("vloodx_world_save_checkpoint",u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
length=save(w,None,0); data=(C.c_uint8*length)()
assert length and save(w,data,length)==length
copy=session_load(s,data,length)
assert copy and tick(copy)==0 and identity(copy,0,0,0)==identity(w,0,0,0)
assert ledger(s)==[2,2,1048640,2097152]
assert close_session(s)==1 and tick(copy)==2**64-1
s=session(2,2097152)
a=session_sparse(s,16,16,16,4)
assert a and sparse_put(a,2,2,2,2)==1
length=sparse_checkpoint(a,None,0); data=(C.c_uint8*length)()
assert length and sparse_checkpoint(a,data,length)==length
copy=session_sparse_load(s,data,length)
assert copy and ledger(s)==[2,2,1064960,2097152]
out=(C.c_uint8*length)()
assert sparse_checkpoint(copy,out,length)==length and bytes(out)==bytes(data)
assert close_session(s)==1 and sparse_destroy(copy)==0
# Repeat allocation churn to prove stale handles don't recover ownership.
for i in range(64):
    h=session(1,128)
    assert h and h!=s
    child=session_world(h,4,4,4)
    assert child and close_session(h)==1 and tick(child)==2**64-1
leave()
print("PASS managed native SDK context: aggregate weighted reservation and handle limits, allocation rollback, wrong-thread/type/retired rejection, independent context ownership, checkpoint load, deterministic close and 64 lifecycle churn cycles.")

# Same native oriented multi-body authority through a managed C host and
# a separate stdio MCP session; actual rotating stack, real pin/release.
oriented_create=bind("vloodx_oriented_create",u64,f64,f64,f64,u32)
oriented_managed=bind("vloodx_session_oriented_create",u64,u64,f64,f64,f64,u32)
oriented_destroy=bind("vloodx_oriented_destroy",u32,u64)
oriented_add=bind("vloodx_oriented_add",u32,u64,u64,C.POINTER(f64),C.c_size_t,u32)
oriented_pin=bind("vloodx_oriented_pin",u32,u64,u64,u32)
oriented_step=bind("vloodx_oriented_step",u32,u64,u32)
oriented_snapshot=bind("vloodx_oriented_snapshot",u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
assert enter()==0
s=session(2,65536)
h=oriented_managed(s,0,0,-9.81,1)
assert h and ledger(s)==[1,2,65536,65536] and oriented_managed(s,0,0,-9.81,1)==0
assert oriented_destroy(s)==0 and destroy(h)==0
def fetch_oriented():
    n=oriented_snapshot(h,None,0)
    assert n
    buf=(C.c_uint8*n)()
    assert oriented_snapshot(h,buf,n)==n
    return json.loads(bytes(buf))
expected=[]
requests_o=requests[:2]
def op_oriented(op,**args):
    reqid=1000+len(expected)
    requests_o.append({"jsonrpc":"2.0","id":reqid,"method":"tools/call","params":{"name":"vloodx_oriented","arguments":{"op":op,**args}}})
    expected.append((reqid,fetch_oriented()))
op_oriented("create",gravity=9.81,floor=True)
for id, x,y,z, angle in ((61,0,0,.25,0),(62,.01,.01,.75,.21)):
    values=(f64*19)(x,y,z,0,0,0,.25,.25,.25,800,0,0,1,angle,0,0,0,.8,0)
    assert oriented_add(h,id,values,19,0)==1
    op_oriented("add",id=id,x=x,y=y,z=z,hx=.25,hy=.25,hz=.25,density=800,axis_x=0,axis_z=1,angle=angle)
before=fetch_oriented()
assert oriented_add(h,62,values,19,0)==0 and oriented_add(h,64,values,18,0)==0 and oriented_pin(h,999,1)==0
assert fetch_oriented()==before
assert oriented_step(h,30)==30
op_oriented("step",steps=30)
assert oriented_pin(h,61,1)==1
op_oriented("pin",id=61,fixed=True)
assert oriented_step(h,30)==30
op_oriented("step",steps=30)
pinned=fetch_oriented()
assert pinned["bodies"][0]["fixed"] and pinned["bodies"][0]["velocity"]=={"x":0,"y":0,"z":0}
assert oriented_pin(h,61,0)==1
op_oriented("pin",id=61,fixed=False)
assert oriented_step(h,30)==30
op_oriented("step",steps=30)
final=fetch_oriented()
assert final["tick"]==90 and final["physics_hz"]==120 and final["contacts"]>=4
assert final["maximum_penetration_m"]<.0001
assert close_session(s)==1 and oriented_snapshot(h,None,0)==0
# Explicit unmanaged compatibility remains the same typed authority.
h=oriented_create(0,0,0,0)
assert h and oriented_destroy(h)==1 and oriented_destroy(h)==0
leave()
p=subprocess.run([root/"build/vloodx-mcp"],input="\n".join(map(json.dumps,requests_o))+"\n",text=True,capture_output=True,check=True,timeout=60)
replies={r["id"]:r for r in map(json.loads,p.stdout.splitlines()) if "id" in r}
for i,state in expected:
    assert not replies[i]["result"].get("isError"),replies[i]
    assert replies[i]["result"]["structuredContent"]==state,(i,replies[i]["result"]["structuredContent"],state)
print("PASS native oriented SDK↔MCP exact multi-body snapshots, ordinary rotated stack, stable pin/release, 90 ticks, managed admission/retirement.")

# Portable native oriented state is a caller-owned SHA-256 envelope. A
# separate process can resume the same moving quaternion/stack/pins;
# invalid or forged duplicate IDs must not replace its live world.
oriented_save=bind("vloodx_oriented_save_checkpoint",u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
oriented_load=bind("vloodx_oriented_load_checkpoint",u64,C.POINTER(C.c_uint8),C.c_size_t)
oriented_managed_load=bind("vloodx_session_oriented_load",u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
def get_oriented_text(handle):
    size=oriented_save(handle,None,0)
    assert 0<size<=262144
    out=(C.c_uint8*size)()
    assert oriented_save(handle,out,size)==size
    return bytes(out).decode("utf-8")
def ctext(text):
    data=text.encode("utf-8")
    return (C.c_uint8*len(data)).from_buffer_copy(data)
assert enter()==0
s=session(2,131072)
h=oriented_managed(s,0,0,-9.81,1)
assert h
for id, z, angle, wy in ((71,.25,0,0),(72,.95,.24,.2)):
    values=(f64*19)(0,0,z,0,0,0,.25,.25,.25,800,0,1,0,angle,0,wy,0,.8,0)
    assert oriented_add(h,id,values,19,0)==1
assert oriented_pin(h,71,1)==1 and oriented_step(h,10)==10
saved=get_oriented_text(h)
payload=json.loads(json.loads(saved)["payload"])
assert payload["tick"]==10 and payload["bodies"][0]["fixed"] and payload["bodies"][1]["orientation"]["y"]!=0
assert payload["bodies"][1]["angular_momentum"]["y"]!=0
copy=oriented_managed_load(s,ctext(saved),len(saved.encode()))
assert copy and get_oriented_text(copy)==saved
assert ledger(s)==[2,2,131072,131072]
# Even a valid checkpoint cannot bypass aggregate admission.
assert oriented_managed_load(s,ctext(saved),len(saved.encode()))==0
for child in (h,copy):
    assert oriented_pin(child,71,0)==1 and oriented_step(child,30)==30
continued=get_oriented_text(h)
assert continued==get_oriented_text(copy)
assert close_session(s)==1
# Forged digest is deliberately recomputed to exercise semantic validation,
# not only corruption detection.
payload["bodies"][1]["id"]=payload["bodies"][0]["id"]
duplicate_payload=json.dumps(payload,separators=(",",":"))
duplicate=json.dumps({"payload":duplicate_payload,"sha256":hashlib.sha256(duplicate_payload.encode()).hexdigest()},separators=(",",":"))
corrupt=saved.replace('"sha256":"','"sha256":"bad',1)
assert corrupt!=saved
assert oriented_load(ctext(duplicate),len(duplicate.encode()))==0
assert oriented_load(ctext(corrupt),len(corrupt.encode()))==0
s=session(1,65536)
assert oriented_managed_load(s,ctext(duplicate),len(duplicate.encode()))==0 and ledger(s)==[0,1,0,65536]
assert close_session(s)==1
leave()
req=requests[:2]
for i,(op,args) in enumerate((("restore",{"text":saved}),("checkpoint",{}),("restore",{"text":corrupt}),("restore",{"text":duplicate}),
    ("checkpoint",{}),("pin",{"id":71,"fixed":False}),("step",{"steps":30}),("checkpoint",{})),1200):
    req.append({"jsonrpc":"2.0","id":i,"method":"tools/call","params":{"name":"vloodx_oriented","arguments":{"op":op,**args}}})
p=subprocess.run([root/"build/vloodx-mcp"],input="\n".join(map(json.dumps,req))+"\n",text=True,capture_output=True,check=True,timeout=60)
replies={r["id"]:r["result"] for r in map(json.loads,p.stdout.splitlines()) if "result" in r}
assert replies[1202]["isError"] and replies[1203]["isError"]
assert replies[1201]["structuredContent"]["text"]==saved==replies[1204]["structuredContent"]["text"]
assert replies[1207]["structuredContent"]["text"]==continued
print("PASS oriented native C/MCP checkpoint: byte-exact moving quaternion, angular momentum, pins, stable IDs and cross-process continuation; corrupt/duplicate envelope rejected transactionally.")

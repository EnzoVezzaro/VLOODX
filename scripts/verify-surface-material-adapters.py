#!/usr/bin/env python3
"""Real native C & MCP grid material quality parity, no browser or simulation advance."""
import ctypes as C
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/"build"/("libvloodx.dylib" if sys.platform=="darwin" else "libvloodx.so")))
u64,u32,i32=C.c_uint64,C.c_uint32,C.c_int32
def bind(name,ret,*args):
    f=getattr(lib,name);f.restype=ret;f.argtypes=args
    return f
enter=bind("blood_thread_enter",i32)
leave=bind("blood_thread_leave",None)
create=bind("vloodx_world_create",u64,u32,u32,u32)
destroy=bind("vloodx_world_destroy",u32,u64)
put=bind("vloodx_world_put",u32,u64,i32,i32,i32,u32)
tick=bind("vloodx_world_tick",u64,u64)
identity=bind("vloodx_world_id",u64,u64,i32,i32,i32)
supports=bind("vloodx_world_surface_materials_supported",u32,u64)
save=bind("vloodx_world_save_checkpoint",u64,u64,C.c_void_p,C.c_size_t)
step=bind("vloodx_world_step",u32,u64,u32)
args=(u64,u32,u32,u32,u32,u32,i32,i32,u32,C.POINTER(u64),C.c_size_t)
render=bind("vloodx_world_render_pixels",u64,*args)
parallel=bind("vloodx_world_render_pixels_parallel",u64,*args,C.POINTER(u64),C.c_size_t)
W,H=320,240
N=W*H
cells=[(x,y,0,1) for x in range(8) for y in range(8)]+[(x,3,z,4) for x in range(2,6) for z in range(1,4)]+[(x,3,4,12) for x in range(2,6)]
def cp(h):
    n=save(h,None,0);assert n>0
    b=C.create_string_buffer(n);assert save(h,b,n)==n
    return b.raw
def frame(h,flags,pooled=False):
    a=(u64*N)(); t=tick(h)
    if pooled:
        meta=(u64*4)()
        assert parallel(h,W,H,1,4,1000,0,0,flags,a,N,meta,4)==N
        assert meta[2]==t and meta[0]>=1
    else:
        assert render(h,W,H,1,4,1000,0,0,flags,a,N)==N
    assert tick(h)==t
    return list(a)

assert enter()==0
assert bind("vloodx_sdk_capabilities",u64)()&(1<<32)
h=create(8,8,8)
flat=create(8,1,8)
assert h and flat and supports(h)==1 and supports(flat)==0 and supports(0)==0
try:
    for x,y,z,m in cells: assert put(h,x,y,z,m)==1
    assert step(h,1)==1
    ids=[identity(h,x,y,z) for x,y,z,_ in cells]
    before=cp(h)
    basic=frame(h,1); quality=frame(h,5)
    assert basic!=quality and all(a>>24==b>>24 for a,b in zip(basic,quality))
    assert frame(h,1)==basic and frame(h,5)==quality
    assert frame(h,1,True)==basic and frame(h,5,True)==quality
    assert frame(h,3)==frame(h,7) # debug grid suppresses recipe consistently
    short=(u64*2)(71,72); meta=(u64*4)(11,22,33,44)
    for f in (render,parallel):
        extra=(meta,4) if f is parallel else ()
        assert f(h,W,H,1,4,1000,0,0,5,short,2,*extra)==N
        assert f(h,W,H,1,4,1000,0,0,8,short,2,*extra)==0
        assert f(flat,W,H,1,4,1000,0,0,5,short,2,*extra)==0
        assert f(0,W,H,1,4,1000,0,0,5,short,2,*extra)==0
        assert list(short)==[71,72] and list(meta)==[11,22,33,44]
    assert cp(h)==before and ids==[identity(h,x,y,z) for x,y,z,_ in cells] and tick(h)==1
finally:
    assert destroy(h)==1 and destroy(flat)==1
    assert supports(h)==0
    leave()

requests=[{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"surfaces","version":"1"}}},{"jsonrpc":"2.0","method":"notifications/initialized"}]
def rpc(method,params):
    i=len(requests)+1
    requests.append({"jsonrpc":"2.0","id":i,"method":method,"params":params})
    return i
def world(op,**args):
    return rpc("tools/call",{"name":"vloodx_world","arguments":{"op":op,**args}})
ls=rpc("tools/list",{})
world("create",width=8,depth=8,height=8)
for x,y,z,m in cells:world("put",x=x,y=y,z=z,material=m)
world("step",steps=1)
pre=world("checkpoint")
view=dict(fw=W,fh=H,turn=1,detail=4)
a=world("frame",**view)
b=world("frame",**view,surface_materials=True)
a2=world("frame",**view,surface_materials=False)
b2=world("frame_full",**view,surface_materials=True)
bad=world("frame",**view,surface_materials="yes")
bad_step=world("step",steps=1,surface_materials=True)
post=world("checkpoint")
world("create",width=8,depth=1,height=8)
flat_bad=world("frame",**view,surface_materials=True)
flat_ok=world("frame",**view)
p=subprocess.run([root/"build/vloodx-mcp"],input="\n".join(map(json.dumps,requests))+"\n",text=True,capture_output=True,check=True,timeout=60)
replies={r["id"]:r for r in map(json.loads,p.stdout.splitlines()) if "id" in r}
def result(i):
    r=replies[i]["result"];assert not r.get("isError"),r
    return r["structuredContent"]
def rejected(i):
    assert "error" in replies[i] or replies[i]["result"].get("isError"),replies[i]
def decode(frame):
    s=frame["pixels"];assert not frame["delta"] and len(s)%9==0
    def word(i):
        return sum((ord(s[i+j])-48)<<(6*j) for j in range(4))
    out=[]
    for i in range(0,len(s),9):
        out.extend([(word(i+5)<<24)|word(i+1)]*(ord(s[i])-47))
    assert len(out)==N
    return out
tools=replies[ls]["result"]["tools"]
schema=next(t["inputSchema"] for t in tools if t["name"]=="vloodx_world")
assert schema["properties"]["surface_materials"]["type"]=="boolean"
assert decode(result(a))==decode(result(a2))==basic
assert decode(result(b))==decode(result(b2))==quality
for i in (bad,bad_step,flat_bad):rejected(i)
assert result(pre)==result(post) and result(pre)["tick"]==1
assert result(pre)["text"].encode()==before
assert result(flat_ok)["tick"]==0
print(json.dumps({"sdk_capability_bit":32,"changed_pixels":sum(a!=b for a,b in zip(basic,quality)),"total_pixels":N,"quality_packed_sha256":hashlib.sha256(b"".join(v.to_bytes(8,"little") for v in quality)).hexdigest(),"scalar_parallel_mcp_exact":True,"checkpoint_c_mcp_exact":True,"unsupported_invalid_unchanged":True},indent=2))

#!/usr/bin/env python3
"""Native C/MCP exact framebuffer parity, actual rotated bodies and stable picks."""
from pathlib import Path
import ctypes as C
import json
import subprocess
import sys
import hashlib

root=Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/"build"/("libvloodx.dylib" if sys.platform=="darwin" else "libvloodx.so")))
U64=C.c_uint64
U32=C.c_uint32
F64=C.c_double
SZ=C.c_size_t
B=C.POINTER(C.c_uint8)
def bind(name,args,res):
    fn=getattr(lib,name);fn.argtypes=args;fn.restype=res;return fn
create=bind("vloodx_oriented_create",[F64,F64,F64,U32],U64)
destroy=bind("vloodx_oriented_destroy",[U64],U32)
add=bind("vloodx_oriented_add",[U64,U64,C.POINTER(F64),SZ,U32],U32)
step=bind("vloodx_oriented_step",[U64,U32],U32)
link=bind("vloodx_oriented_distance_add",[U64,U64,U64,U64,F64,F64],U32)
unlink=bind("vloodx_oriented_distance_remove",[U64,U64],U32)
pin=bind("vloodx_oriented_pin",[U64,U64,U32],U32)
distance=bind("vloodx_oriented_distance_inspect",[U64,U64,B,SZ],U64)
constraints=bind("vloodx_oriented_constraints",[U64,B,SZ],U64)
checkpoint=bind("vloodx_oriented_save_checkpoint",[U64,B,SZ],U64)
def text_packet(fn,*a):
    n=fn(*a,None,0);assert 0<n<3000000
    buf=(C.c_uint8*n)();assert fn(*a,buf,n)==n
    return bytes(buf)
sdk_frame=bind("vloodx_oriented_frame",[U64,U32,U32,U32,F64,F64,F64,F64,B,SZ],U64)
def packet(h,turn=0):
    args=(h,320,240,turn,100.0,0.0,0.0,0.8)
    n=sdk_frame(*args,None,0)
    assert 0<n<3000000
    short=(C.c_uint8*7)(*[0xA5]*7)
    assert sdk_frame(*args,short,len(short))==n and bytes(short)==bytes([0xA5]*7)
    out=(C.c_uint8*n)()
    assert sdk_frame(*args,out,n)==n
    return json.loads(bytes(out))
def owners(frame):
    out=set();visible=0;pixels=0
    s=frame["pixels"]
    assert len(s)%9==0
    for j in range(0,len(s),9):
        n=ord(s[j])-47
        owner=sum((ord(s[j+5+k])-48)<<(6*k) for k in range(4))
        assert 1<=n<=64
        pixels+=n
        if owner:
            index,face=divmod(owner,8)
            assert 1<=index<=len(frame["owner_ids"]) and face<6
            out.add(frame["owner_ids"][index-1]);visible+=n
    assert pixels==frame["width"]*frame["height"] and visible==frame["visible_pixels"]
    return out
p=subprocess.Popen([root/"build/vloodx-mcp"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
req=0
def rpc(method,params):
    global req
    req+=1
    p.stdin.write(json.dumps({"jsonrpc":"2.0","id":req,"method":method,"params":params})+"\n")
    p.stdin.flush()
    reply=json.loads(p.stdout.readline())
    assert reply["id"]==req and "error" not in reply, reply
    return reply["result"]
def call(op,**kwargs):
    result=rpc("tools/call",{"name":"vloodx_oriented","arguments":{"op":op,**kwargs}})
    assert not result.get("isError"),result
    return result["structuredContent"]
h=create(0,0,-9.81,1)
assert h
try:
    rpc("initialize",{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"oriented-frame-test","version":"1"}})
    p.stdin.write(json.dumps({"jsonrpc":"2.0","method":"notifications/initialized"})+"\n");p.stdin.flush()
    call("create",gravity=9.81,floor=True)
    # Ordinary stone support and wooden cuboid, both native SI geometry.
    rows=[
        (9,True,[0,0,.2,0,0,0,.8,.8,.2,2200,1,0,0,0,0,0,0,.8,0]),
        (10,False,[0,0,1.4,0,0,0,.25,.35,.25,650,0,1,0,.4,.2,1,0,.8,0]),
    ]
    keys="x y z vx vy vz hx hy hz density axis_x axis_y axis_z angle wx wy wz friction restitution".split()
    for id,fixed,values in rows:
        assert add(h,id,(F64*19)(*values),19,int(fixed))
        call("add",id=id,fixed=fixed,**dict(zip(keys,values)))
    def mcp_frame(turn):
        return call("frame",fw=320,fh=240,turn=turn,pixels_per_m=100.0,x=0.0,y=0.0,z=.8)
    frames=[]
    for turn in range(4):
        a=packet(h,turn);b=mcp_frame(turn)
        assert a==b and owners(a)=={"9","10"}
        frames.append(a)
    before=call("snapshot")
    assert sdk_frame(h,641,240,0,100,0,0,.8,None,0)==0
    invalid=rpc("tools/call",{"name":"vloodx_oriented","arguments":{"op":"frame","fw":641}})
    assert invalid.get("isError")
    assert before==call("snapshot")
    assert step(h,20)==20
    call("step",steps=20)
    after=packet(h);assert after==mcp_frame(0)
    assert after["tick"]==20 and after["pixels"]!=frames[0]["pixels"]
    assert owners(after)=={"9","10"}
    assert call("snapshot")["tick"]==20
    print(json.dumps({"native_c_mcp_exact":True,"turns":4,"tick":20,"owner_ids":after["owner_ids"],"visible_pixels":after["visible_pixels"],"packed_sha256":hashlib.sha256(after["pixels"].encode()).hexdigest(),"short_buffer_unchanged":True,"invalid_camera_unchanged":True}))
    # Native standalone link tools exercise the same exact OBB solver as owning mode.
    assert destroy(h);h=0
    h=create(0,0,-9.81,1);assert h
    call("create",gravity=9.81,floor=True)
    for id,z,fixed in ((11,1.5,True),(12,1.0,False)):
        values=[1,1,z,0,0,0,.05,.05,.05,1000,1,0,0,0,0,0,0,.3,0]
        assert add(h,id,(F64*19)(*values),19,int(fixed))
        call("add",id=id,fixed=fixed,**dict(zip(keys,values)))
    assert link(h,21,11,12,.5,.002)
    call("distance_add",id=21,first_id=11,second_id=12,rest_m=.5,compliance_m_per_n=.002)
    cp=text_packet(checkpoint,h)
    assert not link(h,22,12,11,.5,.002) and not pin(h,12,1)
    for op,args in (("distance_add",dict(id=22,first_id=12,second_id=11,rest_m=.5,compliance_m_per_n=.002)),("pin",dict(id=12,fixed=True))):
        assert rpc("tools/call",{"name":"vloodx_oriented","arguments":{"op":op,**args}}).get("isError")
    assert text_packet(checkpoint,h)==cp==call("checkpoint")["text"].encode()
    for _ in range(20):assert step(h,30)==30;call("step",steps=30)
    q=json.loads(text_packet(distance,h,21))
    assert q==call("distance_inspect",id=21)
    assert abs(q["extension_m"]-.01962)<.002 and abs(q["signed_force_n"]-9.81)<1
    assert abs(q["residual_m"])<1e-5
    assert json.loads(text_packet(constraints,h))==call("constraints")
    assert text_packet(checkpoint,h)==call("checkpoint")["text"].encode()
    assert unlink(h,21)
    call("distance_remove",id=21)
    assert text_packet(checkpoint,h)==call("checkpoint")["text"].encode()
    print("PASS standalone native OBB center-link C/MCP analytical weight/force, residual, rollback and checkpoint parity.")
finally:
    assert destroy(h)
    p.stdin.close()
    p.wait(timeout=5)

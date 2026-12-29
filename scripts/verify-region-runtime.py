#!/usr/bin/env python3
"""Native C ABI and MCP exercise identical region transactions, without web."""
import ctypes as C
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
suffix="dylib" if sys.platform=="darwin" else "so"
lib=C.CDLL(os.environ.get("VLOODX_REGION_SDK",str(root/"build"/f"libvloodx.{suffix}")))
mcp_path=os.environ.get("VLOODX_REGION_MCP",str(root/"build/vloodx-mcp"))
u32,u64,i32,i64=C.c_uint32,C.c_uint64,C.c_int32,C.c_int64
byteptr=C.POINTER(C.c_uint8)
def bind(name,result,*args):
    f=getattr(lib,name);f.restype=result;f.argtypes=args;return f
enter=bind("blood_thread_enter",i32)
leave=bind("blood_thread_leave",None)
create=bind("vloodx_sparse_create",u64,u64,u64,u64,u64)
destroy=bind("vloodx_sparse_destroy",u32,u64)
put=bind("vloodx_sparse_put",u32,u64,u64,u64,u64,u32)
heat=bind("vloodx_sparse_heat",u32,u64,u64,u64,u64,i64)
moisture=bind("vloodx_sparse_moisture",u32,u64,u64,u64,u64,u32)
evict=bind("vloodx_sparse_evict_chunk",u64,u64,u64,u64,u64,byteptr,C.c_size_t)
save=bind("vloodx_sparse_save_checkpoint",u64,u64,byteptr,C.c_size_t)
load=bind("vloodx_sparse_load_checkpoint",u64,byteptr,C.c_size_t)
plan=bind("vloodx_sparse_region_plan",u64,*([u64]*7),byteptr,C.c_size_t)
switch=bind("vloodx_sparse_region_switch",u64,u64,byteptr,C.c_size_t,byteptr,C.c_size_t)
current=bind("vloodx_sparse_region_current",u64,u64,byteptr,C.c_size_t)
availability=bind("vloodx_sparse_availability",u32,u64,u64,u64,u64)
thermal=bind("vloodx_sparse_thermal_stats",u64,u64,byteptr,C.c_size_t)
capabilities=bind("vloodx_sdk_capabilities",u64)
version=bind("vloodx_sparse_region_schema_version",u32)
max_bytes=bind("vloodx_sparse_region_max_bytes",u64)

def input_bytes(text):
    raw=text.encode()
    return (C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw)
def pull(fn,*args):
    n=fn(*args,None,0);assert 0<n<=16777216
    out=(C.c_uint8*n)();actual=fn(*args,out,n)
    assert 0<actual<=n
    return bytes(out[:actual]).decode()
def pull_page(handle,cx):
    out=(C.c_uint8*1048576)()
    n=evict(handle,cx,0,0,out,len(out))
    assert 0<n<=len(out)
    return bytes(out[:n]).decode()

class MCP:
    def __enter__(self):
        self.proc=subprocess.Popen([mcp_path],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
        self.number=0
        init=self.rpc("initialize",{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"region-runtime","version":"1"}})
        assert "protocolVersion" in init,init
        self.send({"jsonrpc":"2.0","method":"notifications/initialized"})
        return self
    def send(self,msg):
        self.proc.stdin.write(json.dumps(msg,separators=(",",":"))+"\n");self.proc.stdin.flush()
    def rpc(self,method,params={}):
        self.number+=1
        self.send({"jsonrpc":"2.0","id":self.number,"method":method,"params":params})
        while True:
            line=self.proc.stdout.readline()
            assert line,("premature MCP EOF",self.proc.poll())
            r=json.loads(line)
            if r.get("id")==self.number:
                assert "error" not in r,r
                return r["result"]
    def chunk(self,op,error=False,**kw):
        r=self.rpc("tools/call",{"name":"vloodx_chunks","arguments":{"op":op,**kw}})
        if error:
            assert r.get("isError"),r
            return None
        assert not r.get("isError"),r
        return r["structuredContent"]
    def __exit__(self,kind,value,tb):
        self.proc.stdin.close()
        if self.proc.poll() is None:
            try:self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait()
        if kind is None:assert self.proc.returncode==0,self.proc.returncode

assert capabilities()&(1<<13) and version()==1 and max_bytes()==16777216
assert enter()==0
h=create(96,16,16,3);assert h
reopened=0
try:
    with MCP() as m:
        schema=next(x["inputSchema"] for x in m.rpc("tools/list")["tools"] if x["name"]=="vloodx_chunks")
        assert {"prepare_region","switch_region","current_region","availability"}<=set(schema["properties"]["op"]["enum"])
        m.chunk("create",width=96,depth=16,height=16,max_chunks=3)
        for x,mat in [(1,8),(17,4),(33,4)]:
            assert put(h,x,1,1,mat)==1
            m.chunk("put",x=x,y=1,z=1,material=mat)
        assert heat(h,1,1,1,8000)==1 and moisture(h,1,1,1,100)==1
        m.chunk("heat",x=1,y=1,z=1,delta_mj=8000)
        m.chunk("moisture",x=1,y=1,z=1,amount_mg=100)
        pages=[]
        for cx in (0,1):
            p=pull_page(h,cx);pages.append(p)
            assert m.chunk("evict_chunk",cx=cx)["text"]==p
        for x in (49,65):
            assert put(h,x,1,1,4)==1;m.chunk("put",x=x,y=1,z=1,material=4)
        bounds={"x0":0,"y0":0,"z0":0,"x1":2,"y1":0,"z1":0}
        args=tuple(bounds[k] for k in ("x0","y0","z0","x1","y1","z1"))
        p=json.loads(pull(plan,h,*args))
        assert p==m.chunk("prepare_region",bounds=bounds)
        assert [c["x"] for c in p["incoming"]]==[0,1] and [q["coord"]["x"] for q in p["outgoing"]]==[3,4]
        before=pull(save,h)
        assert m.chunk("checkpoint")["text"]==before
        request={"schema_version":1,"bounds":bounds,"world_version":p["world_version"],"tick":p["tick"],"token":p["token"],"packets":pages}
        request_bytes,n=input_bytes(json.dumps(request,separators=(",",":")))
        # Check both read-only sizing and non-mutation on a short caller buffer.
        size=switch(h,request_bytes,n,None,0);assert 0<size<=max_bytes()
        guard=(C.c_uint8*1)(0xA5)
        assert switch(h,request_bytes,n,guard,1)==size and guard[0]==0xA5
        assert pull(save,h)==before
        # Valid first page plus broken second page must leave native world untouched.
        bad={**request,"packets":[pages[0],"invalid"]}
        b,bn=input_bytes(json.dumps(bad,separators=(",",":")))
        out=(C.c_uint8*size)();assert switch(h,b,bn,out,size)==0
        m.chunk("switch_region",error=True,**bad)
        assert pull(save,h)==before==m.chunk("checkpoint")["text"]
        old={**request,"schema_version":2}
        ob,on=input_bytes(json.dumps(old,separators=(",",":")))
        assert switch(h,ob,on,out,size)==0
        # Full commit through both independent native host surfaces.
        actual=switch(h,request_bytes,n,out,size);assert 0<actual<=size
        committed=json.loads(bytes(out[:actual]))
        assert committed==m.chunk("switch_region",**request)
        assert committed["outgoing"]==p["outgoing"] and committed["state"]["logical_cells"]==5
        assert json.loads(pull(current,h))==m.chunk("current_region")=={"bounds":bounds}
        for x,expected in ((1,3),(49,5),(81,1),(96,0)):
            flags=availability(h,x,1,1)
            a=m.chunk("availability",x=x,y=1,z=1)
            assert flags==expected==(int(a["inside_world"])*1+int(a["available"])*2+int(a["paged"])*4)
        t=json.loads(pull(thermal,h))
        assert t==m.chunk("thermal_stats")
        assert t["total_heat_mj"]==8000 and t["total_moisture_mg"]==100 and t["residual_heat_mj"]==t["residual_moisture_mg"]==0
        checkpoint=pull(save,h)
        assert checkpoint==m.chunk("checkpoint")["text"]
        encoded,cn=input_bytes(checkpoint);reopened=load(encoded,cn);assert reopened
        m.chunk("restore_checkpoint",text=checkpoint)
        assert json.loads(pull(current,reopened))==m.chunk("current_region")
        assert pull(save,reopened)==checkpoint==m.chunk("checkpoint")["text"]
        # A stale commit after restoration cannot evict anything again.
        assert switch(reopened,request_bytes,n,out,size)==0
        m.chunk("switch_region",error=True,**request)
        assert pull(save,reopened)==checkpoint==m.chunk("checkpoint")["text"]
        print("PASS external C SDK ↔ local native MCP region plan/commit, short buffers, atomic rejection, closed windows and checkpoint parity; SHA-256",hashlib.sha256(checkpoint.encode()).hexdigest())
finally:
    if reopened:assert destroy(reopened)==1
    assert destroy(h)==1
    leave()

#!/usr/bin/env python3
"""Verify the consuming native sparse/mixed bridge via independent C and MCP clients."""
import ctypes as C
import json
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parents[1]
lib = C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform == 'darwin' else 'libvloodx.so')))
u32,u64,i64,f64=C.c_uint32,C.c_uint64,C.c_int64,C.c_double
p8,p64=C.POINTER(C.c_uint8),C.POINTER(u64)
def bind(name,ret,*args):
    f=getattr(lib,name);f.restype=ret;f.argtypes=args;return f
enter=bind('blood_thread_enter',C.c_int32)
leave=bind('blood_thread_leave',None)
ctx_new=bind('vloodx_session_create',u64,u32,u64)
ctx_close=bind('vloodx_session_destroy',u32,u64)
ctx_stats=bind('vloodx_session_stats',u64,u64,p64,C.c_size_t)
new=bind('vloodx_session_sparse_create',u64,u64,u64,u64,u64,u64)
put=bind('vloodx_sparse_put',u32,u64,u64,u64,u64,u32)
erase=bind('vloodx_sparse_erase',u32,u64,u64,u64,u64,u64)
heat=bind('vloodx_sparse_heat',u32,u64,u64,u64,u64,i64)
step=bind('vloodx_sparse_step',u32,u64,u32)
consume=bind('vloodx_session_sparse_consume_mixed',u64,u64,u64,u32,u32,p8,C.c_size_t,p64,C.c_size_t)
sparse_cp=bind('vloodx_sparse_save_checkpoint',u64,u64,p8,C.c_size_t)
world_cp=bind('vloodx_world_save_checkpoint',u64,u64,p8,C.c_size_t)
snapshot=bind('vloodx_world_mixed_snapshot',u64,u64,p8,C.c_size_t)
water=bind('vloodx_world_mixed_add_water',u64,u64,f64,f64,f64)
def packet(f,h):
    n=f(h,None,0);assert 0<n<=16777216
    b=(C.c_uint8*n)();assert f(h,b,n)==n
    return bytes(b)
def stats(c):
    o=(u64*4)();assert ctx_stats(c,o,4)==4;return tuple(o)
class MCP:
    def __enter__(self):
        self.p=subprocess.Popen([root/'build/vloodx-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.i=0
        self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='native-bridge-test',version='1')))
        return self
    def __exit__(self,*_):
        self.p.stdin.close();self.p.terminate();self.p.wait(timeout=10)
    def req(self,method,params):
        self.i+=1
        self.p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=self.i,method=method,params=params))+'\n');self.p.stdin.flush()
        while True:
            line=self.p.stdout.readline();assert line
            r=json.loads(line)
            if r.get('id')==self.i:return r
    def call(self,tool,op,ok=True,**kw):
        r=self.req('tools/call',dict(name=tool,arguments=dict(op=op,**kw)))
        err=bool(r.get('error') or r.get('result',{}).get('isError'))
        assert err!=ok,(op,r)
        return r.get('result',{}).get('structuredContent')
    def s(self,op,ok=True,**kw):return self.call('vloodx_chunks',op,ok,**kw)
    def w(self,op,ok=True,**kw):return self.call('vloodx_world',op,ok,**kw)

assert enter()==0
c=0
try:
    with MCP() as m:
        c=ctx_new(1,8192);assert c
        h=new(c,32,16,16,2);assert h
        m.w('create',width=8,depth=8,height=8)
        m.s('create',width=32,depth=16,height=16,max_chunks=2)
        for x,y,z,mat in ((2,2,1,1),(4,4,1,1),(17,5,2,8),(20,6,3,3)):
            assert put(h,x,y,z,mat)==1
            m.s('put',x=x,y=y,z=z,material=mat)
        assert erase(h,4,4,1,2)==1;m.s('erase',x=4,y=4,z=1,id=2)
        for x,y,z,j in ((2,2,1,7900),(17,5,2,-4000),(20,6,3,20910)):
            assert heat(h,x,y,z,j)==1;m.s('heat',x=x,y=y,z=z,delta_mj=j)
        assert step(h,3)==1
        m.s('configure_clock',hz=30,max_steps=8)
        assert m.s('advance',elapsed_ns=99999999)['progress']['steps']==3
        cp=packet(sparse_cp,h)
        assert cp==m.s('checkpoint')['text'].encode()
        assert stats(c)==(1,1,8192,8192)
        report=(C.c_uint8*4096)();report[0]=123
        written=(u64*1)(999)
        assert consume(c,h,0,30,report,4096,written,1)==0
        assert consume(c,h,1000,30,report,1,written,1)==0
        assert written[0]==999 and report[0]==123
        m.s('consume_mixed',False,pitch_dmm=0)
        assert packet(sparse_cp,h)==cp==m.s('checkpoint')['text'].encode()
        assert stats(c)==(1,1,8192,8192)
        target=consume(c,h,1000,30,report,4096,written,1)
        assert target and target!=h, (target, written[0], stats(c))
        result=json.loads(bytes(report[:written[0]]))
        assert result==m.s('consume_mixed',pitch_dmm=1000),result
        assert result['preserved_ids']==3 and result['source_tick']==3
        assert result['source_hz']==30 and result['native_hz']==120
        assert abs(result['physical_mass_kg']-4.5)<1e-9
        assert sparse_cp(h,None,0)==0
        assert stats(c)==(1,1,8192,8192)
        assert json.loads(packet(snapshot,target))==m.w('mixed_snapshot')
        assert packet(world_cp,target)==m.w('checkpoint')['text'].encode()
        assert water(target,.8,1.2,1.0)==5
        m.w('mixed_add_water',x_mm=800,y_mm=1200,z_mm=1000)
        assert packet(world_cp,target)==m.w('checkpoint')['text'].encode()
        print('PASS native C/MCP consuming sparse-to-mixed: exact checkpoint, stable IDs, thermal/mass ledger, source retirement and rejection atomicity')
finally:
    if c:assert ctx_close(c)==1
    leave()

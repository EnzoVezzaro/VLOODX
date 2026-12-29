#!/usr/bin/env python3
"""Adversarial ordinary-input/authority checks using native MCP and linked C ABI."""
import ctypes as C
import hashlib
import json
import math
import pathlib
import subprocess
import sys

root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
ptr=C.POINTER(C.c_uint8)
def bind(name,ret,*args):
    f=getattr(lib,name);f.restype=ret;f.argtypes=args;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_world_create',u64,u32,u32,u32)
destroy=bind('vloodx_world_destroy',u32,u64)
cfg=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
erase=bind('vloodx_world_erase',u32,u64,i32,i32,i32)
resize=bind('vloodx_world_resize_blocks',u32,u64,u32)
orient=bind('vloodx_world_migrate_oriented',u32,u64,u32)
mix=bind('vloodx_world_migrate_mixed',u32,u64,u32)
weather=bind('vloodx_world_weather_start',u32,u64,u32)
weather_stop=bind('vloodx_world_weather_stop',u32,u64)
save=bind('vloodx_world_save_checkpoint',u64,u64,ptr,C.c_size_t)
load=bind('vloodx_world_load_checkpoint',u64,ptr,C.c_size_t)
tick=bind('vloodx_world_tick',u64,u64)
move=bind('vloodx_world_cube_move',u32,u64,u64,u64,f64,f64,f64)
step=bind('vloodx_world_step',u32,u64,u32)
material=bind('vloodx_world_material',u32,u64,i32,i32,i32)
solid=bind('vloodx_world_mixed_add_solid',u64,u64,u32,f64,f64,f64,f64)
water=bind('vloodx_world_mixed_add_water',u64,u64,f64,f64,f64)
plan=bind('vloodx_world_mixed_region_plan',u64,u64,u32,u32,u32,ptr,C.c_size_t)
region=bind('vloodx_world_mixed_region_switch',u32,u64,u32,u32,u32,u32,ptr,C.c_size_t)
ctx_new=bind('vloodx_session_create',u64,u32,u64)
ctx_world=bind('vloodx_session_world_create',u64,u64,u32,u32,u32)
ctx_switch=bind('vloodx_session_world_mixed_region_switch',u32,u64,u64,u32,u32,u32,u32,ptr,C.c_size_t)
ctx_stats=bind('vloodx_session_stats',u64,u64,C.POINTER(u64),C.c_size_t)
ctx_close=bind('vloodx_session_destroy',u32,u64)
profile=bind('vloodx_material_profile',u64,u32,ptr,C.c_size_t)
catalog=bind('vloodx_material_catalog',u64,ptr,C.c_size_t)

def packet(fn,*a):
    n=fn(*a,None,0);assert 0<n<=16777216
    out=(C.c_uint8*n)();assert fn(*a,out,n)==n
    return bytes(out)
def copy(data):
    b=data.encode() if isinstance(data,str) else data
    return (C.c_uint8*len(b)).from_buffer_copy(b)
def resign(payload):
    text=json.dumps(payload,separators=(',',':'),ensure_ascii=True)
    return json.dumps({'payload':text,'sha256':hashlib.sha256(text.encode()).hexdigest()},separators=(',',':')).encode()
def reservations(c):
    a=(u64*4)();assert ctx_stats(c,a,4)==4;return tuple(a)
class MCP:
    def __enter__(self):
        self.p=subprocess.Popen([root/'build/vloodx-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.i=0
        self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='ordinary-atomicity',version='1')))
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
        assert err!=ok,(op, "unexpected error" if err else "unexpected success", str(r.get("error") or r.get("result",{}).get("content",[]))[:200])
        return r.get('result',{}).get('structuredContent')
    def w(self,op,ok=True,**kw):return self.call('vloodx_world',op,ok,**kw)
    def cp(self):return self.w('checkpoint')['text'].encode()

def same(cp,h,m):
    assert packet(save,h)==cp==m.cp()

def orientation_guards():
    h=0
    with MCP() as m:
        try:
            h=create(12,12,12);assert h and cfg(h,1000,9810)==1
            m.w('create',width=12,depth=12,height=12);m.w('configure_grid',edge_dmm=1000,gravity_mm=9810)
            for x,y,z,mat in ((2,2,3,20),(5,5,4,25)):
                assert put(h,x,y,z,mat)==1;m.w('put',x=x,y=y,z=z,material=mat)
            cp=packet(save,h);assert orient(h,2)==0;same(cp,h,m)
            assert orient(h,1)==1;m.w('migrate_oriented',allow_open_sides=True)
            cp=packet(save,h);assert cp==m.cp()
            assert material(h,2,2,3)==255
            for action,op,args in [
                (lambda:put(h,0,0,0,1),'put',dict(x=0,y=0,z=0,material=1)),
                (lambda:erase(h,2,2,3),'erase',dict(x=2,y=2,z=3)),
                (lambda:resize(h,1000),'resize_blocks',dict(edge_dmm=1000)),
                (lambda:move(h,0,1,400,400,400),'cube_move',dict(index=0,id=1,x_mm=400,y_mm=400,z_mm=400)),
                (lambda:weather(h,1),'weather_start',dict(mode=1)),
                (lambda:weather_stop(h),'weather_stop',{}),
                (lambda:mix(h,1000),'migrate_mixed',dict(edge_dmm=1000)),
                (lambda:orient(h,1),'migrate_oriented',dict(allow_open_sides=True))]:
                assert action()==0,op;m.w(op,False,**args);same(cp,h,m)
            # Recomputed checksums prevent exercising merely the outer SHA guard.
            payload=json.loads(json.loads(cp)['payload'])
            assert payload['version']==5 and payload['open_sides']
            for field,value in [('open_sides',False),('origin_hz',1),('next_id',1)]:
                bad=json.loads(json.dumps(payload));bad[field]=value
                b=resign(bad);assert load(copy(b),len(b))==0,field
                m.w('restore_checkpoint',False,text=b.decode());same(cp,h,m)
            for field,value in [('density_kg_m3',1),('material',3),('id',0)]:
                bad=json.loads(json.dumps(payload));bad['materials'][0][field]=value
                b=resign(bad);assert load(copy(b),len(b))==0,field
                m.w('restore_checkpoint',False,text=b.decode());same(cp,h,m)
            assert step(h,5)==1;m.w('step',steps=5,compact=True);same(packet(save,h),h,m)
            assert destroy(h)==1;retired=h;h=0
            assert tick(retired)==2**64-1 and put(retired,0,0,0,1)==0 and destroy(retired)==0
            c=ctx_new(1,100);assert c
            try:
                assert tick(c)==2**64-1 and destroy(c)==0 and orient(c,1)==0
                assert reservations(c)==(0,1,0,100)
            finally:assert ctx_close(c)==1
            print('PASS oriented stale edits/canonical checkpoint flags+density+identity/wrong-type+retired handles atomically rejected')
        finally:
            if h:assert destroy(h)==1

def region_guards():
    c=0
    with MCP() as m:
        try:
            c=ctx_new(1,8000);assert c
            h=ctx_world(c,20,20,20);assert h and cfg(h,500,9810)==1 and put(h,6,6,10,3)==1 and mix(h,500)==1
            m.w('create',width=20,depth=20,height=20);m.w('configure_grid',edge_dmm=500,gravity_mm=9810)
            m.w('put',x=6,y=6,z=10,material=3);m.w('migrate_mixed',edge_dmm=500)
            assert solid(h,8,.325,.325,.1,.2)==2;m.w('mixed_add_solid',material=8,x_mm=325,y_mm=325,z_mm=100,edge_dmm=2000)
            cp=packet(save,h);same(cp,h,m)
            assert water(h,math.nan,.2,.2)==0 and solid(h,20,1e6,.2,.2,.1)==0
            m.w('mixed_add_solid',False,material=3,x_mm=100,y_mm=100,z_mm=100,edge_dmm=1000)
            same(cp,h,m)
            q=json.loads(packet(plan,h,20,20,20));assert q==m.w('mixed_region_plan',width=20,depth=20,height=20)
            t=q['token']
            for schema,token in ((0,t),(1,'x'*64),(1,t[:-1])):
                assert region(h,20,20,20,schema,copy(token),len(token))==0
                assert ctx_switch(c,h,20,20,20,schema,copy(token),len(token))==0
                m.w('mixed_region_switch',False,width=20,depth=20,height=20,schema_version=schema,token=token)
                same(cp,h,m);assert reservations(c)==(1,1,8000,8000)
            q=json.loads(packet(plan,h,24,24,24));t=q['token']
            assert region(h,24,24,24,1,copy(t),len(t))==0
            assert ctx_switch(c,h,24,24,24,1,copy(t),len(t))==0
            same(cp,h,m);assert reservations(c)==(1,1,8000,8000)
            # Invalid profile IDs must neither wrap nor mutate a caller buffer.
            guard=(C.c_uint8*3)(11,22,33)
            assert profile(65536,guard,3)==0 and list(guard)==[11,22,33]
            assert profile(0,guard,3)==0 and list(guard)==[11,22,33]
            assert catalog(guard,3)>3 and list(guard)==[11,22,33]
            print('PASS mixed nonfinite/out-of-bound edits, region schema+token+quota, catalogue buffer bounds')
        finally:
            if c:assert ctx_close(c)==1

def clock_guards():
    with MCP() as m:
        m.w('create',width=12,depth=12,height=12);m.w('configure_grid',edge_dmm=2500,gravity_mm=9810)
        m.w('put',x=2,y=2,z=3,material=4);m.w('put',x=5,y=5,z=4,material=3)
        m.w('clock_configure',max_steps=8)
        credit=m.w('advance_time',elapsed_ns=5000000)
        assert credit['world_tick']==0 and credit['plan']['interpolation_permille']==150
        cp=m.cp()
        # Changing native physical rate with pending credit must not strand
        # the exact clock or silently discard model time.
        m.w('migrate_mixed',False,edge_dmm=1000,compact=True)
        assert m.cp()==cp and m.w('clock_inspect')['plan']['interpolation_permille']==150
        m.w('advance_time',elapsed_ns=95000000)
        assert m.w('clock_inspect')['plan']['interpolation_permille']==0
        m.w('migrate_mixed',edge_dmm=1000)
        q=m.w('advance_time',elapsed_ns=100000000)
        assert q['world_tick']>3 and q['plan']['rate_hz']==120
        print('PASS fractional credit guard and exact native rate rebasing across mixed authority switch')

def configure_guard():
    with MCP() as m:
        m.w('create',width=12,depth=12,height=12)
        credit=m.w('advance_time',elapsed_ns=5000000)
        assert credit['native_rate_hz']==60 and credit['plan']['interpolation_permille']==300
        cp=m.cp()
        m.w('configure_grid',False,edge_dmm=2500,gravity_mm=9810,compact=True)
        assert m.cp()==cp and m.w('clock_inspect')['plan']['interpolation_permille']==300
        m.w('create',width=12,depth=12,height=12)
        m.w('configure_grid',edge_dmm=2500,gravity_mm=9810)
        q=m.w('advance_time',elapsed_ns=100000000)
        assert q['world_tick']==3 and q['plan']['rate_hz']==30
        print('PASS empty-grid configure rejects stranded credit and rebases when empty')

def resize_guard():
    with MCP() as m:
        m.w('create',width=12,depth=12,height=12);m.w('configure_grid',edge_dmm=2500,gravity_mm=9810)
        m.w('put',x=2,y=2,z=0,material=4)
        m.w('clock_configure',max_steps=8);m.w('advance_time',elapsed_ns=5000000)
        cp=m.cp()
        m.w('resize_blocks',False,edge_dmm=1250,compact=True)
        assert m.cp()==cp and m.w('clock_inspect')['plan']['interpolation_permille']==150
        m.w('advance_time',elapsed_ns=95000000)
        assert m.w('clock_inspect')['plan']['interpolation_permille']==0
        m.w('resize_blocks',edge_dmm=1250)
        q=m.w('advance_time',elapsed_ns=100000000)
        assert q['world_tick']==9 and q['plan']['rate_hz']==60
        print('PASS dry resize rejects stranded credit and rebases when empty')

def clock_configure_guard():
    with MCP() as m:
        m.w('create',width=12,depth=12,height=12);m.w('configure_grid',edge_dmm=2500,gravity_mm=9810)
        m.w('clock_configure',max_steps=2)
        before=m.w('advance_time',elapsed_ns=255000000)
        assert before['plan']['backlog_ticks']==5 and before['plan']['interpolation_permille']==650
        after=m.w('clock_configure',max_steps=8)
        assert after['plan']['backlog_ticks']==5 and after['plan']['interpolation_permille']==650
        assert m.w('advance_time',elapsed_ns=45000000)['plan']['committed_ticks']==9
        print('PASS changing exact catch-up budget preserves committed+pending clock credit')

assert enter()==0
fail=[]
try:
    for fn in (orientation_guards,region_guards,clock_guards,configure_guard,resize_guard,clock_configure_guard):
        try:fn()
        except AssertionError as e:
            fail.append(fn.__name__);print('FAIL',fn.__name__,e,file=sys.stderr)
finally:leave()
if fail:raise SystemExit('FAILED gates: '+', '.join(fail))

#!/usr/bin/env python3
"""Actual managed C / local MCP cold-liquid residency and native checkpoint parity."""
import ctypes as C
import hashlib,json,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
ptr=C.POINTER(C.c_uint8);sz=C.c_size_t

def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
ctx=bind('vloodx_session_create',u64,u32,u64);close=bind('vloodx_session_destroy',u32,u64)
create=bind('vloodx_session_world_create',u64,u64,u32,u32,u32)
config=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
migrate=bind('vloodx_world_migrate_mixed',u32,u64,u32)
solid=bind('vloodx_world_mixed_add_solid',u64,u64,u32,f64,f64,f64,f64)
water=bind('vloodx_world_mixed_add_water',u64,u64,f64,f64,f64)
step=bind('vloodx_world_step',u32,u64,u32)
world_save=bind('vloodx_world_save_checkpoint',u64,u64,ptr,sz)
open_stream=bind('vloodx_session_world_stream_open',u64,u64,u64,u32,ptr,sz)
manifest=bind('vloodx_stream_manifest',u64,u64,ptr,sz)
region_plan=bind('vloodx_stream_region_prepare',u64,u64,u32,u32,ptr,sz)
stone_plan=bind('vloodx_stream_occupied_prepare',u64,u64,u32,ptr,sz)
stone_restore=bind('vloodx_stream_occupied_restore',u32,u64,ptr,sz)
page_plan=bind('vloodx_stream_liquid_prepare',u64,u64,u32,ptr,sz)
eject=bind('vloodx_stream_liquid_evict',u32,u64,u32,ptr,sz,ptr,sz)
restore=bind('vloodx_stream_liquid_restore',u32,u64,ptr,sz)
advance=bind('vloodx_stream_advance',u64,u64,u64,ptr,sz)
checkpoint=bind('vloodx_stream_checkpoint',u64,u64,ptr,sz)
retire=bind('vloodx_session_stream_retire',u32,u64,u64,ptr,sz)
load=bind('vloodx_session_stream_load',u64,u64,ptr,sz)
exit_stream=bind('vloodx_session_stream_exit',u64,u64,u64,ptr,sz,C.POINTER(u64),sz)

def arg(t):
    b=t.encode() if isinstance(t,str) else t
    return ((C.c_uint8*len(b)).from_buffer_copy(b),len(b))
def get(fn,*a):
    n=fn(*a,None,0);assert 0<n<=67108864,(fn.__name__,n)
    b=(C.c_uint8*n)();assert fn(*a,b,n)==n;return bytes(b)
def obj(fn,*a):return json.loads(get(fn,*a))
def sha(t):return hashlib.sha256(t.encode()).hexdigest()
def clock_step(h,ns):
    b=(C.c_uint8*512)();n=advance(h,ns,b,512);assert 0<n<=512
    return json.loads(bytes(b[:n]))
def fixture(h):
    w=create(h,40,40,40);assert w and config(w,1000,9810)==1
    assert put(w,4,4,25,3)==1 and migrate(w,1000)==1
    assert water(w,.45,.45,.035)==2 and water(w,3.55,.45,.035)==3 and water(w,1.45,1.45,.035)==4
    assert solid(w,1,3.55,3.55,.05,.1)==5 and step(w,1)==1
    return w
class MCP:
    def __enter__(self):
        self.p=subprocess.Popen([root/'build/vloodx-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.i=0;self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='cold-liquid-stream',version='1')));return self
    def __exit__(self,*_):
        self.p.stdin.close();self.p.terminate();self.p.wait(timeout=10)
    def req(self,m,p):
        self.i+=1;self.p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=self.i,method=m,params=p))+'\n');self.p.stdin.flush()
        while True:
            line=self.p.stdout.readline();assert line
            r=json.loads(line)
            if r.get('id')==self.i:return r
    def call(self,tool,op,ok=True,**a):
        r=self.req('tools/call',dict(name=tool,arguments=dict(op=op,**a)));err=bool(r.get('error') or r.get('result',{}).get('isError'))
        assert err!=ok,(op,str(r)[:500]);return r.get('result',{}).get('structuredContent')
    def w(self,op,ok=True,**a):return self.call('vloodx_world',op,ok,**a)
    def s(self,op,ok=True,**a):return self.call('vloodx_stream',op,ok,**a)
    def upload(self,t):
        m=self.s('checkpoint_import_begin',bytes=len(t),sha256=sha(t));i=m['transfer_id']
        for off in range(0,len(t),m['chunk_bytes']):self.s('checkpoint_import_append',transfer_id=i,offset=off,text=t[off:off+m['chunk_bytes']])
        return i
    def download(self):
        m=self.s('checkpoint_prepare');i=m['transfer_id'];t=''.join(self.s('checkpoint_export_chunk',transfer_id=i,offset=o)['text'] for o in range(0,m['bytes'],m['chunk_bytes']))
        assert sha(t)==m['sha256'];self.s('checkpoint_transfer_abort',transfer_id=i);return t
    def fixture(self):
        self.w('create',width=40,depth=40,height=40);self.w('configure_grid',edge_dmm=1000,gravity_mm=9810)
        self.w('put',x=4,y=4,z=25,material=3);self.w('migrate_mixed',edge_dmm=1000)
        for x,y in ((450,450),(3550,450),(1450,1450)):self.w('mixed_add_water',x_mm=x,y_mm=y,z_mm=35)
        self.w('mixed_add_solid',material=1,x_mm=3550,y_mm=3550,z_mm=50,edge_dmm=1000)
        self.w('step',steps=1);self.w('clock_configure',max_steps=2)

assert enter()==0
h=h2=control=0
try:
    clock=dict(hz=120,max_steps=2,credit_units=0,committed_ticks=0);cs=json.dumps(clock,separators=(',',':'))
    h=ctx(1,1052672);assert h;w=fixture(h)
    control=ctx(1,1052672);assert control;c=fixture(control)
    with MCP() as m:
        tools=m.req('tools/list',{})['result']['tools'];tool=next(t for t in tools if t['name']=='vloodx_stream')
        assert {'liquid_prepare','liquid_evict','liquid_restore'}<=set(tool['inputSchema']['properties']['op']['enum'])
        m.fixture();assert m.w('checkpoint')['text'].encode()==get(world_save,w)==get(world_save,c)
        s=open_stream(h,w,20,*arg(cs));assert s and world_save(w,None,0)==0
        assert m.s('open',span_cells=20)['active'];m.w('snapshot',False)
        before=obj(manifest,s);assert before==m.s('manifest') and before['resident_matter']==5
        p=obj(page_plan,s,1);assert p==m.s('liquid_prepare',region_id=1) and p['receipt']['info']['ids']==[2,4]
        assert eject(s,1,*arg(p['token']),*arg(p['packet']+'x'))==0;m.s('liquid_evict',False,region_id=1,token=p['token'],text=p['packet']+'x')
        assert eject(s,1,*arg(p['token']),*arg(p['packet']))==1
        q=m.s('liquid_evict',region_id=1,token=p['token'],text=p['packet']);assert q==obj(manifest,s)
        assert q['resident_matter']==3 and q['paged_matter']==2 and q['matter_count']==5 and q['liquid_page']['info']['ids']==[2,4]
        assert abs(q['mass_kg']-before['mass_kg'])<1e-9 and abs(q['energy_j']-before['energy_j'])<1e-6
        assert region_plan(s,1,1,None,0)==0 and stone_plan(s,4,None,0)==0 and stone_restore(s,*arg(p['packet']))==0
        m.s('region_prepare',False,region_id=1,available=True);m.s('occupied_prepare',False,region_id=4);m.s('occupied_restore',False,text=p['packet'])
        a=clock_step(s,50000001);assert a==m.s('advance',elapsed_ns=50000001) and a['clock']['credit_units']==4000000120
        assert step(c,a['steps'])==1
        text=m.download();assert text.encode()==get(checkpoint,s)
        assert retire(h,s,*arg(text))==1 and checkpoint(s,None,0)==0
        assert not m.s('retire_commit',transfer_id=m.upload(text))['active']
    assert close(h)==1;h=0
    h2=ctx(1,1052672);assert h2;s2=load(h2,*arg(text));assert s2
    with MCP() as fresh:
        assert fresh.s('load_commit',transfer_id=fresh.upload(text))['active']
        assert obj(manifest,s2)==fresh.s('manifest') and fresh.download()==text
        assert restore(s2,*arg(p['packet']+'x'))==0;fresh.s('liquid_restore',False,text=p['packet']+'x')
        assert restore(s2,*arg(p['packet']))==1
        q=fresh.s('liquid_restore',text=p['packet']);assert q==obj(manifest,s2) and q['resident_matter']==5 and q['paged_matter']==0
        assert restore(s2,*arg(p['packet']))==0;fresh.s('liquid_restore',False,text=p['packet'])
        a=clock_step(s2,0);assert a==fresh.s('advance',elapsed_ns=0) and a['clock']['credit_units']==2000000120
        assert step(c,a['steps'])==1
        cb=(C.c_uint8*256)();written=(u64*1)();w2=exit_stream(h2,s2,cb,256,written,1)
        assert w2 and json.loads(bytes(cb[:written[0]]))==a['clock'] and not fresh.s('exit')['active']
        end=fresh.w('checkpoint')['text'];assert end.encode()==get(world_save,w2)==get(world_save,c)
    print('PASS native C/MCP inactive cold-liquid page actual records, exact readback, fresh restart and unwrapped native continuation SHA256='+sha(end))
finally:
    if h:close(h)
    if h2:close(h2)
    if control:close(control)
    leave()

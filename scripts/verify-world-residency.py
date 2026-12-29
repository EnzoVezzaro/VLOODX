#!/usr/bin/env python3
"""Managed C and actual MCP native mixed retirement, readback and exact restart."""
import ctypes as C
import hashlib,json,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32=C.c_uint32,C.c_uint64,C.c_int32
ptr=C.POINTER(C.c_uint8);sz=C.c_size_t

def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
ctx=bind('vloodx_session_create',u64,u32,u64);close=bind('vloodx_session_destroy',u32,u64)
create=bind('vloodx_session_world_create',u64,u64,u32,u32,u32)
config=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
migrate=bind('vloodx_world_migrate_mixed',u32,u64,u32)
step=bind('vloodx_world_step',u32,u64,u32)
save=bind('vloodx_world_save_checkpoint',u64,u64,ptr,sz)
prepare=bind('vloodx_session_world_suspend_prepare',u64,u64,u64,ptr,sz,ptr,sz)
commit=bind('vloodx_session_world_suspend_commit',u64,u64,u64,ptr,sz,ptr,sz,ptr,sz,ptr,sz)
load=bind('vloodx_session_world_suspension_load',u64,u64,ptr,sz)
resume=bind('vloodx_session_world_resume',u64,u64,u64,ptr,sz,ptr,sz,C.POINTER(u64),sz)
stats=bind('vloodx_session_stats',u64,u64,C.POINTER(u64),sz)

def arg(t):
    b=t.encode() if isinstance(t,str) else t
    return ((C.c_uint8*len(b)).from_buffer_copy(b),len(b))
def packet(fn,*a):
    n=fn(*a,None,0);assert 0<n<=33554432
    v=(C.c_uint8*n)();assert fn(*a,v,n)==n
    return bytes(v)
def ledger(h):
    b=(u64*4)();assert stats(h,b,4)==4;return tuple(b)
def sha(t):return hashlib.sha256(t.encode()).hexdigest()
class MCP:
    def __enter__(self):
        self.p=subprocess.Popen([root/'build/vloodx-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.i=0;self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='residency',version='1')));return self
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
    def upload(self,t):
        m=self.w('checkpoint_import_begin',bytes=len(t),sha256=sha(t));id=m['transfer_id']
        for off in range(0,len(t),m['chunk_bytes']):self.w('checkpoint_import_append',transfer_id=id,offset=off,text=t[off:off+m['chunk_bytes']])
        return id
    def download(self,m):
        id=m['transfer_id'];text=''.join(self.w('checkpoint_export_chunk',transfer_id=id,offset=off)['text'] for off in range(0,m['bytes'],m['chunk_bytes']))
        assert sha(text)==m['sha256'];self.w('checkpoint_transfer_abort',transfer_id=id);return text

assert enter()==0
h=ctx(1,1048576);h2=0;assert h
try:
    w=create(h,8,8,8);assert w and config(w,2000,9810)==1
    assert put(w,2,2,1,1)==1 and put(w,5,5,2,3)==1 and migrate(w,1000)==1 and step(w,2)==1
    clock=dict(hz=120,max_steps=2,credit_units=4000000120,committed_ticks=2)
    cs=json.dumps(clock,separators=(',',':'));old=ledger(h)
    with MCP() as m:
        m.w('create',width=8,depth=8,height=8);m.w('configure_grid',edge_dmm=2000,gravity_mm=9810)
        m.w('put',x=2,y=2,z=1,material=1);m.w('put',x=5,y=5,z=2,material=3);m.w('migrate_mixed',edge_dmm=1000)
        m.w('clock_configure',max_steps=2);m.w('advance_time',elapsed_ns=50000001)
        p=m.w('suspend_prepare');text=m.download(p)
        cp=json.loads(packet(prepare,h,w,*arg(cs)));assert cp['checkpoint']==text and cp['receipt']==p['receipt'] and cp['token']==p['token'] and cp['info']['clock']==clock
        assert commit(h,w,*arg(cs),*arg(p['token']),*arg(text+'x'),*arg(p['receipt']))==0 and ledger(h)==old and packet(save,w).decode()==text
        m.w('suspend_commit',False,transfer_id=m.upload(text+'x'),token=p['token'],text=p['receipt'])
        assert m.w('checkpoint')['text']==text
        d=commit(h,w,*arg(cs),*arg(p['token']),*arg(text),*arg(p['receipt']));assert d and d!=w and save(w,None,0)==0 and step(w,1)==0 and ledger(h)==old
        assert m.w('suspend_commit',transfer_id=m.upload(text),token=p['token'],text=p['receipt'])['suspended']
        for op in ('snapshot','step','create','scenario','checkpoint_prepare','restore_checkpoint','clock_inspect'):
            m.w(op,False)
        m.call('vloodx_journal','publish',False);m.call('vloodx_microcells','link',False,target='world');m.call('vloodx_chunks','consume_mixed',False,pitch_dmm=1000)
        m.w('resume_commit',False,transfer_id=m.upload(text+'x'));assert m.w('suspension_status')['suspended']
        clock_out=(C.c_uint8*256)();written=(u64*1)()
        assert resume(h,d,*arg(text+'x'),clock_out,256,written,1)==0 and ledger(h)==old
        w2=resume(h,d,*arg(text),clock_out,256,written,1);assert w2 and w2!=w and json.loads(bytes(clock_out[:written[0]]))==clock and packet(save,w2).decode()==text and ledger(h)==old
        assert resume(h,d,*arg(text),clock_out,256,written,1)==0
        assert not m.w('resume_commit',transfer_id=m.upload(text))['suspended'];assert m.w('checkpoint')['text']==text
        m.w('advance_time',elapsed_ns=0);assert step(w2,2)==1 and packet(save,w2).decode()==m.w('checkpoint')['text']
        continued=m.w('checkpoint')['text']
    # Explicit durable receipt reopens in a fresh owning host; no original live
    # world remains after session teardown. Client owns persistence/lease.
    assert close(h)==1;h=0
    h2=ctx(1,1048576);assert h2
    d2=load(h2,*arg(p['receipt']));assert d2 and ledger(h2)==(1,1,1048576,1048576)
    w3=resume(h2,d2,*arg(text),clock_out,256,written,1);assert w3 and step(w3,2)==1 and packet(save,w3).decode()==continued
    assert close(h2)==1;h2=0
    with MCP() as fresh:
        assert fresh.w('suspension_load',text=p['receipt'])['suspended']
        fresh.w('resume_commit',transfer_id=fresh.upload(text));fresh.w('advance_time',elapsed_ns=0)
        assert fresh.w('checkpoint')['text']==continued
    print('PASS managed C and MCP exact native suspension readback, retired handles, reserved quota, dormant guards, bad readback rollback and fresh host restart; SHA256='+sha(continued))
finally:
    if h:close(h)
    if h2:close(h2)
    leave()

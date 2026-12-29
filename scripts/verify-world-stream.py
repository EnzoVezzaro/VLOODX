#!/usr/bin/env python3
"""Public managed C and local MCP native occupied-page and guarded frontier acceptance."""
import ctypes as C
import hashlib,json,pathlib,subprocess,sys,threading
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
ptr=C.POINTER(C.c_uint8);sz=C.c_size_t

def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
cap=bind('vloodx_sdk_capabilities',u64)
ctx=bind('vloodx_session_create',u64,u32,u64);close=bind('vloodx_session_destroy',u32,u64)
create=bind('vloodx_session_world_create',u64,u64,u32,u32,u32)
config=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
migrate=bind('vloodx_world_migrate_mixed',u32,u64,u32)
solid=bind('vloodx_world_mixed_add_solid',u64,u64,u32,f64,f64,f64,f64)
step=bind('vloodx_world_step',u32,u64,u32)
world_save=bind('vloodx_world_save_checkpoint',u64,u64,ptr,sz)
open_stream=bind('vloodx_session_world_stream_open',u64,u64,u64,u32,ptr,sz)
manifest=bind('vloodx_stream_manifest',u64,u64,ptr,sz)
region_plan=bind('vloodx_stream_region_prepare',u64,u64,u32,u32,ptr,sz)
region_switch=bind('vloodx_stream_region_switch',u32,u64,u32,u32,ptr,sz)
page_plan=bind('vloodx_stream_occupied_prepare',u64,u64,u32,ptr,sz)
eject=bind('vloodx_stream_occupied_evict',u32,u64,u32,ptr,sz,ptr,sz)
restore=bind('vloodx_stream_occupied_restore',u32,u64,ptr,sz)
advance=bind('vloodx_stream_advance',u64,u64,u64,ptr,sz)
checkpoint=bind('vloodx_stream_checkpoint',u64,u64,ptr,sz)
retire=bind('vloodx_session_stream_retire',u32,u64,u64,ptr,sz)
load=bind('vloodx_session_stream_load',u64,u64,ptr,sz)
exit_stream=bind('vloodx_session_stream_exit',u64,u64,u64,ptr,sz,C.POINTER(u64),sz)
stats=bind('vloodx_session_stats',u64,u64,C.POINTER(u64),sz)

def arg(t):
    b=t.encode() if isinstance(t,str) else t
    return ((C.c_uint8*len(b)).from_buffer_copy(b),len(b))
def get(fn,*a):
    n=fn(*a,None,0);assert 0<n<=67108864,(fn.__name__,n)
    b=(C.c_uint8*n)();assert fn(*a,b,n)==n;return bytes(b)
def obj(fn,*a):return json.loads(get(fn,*a))
def ledger(h):
    b=(u64*4)();assert stats(h,b,4)==4;return tuple(b)
def sha(t):return hashlib.sha256(t.encode()).hexdigest()
def clock_step(h,ns):
    b=(C.c_uint8*512)();n=advance(h,ns,b,512);assert 0<n<=512
    return json.loads(bytes(b[:n]))
def fixture(h):
    w=create(h,20,20,40);assert w and config(w,1000,9810)==1
    assert put(w,4,4,25,3)==1 and migrate(w,1000)==1
    assert solid(w,1,0.45,0.45,0.05,0.1)==2 and solid(w,1,1.55,1.55,0.05,0.1)==3
    return w

class MCP:
    def __enter__(self):
        self.p=subprocess.Popen([root/'build/vloodx-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.i=0;self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='native-stream',version='1')));return self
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
        self.w('create',width=20,depth=20,height=40);self.w('configure_grid',edge_dmm=1000,gravity_mm=9810)
        self.w('put',x=4,y=4,z=25,material=3);self.w('migrate_mixed',edge_dmm=1000)
        self.w('mixed_add_solid',material=1,x_mm=450,y_mm=450,z_mm=50,edge_dmm=1000)
        self.w('mixed_add_solid',material=1,x_mm=1550,y_mm=1550,z_mm=50,edge_dmm=1000)
        self.w('clock_configure',max_steps=2)

assert enter()==0
h=small=h2=0
try:
    assert cap()&(1<<31)
    clock=dict(hz=120,max_steps=2,credit_units=0,committed_ticks=0);cs=json.dumps(clock,separators=(',',':'))
    small=ctx(1,16000);assert small
    w=fixture(small);cp=get(world_save,w)
    assert open_stream(small,w,10,*arg(cs))==0 and get(world_save,w)==cp and ledger(small)==(1,1,16000,16000)
    assert close(small)==1;small=0
    h=ctx(1,1052672);assert h;w=fixture(h)
    with MCP() as m:
        assert 'vloodx_stream' in {x['name'] for x in m.req('tools/list',{})['result']['tools']}
        m.fixture();assert m.w('checkpoint')['text'].encode()==get(world_save,w)
        s=open_stream(h,w,10,*arg(cs));assert s and world_save(w,None,0)==0 and step(w,1)==0 and ledger(h)==(1,1,20096,1052672)
        # Foreign registered threads cannot mutate or inspect this owned handle.
        def foreign():
            assert enter()==0
            try: assert manifest(s,None,0)==0 and advance(s,0,None,0)==0 and retire(h,s,*arg(b'wrong'))==0
            finally: leave()
        errors=[]
        def checked():
            try: foreign()
            except BaseException as e: errors.append(e)
        thread=threading.Thread(target=checked);thread.start();thread.join();assert not errors
        assert m.s('open',span_cells=10)['active']
        for op in ('snapshot','step','create','scenario','suspend_prepare','restore_checkpoint','clock_inspect'):
            m.w(op,False)
        m.call('vloodx_journal','publish',False);m.call('vloodx_microcells','link',False,target='world');m.call('vloodx_chunks','consume_mixed',False,pitch_dmm=1000)
        assert obj(manifest,s)==m.s('manifest')
        for available in (False,True):
            p=obj(region_plan,s,16,int(available));assert p==m.s('region_prepare',region_id=16,available=available)
            assert region_switch(s,16,int(available),*arg(p['token']))==1
            assert obj(manifest,s)==m.s('region_switch',region_id=16,available=available,token=p['token'])
        p=obj(page_plan,s,1);assert p==m.s('occupied_prepare',region_id=1)
        assert eject(s,1,*arg(p['token']),*arg(p['packet']+'x'))==0;m.s('occupied_evict',False,region_id=1,token=p['token'],text=p['packet']+'x')
        assert eject(s,1,*arg(p['token']),*arg(p['packet']))==1
        q=m.s('occupied_evict',region_id=1,token=p['token'],text=p['packet']);assert q==obj(manifest,s) and q['resident_matter']==2 and q['paged_matter']==1 and q['matter_count']==3
        assert not q['regions'][0]['available'] and q['regions'][0]['owner_ids']==[2]
        # Old schema 2 stored only the first receipt; test its exact migration
        # after all current live handles have been retired.
        old=json.loads(get(checkpoint,s));legacy=json.loads(old['payload']);legacy['schema_version']=2;legacy.pop('pages')
        old_payload=json.dumps(legacy,separators=(',',':'),ensure_ascii=True)
        legacy_text=json.dumps(dict(payload=old_payload,sha256=sha(old_payload)),separators=(',',':'))
        p2=obj(page_plan,s,4);assert p2==m.s('occupied_prepare',region_id=4)
        assert eject(s,4,*arg(p2['token']),*arg(p2['packet']))==1
        q=m.s('occupied_evict',region_id=4,token=p2['token'],text=p2['packet'])
        assert q==obj(manifest,s) and q['resident_matter']==1 and q['paged_matter']==2 and len(q['pages'])==2
        cb=(C.c_uint8*256)();written=(u64*1)()
        assert exit_stream(h,s,cb,256,written,1)==0;m.s('exit',False)
        raw=get(checkpoint,s);assert advance(s,50000001,None,0)==0 and get(checkpoint,s)==raw
        a=clock_step(s,50000001);assert a==m.s('advance',elapsed_ns=50000001) and a['clock']['credit_units']==4000000120
        text=m.download();assert text.encode()==get(checkpoint,s)
        assert retire(h,s,*arg(text+'x'))==0;m.s('retire_commit',False,transfer_id=m.upload(text+'x'))
        assert get(checkpoint,s).decode()==text and m.download()==text
        assert retire(h,s,*arg(text))==1 and checkpoint(s,None,0)==0 and ledger(h)==(0,1,0,1052672)
        assert not m.s('retire_commit',transfer_id=m.upload(text))['active']
    assert close(h)==1;h=0
    h2=ctx(1,1052672);assert h2
    assert load(h2,*arg(text+'x'))==0 and ledger(h2)==(0,1,0,1052672)
    s2=load(h2,*arg(text));assert s2 and ledger(h2)==(1,1,1052672,1052672)
    with MCP() as fresh:
        t=fresh.upload(text);fresh.w('create',False);assert fresh.s('load_commit',transfer_id=t)['active']
        assert obj(manifest,s2)==fresh.s('manifest') and fresh.download()==text
        assert restore(s2,*arg(p['packet']+'x'))==0;fresh.s('occupied_restore',False,text=p['packet']+'x')
        assert restore(s2,*arg(p2['packet']))==1
        q=fresh.s('occupied_restore',text=p2['packet']);assert q==obj(manifest,s2) and q['paged_matter']==1 and len(q['pages'])==1
        assert restore(s2,*arg(p2['packet']))==0;fresh.s('occupied_restore',False,text=p2['packet'])
        assert restore(s2,*arg(p['packet']))==1
        q=fresh.s('occupied_restore',text=p['packet']);assert q==obj(manifest,s2) and q['resident_matter']==3 and q['paged_matter']==0
        a=clock_step(s2,0);assert a==fresh.s('advance',elapsed_ns=0) and a['clock']['credit_units']==2000000120
        w2=exit_stream(h2,s2,cb,256,written,1);assert w2 and manifest(s2,None,0)==0 and ledger(h2)==(1,1,1048576,1052672)
        assert json.loads(bytes(cb[:written[0]]))==a['clock'] and not fresh.s('exit')['active']
        assert get(world_save,w2).decode()==fresh.w('checkpoint')['text']
        fresh.w('advance_time',elapsed_ns=0);assert step(w2,2)==1
        end=fresh.w('checkpoint')['text'];assert get(world_save,w2).decode()==end
    assert close(h2)==1;h2=ctx(1,1052672);assert h2
    legacy_handle=load(h2,*arg(legacy_text));assert legacy_handle and obj(manifest,legacy_handle)['paged_matter']==1
    assert restore(legacy_handle,*arg(p['packet']))==1 and obj(manifest,legacy_handle)['paged_matter']==0
    print('PASS native C/MCP managed stream ownership/quota and exact region + multiple occupied page readback, retired handle, fresh restart and exact clock/native continuation SHA256='+sha(end))
finally:
    if small:close(small)
    if h:close(h)
    if h2:close(h2)
    leave()

#!/usr/bin/env python3
"""Actual native same-world fractional pool lifecycle: managed C, stdio MCP, CLI."""
import ctypes as C
import hashlib,json,math,pathlib,subprocess,sys,threading
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
ptr=C.POINTER(C.c_uint8);sz=C.c_size_t

def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
cap=bind('vloodx_sdk_capabilities',u64)
ctx=bind('vloodx_session_create',u64,u32,u64);close=bind('vloodx_session_destroy',u32,u64);release=bind('vloodx_session_release',u32,u64,u64)
create=bind('vloodx_session_world_create',u64,u64,u32,u32,u32)
cfg=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
step=bind('vloodx_world_step',u32,u64,u32)
pool=bind('vloodx_session_shallow_pool_create',u64,u64,u32)
migrate=bind('vloodx_session_shallow_migrate',u32,u64,u64)
snapshot=bind('vloodx_world_shallow_snapshot',u64,u64,ptr,sz)
cell=bind('vloodx_world_shallow_cell',u64,u64,u64,u64,u64,ptr,sz)
pick=bind('vloodx_world_shallow_pick',u64,u64,*([f64]*7),ptr,sz)
report=bind('vloodx_world_shallow_report',u64,u64,ptr,sz)
remove=bind('vloodx_world_shallow_remove_water',u32,u64,u64,u64,u64)
lift=bind('vloodx_world_shallow_lift_static',u32,u64,u64,u64,u64,u64,u64)
checkpoint=bind('vloodx_world_save_checkpoint',u64,u64,ptr,sz)
load=bind('vloodx_session_world_load',u64,u64,ptr,sz)
stats=bind('vloodx_session_stats',u64,u64,C.POINTER(u64),sz)
contract=bind('vloodx_world_contract',u64,u64,C.POINTER(u64),sz)
render=bind('vloodx_world_render_pixels',u64,u64,u32,u32,u32,u32,u32,i32,i32,u32,C.POINTER(u64),sz)

def arg(t):
    b=t.encode() if isinstance(t,str) else t
    return (C.c_uint8*len(b)).from_buffer_copy(b),len(b)
def get(fn,*a):
    n=fn(*a,None,0);assert 0<n<=16777216,(fn.__name__,n)
    b=(C.c_uint8*n)();assert fn(*a,b,n)==n;return bytes(b)
def obj(fn,*a):return json.loads(get(fn,*a))
def ledger(h):
    b=(u64*4)();assert stats(h,b,4)==4;return tuple(b)
def ccontract(h):
    b=(u64*8)();assert contract(h,b,8)==8
    return dict(zip(('kind','operations','native_hz','tick','matter_count','grid_cells','solid_body_limit','liquid_parcel_limit'),b))
def ticks(h,n):
    while n:
        k=min(n,5);assert step(h,k)==1;n-=k
def native_frame(h):
    count=320*240;px=(u64*count)()
    assert render(h,320,240,0,1,1000,0,0,1,px,count)==count
    return list(px)
def decode(f):
    text=f['pixels'];assert not f['delta'] and len(text)%9==0
    def word(i):return sum((ord(text[i+j])-48)<<(6*j) for j in range(4))
    out=[]
    for i in range(0,len(text),9):out.extend([(word(i+5)<<24)|word(i+1)]*(ord(text[i])-47))
    assert len(out)==320*240;return out
def sha(x):return hashlib.sha256(x).hexdigest()
def cli(req,ok=True):
    r=subprocess.run([root/'build/vloodx','world'],input=json.dumps(req),capture_output=True,text=True,timeout=120)
    if ok:assert r.returncode==0 and not r.stderr,(r.returncode,r.stderr);return json.loads(r.stdout)
    assert r.returncode==2 and not r.stdout,(r.returncode,r.stdout[:100],r.stderr)
    return json.loads(r.stderr)
class MCP:
    def __enter__(self):
        self.p=subprocess.Popen([root/'build/vloodx-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.i=0;self.req('initialize',dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='shallow-native',version='1')));return self
    def __exit__(self,*_):
        self.p.stdin.close();self.p.terminate();self.p.wait(timeout=10)
    def req(self,m,p):
        self.i+=1;self.p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=self.i,method=m,params=p))+'\n');self.p.stdin.flush()
        while True:
            line=self.p.stdout.readline();assert line
            r=json.loads(line)
            if r.get('id')==self.i:return r
    def call(self,tool,op=None,ok=True,**a):
        args=dict(op=op,**a) if op is not None else a
        r=self.req('tools/call',dict(name=tool,arguments=args));err=bool(r.get('error') or r.get('result',{}).get('isError'))
        assert err!=ok,(op,str(r)[:1000]);return r.get('result',{}).get('structuredContent')
    def w(self,op,ok=True,**a):return self.call('vloodx_world',op,ok,**a)
    def ticks(self,n):
        while n:
            k=min(n,5);self.w('step',steps=k,compact=True);n-=k

ray=(.25,.25,.45,0.,0.,-1.,1.)
rayargs=dict(zip(('origin_x_m','origin_y_m','origin_z_m','direction_x','direction_y','direction_z','limit_m'),ray))
def grid_ops():
    cells=[(x,y,0,1) for y in range(5) for x in range(7)]
    cells += [(x,y,1,4) for y in range(5) for x in range(5) if x in (0,4) or y in (0,4)]
    cells += [(x,y,1,3) for y in range(1,4) for x in range(1,4)]
    return cells

assert enter()==0
h=small=h2=0
try:
    assert cap()==((1<<38)-1)|(1<<39)
    small=ctx(1,135999);assert small and pool(small,0)==0
    source=create(small,7,5,5);assert source and cfg(source,1000,9810)==1
    for x,y,z,m in grid_ops():assert put(source,x,y,z,m)==1
    before=get(checkpoint,source)
    assert ccontract(source)['operations']&(1<<23)
    assert migrate(small,source)==0 and get(checkpoint,source)==before and ledger(small)==(1,1,175,135999)
    assert close(small)==1;small=0
    h=ctx(2,1048576);assert h
    source=create(h,7,5,5);assert source and cfg(source,1000,9810)==1
    for x,y,z,m in grid_ops():assert put(source,x,y,z,m)==1
    with MCP() as m:
        m.w('create',width=7,depth=5,height=5);m.w('configure_grid',edge_dmm=1000,gravity_mm=9810)
        for x,y,z,v in grid_ops():m.w('put',x=x,y=y,z=z,material=v)
        assert get(checkpoint,source)==m.w('checkpoint')['text'].encode()
        assert m.w('world_contract')['operations']&(1<<23)
        clock=m.w('advance_time',elapsed_ns=1)
        assert clock['plan']['steps']==0
        m.w('migrate_shallow_supported',False)
        assert m.w('checkpoint')['text'].encode()==get(checkpoint,source)
        # Explicit create is the established intentional reset; recreate the
        # exact grid fixture after demonstrating the pending-clock guard.
        m.w('create',width=7,depth=5,height=5);m.w('configure_grid',edge_dmm=1000,gravity_mm=9810)
        for x,y,z,v in grid_ops():m.w('put',x=x,y=y,z=z,material=v)
        assert migrate(h,source)==1 and ledger(h)==(1,2,136000,1048576)
        m.w('migrate_shallow_supported')
        assert ccontract(source)==m.w('world_contract')
        assert obj(snapshot,source)==m.w('shallow_snapshot')
        native=m.w('checkpoint')['text'];assert get(checkpoint,source)==native.encode()
        made=cli(dict(new_world=dict(width=7,depth=5,height=5,edge_dmm=1000),commands=[dict(op='put',x=x,y=y,z=z,material=v) for x,y,z,v in grid_ops()]+[dict(op='migrate_shallow_supported')],save_checkpoint=True))
        assert made['checkpoint']==native and made['contract']==ccontract(source)
    assert release(h,source)==1 and snapshot(source,None,0)==0
    for obstacle in (False,True):
        w=pool(h,int(obstacle));assert w and ledger(h)==(1,2,136000,1048576)
        with MCP() as m:
            tools=m.req('tools/list',{})['result']['tools'];schema=next(t['inputSchema'] for t in tools if t['name']=='vloodx_world')
            assert {'shallow_create_pool','migrate_shallow_supported','shallow_snapshot','shallow_cell','shallow_pick','shallow_report','shallow_remove_water','shallow_lift_static'}<=set(schema['properties']['op']['enum'])
            assert 'supported shallow' in next(c['state_scope'] for c in m.call('vloodx_capabilities')['tools'] if c['tool']=='vloodx_world')
            initial=m.w('shallow_create_pool',obstacle=obstacle)
            assert initial==obj(snapshot,w);assert m.w('world_contract')==ccontract(w)
            errors=[]
            def foreign():
                try:
                    assert enter()==0
                    try: assert snapshot(w,None,0)==0 and remove(w,2,2,1)==0 and migrate(h,w)==0
                    finally:leave()
                except BaseException as e:errors.append(e)
            t=threading.Thread(target=foreign);t.start();t.join();assert not errors
            required=snapshot(w,None,0);short=(C.c_uint8*8)(*([0xAC]*8))
            assert required>8 and snapshot(w,short,8)==required and bytes(short)==bytes([0xAC]*8)
            assert ccontract(w)['kind']==6 and ccontract(w)['operations']==(1<<21)|(1<<22)|(1<<4)|(1<<8)
            start=cli(dict(new_shallow_pool=obstacle,save_checkpoint=True))
            assert start['checkpoint']==get(checkpoint,w).decode() and start['shallow']==initial
            center=obj(cell,w,2,2,1);assert center==m.w('shallow_cell',x=2,y=2,z=1)
            ticks(w,24);m.ticks(24)
            cp=get(checkpoint,w)
            assert put(w,2,2,1,4)==0 and migrate(h,w)==0 and get(checkpoint,w)==cp
            m.w('put',False,x=2,y=2,z=1,material=4);m.w('shallow_create_pool',False,obstacle=False)
            identity=center['solid_id']
            if obstacle:
                assert lift(w,2,2,5,2,identity+1)==0 and get(checkpoint,w)==cp
                m.w('shallow_lift_static',False,x=2,y=2,tx=5,ty=2,id=identity+1)
                assert lift(w,2,2,5,2,identity)==1
                edit=dict(op='shallow_lift_static',x=2,y=2,tx=5,ty=2,id=identity)
            else:
                assert remove(w,0,0,1)==0 and get(checkpoint,w)==cp
                m.w('shallow_remove_water',False,x=0,y=0,z=1)
                assert remove(w,2,2,1)==1
                edit=dict(op='shallow_remove_water',x=2,y=2,z=1)
            m.w(edit['op'],**{k:v for k,v in edit.items() if k!='op'})
            assert obj(cell,w,2,2,1)['volume_q']==0
            ticks(w,120);m.ticks(120)
            wet=obj(cell,w,2,2,1);actual=obj(report,w);hit=obj(pick,w,*ray)
            assert wet['volume_q']==228 and len(wet['fragments'])>1
            assert actual['volume_q']==2048 and actual['tick']==144 and actual['removed_volume_q']==(0 if obstacle else 256)
            assert hit['hit']['cell']==wet and abs(hit['hit']['distance_m']-.2609375)<1e-12
            assert hit==m.w('shallow_pick',**rayargs)
            assert obj(pick,w,.9,.9,.45,0.,0.,-1.,1.)=={'hit':None}
            assert pick(w,.25,.25,.45,0.,0.,0.,1.,None,0)==0
            assert pick(w,math.nan,.25,.45,0.,0.,-1.,1.,None,0)==0
            m.w('shallow_pick',False,origin_x_m=.25,origin_y_m=.25,origin_z_m=.45,direction_x=0,direction_y=0,direction_z=0,limit_m=1)
            assert obj(snapshot,w)==m.w('shallow_snapshot') and actual==m.w('shallow_report')
            saved=get(checkpoint,w);assert saved==m.w('checkpoint')['text'].encode()
            frame=native_frame(w);assert frame==decode(m.w('frame',fw=320,fh=240,turn=0,detail=1))
            assert any(p>>24==(wet['index']+1)*4 for p in frame) and get(checkpoint,w)==saved
            cli_state=cli(dict(new_shallow_pool=obstacle,commands=[dict(op='step',steps=24),edit,dict(op='step',steps=120),dict(op='shallow_cell',x=2,y=2,z=1),dict(op='shallow_pick',**rayargs),dict(op='shallow_report')],save_checkpoint=True,include_shallow_frame=True))
            assert cli_state['checkpoint'].encode()==saved and cli_state['shallow']==obj(snapshot,w)
            assert cli_state['observations'][0]['shallow_cell']==wet and cli_state['observations'][1]['shallow_query']==hit and cli_state['observations'][2]['shallow_report']==actual
            assert decode(cli_state['shallow_frame'])==frame
            if obstacle:assert obj(cell,w,5,2,1)['solid_id']==identity
            assert release(h,w)==1
        # Fresh managed C handle, separate fresh stdio MCP and CLI processes,
        # all restored from identical native checkpoint bytes.
        h2=ctx(1,1048576);assert h2
        private=json.loads(json.loads(saved)['payload'])['state']
        assert load(h2,*arg(private))==0 and ledger(h2)==(0,1,0,1048576)
        assert cli(dict(checkpoint=private),False)['error']=='invalid_initial_world'
        fresh=load(h2,*arg(saved));assert fresh and get(checkpoint,fresh)==saved
        with MCP() as m:
            m.w('restore_checkpoint',False,text=private)
            m.w('restore_checkpoint',text=saved.decode())
            assert m.w('checkpoint')['text'].encode()==saved
            ticks(fresh,16);m.ticks(16)
            resumed=get(checkpoint,fresh)
            assert resumed==m.w('checkpoint')['text'].encode()
            assert cli(dict(checkpoint=saved.decode(),commands=[dict(op='step',steps=16)],save_checkpoint=True))['checkpoint'].encode()==resumed
            m.w('restore_checkpoint',False,text='corrupt')
            assert m.w('checkpoint')['text'].encode()==resumed
        assert close(h2)==1;h2=0
        print('PASS supported shallow',('static lift' if obstacle else 'water removal'),'native C/MCP/CLI exact checkpoint',sha(saved),'continued',sha(resumed),'native raster',sha(b''.join(p.to_bytes(8,'little') for p in frame)))
    assert close(h)==1;h=0
finally:
    for c in (h,small,h2):
        if c:close(c)
    leave()

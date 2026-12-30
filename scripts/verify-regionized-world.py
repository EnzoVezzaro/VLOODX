#!/usr/bin/env python3
"""Actual native managed C and MCP regional authority parity and retirement."""
import ctypes as C
import hashlib,json,pathlib,re,subprocess,sys,threading
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32=C.c_uint32,C.c_uint64,C.c_int32
ptr=C.POINTER(C.c_uint8);sz=C.c_size_t

def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
cap=bind('vloodx_sdk_capabilities',u64)
ctx=bind('vloodx_session_create',u64,u32,u64);close=bind('vloodx_session_destroy',u32,u64)
create=bind('vloodx_session_world_create',u64,u64,u32,u32,u32)
cfg=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
hz=bind('vloodx_world_model_hz',u64,u64)
step=bind('vloodx_world_step',u32,u64,u32)
prepare=bind('vloodx_regionized_prepare',u64,u64,u32,ptr,sz,ptr,sz)
open_region=bind('vloodx_session_regionized_open',u64,u64,u64,u32,ptr,sz,ptr,sz)
snapshot=bind('vloodx_regionized_snapshot',u64,u64,ptr,sz)
pose=bind('vloodx_regionized_pose',u64,u64,u64,ptr,sz)
advance=bind('vloodx_regionized_advance',u64,u64,u64,u32,ptr,sz)
merge_prepare=bind('vloodx_regionized_merge_prepare',u64,u64,u64,u64,ptr,sz)
merge_commit=bind('vloodx_regionized_merge_commit',u32,u64,u64,u64,ptr,sz)
checkpoint=bind('vloodx_regionized_checkpoint',u64,u64,ptr,sz)
retire=bind('vloodx_session_regionized_retire',u32,u64,u64,ptr,sz)
load=bind('vloodx_session_regionized_load',u64,u64,ptr,sz)
stats=bind('vloodx_session_stats',u64,u64,C.POINTER(u64),sz)

def arg(t):
    b=t.encode() if isinstance(t,str) else t
    return (C.c_uint8*len(b)).from_buffer_copy(b),len(b)
def get(fn,*a):
    n=fn(*a,None,0);assert 0<n<=33554432,(fn.__name__,n)
    b=(C.c_uint8*n)();assert fn(*a,b,n)==n;return bytes(b)
def obj(fn,*a):return json.loads(get(fn,*a))
def ledger(h):
    b=(u64*4)();assert stats(h,b,4)==4;return tuple(b)
def clockstep(h,ns,auto=True):
    b=(C.c_uint8*512)();n=advance(h,ns,1 if auto else 0,b,512);assert 0<n<=512
    return json.loads(bytes(b[:n]))
def sha(t):return hashlib.sha256(t.encode()).hexdigest()
def rank_envelope(data):
    payload=json.dumps(data,separators=(',',':'))
    return json.dumps(dict(payload=payload,sha256=sha(payload)),separators=(',',':'))
def sequential_mean(values):
    total=0.0
    for value in values:total+=value
    return total/len(values) if values else 0.0
cells=[(5,5,6,3),(25,5,6,8),(40,5,6,8),(60,5,6,3),(72,5,6,8)]
def fixture(h):
    w=create(h,80,16,20);assert w and cfg(w,1250,9810)==1
    for x,y,z,m in cells:assert put(w,x,y,z,m)==1
    return w

class MCP:
    def __enter__(self):
        self.p=subprocess.Popen([root/'build/vloodx-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.i=0;self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='regional-native',version='1')));return self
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
        assert err!=ok,(op,str(r)[:800]);return r.get('result',{}).get('structuredContent')
    def w(self,op,ok=True,**a):return self.call('vloodx_world',op,ok,**a)
    def r(self,op,ok=True,**a):return self.call('vloodx_regionized',op,ok,**a)
    def upload(self,t):
        m=self.r('checkpoint_import_begin',bytes=len(t),sha256=sha(t));i=m['transfer_id']
        for off in range(0,len(t),m['chunk_bytes']):self.r('checkpoint_import_append',transfer_id=i,offset=off,text=t[off:off+m['chunk_bytes']])
        return i
    def download(self):
        m=self.r('checkpoint_prepare');i=m['transfer_id'];t=''.join(self.r('checkpoint_export_chunk',transfer_id=i,offset=o)['text'] for o in range(0,m['bytes'],m['chunk_bytes']))
        assert sha(t)==m['sha256'];self.r('checkpoint_transfer_abort',transfer_id=i);return t
    def fixture(self):
        self.r('source_create',width=80,depth=16,height=20);self.w('configure_grid',edge_dmm=1250,gravity_mm=9810)
        for x,y,z,m in cells:self.w('put',x=x,y=y,z=z,material=m)
        self.w('clock_configure',max_steps=2)


# Recompute both nested semantic checkpoint integrity digests. A hash is
# not admission authority: cold rows and genesis diagnostics are native
# invariants independent of the aggregate ledger or checksum.
def regional_encode(o):return json.dumps(o,separators=(',',':'),allow_nan=False)
def regional_envelope(payload):
    text=regional_encode(payload);return regional_encode(dict(sha256=sha(text),payload=text))
def regional_rewrite(cp,tile_id,mutate):
    wrapper=json.loads(json.loads(cp)['payload']);base=wrapper.get('base',wrapper)
    tile=next(t for t in base['tiles'] if t['id']==tile_id)
    local=json.loads(json.loads(tile['checkpoint'])['payload']);prior=dict(local['fluid']);mutate(local)
    if wrapper['version']==3:
        row=next(x for x in wrapper['pressure'] if x['id']==tile_id)
        for name in ('before','after'):
            field='pressure_'+name
            if local['fluid'][field]!=prior[field]:
                vals=[local['fluid'][field]]*len(row['water_ids']);row['history'][name]=vals
                local['fluid'][field]=sequential_mean(vals)
        tile['checkpoint']=regional_envelope(local);row['checkpoint_sha256']=sha(tile['checkpoint'])
    else:tile['checkpoint']=regional_envelope(local)
    return regional_envelope(wrapper)
def regional_cold_fixture(h):
    w=create(h,64,32,24);assert w and cfg(w,1250,9810)==1
    for x in (10,42,48):assert put(w,x,10,10,3)==1
    cs=regional_encode(dict(hz=hz(w),max_steps=2,credit_units=0,committed_ticks=0))
    p=obj(prepare,w,32,*arg(cs));r=open_region(h,w,32,*arg(cs),*arg(p['token']));assert r
    return r
def regional_bad_pressure(local):
    assert local['ticks']==0 and len(local['water_ids'])==1
    local['fluid']['pressure_before']=1.0
def regional_bad_energy(local):
    a=local['water_energy'];assert a==[815781.25,815781.25]
    local['water_energy']=[0.0,sum(a)]
def regional_bad_counter(local):
    assert local['ticks']>0 and len(local['water_ids'])==1
    local['fluid']['velocity_clamps']=10**18
    local['fluid']['velocities'][0]={'x':0.0,'y':0.0,'z':-6.0}
def regional_bad_pressure_field(field,value):
    def mutate(local):local['fluid'][field]=value
    return mutate
def regional_bad_seed_overlap(local):
    assert local['ticks']==0 and len(local['water_ids'])==2
    local['fluid']['positions'][1]=local['fluid']['positions'][0]
def regional_bad_compressed_after_zero(local):
    assert local['ticks']>0;f=local['fluid'];p=f['positions'];c=p[0]
    for q in p[1:]:
        for k in ('x','y','z'):q[k]=c[k]+0.5*(q[k]-c[k])
    f['pressure_after']=0.0
def regional_bad_all_current_compressed(local):
    regional_bad_compressed_after_zero(local);local['fluid']['pressure_before']=0.0
def check_regional_cold_admission():
    h=ctx(1,1048576);assert h
    try:
        r=regional_cold_fixture(h);genesis=get(checkpoint,r)
        assert merge_prepare(r,1,2,None,0)>0
        assert clockstep(r,8333334)['steps']==1
        after=get(checkpoint,r);assert retire(h,r,*arg(after))==1
        forged=[('genesis pressure',regional_rewrite(genesis,1,regional_bad_pressure)),('cold-row enthalpy',regional_rewrite(genesis,2,regional_bad_energy)),('impossible clamp provenance',regional_rewrite(after,1,regional_bad_counter)),('posttick two-liquid pressure-before',regional_rewrite(after,2,regional_bad_pressure_field('pressure_before',1.0))),('posttick two-liquid pressure-after',regional_rewrite(after,2,regional_bad_pressure_field('pressure_after',1.0))),('coincident genesis seeds',regional_rewrite(genesis,2,regional_bad_seed_overlap))]
        with MCP() as m:
            for name,text in forged:
                assert load(h,*arg(text))==0 and ledger(h)==(0,1,0,1048576)
                m.r('load_commit',False,transfer_id=m.upload(text))
                assert not m.r('status')['active']
                print('recomputed nested regional',name,'rejected by actual C/MCP, fresh owner unchanged')
            # Valid initial and posttick state remains exactly roundtrippable
            # after every rejected transaction, with legitimate merge gate.
            for cp in (genesis,after):
                r=load(h,*arg(cp));assert r and get(checkpoint,r)==cp
                assert m.r('load_commit',transfer_id=m.upload(cp.decode()))['active'] and m.download().encode()==cp
                assert merge_prepare(r,1,2,None,0)>0
                assert retire(h,r,*arg(cp))==1
                assert not m.r('retire_commit',transfer_id=m.upload(cp.decode()))['active']
    finally:assert close(h)==1


# All rows are actual native source cold material. Six isolated waters have
# no attainable first-pass neighbors after bounded native correction, and
# the independent solid cannot acquire spin or horizontal acceleration.
def regional_evolved_fixture(h):
    w=create(h,64,32,24);assert w and cfg(w,1250,9810)==1
    for x in (5,11,17):
        for y in (5,11):assert put(w,x,y,10,3)==1
    assert put(w,45,10,10,8)==1
    cs=regional_encode(dict(hz=hz(w),max_steps=2,credit_units=0,committed_ticks=0));p=obj(prepare,w,32,*arg(cs));r=open_region(h,w,32,*arg(cs),*arg(p['token']));assert r
    return r
def regional_bad_liquid_speed(local):
    assert local['ticks']>0
    local['fluid']['velocities'][0]={'x':12.0,'y':0.0,'z':0.0}
def regional_bad_isolated_before(local):
    assert len(local['water_ids'])==6 and local['fluid']['pressure_before']==0.0
    local['fluid']['pressure_before']=0.1
def regional_bad_outward_wall(local):
    local['fluid']['positions'][0]['z']=local['fluid']['spacing']*0.35
    local['fluid']['velocities'][0]={'x':0.0,'y':0.0,'z':-0.5}
def regional_bad_solid_spin(local):
    assert len(local['solids'])==1;local['solids'][0]['omega']={'x':1.0,'y':0.0,'z':0.0}
def regional_bad_solid_horizontal(local):
    local['solids'][0]['velocity']={'x':12.0,'y':0.0,'z':0.0}
def check_regional_evolved_admission():
    h=ctx(1,1048576);assert h
    try:
        r=regional_evolved_fixture(h);assert clockstep(r,8333334)['steps']==1
        cp=get(checkpoint,r);assert retire(h,r,*arg(cp))==1
        forged=[('evolved liquid speed 12',regional_rewrite(cp,1,regional_bad_liquid_speed)),('six isolated historical pressure-before 0.1',regional_rewrite(cp,1,regional_bad_isolated_before)),('evolved liquid outward wall',regional_rewrite(cp,1,regional_bad_outward_wall)),('evolved isolated solid spin',regional_rewrite(cp,2,regional_bad_solid_spin)),('evolved isolated solid horizontal speed 12',regional_rewrite(cp,2,regional_bad_solid_horizontal))]
        with MCP() as m:
            for name,text in forged:
                assert load(h,*arg(text))==0 and ledger(h)==(0,1,0,1048576)
                m.r('load_commit',False,transfer_id=m.upload(text));assert not m.r('status')['active']
                print('recomputed nested regional',name,'rejected by actual C/MCP, fresh owner unchanged')
            r=load(h,*arg(cp));assert r and get(checkpoint,r)==cp
            assert m.r('load_commit',transfer_id=m.upload(cp.decode()))['active'] and m.download().encode()==cp
            for _ in range(3):assert clockstep(r,8333334)==m.r('advance',elapsed_ns=8333334,auto_merge=True)
            end=get(checkpoint,r);assert end==m.download().encode();print('native evolved six-water/solid legitimate exact continuation',hashlib.sha256(end).hexdigest())
    finally:assert close(h)==1


def regional_geometry_fixture(h,rows,compress=False):
    w=create(h,64,32,24);assert w and cfg(w,1250,9810)==1
    for x,y,z,m in rows:assert put(w,x,y,z,m)==1
    cs=regional_encode(dict(hz=hz(w),max_steps=2,credit_units=0,committed_ticks=0));p=obj(prepare,w,32,*arg(cs));r=open_region(h,w,32,*arg(cs),*arg(p['token']));assert r
    if compress:
        cp=get(checkpoint,r);assert retire(h,r,*arg(cp))==1
        def compress_genesis(l):
            p=l['fluid']['positions'];c=p[0].copy()
            for q in p:
                for k in ('x','y','z'):q[k]=c[k]+.4*(q[k]-c[k])
        t=regional_rewrite(cp,1,compress_genesis);r=load(h,*arg(t));assert r
    assert clockstep(r,8333334)['steps']==1
    cp=get(checkpoint,r);assert retire(h,r,*arg(cp))==1
    return cp
def regional_overlap(l):l['fluid']['positions'][0]=l['solids'][0]['position'].copy()
def regional_contact(l):l['fluid']['contacts']=1
def regional_huge(l):l['solids'][0]['velocity']['z']=-100000.0
def regional_mass(l):l['initial_mass_kg']+=l['initial_mass_kg']*1e-10
def regional_energy(l):l['placed_energy_j']+=l['placed_energy_j']*1e-10

def check_regional_geometry_admission():
    h=ctx(1,1048576);assert h
    try:
        solo=regional_geometry_fixture(h,[(8,8,10,3),(18,8,10,8)])
        sparse=regional_geometry_fixture(h,[(12,12,12,3),(9,12,12,3),(15,12,12,3),(12,9,12,3),(12,15,12,3),(12,12,15,3)])
        # Native grid has no fractional genesis placement API. Rehash
        # admissible source-coordinate seeds at .4 spacing, then actually
        # load and advance native C; no forged evolved diagnostic is used.
        dense=regional_geometry_fixture(h,[(14+x,14+y,10+z,3) for x in range(5) for y in range(5) for z in range(5)],True)
        rows=json.loads(json.loads(dense)['payload'])['base']['tiles']
        d=json.loads(json.loads(rows[0]['checkpoint'])['payload'])
        assert d['fluid']['pressure_before']>0.0 and d['fluid']['pressure_after']>0.0
        print('actual native compressed source fixture first/final',d['fluid']['pressure_before'],d['fluid']['pressure_after'])
        cases=[('committed overlap',solo,regional_overlap),('axial3s historical pressure',sparse,regional_bad_pressure_field('pressure_before',.01)),('zero-before real nonzero-after geometry',dense,regional_bad_pressure_field('pressure_before',0.0)),('interior wall count',solo,regional_contact),('unsteppable solid',solo,regional_huge),('cold mass ledger',solo,regional_mass),('cold energy ledger',solo,regional_energy)]
        with MCP() as m:
            for name,cp,mut in cases:
                t=regional_rewrite(cp,1,mut)
                assert load(h,*arg(t))==0 and ledger(h)==(0,1,0,1048576)
                m.r('load_commit',False,transfer_id=m.upload(t))
                assert not m.r('status')['active']
                print('recomputed nested regional',name,'rejected by actual C/MCP, fresh owner unchanged')
            for field in ('original_mass_kg','original_energy_j'):
                wrapper=json.loads(json.loads(solo)['payload']);base=wrapper.get('base',wrapper);base[field]+=base[field]*1e-10
                t=regional_envelope(wrapper)
                assert load(h,*arg(t))==0 and ledger(h)==(0,1,0,1048576)
                m.r('load_commit',False,transfer_id=m.upload(t));assert not m.r('status')['active']
                print('recomputed outer regional',field,'rejected by actual C/MCP, fresh owner unchanged')
            for cp in (solo,sparse,dense):
                r=load(h,*arg(cp));assert r and get(checkpoint,r)==cp
                assert m.r('load_commit',transfer_id=m.upload(cp.decode()))['active'] and m.download().encode()==cp
                assert retire(h,r,*arg(cp))==1
                assert not m.r('retire_commit',transfer_id=m.upload(cp.decode()))['active']
    finally:assert close(h)==1


def regional_bad_upward_solid(l):l['solids'][0]['velocity']['z']=1000.0
def regional_bad_inward_wall(axis,upper=False):
    def mutate(l):
        f=l['fluid'];r=f['spacing']*.35
        f['positions'][0][axis]=f['bounds'][axis]-r if upper else r
        f['velocities'][0]={'x':0.,'y':0.,'z':0.}
        f['velocities'][0][axis]=-6. if upper else 6.
    return mutate
def check_regional_kinematic_admission():
    h=ctx(1,1048576);assert h
    try:
        cp=regional_geometry_fixture(h,[(8,8,10,3),(18,8,10,8)])
        # Tile one's physical faces: x lower; both y, both z. Its
        # x upper is an artificial tile frontier, not a physical wall.
        cases=[('solid upward 1000',regional_bad_upward_solid),('isolated liquid inward floor',regional_bad_inward_wall('z')),('isolated liquid inward ceiling',regional_bad_inward_wall('z',True)),('isolated liquid inward x lower',regional_bad_inward_wall('x')),('isolated liquid inward y lower',regional_bad_inward_wall('y')),('isolated liquid inward y upper',regional_bad_inward_wall('y',True))]
        with MCP() as m:
            for name,mut in cases:
                t=regional_rewrite(cp,1,mut)
                assert load(h,*arg(t))==0 and ledger(h)==(0,1,0,1048576)
                m.r('load_commit',False,transfer_id=m.upload(t));assert not m.r('status')['active']
                print('recomputed native regional',name,'rejected by actual C/MCP, fresh owner unchanged')
            r=load(h,*arg(cp));assert r and get(checkpoint,r)==cp
            assert m.r('load_commit',transfer_id=m.upload(cp.decode()))['active'] and m.download().encode()==cp
            for _ in range(3):assert clockstep(r,8333334)==m.r('advance',elapsed_ns=8333334,auto_merge=True)
            end=get(checkpoint,r);assert end==m.download().encode()
    finally:assert close(h)==1


def regional_bad_solid_down(l):l['solids'][0]['velocity']['z']=-300.
def regional_bad_shared_floor(l):
    f=l['fluid'];assert len(f['positions'])==2 and f['contacts']==2
    assert all(p['z']==f['spacing']*.35 for p in f['positions'])
    assert all(v['z']==0. for v in f['velocities'])
    f['velocities'][0]['z']=6.
def regional_bad_solid_wall(axis,upper=False):
    def mutate(l):
        c=l['solids'][0];r=l['fluid']['spacing']*.5
        c['position'][axis]=l['fluid']['bounds'][axis]-r if upper else r
        c['velocity']={'x':0.,'y':0.,'z':0.};c['velocity'][axis]=-1. if upper else 1.
    return mutate
def regional_shared_floor_fixture(h):
    w=create(h,64,32,24);assert w and cfg(w,1250,9810)==1
    for x in (8,9):assert put(w,x,8,0,3)==1
    cs=regional_encode(dict(hz=hz(w),max_steps=2,credit_units=0,committed_ticks=0));p=obj(prepare,w,32,*arg(cs));r=open_region(h,w,32,*arg(cs),*arg(p['token']));assert r
    for _ in range(20):
        assert clockstep(r,8333334)['steps']==1
        t=get(checkpoint,r)
        local=json.loads(json.loads(json.loads(json.loads(t)['payload'])['base']['tiles'][0]['checkpoint'])['payload']);f=local['fluid']
        if f['contacts']==2 and all(p['z']==f['spacing']*.35 for p in f['positions']):break
    assert f['contacts']==2 and all(p['z']==f['spacing']*.35 for p in f['positions'])
    assert retire(h,r,*arg(t))==1;return t
def check_regional_coupled_kinematic_admission():
    h=ctx(1,1048576);assert h
    try:
        solo=regional_geometry_fixture(h,[(8,8,10,3),(18,8,10,8)])
        pair=regional_shared_floor_fixture(h)
        cases=[('solid interior down300',solo,regional_bad_solid_down),('two supported floor normals',pair,regional_bad_shared_floor),('solid impossible x lower',solo,regional_bad_solid_wall('x')),('solid impossible y lower',solo,regional_bad_solid_wall('y')),('solid impossible y upper',solo,regional_bad_solid_wall('y',True)),('solid impossible floor rising',solo,regional_bad_solid_wall('z'))]
        with MCP() as m:
            for name,cp,mut in cases:
                t=regional_rewrite(cp,1,mut)
                assert load(h,*arg(t))==0 and ledger(h)==(0,1,0,1048576)
                m.r('load_commit',False,transfer_id=m.upload(t));assert not m.r('status')['active']
                print('recomputed native regional',name,'rejected by actual C/MCP, fresh owner unchanged')
            for cp in (solo,pair):
                r=load(h,*arg(cp));assert r and get(checkpoint,r)==cp
                assert m.r('load_commit',transfer_id=m.upload(cp.decode()))['active'] and m.download().encode()==cp
                for _ in range(3):assert clockstep(r,8333334)==m.r('advance',elapsed_ns=8333334,auto_merge=True)
                end=get(checkpoint,r);assert end==m.download().encode()
                assert retire(h,r,*arg(end))==1
                assert not m.r('retire_commit',transfer_id=m.upload(end.decode()))['active']
    finally:assert close(h)==1


# Build ordinary cold native cluster genesis through the actual C host, then
# author only valid seed geometry within constructor limits (the public grid
# API has no Q8 offset editor). C and MCP both step the admitted native
# checkpoint, producing actual histories. No client pressure calculation.
def regional_history_fixture(h,edge,isolate=False,factor=0.5,only_first=False,axial=False):
    w=create(h,64,32,24);assert w and cfg(w,1250,9810)==1
    if isolate:assert put(w,6,6,6,3)==1
    if axial:
        for x,y,z in ((8,8,6),(5,8,6),(11,8,6),(8,5,6),(8,11,6),(8,8,9)):assert put(w,x,y,z,3)==1
    for tile in range(1 if only_first else 2):
        for z in range(10,10+edge):
            for y in range(14,14+edge):
                for x in range(14,14+edge):assert put(w,tile*32+x,y,z,3)==1
    cs=regional_encode(dict(hz=hz(w),max_steps=2,credit_units=0,committed_ticks=0));p=obj(prepare,w,32,*arg(cs));r=open_region(h,w,32,*arg(cs),*arg(p['token']));assert r
    cp=get(checkpoint,r);assert retire(h,r,*arg(cp))==1
    for tile_id in ((1,) if only_first else (1,2)):
        def compress(local):
            ps=local['fluid']['positions'];i=(6 if axial else 1 if isolate else 0) if tile_id==1 else 0;c=ps[i]
            for q in ps[i+1:]:
                for k in ('x','y','z'):q[k]=c[k]+factor*(q[k]-c[k])
        cp=regional_rewrite(cp,tile_id,compress)
    r=load(h,*arg(cp));assert r
    with MCP() as m:
        assert m.r('load_commit',transfer_id=m.upload(cp))['active']
        assert clockstep(r,8333334,False)==m.r('advance',elapsed_ns=8333334,auto_merge=False)
        cp=get(checkpoint,r);assert cp==m.download().encode()
    assert retire(h,r,*arg(cp))==1
    return cp

def check_regional_history_admission():
    h=ctx(1,1048576);assert h
    try:
        for edge,isolate,factor in ((3,False,0.65),(5,True,0.5)):
            cp=regional_history_fixture(h,edge,isolate,factor);wrap=json.loads(json.loads(cp)['payload']);row=wrap['pressure'][0]['history'];forged=[]
            if not isolate:
                old=row['before'];total=0.0
                for v in old:total+=v
                assert 5.0<total<=27.0 and len(old)==27
                vals=[total]+[0.0]*26;assert sequential_mean(vals)==sequential_mean(old)
                wrong=json.loads(json.dumps(wrap));wrong['pressure'][0]['history']['before']=vals
                forged.append(('27-row same-mean impossible peak',regional_envelope(wrong)))
                print('actual 27-water pressure-before mean',sequential_mean(old),'forged single-row total',total)
            else:
                for field in ('before','after'):
                    old=row[field];assert old[0]==0.0;vals=None
                    for j,v in enumerate(old[1:],1):
                        if v>0.0:
                            candidate=old.copy();candidate[0],candidate[j]=candidate[j],candidate[0]
                            if sequential_mean(candidate)==sequential_mean(old):vals=candidate;break
                    assert vals is not None
                    wrong=json.loads(json.dumps(wrap));wrong['pressure'][0]['history'][field]=vals
                    forged.append(('isolated parcel same-mean '+field,regional_envelope(wrong)))
                    print('actual 126-water isolated row',field,'forged contribution',vals[0],'same mean',sequential_mean(old))
                wrong=json.loads(json.dumps(wrap));vals=wrong['pressure'][0]['history']['before']
                assert vals[0]==0.0
                mean=sequential_mean(vals);vals[0]=2.0**-60
                assert sequential_mean(vals)==mean
                forged.append(('nonrepresentable tiny rho-minus-one history',regional_envelope(wrong)))
            with MCP() as m:
                for name,text in forged:
                    assert load(h,*arg(text))==0 and ledger(h)==(0,1,0,1048576)
                    m.r('load_commit',False,transfer_id=m.upload(text));assert not m.r('status')['active']
                    print(name,'rejected by actual C/MCP, fresh owner unchanged')
                r=load(h,*arg(cp));assert r and get(checkpoint,r)==cp
                assert m.r('load_commit',transfer_id=m.upload(cp.decode()))['active'] and m.download().encode()==cp
                assert retire(h,r,*arg(cp))==1
                assert not m.r('retire_commit',transfer_id=m.upload(cp.decode()))['active']
    finally:assert close(h)==1



def regional_two_component_fixture(h):
    w=create(h,64,32,24);assert w and cfg(w,1250,9810)==1
    for start in (5,20):
        for z in range(10,15):
            for y in range(14,19):
                for x in range(start,start+5):assert put(w,x,y,z,3)==1
    cs=regional_encode(dict(hz=hz(w),max_steps=2,credit_units=0,committed_ticks=0));p=obj(prepare,w,32,*arg(cs));r=open_region(h,w,32,*arg(cs),*arg(p['token']));assert r
    cp=get(checkpoint,r);assert retire(h,r,*arg(cp))==1
    def compress(local):
        ps=local['fluid']['positions'];ids=local['water_ids']
        for group in (range(1,126),range(126,251)):
            ix=[i for i,id in enumerate(ids) if id in group];assert len(ix)==125
            c=ps[ix[0]].copy()
            for i in ix:
                for k in ('x','y','z'):ps[i][k]=c[k]+0.5*(ps[i][k]-c[k])
    r=load(h,*arg(regional_rewrite(cp,1,compress)));assert r
    assert clockstep(r,8333334,False)['steps']==1
    cp=get(checkpoint,r);assert retire(h,r,*arg(cp))==1
    return cp

def regional_history_before_rewrite(cp,replace):
    packet=json.loads(json.loads(cp)['payload']);row=packet['pressure'][0]
    vals=row['history']['before'];replace(row,vals)
    tile=packet['base']['tiles'][0];local=json.loads(json.loads(tile['checkpoint'])['payload'])
    local['fluid']['pressure_before']=sequential_mean(vals)
    tile['checkpoint']=regional_envelope(local);row['checkpoint_sha256']=sha(tile['checkpoint'])
    return regional_envelope(packet)

def check_regional_component_history_admission():
    h=ctx(1,1048576);assert h
    try:
        axial=regional_history_fixture(h,5,False,0.5,True,True)
        pair=regional_two_component_fixture(h)
        def replace_axial(row,vals):
            i=row['water_ids'].index(1);assert vals[i]==0.0
            vals[i]=0.015625
        def replace_component(row,vals):
            first=[i for i,id in enumerate(row['water_ids']) if id<=125]
            assert len(first)==125 and max(row['history']['after'][i] for i in first)>0.0
            for i in first:vals[i]=0.0
        with MCP() as m:
            for name,cp,replace in (('distance-aware axial three-spacing row',axial,replace_axial),('zero-before positive-final disconnected component',pair,replace_component)):
                bad=regional_history_before_rewrite(cp,replace)
                assert load(h,*arg(bad))==0 and ledger(h)==(0,1,0,1048576)
                m.r('load_commit',False,transfer_id=m.upload(bad));assert not m.r('status')['active']
                r=load(h,*arg(cp));assert r and get(checkpoint,r)==cp
                assert m.r('load_commit',transfer_id=m.upload(cp.decode()))['active'] and m.download().encode()==cp
                assert retire(h,r,*arg(cp))==1 and not m.r('retire_commit',transfer_id=m.upload(cp.decode()))['active']
                print(name,'rejected by actual C/MCP, genuine source restart unchanged')
    finally:assert close(h)==1

def check_regional_exact_positive_final_union():
    h=ctx(1,1048576);assert h
    try:
        # Tile one keeps the same local origin; tile two is empty. Actual
        # positive final native rows are unchanged under the admitted union.
        cp=regional_history_fixture(h,5,False,0.5,True)
        packet=json.loads(json.loads(cp)['payload'])
        actual=packet['pressure'][0]['history'];assert max(actual['before'])>0.0 and max(actual['after'])>0.0
        with MCP() as m:
            r=load(h,*arg(cp));assert r and m.r('load_commit',transfer_id=m.upload(cp.decode()))['active']
            p=obj(merge_prepare,r,1,2);assert p==m.r('merge_prepare',first=1,second=2)
            assert merge_commit(r,1,2,*arg(p['token']))==1
            m.r('merge_commit',first=1,second=2,token=p['token'])
            merged=get(checkpoint,r);assert merged==m.download().encode()
            after=json.loads(json.loads(merged)['payload']);assert after['pressure'][0]['history']==actual
            assert retire(h,r,*arg(merged))==1 and not m.r('retire_commit',transfer_id=m.upload(merged.decode()))['active']
            r=load(h,*arg(merged));assert r and m.r('load_commit',transfer_id=m.upload(merged.decode()))['active']
            assert clockstep(r,8333334)==m.r('advance',elapsed_ns=8333334,auto_merge=True)
            assert get(checkpoint,r)==m.download().encode()
            print('native C/MCP exact-current positive-final historical union, unchanged origin and empty second tile')
    finally:assert close(h)==1

assert enter()==0
h=small=h2=0
try:
    assert cap()&(1<<36)
    check_regional_cold_admission()
    check_regional_evolved_admission()
    check_regional_geometry_admission()
    check_regional_kinematic_admission()
    check_regional_coupled_kinematic_admission()
    check_regional_history_admission()
    check_regional_component_history_admission()
    check_regional_exact_positive_final_union()
    small=ctx(1,25600);assert small;w=fixture(small)
    cs=json.dumps(dict(hz=hz(w),max_steps=2,credit_units=0,committed_ticks=0),separators=(',',':'))
    plan=obj(prepare,w,16,*arg(cs))
    assert open_region(small,w,16,*arg(cs),*arg(plan['token']))==0
    assert ledger(small)==(1,1,25600,25600) and hz(w)>0
    assert close(small)==1;small=0
    h=ctx(1,1048576);assert h;w=fixture(h)
    with MCP() as m:
        assert 'vloodx_regionized' in {t['name'] for t in m.req('tools/list',{})['result']['tools']}
        m.fixture();p=obj(prepare,w,16,*arg(cs));mp=m.r('prepare',span_cells=16)
        assert p==mp,(p,mp)
        bad='0'*64
        assert open_region(h,w,16,*arg(cs),*arg(bad))==0 and hz(w)>0
        m.r('open',False,span_cells=16,token=bad)
        r=open_region(h,w,16,*arg(cs),*arg(p['token']));assert r and step(w,1)==0 and ledger(h)==(1,1,1048576,1048576)
        assert m.r('open',span_cells=16,token=mp['token'])['active']
        assert obj(snapshot,r)==m.r('snapshot')
        m.w('snapshot',False);m.call('vloodx_stream','open',False);m.call('vloodx_microcells','stats',False,target='world')
        assert snapshot(w,None,0)==0 and pose(r,900,None,0)==0
        errors=[]
        def wrong_thread():
            try:
                assert enter()==0
                try: assert snapshot(r,None,0)==0 and retire(h,r,*arg(b'wrong'))==0
                finally:leave()
            except BaseException as e:errors.append(e)
        t=threading.Thread(target=wrong_thread);t.start();t.join();assert not errors
        before=get(checkpoint,r);assert before==m.download().encode()
        assert advance(r,8333334,1,None,0)==0 and get(checkpoint,r)==before
        a=clockstep(r,8333334);assert a==m.r('advance',elapsed_ns=8333334,auto_merge=True)
        assert a['steps']==1 and a['clock']['credit_units']==80
        assert obj(pose,r,1)==m.r('pose',id=1)
        mp=m.r('merge_prepare',first=1,second=2);p=obj(merge_prepare,r,1,2);assert p==mp
        assert merge_commit(r,1,2,*arg(bad))==0;m.r('merge_commit',False,first=1,second=2,token=bad)
        assert merge_commit(r,1,2,*arg(p['token']))==1
        m.r('merge_commit',first=1,second=2,token=mp['token'])
        assert obj(snapshot,r)==m.r('snapshot')
        cp=get(checkpoint,r);assert cp==m.download().encode()
        assert retire(h,r,*arg(before))==0 and get(checkpoint,r)==cp
        m.r('retire_commit',False,transfer_id=m.upload(before.decode()));assert m.download().encode()==cp
        assert retire(h,r,*arg(cp))==1 and snapshot(r,None,0)==0 and ledger(h)==(0,1,0,1048576)
        assert not m.r('retire_commit',transfer_id=m.upload(cp.decode()))['active']
    assert close(h)==1;h=0
    h2=ctx(1,1048576);assert h2 and load(h2,*arg(b'corrupt'))==0
    # Recompute the legitimate outer hash around specifically forged source
    # metadata. A hash only detects corruption; native admission must reject.
    forged=[]
    for field,value in (('next_id',10**12+1),('source_removed',10**18+1),('source_released',10**18+1),('source_contacts',10**18+1)):
        packet=json.loads(cp);payload=packet['payload']
        payload,n=re.subn(r'("'+field+r'"\s*:\s*)\d+',lambda m:m[1]+str(value),payload,count=1)
        assert n==1
        packet['payload']=payload;packet['sha256']=sha(payload)
        text=json.dumps(packet,separators=(',',':'))
        assert load(h2,*arg(text))==0 and ledger(h2)==(0,1,0,1048576)
        forged.append(text)
    r=load(h2,*arg(cp));assert r and get(checkpoint,r)==cp
    with MCP() as m:
        for text in forged:
            m.r('load_commit',False,transfer_id=m.upload(text))
            assert not m.r('status')['active']
        assert m.r('load_commit',transfer_id=m.upload(cp.decode()))['active']
        assert m.download().encode()==cp
        for _ in range(4):assert clockstep(r,8333334)==m.r('advance',elapsed_ns=8333334,auto_merge=True)
        end=get(checkpoint,r);assert end==m.download().encode()
        print('native regionized managed C/MCP parity SHA256',hashlib.sha256(end).hexdigest())
    assert close(h2)==1;h2=0
    # Genuine aggregate source larger than public single mixed solid capacity.
    # The source is native, not a fabricated checkpoint or client solver.
    h=ctx(1,1048576);assert h
    w=create(h,128,96,24);assert w and cfg(w,1250,9810)==1
    for ty in range(6):
        for tx in range(8):
            for z in (4,6,8):
                for y in (4,6,8,10):
                    for x in (4,6,8,10):assert put(w,tx*16+x,ty*16+y,z,8)==1
            assert put(w,tx*16+5,ty*16+5,16,3)==1
    cs=json.dumps(dict(hz=hz(w),max_steps=2,credit_units=0,committed_ticks=0),separators=(',',':'))
    p=obj(prepare,w,16,*arg(cs));assert len(p['tiles'])==48
    r=open_region(h,w,16,*arg(cs),*arg(p['token']));assert r
    s=obj(snapshot,r);assert s['matter_count']==2352 and len(s['tiles'])==48
    assert clockstep(r,8333334)['steps']==1
    cp=get(checkpoint,r);assert retire(h,r,*arg(cp))==1
    assert close(h)==1;h=0
    with MCP() as m:
        assert m.r('load_commit',transfer_id=m.upload(cp.decode()))['active']
        assert m.download().encode()==cp
        s=m.r('snapshot');assert s['matter_count']==2352 and len(s['tiles'])==48
        assert m.r('advance',elapsed_ns=8333334)['steps']==1
        p=m.r('pose',id=1);assert p['id']==1 and p['center_m']['z']<0.5625
        print('native 48-owner aggregate checkpoint C->fresh MCP',len(cp),'bytes, 2352 IDs')
    # Actual interacting dense interior water, not sparse independent
    # particles. C and MCP construct the same native source lattice.
    h=ctx(1,1048576);assert h
    w=create(h,64,32,24);assert w and cfg(w,1250,9810)==1
    dense=[(tile*32+x,y,z,3) for tile in range(2) for z in range(10,15) for y in range(14,19) for x in range(14,19)]
    for x,y,z,matter in dense:assert put(w,x,y,z,matter)==1
    cs=json.dumps(dict(hz=hz(w),max_steps=2,credit_units=0,committed_ticks=0),separators=(',',':'))
    with MCP() as m:
        m.r('source_create',width=64,depth=32,height=24);m.w('configure_grid',edge_dmm=1250,gravity_mm=9810)
        for x,y,z,matter in dense:m.w('put',x=x,y=y,z=z,material=matter)
        m.w('clock_configure',max_steps=2)
        p=obj(prepare,w,32,*arg(cs));mp=m.r('prepare',span_cells=32);assert p==mp
        r=open_region(h,w,32,*arg(cs),*arg(p['token']));assert r
        assert m.r('open',span_cells=32,token=mp['token'])['active']
        genesis=get(checkpoint,r);assert genesis==m.download().encode()
        assert retire(h,r,*arg(genesis))==1 and not m.r('retire_commit',transfer_id=m.upload(genesis.decode()))['active']
        r=load(h,*arg(genesis));assert r and get(checkpoint,r)==genesis
        assert m.r('load_commit',transfer_id=m.upload(genesis.decode()))['active'] and m.download().encode()==genesis
        print('dense genuine initialized cold checkpoint exact C/MCP SHA256',hashlib.sha256(genesis).hexdigest())
        # Genesis zero historical diagnostics do not prove current zero.
        assert merge_prepare(r,1,2,None,0)==0;m.r('merge_prepare',False,first=1,second=2)
        assert get(checkpoint,r)==genesis==m.download().encode()
        print('native ordered dense genesis current-compression merge rejected C/MCP, exact active checkpoint unchanged')
        assert clockstep(r,8333334)==m.r('advance',elapsed_ns=8333334,auto_merge=True)
        first=get(checkpoint,r);assert first==m.download().encode()
        # Read genuine per-region native pressure diagnostics from checkpoint.
        # They are means, not separate forces or synthetic visual metadata.
        packet=json.loads(json.loads(first)['payload']);assert packet['version']==3
        locals_=packet['base']['tiles'];assert len(packet['source_order'])==250 and len(packet['pressure'])==2
        pressure=[json.loads(json.loads(t['checkpoint'])['payload'])['fluid']['pressure_before'] for t in locals_]
        assert len(pressure)==2 and min(pressure)>0.0,pressure
        # Legacy v2 has rank but no actual historical terms. It must still
        # reject nonzero union even when the entire wrapper is reconstructed.
        legacy2=rank_envelope(dict(version=2,base=packet['base'],source_order=packet['source_order']))
        assert retire(h,r,*arg(first))==1;assert not m.r('retire_commit',transfer_id=m.upload(first.decode()))['active']
        r=load(h,*arg(legacy2));assert r and m.r('load_commit',transfer_id=m.upload(legacy2))['active']
        old=get(checkpoint,r);assert old==m.download().encode() and json.loads(json.loads(old)['payload'])['version']==2
        assert merge_prepare(r,1,2,None,0)==0;m.r('merge_prepare',False,first=1,second=2)
        assert get(checkpoint,r)==old
        assert retire(h,r,*arg(old))==1;assert not m.r('retire_commit',transfer_id=m.upload(old.decode()))['active']
        # Inherited cold admission forgeries rebind both local envelope and
        # actual v3 row sidecar before the native admission attempt.
        forged=[('dense impossible upper pressure bound',regional_rewrite(first,2,regional_bad_pressure_field('pressure_before',1000.0))),('dense compressed geometry forged zero final pressure',regional_rewrite(first,2,regional_bad_compressed_after_zero)),('dense incompatible positive final pressure',regional_rewrite(first,2,regional_bad_pressure_field('pressure_after',0.001))),('ranked both dense posttick histories forged zero',regional_rewrite(regional_rewrite(first,1,regional_bad_all_current_compressed),2,regional_bad_all_current_compressed))]
        for name,text in forged:
            assert load(h,*arg(text))==0 and ledger(h)==(0,1,0,1048576)
            m.r('load_commit',False,transfer_id=m.upload(text));assert not m.r('status')['active']
            print('recomputed nested regional',name,'rejected by actual C/MCP, fresh owner unchanged')
        # V3 native historical terms remain exactly bound. Reject malformed
        # full envelopes with recomputed digests before publishing an owner.
        for kind in range(4):
            wrong=json.loads(json.dumps(packet))
            if kind==0:wrong['pressure'][0]['history']['tick']+=1
            elif kind==1:wrong['pressure'][0]['checkpoint_sha256']='0'*64
            elif kind==2:wrong['pressure'][0]['water_ids'][0],wrong['pressure'][0]['water_ids'][1]=wrong['pressure'][0]['water_ids'][1],wrong['pressure'][0]['water_ids'][0]
            else:wrong['pressure'][0]['history']['before'][0]+=1.0
            invalid=rank_envelope(wrong)
            assert load(h,*arg(invalid))==0 and ledger(h)==(0,1,0,1048576)
            m.r('load_commit',False,transfer_id=m.upload(invalid));assert not m.r('status')['active']
        r=load(h,*arg(first));assert r and m.r('load_commit',transfer_id=m.upload(first.decode()))['active']
        by_id={i:(b,a) for row in packet['pressure'] for i,b,a in zip(row['water_ids'],row['history']['before'],row['history']['after'])}
        order=packet['source_order'];assert set(order)==set(by_id)
        expected_before=[by_id[i][0] for i in order];expected_after=[by_id[i][1] for i in order]
        mp=m.r('merge_prepare',first=1,second=2);p=obj(merge_prepare,r,1,2);assert p==mp
        assert merge_commit(r,1,2,*arg(p['token']))==1;m.r('merge_commit',first=1,second=2,token=mp['token'])
        merged=get(checkpoint,r);assert merged==m.download().encode()
        merged_packet=json.loads(json.loads(merged)['payload']);assert merged_packet['version']==3 and len(merged_packet['pressure'])==1
        row=merged_packet['pressure'][0];assert row['water_ids']==order and row['history']['before']==expected_before and row['history']['after']==expected_after
        actual=json.loads(json.loads(merged_packet['base']['tiles'][0]['checkpoint'])['payload'])['fluid']
        assert actual['pressure_before']==sequential_mean(expected_before)>0.0 and actual['pressure_after']==sequential_mean(expected_after)
        # A revision-changing union does not relax after-row admission.
        # Rebind nested local digest and the sidecar to a forged positive
        # native-representable value in a genuine zero-final row.
        assert max(expected_after)==0.0
        wrong=json.loads(json.dumps(merged_packet))
        row=wrong['pressure'][0];row['history']['after'][0]=2.0**-30
        tile=wrong['base']['tiles'][0]
        local=json.loads(json.loads(tile['checkpoint'])['payload'])
        local['fluid']['pressure_after']=sequential_mean(row['history']['after'])
        tile['checkpoint']=regional_envelope(local);row['checkpoint_sha256']=sha(tile['checkpoint'])
        forged=regional_envelope(wrong)
        assert retire(h,r,*arg(merged))==1 and not m.r('retire_commit',transfer_id=m.upload(merged.decode()))['active']
        assert load(h,*arg(forged))==0 and ledger(h)==(0,1,0,1048576)
        m.r('load_commit',False,transfer_id=m.upload(forged));assert not m.r('status')['active']
        r=load(h,*arg(merged));assert r and m.r('load_commit',transfer_id=m.upload(merged.decode()))['active']
        assert get(checkpoint,r)==merged==m.download().encode()
        for _ in range(5):
            a=clockstep(r,8333334);assert a==m.r('advance',elapsed_ns=8333334,auto_merge=True) and a['steps']==1 and not a['blocked']
        last=get(checkpoint,r);assert last==m.download().encode()
        s=obj(snapshot,r);assert s==m.r('snapshot') and s['matter_count']==250 and s['tick']==6 and s['revision']==1 and len(s['tiles'])==1 and abs(s['mass_residual_kg'])<1e-7 and abs(s['energy_residual_j'])<1e-6
        assert retire(h,r,*arg(last))==1;assert not m.r('retire_commit',transfer_id=m.upload(last.decode()))['active']
        r=load(h,*arg(last));assert r and get(checkpoint,r)==last
        assert m.r('load_commit',transfer_id=m.upload(last.decode()))['active']
        for _ in range(2):assert clockstep(r,8333334)==m.r('advance',elapsed_ns=8333334,auto_merge=True)
        end=get(checkpoint,r);assert end==m.download().encode()
        print('native two-owner positive-pressure ordered union C/MCP checkpoint/restart',len(dense),'stable IDs, pressure-before',pressure,'canonical merged',actual['pressure_before'],'SHA256',hashlib.sha256(end).hexdigest())
    assert close(h)==1;h=0
    # Ranked zero-compression local neighbors: source IDs intentionally
    # authored in reverse tile/row order; actual global grid enumeration
    # rather than ID sort is the persisted merge order. Host C and MCP
    # share exact rank, native arrays, merge and restart checkpoint bytes.
    for edge in (2,3):
        h=ctx(1,1048576);assert h
        w=create(h,64,32,20);assert w and cfg(w,1250,9810)==1
        ranked_cells=[(28+x if tile==0 else 34+x,y,z,3) for tile in (1,0) for z in range(9,9-edge,-1) for y in range(16,16-edge,-1) for x in (1,0)]
        for x,y,z,matter in ranked_cells:assert put(w,x,y,z,matter)==1
        source_hz=hz(w)
        cs=json.dumps(dict(hz=source_hz,max_steps=2,credit_units=0,committed_ticks=0),separators=(',',':'))
        expected=[i+1 for i,c in sorted(enumerate(ranked_cells),key=lambda row:(row[1][2],row[1][1],row[1][0]))]
        assert expected!=sorted(expected)
        def rank_envelope(data):
            payload=json.dumps(data,separators=(',',':'))
            return json.dumps(dict(payload=payload,sha256=sha(payload)),separators=(',',':'))
        with MCP() as m:
            m.r('source_create',width=64,depth=32,height=20);m.w('configure_grid',edge_dmm=1250,gravity_mm=9810)
            for x,y,z,matter in ranked_cells:m.w('put',x=x,y=y,z=z,material=matter)
            m.w('clock_configure',max_steps=2)
            p=obj(prepare,w,32,*arg(cs));mp=m.r('prepare',span_cells=32);assert p==mp
            r=open_region(h,w,32,*arg(cs),*arg(p['token']));assert r
            assert m.r('open',span_cells=32,token=mp['token'])['active']
            before=get(checkpoint,r);assert before==m.download().encode()
            packet=json.loads(json.loads(before)['payload']);assert packet['version']==3 and packet['source_order']==expected
            legacy=rank_envelope(packet['base'])
            invalids=[rank_envelope(dict(packet,source_order=expected[:-1])),rank_envelope(dict(packet,source_order=[expected[0]]+expected[:-1])),rank_envelope(dict(packet,source_order=[expected[1],expected[0]]+expected[2:])),rank_envelope(dict(packet,source_order=[len(expected)+1]+expected[1:]))]
            assert retire(h,r,*arg(before))==1;assert not m.r('retire_commit',transfer_id=m.upload(before.decode()))['active']
            for invalid in invalids:
                assert load(h,*arg(invalid))==0 and ledger(h)==(0,1,0,1048576)
                m.r('load_commit',False,transfer_id=m.upload(invalid));assert not m.r('status')['active']
            r=load(h,*arg(legacy));assert r
            assert m.r('load_commit',transfer_id=m.upload(legacy))['active']
            # The genuine native re-encoder defines canonical floating JSON
            # spelling; the reconstructed Python envelope need not be bytewise.
            legacy_native=get(checkpoint,r);assert legacy_native==m.download().encode()
            assert json.loads(json.loads(legacy_native)['payload'])['version']==1
            assert merge_prepare(r,1,2,None,0)==0;m.r('merge_prepare',False,first=1,second=2)
            assert retire(h,r,*arg(legacy_native))==1;assert not m.r('retire_commit',transfer_id=m.upload(legacy_native.decode()))['active']
            r=load(h,*arg(before));assert r and m.r('load_commit',transfer_id=m.upload(before.decode()))['active']
            # Public grid creation does not expose source Q8 velocity authoring.
            # Author the equivalent legitimate genesis velocity in the actual
            # native checkpoint; native tests independently author the source
            # grid Q8 directly. All subsequent pose/pressure comes from native
            # C/MCP ticks, never a client-side motion or pressure model.
            seed_v=(256 if edge==3 else 128)*0.125*source_hz/256.0
            def seed_velocity(local):
                assert local['ticks']==0
                for v in local['fluid']['velocities']:v['x']=seed_v
            moving=regional_rewrite(before,1,seed_velocity)
            assert retire(h,r,*arg(before))==1 and not m.r('retire_commit',transfer_id=m.upload(before.decode()))['active']
            r=load(h,*arg(moving));assert r and m.r('load_commit',transfer_id=m.upload(moving))['active']
            initial_moving=get(checkpoint,r);assert initial_moving==m.download().encode()
            stopped=clockstep(r,8333334,False);assert stopped==m.r('advance',elapsed_ns=8333334,auto_merge=False) and stopped['steps']==0 and stopped['blocked']
            pending=get(checkpoint,r);assert pending==m.download().encode()
            assert json.loads(json.loads(pending)['payload'])['base']['tiles']==json.loads(json.loads(initial_moving)['payload'])['base']['tiles']
            first=clockstep(r,0);assert first==m.r('advance',elapsed_ns=0,auto_merge=True) and first['steps']==1 and not first['blocked']
            merged=get(checkpoint,r);assert merged==m.download().encode()
            ranked=json.loads(json.loads(merged)['payload']);assert ranked['source_order']==expected and len(ranked['base']['tiles'])==1
            native=json.loads(json.loads(ranked['base']['tiles'][0]['checkpoint'])['payload']);assert native['water_ids']==expected
            crossed=coupled=positive=False;half=len(expected)//2
            for i in range(30):
                if i:assert clockstep(r,8333334)==m.r('advance',elapsed_ns=8333334,auto_merge=True)
                state=get(checkpoint,r);assert state==m.download().encode()
                local=json.loads(json.loads(json.loads(json.loads(state)['payload'])['base']['tiles'][0]['checkpoint'])['payload'])
                for id,p,v in zip(local['water_ids'],local['fluid']['positions'],local['fluid']['velocities']):
                    if id>half and p['x']>4.0:crossed=True
                    if id<=half and v['x']>1e-9:coupled=True
                positive=positive or local['fluid']['pressure_before']>0 or local['fluid']['pressure_after']>0
            assert crossed and coupled and (edge==2 or positive)
            final=get(checkpoint,r);assert final==m.download().encode()
            assert retire(h,r,*arg(final))==1;assert not m.r('retire_commit',transfer_id=m.upload(final.decode()))['active']
            r=load(h,*arg(final));assert r and m.r('load_commit',transfer_id=m.upload(final.decode()))['active']
            assert clockstep(r,8333334)==m.r('advance',elapsed_ns=8333334,auto_merge=True)
            end=get(checkpoint,r);assert end==m.download().encode()
            print('native ordered zero-compression C/MCP 30-tick actual crossing and restart',len(expected),'source-ordered IDs, crossed',crossed,'coupled',coupled,'positive',positive,'SHA256',hashlib.sha256(end).hexdigest())
        assert close(h)==1;h=0
finally:
    for c in (h,small,h2):
        if c:close(c)
    leave()

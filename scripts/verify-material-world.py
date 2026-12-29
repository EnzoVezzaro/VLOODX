#!/usr/bin/env python3
"""Native same-identity vapor cycle and steel/quartz C/MCP parity."""
import ctypes as C, json, pathlib, subprocess, sys
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
buf=C.POINTER(C.c_uint8)
def bind(n,ret,*args):
    f=getattr(lib,n);f.restype=ret;f.argtypes=args;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_mixed_create',u64,f64,f64,f64,f64)
add=bind('vloodx_mixed_add_water',u32,u64,u64,*([f64]*6))
heat=bind('vloodx_mixed_heat',u32,u64,u64,f64)
step=bind('vloodx_mixed_step',u32,u64,u32)
snap=bind('vloodx_mixed_snapshot',u64,u64,buf,C.c_size_t)
vapor=bind('vloodx_mixed_vapor_snapshot',u64,u64,buf,C.c_size_t)
destroy=bind('vloodx_mixed_destroy',u32,u64)
def packet(fn,h):
    n=fn(h,None,0);assert 0<n<16777216
    out=(C.c_uint8*n)();assert fn(h,out,n)==n
    return json.loads(bytes(out))
p=subprocess.Popen([str(root/'build/vloodx-mcp')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
seq=0
def req(method,params):
    global seq
    seq+=1;p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=seq,method=method,params=params))+'\n');p.stdin.flush()
    while True:
        line=p.stdout.readline();assert line
        ret=json.loads(line)
        if ret.get('id')==seq:return ret['result']
def call(tool,op,**kw):
    r=req('tools/call',dict(name=tool,arguments=dict(op=op,**kw)))
    assert not r.get('isError'),r
    return r['structuredContent']
def m(op,**kw):return call('vloodx_mixed',op,**kw)
assert enter()==0
h=0
try:
    req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='material-world',version='1')))
    h=create(2,2,2,.1);assert h
    m('create',bx=2,by=2,bz=2,spacing=.1)
    assert add(h,771,1,1,.8,0,0,0)==1
    s=m('add_water',id=771,x=1,y=1,z=.8)
    assert s==packet(snap,h)
    mass=s['total_water_mass_kg']
    for target in (0,400000,3050000):
        old=packet(snap,h);body=(old['water'] or old['solids'])[0]
        delta=target*mass-body['enthalpy_j']
        assert heat(h,771,delta)==1;m('heat',id=771,delta_j=delta)
        assert step(h,1)==1;assert m('step',steps=1)==packet(snap,h)
    gas=m('vapor_snapshot');assert gas==packet(vapor,h) and gas['parcels'][0]['id']==771
    for _ in range(2):
        assert step(h,60)==1;assert m('step',steps=60)==packet(snap,h)
    risen=m('vapor_snapshot');assert risen==packet(vapor,h) and risen['parcels'][0]['position']['z']>gas['parcels'][0]['position']['z']
    delta=752400*mass-risen['energy_j']
    assert heat(h,771,delta)==1;m('heat',id=771,delta_j=delta)
    assert step(h,4)==1;final=m('step',steps=4);assert final==packet(snap,h)
    assert final['water'][0]['id']==771 and abs(final['total_water_mass_kg']-mass)<1e-9
    assert m('vapor_snapshot')==packet(vapor,h) and not packet(vapor,h)['parcels']
    print('PASS C/MCP same-ID ice/liquid/vapor/condensation, rising transport and mass ledger',final['mass_residual_kg'],final['energy_residual_j'])

    extra=create(2,2,2,.1);assert extra
    try:
        add_solid=bind('vloodx_mixed_add_solid',u32,u64,u64,u32,*([f64]*8))
        m('create',bx=2,by=2,bz=2,spacing=.1)
        assert add_solid(extra,10,20,1,1,.5,0,0,0,.1,1300)==0
        reject=req('tools/call',dict(name='vloodx_mixed',arguments=dict(op='add_solid',id=10,material=20,x=1,y=1,z=.5,edge=.1,density=1300)))
        assert reject['isError']
        assert packet(snap,extra)==m('snapshot')
        for id,x,material,d in ((10,.8,20,7850),(11,1.2,25,2650)):
            assert add_solid(extra,id,material,x,1,.5,0,0,0,.1,d)==1
            assert m('add_solid',id=id,material=material,x=x,y=1,z=.5,edge=.1,density=d)==packet(snap,extra)
    finally:assert destroy(extra)==1

    def w(op,**kw):return call('vloodx_world',op,**kw)
    w('create',width=8,depth=8,height=8);w('configure_grid',edge_dmm=2500,gravity_mm=9810)
    for i,material in enumerate((8,20,25)):w('put',x=1+i*2,y=2,z=1,material=material)
    w('resize_blocks',edge_dmm=1000)
    for i,d in enumerate((1300,7850,2650)):
        c=w('cube_inspect',index=i);assert c['density_kg_m3']==d and abs(c['mass_kg']-d*.1**3)<1e-9
    assert not (w('world_contract')['operations'] & 64)
    print('PASS native MCP soil, steel and quartz density/mass, accurate constraint capability')
    w('create',width=8,depth=8,height=8);w('configure_grid',edge_dmm=2500,gravity_mm=9810)
    w('put',x=3,y=3,z=2,material=3);w('migrate_mixed',edge_dmm=1000)
    s=w('mixed_snapshot');body=s['water'][0];ident=body['id']
    w('mixed_heat',id=ident,delta_j=3050000*body['mass_kg']-body['enthalpy_j']);w('step',steps=1)
    gas=w('mixed_vapor_snapshot');assert gas['parcels'][0]['id']==ident
    wc=bind('vloodx_world_create',u64,u32,u32,u32)
    cfg=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
    put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
    migrate=bind('vloodx_world_migrate_mixed',u32,u64,u32)
    wh=bind('vloodx_world_mixed_heat',u32,u64,u64,f64)
    ws=bind('vloodx_world_step',u32,u64,u32)
    wv=bind('vloodx_world_vapor_snapshot',u64,u64,buf,C.c_size_t)
    wd=bind('vloodx_world_destroy',u32,u64)
    render=bind('vloodx_world_render_pixels',u64,u64,u32,u32,u32,u32,u32,i32,i32,u32,C.POINTER(u64),C.c_size_t)
    world=wc(8,8,8);assert world
    try:
        assert cfg(world,2500,9810)==1 and put(world,3,3,2,3)==1 and migrate(world,1000)==1
        assert wh(world,ident,3050000*body['mass_kg']-body['enthalpy_j'])==1 and ws(world,1)==1
        assert packet(wv,world)==gas
        pixels=(u64*(320*240))()
        assert render(world,320,240,0,1,1000,0,0,1,pixels,len(pixels))==len(pixels)
        assert any(px>>24 for px in pixels), 'actual vapor marker has no native owned pixels'
        assert packet(wv,world)==gas, 'render must not mutate vapor'
    finally:assert wd(world)==1
    print('PASS active voxel world native C/MCP vapor query and visible immutable native marker',gas['mass_kg'])

    # One authoritative world: dry soil, steel, quartz, liquid, and later vapor.
    ms=bind('vloodx_world_mixed_snapshot',u64,u64,buf,C.c_size_t)
    save=bind('vloodx_world_save_checkpoint',u64,u64,buf,C.c_size_t)
    world=wc(12,12,12);assert world
    try:
        assert cfg(world,1000,9810)==1
        w('create',width=12,depth=12,height=12);w('configure_grid',edge_dmm=1000,gravity_mm=9810)
        for x,y,z,material in ((3,3,0,8),(4,3,0,20),(5,3,0,25),(4,3,2,3)):
            assert put(world,x,y,z,material)==1;w('put',x=x,y=y,z=z,material=material)
        assert migrate(world,1000)==1;w('migrate_mixed',edge_dmm=1000)
        mix=w('mixed_snapshot');assert mix==packet(ms,world)
        assert [b['material'] for b in mix['solids']]==[8,20,25]
        assert all(abs(b['mass_kg']-mass)<1e-9 for b,mass in zip(mix['solids'],[1.3,7.85,2.65]))
        ident=mix['solids'][1]['id'];assert wh(world,ident,1000)==1;w('mixed_heat',id=ident,delta_j=1000)
        for _ in range(24):
            assert ws(world,5)==1;w('step',steps=5,compact=True)
        mix=w('mixed_snapshot');assert mix==packet(ms,world)
        assert mix['fluid_contacts']>0 and mix['thermal_contacts']>0
        assert abs(mix['mass_residual_kg'])<1e-9 and abs(mix['energy_residual_j'])<1e-6
        cp=w('checkpoint')['text'];assert json.loads(cp)==packet(save,world)
        print('PASS combined native C/MCP soil/steel/quartz/liquid mass, contact, heat and checkpoint',mix['fluid_contacts'],mix['thermal_contacts'])
    finally:assert wd(world)==1



finally:
    if h:assert destroy(h)==1
    leave();p.stdin.close();p.terminate();p.wait(timeout=10)

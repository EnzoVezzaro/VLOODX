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
    print('PASS active voxel world native vapor query',gas['parcels'][0]['phase'],gas['mass_kg'])

finally:
    if h:assert destroy(h)==1
    leave();p.stdin.close();p.terminate();p.wait(timeout=10)

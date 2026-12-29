#!/usr/bin/env python3
"""One mixed owning World through material phases, managed restore and fresh native MCP."""
import ctypes as C
import hashlib
import json
import pathlib
import subprocess
import sys

root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
buf=C.POINTER(C.c_uint8)
def bind(name,ret,*args):
    f=getattr(lib,name);f.restype=ret;f.argtypes=args;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_world_create',u64,u32,u32,u32)
destroy=bind('vloodx_world_destroy',u32,u64)
configure=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
migrate=bind('vloodx_world_migrate_mixed',u32,u64,u32)
heat=bind('vloodx_world_mixed_heat',u32,u64,u64,f64)
step=bind('vloodx_world_step',u32,u64,u32)
snapshot=bind('vloodx_world_mixed_snapshot',u64,u64,buf,C.c_size_t)
gas_snapshot=bind('vloodx_world_vapor_snapshot',u64,u64,buf,C.c_size_t)
save=bind('vloodx_world_save_checkpoint',u64,u64,buf,C.c_size_t)
session=bind('vloodx_session_create',u64,u32,u64)
managed_load=bind('vloodx_session_world_load',u64,u64,buf,C.c_size_t)
stats=bind('vloodx_session_stats',u64,u64,C.POINTER(u64),C.c_size_t)
close=bind('vloodx_session_destroy',u32,u64)
tick=bind('vloodx_world_tick',u64,u64)

def get(fn,h):
    n=fn(h,None,0);assert 0<n<=16777216
    out=(C.c_uint8*n)();assert fn(h,out,n)==n
    return bytes(out)

def copy(data):return (C.c_uint8*len(data)).from_buffer_copy(data)
def ledger(h):
    result=json.loads(get(snapshot,h))
    assert abs(result['mass_residual_kg'])<1e-9 and abs(result['energy_residual_j'])<1e-6
    return result

def reservations(ctx):
    a=(u64*4)();assert stats(ctx,a,4)==4
    return tuple(a)

def world(i,op,**kw):
    return {'jsonrpc':'2.0','id':i,'method':'tools/call','params':{'name':'vloodx_world','arguments':{'op':op,**kw}}}
def fresh(req):
    init=[{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'material-restart','version':'1'}}},{'jsonrpc':'2.0','method':'notifications/initialized'}]
    out=subprocess.run([root/'build/vloodx-mcp'],input='\n'.join(map(json.dumps,init+req))+'\n',text=True,capture_output=True,check=True,timeout=60)
    replies={i['id']:i for i in map(json.loads,out.stdout.splitlines()) if 'id' in i}
    for r in req:
        reply=replies[r['id']]
        assert not reply.get('error') and not reply['result'].get('isError'),reply
    return {i:r['result'].get('structuredContent') for i,r in replies.items() if i>1}

assert enter()==0
h=ctx=restored=0
try:
    h=create(12,12,12);assert h and configure(h,1000,9810)==1
    for x,y,z,m in ((3,3,0,8),(4,3,0,20),(5,3,0,25),(4,3,2,3)):
        assert put(h,x,y,z,m)==1
    assert migrate(h,1000)==1
    initial=ledger(h)
    solid_inventory={b['id']:(b['material'],b['mass_kg']) for b in initial['solids']}
    water=initial['water'][0];wid=water['id'];mass=water['mass_kg']
    assert set(m for m,_ in solid_inventory.values())=={8,20,25}
    assert heat(h,wid,3050000*mass-water['enthalpy_j'])==1 and step(h,1)==1
    for _ in range(4):assert step(h,5)==1
    before=ledger(h);gas=json.loads(get(gas_snapshot,h))
    assert gas['parcels'][0]['id']==wid and not before['water']
    assert abs(before['total_water_mass_kg']-mass)<1e-9
    checkpoint=get(save,h); good=copy(checkpoint)
    # A malformed source must consume neither a managed allocation nor its reservation.
    ctx=session(1,1048576);assert ctx
    assert reservations(ctx)==(0,1,0,1048576)
    bad=b'invalid checkpoint';assert managed_load(ctx,copy(bad),len(bad))==0
    assert reservations(ctx)==(0,1,0,1048576)
    restored=managed_load(ctx,good,len(good));assert restored
    assert reservations(ctx)==(1,1,1048576,1048576)
    assert managed_load(ctx,good,len(good))==0
    assert get(save,restored)==checkpoint
    delta=752400*mass-gas['energy_j']
    for w in (h,restored):
        assert heat(w,wid,delta)==1
        for _ in range(6):assert step(w,5)==1
    continued=get(save,h); assert get(save,restored)==continued
    final=ledger(h)
    assert final['water'][0]['id']==wid and not json.loads(get(gas_snapshot,h))['parcels']
    assert {b['id']:(b['material'],b['mass_kg']) for b in final['solids']}==solid_inventory
    assert abs(final['total_water_mass_kg']-mass)<1e-9
    req=[world(2,'restore_checkpoint',text=checkpoint.decode(),compact=True),
         world(3,'checkpoint'),world(4,'mixed_vapor_snapshot'),
         world(5,'mixed_heat',id=wid,delta_j=delta)]
    req += [world(6+i,'step',steps=5,compact=True) for i in range(6)]
    req += [world(12,'checkpoint'),world(13,'mixed_snapshot')]
    remote=fresh(req)
    assert remote[3]['text'].encode()==checkpoint and remote[4]==gas
    assert remote[12]['text'].encode()==continued and remote[13]==final
    assert close(ctx)==1;ctx=0
    assert tick(restored)==2**64-1 and get(save,h)==continued
    print(json.dumps({'pass':True,'stable_solid_ids':sorted(solid_inventory),'water_id':wid,
      'water_mass_kg':mass,'vapor_checkpoint_bytes':len(checkpoint),'restored_tick':tick(h),
      'mass_residual_kg':final['mass_residual_kg'],'energy_residual_j':final['energy_residual_j'],
      'continued_sha256':hashlib.sha256(continued).hexdigest()}))
finally:
    if ctx:assert close(ctx)==1
    if h:assert destroy(h)==1
    leave()

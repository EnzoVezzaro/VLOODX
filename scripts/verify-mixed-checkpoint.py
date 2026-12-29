#!/usr/bin/env python3
"""Native mixed checkpoint cross-host restore with liquid/ice conservation."""
import ctypes as C
import pathlib,json,subprocess,sys,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
buf=C.POINTER(C.c_uint8)
def bind(name,ret,*args):
    f=getattr(lib,name);f.restype=ret;f.argtypes=args;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_mixed_create',u64,f64,f64,f64,f64)
destroy=bind('vloodx_mixed_destroy',u32,u64)
solid=bind('vloodx_mixed_add_solid',u32,u64,u64,u32,*([f64]*8))
water=bind('vloodx_mixed_add_water',u32,u64,u64,*([f64]*6))
heat=bind('vloodx_mixed_heat',u32,u64,u64,f64)
step=bind('vloodx_mixed_step',u32,u64,u32)
save=bind('vloodx_mixed_save_checkpoint',u64,u64,buf,C.c_size_t)
load=bind('vloodx_mixed_load_checkpoint',u64,buf,C.c_size_t)
snapshot=bind('vloodx_mixed_snapshot',u64,u64,buf,C.c_size_t)
create_context=bind('vloodx_session_create',u64,u32,u64)
load_managed=bind('vloodx_session_mixed_load',u64,u64,buf,C.c_size_t)
close_context=bind('vloodx_session_destroy',u32,u64)

def get(fn,h):
    n=fn(h,None,0); assert n>0
    out=(C.c_uint8*n)(); assert fn(h,out,n)==n
    return bytes(out)

def op(i,name,**args):
    return {'jsonrpc':'2.0','id':i,'method':'tools/call','params':{'name':'vloodx_mixed','arguments':{'op':name,**args}}}

def mcp(req):
    init=[{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'mixed-checkpoint','version':'1'}}},{'jsonrpc':'2.0','method':'notifications/initialized'}]
    out=subprocess.run([root/'build/vloodx-mcp'],input='\n'.join(map(json.dumps,init+req))+'\n',text=True,capture_output=True,check=True,timeout=60)
    rows={r.get('id'):r for r in map(json.loads,out.stdout.splitlines())}
    for x in req: assert not rows[x['id']].get('error') and not rows[x['id']]['result'].get('isError'),(x['id'],str(rows[x['id']])[:300])
    return {i:r['result'].get('structuredContent') for i,r in rows.items() if i and i>1}

assert enter()==0
h=restored=session=0
try:
    h=create(32,32,4,0.1); assert h
    assert solid(h,1,4,20.0,20.0,0.2,0,0,0,0.1,1900)==1
    assert water(h,2,20.0,20.0,0.5,0,0,0)==1
    assert heat(h,2,-500000)==1 and step(h,3)==1
    initial=get(save,h); state=json.loads(get(snapshot,h)); assert state['ticks']==3 and state['freeze_count']==1
    arr=(C.c_uint8*len(initial)).from_buffer_copy(initial)
    restored=load(arr,len(arr)); assert restored and get(save,restored)==initial
    session=create_context(1,65536); assert session
    managed=load_managed(session,arr,len(arr)); assert managed and get(save,managed)==initial
    assert load_managed(session,arr,len(arr))==0
    assert close_context(session)==1;session=0
    assert get(save,h)==initial
    for x in (h,restored): assert heat(x,2,600000)==1 and step(x,5)==1
    continued=get(save,h); assert get(save,restored)==continued
    state=json.loads(get(snapshot,h)); assert state['ticks']==8 and state['thaw_count']==1 and abs(state['mass_residual_kg'])<1e-8 and abs(state['energy_residual_j'])<1e-5
    actual=mcp([op(2,'create',bx=32,by=32,bz=4,spacing=0.1),op(3,'add_solid',id=1,material=4,x=20,y=20,z=0.2,edge=0.1,density=1900),op(4,'add_water',id=2,x=20,y=20,z=0.5),op(5,'heat',id=2,delta_j=-500000),op(6,'step',steps=3),op(7,'checkpoint')])
    assert actual[7]['text'].encode()==initial
    resumed=mcp([op(10,'restore_checkpoint',text=initial.decode()),op(11,'heat',id=2,delta_j=600000),op(12,'step',steps=5),op(13,'checkpoint')])
    assert resumed[13]['text'].encode()==continued
    print(f'PASS native mixed broad domain C/MCP checkpoint, freeze/thaw identity and exact continuation SHA256={hashlib.sha256(continued).hexdigest()}')
finally:
    if session: close_context(session)
    if restored: destroy(restored)
    if h: destroy(h)
    leave()

# A migrated grid handle has the same unified public checkpoint contract.
world_create=bind('vloodx_world_create',u64,u32,u32,u32)
world_destroy=bind('vloodx_world_destroy',u32,u64)
world_configure=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
world_put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
world_migrate=bind('vloodx_world_migrate_mixed',u32,u64,u32)
world_step=bind('vloodx_world_step',u32,u64,u32)
world_heat=bind('vloodx_world_mixed_heat',u32,u64,u64,f64)
world_save=bind('vloodx_world_save_checkpoint',u64,u64,buf,C.c_size_t)
world_load=bind('vloodx_world_load_checkpoint',u64,buf,C.c_size_t)
world_hz=bind('vloodx_world_model_hz',u64,u64)
world_tick=bind('vloodx_world_tick',u64,u64)
def wop(i,name,**args):
    msg=op(i,name,**args);msg['params']['name']='vloodx_world';return msg
assert enter()==0
h=restored=0
try:
    h=world_create(8,8,8); assert h and world_configure(h,2000,9810)==1
    assert world_put(h,2,2,0,4)==1 and world_put(h,5,5,2,3)==1
    assert world_migrate(h,1000)==1 and world_step(h,3)==1
    initial=get(world_save,h); arr=(C.c_uint8*len(initial)).from_buffer_copy(initial)
    restored=world_load(arr,len(arr)); assert restored and world_hz(restored)==120 and world_tick(restored)==3
    assert get(world_save,restored)==initial
    for x in (h,restored): assert world_heat(x,2,-400000)==1 and world_step(x,5)==1
    continued=get(world_save,h); assert get(world_save,restored)==continued
    actual=mcp([wop(2,'create',width=8,depth=8,height=8),wop(3,'configure_grid',edge_dmm=2000,gravity_mm=9810),wop(4,'put',x=2,y=2,z=0,material=4),wop(5,'put',x=5,y=5,z=2,material=3),wop(6,'migrate_mixed',edge_dmm=1000),wop(7,'step',steps=3),wop(8,'checkpoint')])
    assert actual[8]['text'].encode()==initial
    actual=mcp([wop(10,'restore_checkpoint',text=initial.decode()),wop(11,'mixed_heat',id=2,delta_j=-400000),wop(12,'step',steps=5),wop(13,'checkpoint')])
    assert actual[13]['text'].encode()==continued
    print(f'PASS same native migrated World C/MCP checkpoint, exact continuation SHA256={hashlib.sha256(continued).hexdigest()}')
finally:
    if restored: world_destroy(restored)
    if h: world_destroy(h)
    leave()

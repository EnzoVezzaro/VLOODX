#!/usr/bin/env python3
"""One wet owning world, heterogeneous matter, atomic domain edit, C/MCP parity."""
import ctypes as C,json,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
buf=C.POINTER(C.c_uint8)
def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
ctx_create=bind('vloodx_session_create',u64,u32,u64)
ctx_world=bind('vloodx_session_world_create',u64,u64,u32,u32,u32)
ctx_close=bind('vloodx_session_destroy',u32,u64)
ctx_stats=bind('vloodx_session_stats',u64,u64,C.POINTER(u64),C.c_size_t)
configure=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
migrate=bind('vloodx_world_migrate_mixed',u32,u64,u32)
solid=bind('vloodx_world_mixed_add_solid',u64,u64,u32,f64,f64,f64,f64)
water=bind('vloodx_world_mixed_add_water',u64,u64,f64,f64,f64)
step=bind('vloodx_world_step',u32,u64,u32)
heat=bind('vloodx_world_mixed_heat',u32,u64,u64,f64)
moist=bind('vloodx_world_mixed_moisture_snapshot',u64,u64,buf,C.c_size_t)
snap=bind('vloodx_world_mixed_snapshot',u64,u64,buf,C.c_size_t)
save=bind('vloodx_world_save_checkpoint',u64,u64,buf,C.c_size_t)
plan=bind('vloodx_world_mixed_region_plan',u64,u64,u32,u32,u32,buf,C.c_size_t)
switch=bind('vloodx_world_mixed_region_switch',u32,u64,u32,u32,u32,u32,buf,C.c_size_t)
managed=bind('vloodx_session_world_mixed_region_switch',u32,u64,u64,u32,u32,u32,u32,buf,C.c_size_t)
def packet(fn,*a):
    n=fn(*a,None,0);assert 0<n<=16777216
    out=(C.c_uint8*n)();assert fn(*a,out,n)==n
    return bytes(out)
def stats(c):
    a=(u64*4)();assert ctx_stats(c,a,4)==4
    return tuple(a)
def tok(s):
    b=s.encode('ascii');return (C.c_uint8*len(b)).from_buffer_copy(b)
p=subprocess.Popen([str(root/'build/vloodx-mcp')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
seq=0
def req(method,params):
    global seq;seq+=1
    p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=seq,method=method,params=params))+'\n');p.stdin.flush()
    while True:
        line=p.stdout.readline();assert line
        r=json.loads(line)
        if r.get('id')==seq:return r['result']
def w(op,**kw):
    r=req('tools/call',dict(name='vloodx_world',arguments=dict(op=op,**kw)))
    assert not r.get('isError'),r
    return r['structuredContent']
def seed(c):
    h=ctx_world(c,20,20,20);assert h and configure(h,500,9810)==1
    assert put(h,6,6,10,3)==1 and migrate(h,500)==1
    assert solid(h,8,.325,.325,.1,.2)==2 and solid(h,20,.525,.325,.1,.2)==3 and water(h,.35,.325,.65)==4
    return h
assert enter()==0;c=small=0
try:
    req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='wet-region',version='1')))
    c=ctx_create(1,16000);assert c
    h=seed(c);assert stats(c)[2]==8000
    w('create',width=20,depth=20,height=20);w('configure_grid',edge_dmm=500,gravity_mm=9810);w('put',x=6,y=6,z=10,material=3);w('migrate_mixed',edge_dmm=500)
    assert w('mixed_add_solid',material=8,x_mm=325,y_mm=325,z_mm=100,edge_dmm=2000)['id']==2
    assert w('mixed_add_solid',material=20,x_mm=525,y_mm=325,z_mm=100,edge_dmm=2000)['id']==3
    assert w('mixed_add_water',x_mm=350,y_mm=325,z_mm=650)['id']==4
    for _ in range(24):assert step(h,5)==1;w('step',steps=5,compact=True)
    wet=json.loads(packet(moist,h));assert wet==w('mixed_moisture_snapshot') and wet['parcels']
    assert all(q['host_id']==2 for q in wet['parcels'])
    before=packet(save,h)
    assert json.loads(before)==json.loads(w('checkpoint')['text'])
    assert w('world_contract')['matter_count']==4
    q=json.loads(packet(plan,h,24,24,24));assert q==w('mixed_region_plan',width=24,depth=24,height=24)
    t=tok(q['token'])
    assert switch(h,24,24,24,1,t,64)==0 and packet(save,h)==before and stats(c)[2]==8000
    assert managed(c,h,24,24,24,1,t,64)==1 and stats(c)[2]==13824
    w('mixed_region_switch',width=24,depth=24,height=24,schema_version=1,token=q['token'])
    assert json.loads(packet(moist,h))==wet
    assert json.loads(packet(save,h))==json.loads(w('checkpoint')['text'])
    # Reject stale transition after same-tick heat on retained water.
    q=json.loads(packet(plan,h,20,20,20));t=tok(q['token']);ident=wet['parcels'][0]['id']
    assert heat(h,ident,0.1)==1;w('mixed_heat',id=ident,delta_j=.1)
    after_heat=packet(save,h)
    assert managed(c,h,20,20,20,1,t,64)==0 and packet(save,h)==after_heat
    assert stats(c)[2]==13824
    q=json.loads(packet(plan,h,20,20,20));t=tok(q['token'])
    assert managed(c,h,20,20,20,1,t,64)==1 and stats(c)[2]==13824
    w('mixed_region_switch',width=20,depth=20,height=20,schema_version=1,token=q['token'])
    assert json.loads(packet(save,h))==json.loads(w('checkpoint')['text'])
    small=ctx_create(1,8000);assert small
    h2=seed(small);q=json.loads(packet(plan,h2,24,24,24));before=packet(save,h2)
    assert managed(small,h2,24,24,24,1,tok(q['token']),64)==0 and packet(save,h2)==before and stats(small)[2]==8000
    print('PASS native owning wet soil C/MCP: retained IDs and mass, checkpoint, region edit/stale token, managed reservation growth and quota rejection',wet['mass_kg'])
finally:
    if small:assert ctx_close(small)==1
    if c:assert ctx_close(c)==1
    leave();p.stdin.close();p.terminate();p.wait(timeout=10)

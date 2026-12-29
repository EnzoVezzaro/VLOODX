#!/usr/bin/env python3
"""Owning dry world converts atomically into actual native OBB state and frames."""
import ctypes as C,json,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
buf=C.POINTER(C.c_uint8)
def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_world_create',u64,u32,u32,u32)
destroy=bind('vloodx_world_destroy',u32,u64)
cfg=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
resize=bind('vloodx_world_resize_blocks',u32,u64,u32)
step=bind('vloodx_world_step',u32,u64,u32)
migrate=bind('vloodx_world_migrate_oriented',u32,u64,u32)
snap=bind('vloodx_world_owned_oriented_snapshot',u64,u64,buf,C.c_size_t)
frame=bind('vloodx_world_owned_oriented_frame',u64,u64,u32,u32,u32,f64,f64,f64,f64,buf,C.c_size_t)
save=bind('vloodx_world_save_checkpoint',u64,u64,buf,C.c_size_t)
load=bind('vloodx_world_load_checkpoint',u64,buf,C.c_size_t)
pin=bind('vloodx_world_owned_oriented_pin',u32,u64,u64,u32)
link=bind('vloodx_world_owned_oriented_distance_add',u32,u64,u64,u64,u64,f64,f64)
unlink=bind('vloodx_world_owned_oriented_distance_remove',u32,u64,u64)
inspect=bind('vloodx_world_owned_oriented_distance_inspect',u64,u64,u64,buf,C.c_size_t)
report=bind('vloodx_world_owned_oriented_constraints',u64,u64,buf,C.c_size_t)
def packet(fn,*a):
    n=fn(*a,None,0);assert 0<n<16777216
    out=(C.c_uint8*n)();assert fn(*a,out,n)==n
    return bytes(out)
p=subprocess.Popen([str(root/'build/vloodx-mcp')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
seq=0
def req(method,params):
    global seq;seq+=1
    p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=seq,method=method,params=params))+'\n');p.stdin.flush()
    while True:
        line=p.stdout.readline();assert line
        r=json.loads(line)
        if r.get('id')==seq:return r['result']
def w(op,expect=True,**kw):
    r=req('tools/call',dict(name='vloodx_world',arguments=dict(op=op,**kw)))
    assert bool(r.get('isError'))!=expect,r
    return r.get('structuredContent')
assert enter()==0;h=other=0
try:
    req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='owning-oriented',version='1')))
    h=create(12,12,12);assert h and cfg(h,1000,9810)==1
    w('create',width=12,depth=12,height=12);w('configure_grid',edge_dmm=1000,gravity_mm=9810)
    for x,y,z,m in ((2,2,4,20),(5,5,6,25)):
        assert put(h,x,y,z,m)==1;w('put',x=x,y=y,z=z,material=m)
    assert resize(h,1000)==1;w('resize_blocks',edge_dmm=1000)
    assert step(h,2)==1;w('step',steps=2)
    before=packet(save,h)
    assert migrate(h,2)==0 and packet(save,h)==before
    w('migrate_oriented',expect=False,allow_open_sides=2)
    assert json.loads(w('checkpoint')['text'])==json.loads(before)
    assert migrate(h,0)==1;w('migrate_oriented',allow_open_sides=False)
    q=w('owned_oriented_snapshot');assert q==json.loads(packet(snap,h)) and q['origin_tick']==2 and q['state']['tick']==0 and q['open_sides']==False and q['closed_bounds'] is not None
    assert set(x['material'] for x in q['materials'])=={20,25}
    assert w('world_contract')['kind']==5 and w('clock_inspect')['native_rate_hz']==120
    assert put(h,0,0,0,1)==0;w('put',expect=False,x=0,y=0,z=0,material=1)
    for _ in range(12):assert step(h,5)==1;w('step',steps=5,compact=True)
    q=w('owned_oriented_snapshot');assert q==json.loads(packet(snap,h)) and q['world_tick']==62
    for turn in range(4):
        f=json.loads(packet(frame,h,320,240,turn,160,.35,.35,.5))
        assert f==w('owned_oriented_frame',fw=320,fh=240,turn=turn,pixels_per_m=160,camera_x_m=.35,camera_y_m=.35,camera_z_m=.5)
        assert f['frame']['visible_pixels']>0 and f['frame']['owner_ids']==['1','2']
    cp=packet(save,h);b=(C.c_uint8*len(cp)).from_buffer_copy(cp);other=load(b,len(cp));assert other and packet(save,other)==cp
    assert step(h,5)==1 and step(other,5)==1 and packet(save,h)==packet(save,other)
    # A new authority rate cannot silently discard fractional physical time.
    w('create',width=12,depth=12,height=12);w('configure_grid',edge_dmm=1000,gravity_mm=9810);w('put',x=2,y=2,z=4,material=20)
    w('clock_configure',max_steps=8);w('advance_time',elapsed_ns=1)
    cp=w('checkpoint')['text'];w('migrate_oriented',expect=False,allow_open_sides=True);assert w('checkpoint')['text']==cp
    # Same actual owning oriented contact world, now with persistent elastic links.
    assert destroy(other)==1;other=0
    assert destroy(h)==1;h=0
    h=create(16,16,16);assert h and cfg(h,1000,9810)==1
    w('create',width=16,depth=16,height=16);w('configure_grid',edge_dmm=1000,gravity_mm=9810)
    for z in (10,6):
        assert put(h,5,5,z,4)==1;w('put',x=5,y=5,z=z,material=4)
    assert migrate(h,0)==1;w('migrate_oriented',allow_open_sides=False)
    assert pin(h,1,1)==1;w('owned_oriented_pin',id=1,pinned=True)
    assert link(h,9,1,2,.4,0)==1
    w('owned_oriented_distance_add',id=9,first_id=1,second_id=2,rest_m=.4,compliance_m_per_n=0)
    cp=packet(save,h)
    assert link(h,9,1,2,.4,0)==0 and pin(h,2,1)==0 and unlink(h,99)==0
    w('owned_oriented_distance_add',expect=False,id=9,first_id=1,second_id=2,rest_m=.4,compliance_m_per_n=0)
    w('owned_oriented_pin',expect=False,id=2,pinned=True)
    w('owned_oriented_distance_remove',expect=False,id=99)
    assert packet(save,h)==cp==w('checkpoint')['text'].encode()
    for _ in range(12):assert step(h,5)==1;w('step',steps=5,compact=True)
    q=json.loads(packet(report,h));assert q==w('owned_oriented_constraints')
    assert q['pins']==1 and len(q['links'])==1 and q['maximum_xpbd_residual_m']<1e-5
    assert json.loads(packet(inspect,h,9))==w('owned_oriented_distance_inspect',id=9)
    cp=packet(save,h);b=(C.c_uint8*len(cp)).from_buffer_copy(cp);other=load(b,len(cp));assert other
    for _ in range(12):assert step(h,5)==1 and step(other,5)==1;w('step',steps=5,compact=True)
    assert packet(save,h)==packet(save,other)==w('checkpoint')['text'].encode()
    assert unlink(h,9)==1;w('owned_oriented_distance_remove',id=9)
    assert pin(h,1,0)==1;w('owned_oriented_pin',id=1,pinned=False)
    assert packet(save,h)==w('checkpoint')['text'].encode()
    print('PASS native owning oriented XPBD C/MCP link, pin, residual, rollback and exact continuation')
    print('PASS owning native oriented authority: C/MCP state/material/frame parity, six-plane walls, exact checkpoint and clock credit guard')
finally:
    if other:assert destroy(other)==1
    if h:assert destroy(h)==1
    leave();p.stdin.close();p.terminate();p.wait(timeout=10)

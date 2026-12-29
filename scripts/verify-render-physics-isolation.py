#!/usr/bin/env python3
"""Native cross-feature regression: rendering must never change physical state.

Two independently created native worlds receive identical physical edits and
fixed ticks. Only one receives varying scalar/pooled render calls. Compare
actual native checkpoints, identity/material/pose and contact/thermal ledgers.
"""
import ctypes as C
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
lib=C.CDLL(str(ROOT/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
buf=C.POINTER(C.c_uint8)
def bind(name,ret,*args):
    f=getattr(lib,name);f.restype=ret;f.argtypes=args;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_world_create',u64,u32,u32,u32)
scenario=bind('vloodx_world_create_scenario',u64,u32)
configure=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
resize=bind('vloodx_world_resize_blocks',u32,u64,u32)
move=bind('vloodx_world_cube_move',u32,u64,u64,u64,f64,f64,f64)
inspect=bind('vloodx_world_cube_inspect',u32,u64,u64,C.POINTER(u64),C.c_size_t,C.POINTER(f64),C.c_size_t)
physics=bind('vloodx_world_cube_physics',u32,u64,u64,C.POINTER(u64),C.c_size_t,C.POINTER(f64),C.c_size_t)
step=bind('vloodx_world_step',u32,u64,u32)
tick=bind('vloodx_world_tick',u64,u64)
count=bind('vloodx_world_cube_count',u64,u64)
destroy=bind('vloodx_world_destroy',u32,u64)
save=bind('vloodx_world_save_checkpoint',u64,u64,buf,C.c_size_t)
msnap=bind('vloodx_world_mixed_snapshot',u64,u64,buf,C.c_size_t)
heat=bind('vloodx_world_mixed_heat',u32,u64,u64,f64)
args=(u64,u32,u32,u32,u32,u32,i32,i32,u32,C.POINTER(u64),C.c_size_t)
scalar=bind('vloodx_world_render_pixels',u64,*args)
parallel=bind('vloodx_world_render_pixels_parallel',u64,*args,C.POINTER(u64),C.c_size_t)

def packet(fn,h):
    n=fn(h,None,0);assert 0<n<=16777216
    out=(C.c_uint8*n)();assert fn(h,out,n)==n
    return bytes(out)

def cube(h,i):
    m=(u64*2)();p=(f64*4)();assert inspect(h,i,m,2,p,4)==1
    return tuple(m),tuple(p)

def properties(h,i):
    m=(u64*2)();p=(f64*10)();assert physics(h,i,m,2,p,10)==1
    return tuple(m),tuple(p)

def render(h,idx,large=False):
    w,hgt=(1920,1080) if large else ((320,240),(512,320),(640,360))[idx%3]
    n=w*hgt; a=(u64*n)();b=(u64*n)();stats=(u64*4)()
    native_tick=tick(h);turn=idx%4;zoom=(1000,1250,800)[idx%3];detail=(1,2,4,8)[idx%4]
    # No camera setting, native raster or SDK transport can mutate rows of matter.
    assert scalar(h,w,hgt,turn,detail,zoom,0,0,1,a,n)==n
    assert parallel(h,w,hgt,turn,detail,zoom,0,0,1,b,n,stats,4)==n
    assert bytes(a)==bytes(b) and tick(h)==native_tick==stats[2]
    assert any(pixel>>24 for pixel in b), 'expected actual owned visible pixels'
    return stats[0]

assert enter()==0
worlds=[]
try:
    # Falling stacked ordinary materials; inspect contact position independent
    # of rendering, then physical resize the same bodies and settle again.
    for _ in range(2):
        h=create(8,8,10);assert h;worlds.append(h)
        assert configure(h,2500,9810)==1
        for i,m in enumerate((1,4,2)):assert put(h,3,3,i+1,m)==1
        assert resize(h,1250)==1
        meta,p=cube(h,2);assert move(h,2,meta[0],p[0],p[1],1500)==1
    a,b=worlds
    original=[cube(a,i)[0] for i in range(3)]
    assert original==[(1,1),(2,4),(3,2)]
    original_properties=[properties(a,i) for i in range(3)]
    for i,expected_density in enumerate((2200,1900,1600)):
        meta,p=original_properties[i]
        assert meta==original[i] and p[0]==expected_density
        assert abs(p[1]-expected_density*0.125**3)<1e-9 and abs(p[2]-p[1]*0.125**2/6)<1e-9
    sentinel=(f64*2)(12,34);meta=(u64*2)(11,22)
    assert physics(a,0,meta,2,sentinel,2)==0 and list(sentinel)==[12,34] and list(meta)==[11,22]
    frames=0
    for i in range(24):
        render(a,i,large=(i==0 or i==12));frames+=1
        assert step(a,5)==step(b,5)==1
        if i==11: assert resize(a,1000)==resize(b,1000)==1
        assert packet(save,a)==packet(save,b)
        assert [cube(a,j)[0] for j in range(3)]==original
    physical=[cube(a,i)[1] for i in range(3)]
    floor=sorted(x[2] for x in physical)
    edge=physical[0][3]
    assert abs(floor[0]-edge/2)<0.0001 and all(abs((y-x)-edge)<0.0001 for x,y in zip(floor,floor[1:])),physical
    assert all(abs(p[3]-100)<1e-8 for p in physical)
    for i,(meta0,p0) in enumerate(original_properties):
        meta,p=properties(a,i)
        assert meta==meta0 and abs(p[0]-p0[0])<1e-9 and abs(p[1]-p[0]*0.1**3)<1e-9 and abs(p[2]-p[1]*0.1**2/6)<1e-9
        assert properties(a,i)==properties(b,i)

    print(f'PASS dry collision/material state: ticks={tick(a)}, render_calls={frames*2}, exact floor/contact positions_mm={floor}, identities/materials={original}, checkpoint_sha256={hashlib.sha256(packet(save,a)).hexdigest()}')
finally:
    for h in worlds:assert destroy(h)==1
    leave()

assert enter()==0
worlds=[]
try:
    for _ in range(2):
        h=scenario(19);assert h;worlds.append(h)
    a,b=worlds
    initial=json.loads(packet(msnap,a));water=initial['water'][0];identity=water['id']
    for h in worlds:assert heat(h,identity,-water['enthalpy_j']-10000*water['mass_kg'])==1
    for i in range(24):
        render(a,i,large=(i==0 or i==12))
        assert step(a,5)==step(b,5)==1
        if i==0:
            frozen=json.loads(packet(msnap,a));assert any(x['id']==identity and x['phase']=='ice' for x in frozen['solids'])
        if i==11:
            now=json.loads(packet(msnap,a));ice=next(x for x in now['solids'] if x['id']==identity)
            for h in worlds: assert heat(h,identity,ice['mass_kg']*420000-ice['enthalpy_j'])==1
        assert packet(save,a)==packet(save,b)
    final=json.loads(packet(msnap,a))
    assert final['ticks']==120 and final['freeze_count']>=1 and final['thaw_count']>=1
    assert final['fluid_contacts']>0 and final['thermal_contacts']>0
    assert abs(final['mass_residual_kg'])<1e-8 and abs(final['energy_residual_j'])<1e-4
    assert any(x['id']==identity for x in final['water'])
    assert {x['id'] for x in final['solids']+final['water']}=={x['id'] for x in initial['solids']+initial['water']}
    print(f'PASS mixed native collision/thermal state: ticks={final["ticks"]}, fluid_contacts={final["fluid_contacts"]}, thermal_contacts={final["thermal_contacts"]}, mass_residual_kg={final["mass_residual_kg"]}, energy_residual_j={final["energy_residual_j"]}, checkpoint_sha256={hashlib.sha256(packet(save,a)).hexdigest()}')
finally:
    for h in worlds:assert destroy(h)==1
    leave()

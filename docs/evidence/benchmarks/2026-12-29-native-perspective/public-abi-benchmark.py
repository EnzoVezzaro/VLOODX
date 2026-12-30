#!/usr/bin/env python3
"""Matched public C ABI corrected native ordinary wet/coastal moving-camera benchmark."""
import argparse, array, ctypes as C, hashlib, json, math, resource, time
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('library',type=Path);p.add_argument('mode',choices=('direct','oversized'));p.add_argument('--frames',type=int,default=60)
p.add_argument('--scene',type=int,choices=(12,17),default=17)
p.add_argument('--width',type=int,default=1920);p.add_argument('--height',type=int,default=1080)
a=p.parse_args()
assert 2<=a.frames<=120 and 1<=a.width<=1920 and 1<=a.height<=1080
lib=C.CDLL(str(a.library.resolve()))
u64,u32,i32,f64=C.c_uint64,C.c_uint32,C.c_int32,C.c_double
size=C.c_size_t;P=C.POINTER
def bind(name,r,*args):
    f=getattr(lib,name);f.restype=r;f.argtypes=args;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_world_create_scenario',u64,u32)
destroy=bind('vloodx_world_destroy',u32,u64)
step=bind('vloodx_world_step',u32,u64,u32)
tick=bind('vloodx_world_tick',u64,u64)
support=bind('vloodx_world_perspective_supported',u32,u64)
contract=bind('vloodx_world_contract',u64,u64,P(u64),size)
render=bind('vloodx_world_perspective_render',u64,u64,u32,u32,P(f64),size,u32,P(u64),size,P(u64),size)
checkpoint=bind('vloodx_world_save_checkpoint',u64,u64,P(C.c_uint8),size)
copy_materials=bind('vloodx_world_copy_materials',u64,u64,P(C.c_uint8),size)
identity=bind('vloodx_world_id',u64,u64,i32,i32,i32)
trap=bind('blood_last_trap_code',i32)
width,height=a.width,a.height
n=width*height*5;tail=0 if a.mode=='direct' else 3
sentinel=0xfedcba9876543210
def camera(ratio):
    if a.scene==17:
        origin=(8.5-0.7*ratio,3.0+1.8*ratio,3.4)
        forward=tuple(t-o for t,o in zip((6.05,4.0,2.5),origin))
    else:
        origin=(16.625+1.1*ratio,14.875-0.7*ratio,2.6)
        forward=(0.25+0.7*ratio,-1.0+1.15*ratio,-0.06)
    return (f64*12)(*origin,*forward,0.,0.,1.,62.,.03,70.)
def save(h):
    length=checkpoint(h,None,0);assert length
    out=(C.c_uint8*length)()
    assert checkpoint(h,out,length)==length and trap()==0
    raw=bytes(out);packet=json.loads(raw);payload=packet['payload']
    assert hashlib.sha256(payload.encode()).hexdigest()==packet['sha256']
    return raw,json.loads(payload)
def coast_state(h):
    # Actual scene12 is a bounded native 192x128x40 grid but exceeds the
    # ordinary owning-checkpoint admission. Do not claim a full checkpoint.
    # Read every material and every occupied stable owner via public ABI.
    assert checkpoint(h,None,0)==0 and trap()==0
    n=copy_materials(h,None,0);assert n==192*128*40
    m=(C.c_uint8*n)();assert copy_materials(h,m,n)==n and trap()==0
    raw=bytes(m);ids=array.array('Q')
    for i,kind in enumerate(raw):
        if kind:ids.append(identity(h,i%192,(i//192)%128,i//(192*128)))
    assert ids.itemsize==8 and len(ids)>0 and all(ids)
    c=(u64*8)();assert contract(h,c,8)==8 and c[3]==0
    return dict(material_sha256=hashlib.sha256(raw).hexdigest(),owner_sha256=hashlib.sha256(ids.tobytes()).hexdigest(),contract=tuple(c),occupied=len(ids))
assert enter()==0
h=0
try:
    h=create(a.scene);assert h and support(h)==1 and trap()==0
    c=(u64*8)();assert contract(h,c,8)==8 and c[1]&(1<<25)
    assert render(h,width,height,camera(.5),12,3,None,0,None,0)==n and trap()==0
    if a.scene==17:
        for _ in range(6):assert step(h,5)==1 and trap()==0
    initial=tick(h);assert initial==(30 if a.scene==17 else 0)
    if a.scene==17:initial_raw,initial_state=save(h)
    else:initial_coast=coast_state(h)
    init=time.perf_counter_ns()
    data=(u64*(n+tail))();meta=(u64*7)()
    init_ns=time.perf_counter_ns()-init;address=C.addressof(data)
    for j in range(n,n+tail):data[j]=sentinel
    meta[5]=meta[6]=sentinel
    def frame(cam):
        start=time.perf_counter_ns()
        returned=render(h,width,height,cam,12,3,data,n+tail,meta,7)
        elapsed=time.perf_counter_ns()-start
        assert returned==n and trap()==0 and C.addressof(data)==address
        assert list(meta)[:3]==[width,height,tick(h)] and meta[3]>0 and meta[4]>=1
        assert meta[5]==meta[6]==sentinel and all(data[j]==sentinel for j in range(n,n+tail))
        return elapsed
    def snapshot_words():
        words=array.array('Q')
        words.frombytes(memoryview(data).cast('B')[:n*8])
        assert words.itemsize==8 and len(words)==n
        return words
    # One actual fixed-camera frame, outside acceptance timer, and a
    # visible-water comparison against final same-camera native frame.
    frame(camera(.5));before=snapshot_words()
    print(f"WORKSPACE scene={a.scene} mode={a.mode} words={n+tail} init_ns={init_ns} peak_rss_kib={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}",flush=True)
    distinct=set()
    for i in range(a.frames):
        old=tick(h);t=time.perf_counter_ns()
        if a.scene==17:assert step(h,2)==1 and trap()==0
        physics_ns=time.perf_counter_ns()-t
        assert tick(h)==old+(2 if a.scene==17 else 0)
        elapsed=frame(camera(i/(a.frames-1)))
        digest=hashlib.sha256(memoryview(data).cast('B')[:n*8]).hexdigest()
        distinct.add(digest)
        print(f"FRAME i={i} tick={tick(h)} workers={meta[4]} visible={meta[3]} sha256={digest} physics_ns={physics_ns} render_ns={elapsed}",flush=True)
    frame(camera(.5));after=snapshot_words()
    changed=sum((before[i+2]==3 or after[i+2]==3) and (before[i+1]!=after[i+1] or before[i+2]!=after[i+2] or before[i+3]!=after[i+3]) for i in range(0,n,5))
    assert len(distinct)==a.frames
    if a.scene==17:
        final_raw,state=save(h)
        transfers=state['water']['transfers']-initial_state['water']['transfers']
        ledger=sum(state['water']['height_q'])
        assert ledger==0 and changed>0 and transfers>0 and tick(h)==initial+2*a.frames
        assert state['live']==initial_state['live']
        print(f"STATE initial_sha256={hashlib.sha256(initial_raw).hexdigest()} checkpoint_sha256={hashlib.sha256(final_raw).hexdigest()}",flush=True)
        print(f"AUDIT scene=17 frames={a.frames} distinct={len(distinct)} start={initial} end={tick(h)} transfers={transfers} ledger={ledger} live={state['live']} fixed_water_changed={changed} peak_rss_kib={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}",flush=True)
    else:
        final_coast=coast_state(h)
        assert final_coast==initial_coast and changed==0 and tick(h)==0 and before==after
        print(f"STATE checkpoint=unsupported material_sha256={final_coast['material_sha256']} owner_sha256={final_coast['owner_sha256']} contract={','.join(map(str,final_coast['contract']))}",flush=True)
        print(f"AUDIT scene=12 frames={a.frames} distinct={len(distinct)} start={initial} end={tick(h)} occupied={final_coast['occupied']} fixed_words_unchanged=1 peak_rss_kib={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}",flush=True)
finally:
    if h: assert destroy(h)==1 and trap()==0
    leave()

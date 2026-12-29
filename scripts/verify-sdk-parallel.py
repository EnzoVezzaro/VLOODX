#!/usr/bin/env python3
"""Foreign native pooled-raster proof; independent of CLI, Lab, or browser."""
import ctypes as C
import hashlib
import json
from pathlib import Path
import statistics
import sys
import threading
import time

root=Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/"build"/("libvloodx.dylib" if sys.platform=="darwin" else "libvloodx.so")))
u64,u32,i32=C.c_uint64,C.c_uint32,C.c_int32
def bind(name,ret,*args):
    f=getattr(lib,name)
    f.restype=ret
    f.argtypes=args
    return f
enter=bind("blood_thread_enter",i32)
leave=bind("blood_thread_leave",None)
scenario=bind("vloodx_world_create_scenario",u64,u32)
resize=bind("vloodx_world_resize_blocks",u32,u64,u32)
step=bind("vloodx_world_step",u32,u64,u32)
tick=bind("vloodx_world_tick",u64,u64)
destroy=bind("vloodx_world_destroy",u32,u64)
args=(u64,u32,u32,u32,u32,u32,i32,i32,u32,C.POINTER(u64),C.c_size_t)
scalar=bind("vloodx_world_render_pixels",u64,*args)
parallel=bind("vloodx_world_render_pixels_parallel",u64,*args,C.POINTER(u64),C.c_size_t)
W,H=1920,1080
N=W*H

def create():
    h=scenario(18)
    assert h and resize(h,1000)==1 and step(h,2)==1
    return h

def capture(h,turn=1,detail=1,zoom=1000,width=W,height=H):
    n=width*height
    a,b=(u64*n)(),(u64*n)()
    meta=(u64*4)(0,0,0,0)
    t=tick(h)
    assert scalar(h,width,height,turn,detail,zoom,0,0,1,a,n)==n
    assert parallel(h,width,height,turn,detail,zoom,0,0,1,b,n,meta,4)==n
    assert tick(h)==t==meta[2]
    assert bytes(a)==bytes(b)
    return meta[0],meta[1],hashlib.sha256(bytes(a)).hexdigest()

assert enter()==0
assert bind("vloodx_sdk_capabilities",u64)() & (1<<15)
h=create()
try:
    meta=(u64*4)(11,22,33,44)
    # Size queries do not write metadata or pixel buffers.
    short=(u64*2)(51,52)
    assert parallel(h,W,H,1,1,1000,0,0,1,short,2,meta,4)==N
    assert list(short)==[51,52] and list(meta)==[11,22,33,44]
    pixels=(u64*N)()
    pixels[0]=123
    assert parallel(h,W,H,1,1,1000,0,0,1,pixels,N,meta,3)==0
    assert pixels[0]==123 and list(meta)==[11,22,33,44]
    assert parallel(h,W,H,9,1,1000,0,0,1,pixels,N,meta,4)==0
    assert tick(h)==2
    results=[capture(h,turn) for turn in (0,1)]
    assert all(r[0]>=1 for r in results)
    fallback=capture(h,width=320,height=240)
    assert fallback[0]==1
    # The caller on another registered native thread cannot borrow this
    # world, but can use its own native world and official task provider.
    thread_result=[]
    errors=[]
    def work():
        try:
            assert enter()==0
            try:
                untouched=(u64*4)(1,2,3,4)
                assert parallel(h,W,H,1,1,1000,0,0,1,None,0,untouched,4)==0
                assert list(untouched)==[1,2,3,4]
                wrong=(u64*N)()
                wrong[0]=12345
                assert parallel(h,W,H,1,1,1000,0,0,1,wrong,N,untouched,4)==0
                assert wrong[0]==12345 and list(untouched)==[1,2,3,4]
                other=create()
                try:
                    thread_result.append(capture(other,turn=1))
                finally:
                    assert destroy(other)==1
            finally:
                leave()
        except BaseException as exc:
            errors.append(exc)
    t=threading.Thread(target=work)
    t.start();t.join()
    assert not errors,errors
    assert thread_result and thread_result[0][2]==results[1][2]
    # Native scheduler remains reusable after the independent host exits.
    assert capture(h,turn=1)[2]==results[1][2]
    other=scenario(19)
    assert other
    try:
        mixed=capture(other,width=320,height=240)
        assert mixed[0]==1
    finally:
        assert destroy(other)==1
    print(json.dumps({"main":results,"foreign_secondary":thread_result[0],"small_scalar_fallback":fallback,"mixed_scalar_fallback":mixed,"resolution":[W,H],"tick":2}))
    if "--benchmark" in sys.argv:
        # Same immutable state, camera and output; times include native copy
        # into C-owned memory and no Python pixel processing during timing.
        out=(u64*N)()
        stats=(u64*4)()
        timings={"scalar_ns":[],"parallel_ns":[]}
        for i in range(30):
            order=("scalar","parallel") if i%2==0 else ("parallel","scalar")
            for mode in order:
                start=time.perf_counter_ns()
                if mode=="scalar":
                    assert scalar(h,W,H,1,1,1000,0,0,1,out,N)==N
                else:
                    assert parallel(h,W,H,1,1,1000,0,0,1,out,N,stats,4)==N
                timings[mode+"_ns"].append(time.perf_counter_ns()-start)
        print(json.dumps({k:{"median_ms":statistics.median(v)/1e6,"p95_ms":sorted(v)[28]/1e6}
            for k,v in timings.items()}|{"raster_workers":stats[0],"last_native_raster_ms":stats[1]/1e6}))
finally:
    assert destroy(h)==1
    leave()
print("PASS actual registered-thread C native pooled renderer RGB/owner parity, explicit fallback, lifecycle and wrong-thread rejection.")

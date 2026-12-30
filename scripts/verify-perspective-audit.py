#!/usr/bin/env python3
"""Actual native SDK read-only five-word audit, not a Python geometry oracle."""
import ctypes as C
import hashlib
import json
import pathlib
import struct
import sys
import threading

root = pathlib.Path(__file__).resolve().parents[1]
lib = C.CDLL(str(root / "build" / ("libvloodx.dylib" if sys.platform == "darwin" else "libvloodx.so")))
u64, u32, i32, f64, size = C.c_uint64, C.c_uint32, C.c_int32, C.c_double, C.c_size_t
P = C.POINTER

def bind(name, result, *args):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = result, args
    return fn

enter = bind("blood_thread_enter", i32)
leave = bind("blood_thread_leave", None)
create = bind("vloodx_world_create", u64, u32, u32, u32)
scenario = bind("vloodx_world_create_scenario", u64, u32)
destroy = bind("vloodx_world_destroy", u32, u64)
configure = bind("vloodx_world_configure_grid", u32, u64, u32, u32)
put = bind("vloodx_world_put", u32, u64, i32, i32, i32, u32)
resize = bind("vloodx_world_resize_blocks", u32, u64, u32)
tick = bind("vloodx_world_tick", u64, u64)
step = bind("vloodx_world_step", u32, u64, u32)
checkpoint = bind("vloodx_world_save_checkpoint", u64, u64, P(C.c_uint8), size)
copy_materials = bind("vloodx_world_copy_materials", u64, u64, P(C.c_uint8), size)
identity = bind("vloodx_world_id", u64, u64, i32, i32, i32)
contract = bind("vloodx_world_contract", u64, u64, P(u64), size)
render = bind("vloodx_world_perspective_render", u64, u64, u32, u32, P(f64), size, u32, P(u64), size, P(u64), size)
audit = bind("vloodx_world_perspective_audit", u64, u64, u32, u32, P(f64), size, u32, P(u64), size, P(u64), size, P(u64), size, u64, P(u64), size)
trap = bind("blood_last_trap_code", i32)
sentinel = 0xfedcba9876543210
fields = "schema status errors width height tick total scanned visible unowned geometry_budget geometry_checked geometry_mismatches repeat_checked repeat_mismatches pick_checked pick_mismatches first_bad".split()

def camera(origin, forward, near=0., far=70.):
    return (f64 * 12)(*origin, *forward, 0., 0., 1., 62., near, far)

def state(h, scene):
    n = checkpoint(h, None, 0)
    if n:
        data = (C.c_uint8*n)()
        assert checkpoint(h, data, n) == n
        return ("checkpoint", hashlib.sha256(bytes(data)).hexdigest(), tick(h))
    assert scene == 12 and trap() == 0
    n = copy_materials(h, None, 0); assert n == 192*128*40
    data = (C.c_uint8*n)(); assert copy_materials(h,data,n)==n
    ids = hashlib.sha256()
    for i, m in enumerate(data):
        if m:
            id = identity(h,i%192,i//192%128,i//(192*128))
            assert id
            ids.update(struct.pack("<Q",id))
    c=(u64*8)();assert contract(h,c,8)==8
    return ("material+occupied_owner+contract",hashlib.sha256(bytes(data)).hexdigest(),ids.hexdigest(),tuple(c),tick(h))

def frames(h,w,hgt,cam,flags):
    n=w*hgt*5
    a=(u64*n)(); b=(u64*(n+3))(); b[n:n+3]=[sentinel]*3
    m=(u64*5)(); m2=(u64*7)(); m2[5:]=[sentinel]*2
    assert render(h,w,hgt,cam,12,flags,a,n,m,5)==n and trap()==0
    assert render(h,w,hgt,cam,12,flags,b,n+3,m2,7)==n and trap()==0
    assert hashlib.sha256(memoryview(a).cast("B")).digest()==hashlib.sha256(memoryview(b).cast("B")[:n*8]).digest()
    assert list(m)==list(m2)[:5] and list(m2)[5:]==[sentinel]*2 and list(b[n:n+3])==[sentinel]*3
    return a,b,m

def check(h,w,hgt,cam,flags,a,b,m,budget,expected,repeat=True):
    n=w*hgt*5
    out=(u64*20)(*([sentinel]*20))
    before=hashlib.sha256(memoryview(a).cast("B")).digest()
    assert audit(h,w,hgt,cam,12,flags,a,n,m,5,b if repeat else None,n if repeat else 0,budget,out,20)==18 and trap()==0
    assert list(out)[18:]==[sentinel]*2 and hashlib.sha256(memoryview(a).cast("B")).digest()==before
    report=dict(zip(fields,out))
    assert report["schema"]==1 and report["status"]==expected
    return report

assert enter()==0
h=0
try:
    h=create(8,8,8);assert h and configure(h,2500,9810)==1
    assert put(h,2,3,3,4)==1 and put(h,4,3,3,1)==1
    c=camera((0.,.875,.875),(1.,0.,0.),near=.749999999,far=2.)
    w=hgt=33; n=w*hgt*5
    before=state(h,0)
    a,b,m=frames(h,w,hgt,c,0)
    positive=check(h,w,hgt,c,0,a,b,m,w*hgt,3)
    assert positive["geometry_checked"]==positive["repeat_checked"]==w*hgt and positive["pick_checked"]==5
    partial=check(h,w,hgt,c,0,a,b,m,9,2)
    assert 5<=partial["geometry_checked"]<=9 and partial["repeat_checked"]==w*hgt
    absent=check(h,w,hgt,c,0,a,b,m,w*hgt,2,False)
    assert absent["repeat_checked"]==0
    center=(16*33+16)*5
    a[center]^=1
    bad=check(h,w,hgt,c,0,a,b,m,w*hgt,1)
    assert bad["geometry_mismatches"]==bad["repeat_mismatches"]==1 and bad["first_bad"]==center//5
    a[center]=b[center]
    a[center+3]=0x7ff8000000000000
    bad=check(h,w,hgt,c,0,a,b,m,w*hgt,1)
    assert bad["errors"]&128 and bad["geometry_mismatches"]==bad["repeat_mismatches"]==bad["pick_mismatches"]==1
    a[center+3]=b[center+3]
    out=(u64*20)(*([sentinel]*20))
    def rejected(*args):
        assert audit(*args,out,20)==0 and list(out)==[sentinel]*20 and trap()==0
    rejected(h,w,hgt,c,11,0,a,n,m,5,b,n,12)
    rejected(h,w,hgt,c,12,4,a,n,m,5,b,n,12)
    rejected(h,w,hgt,c,12,0,a,n,m,4,b,n,12)
    assert audit(h,w,hgt,c,12,0,a,n,m,5,b,n,12,out,17)==0 and list(out)==[sentinel]*20
    assert audit(h,w,hgt,c,12,0,a,n-1,m,5,b,n,12,out,20)==18
    assert out[1]==1 and out[2]==4 and out[7]==0
    out[:]=[sentinel]*20
    denied=[]
    def wrong_thread():
        assert enter()==0
        try:denied.append(audit(h,w,hgt,c,12,0,a,n,m,5,b,n,12,out,20))
        finally:leave()
    t=threading.Thread(target=wrong_thread);t.start();t.join()
    assert denied==[0] and list(out)==[sentinel]*20
    assert state(h,0)==before
    assert resize(h,1250)==1
    unsupported=check(h,w,hgt,c,0,a,b,m,12,0)
    assert unsupported["scanned"]==0 and unsupported["errors"]==1
    assert destroy(h)==1
    rejected(h,w,hgt,c,12,0,a,n,m,5,b,n,12);h=0
    results=[]
    for scene in (17,12):
        h=scenario(scene);assert h
        if scene==17:assert step(h,2)==1
        c=camera((8.15,3.9,3.4),(-2.1,.1,-.9)) if scene==17 else camera((17.175,14.525,2.6),(.6,-.425,-.06))
        before=state(h,scene)
        for w,hgt,budget,expected in ((65,33,65*33,3),(1920,1080,257,2)):
            a,b,m=frames(h,w,hgt,c,3)
            r=check(h,w,hgt,c,3,a,b,m,budget,expected)
            assert r["scanned"]==r["repeat_checked"]==w*hgt and r["visible"]>0
            results.append(dict(scene=scene,report=r,words_sha256=hashlib.sha256(memoryview(a).cast("B")).hexdigest()))
        assert state(h,scene)==before
        assert destroy(h)==1;h=0
    print(json.dumps(dict(status="PASS",ordinary=positive,partial=partial,missing_repeat=absent,unsupported=unsupported,scenes=results),sort_keys=True))
finally:
    if h:destroy(h)
    leave()

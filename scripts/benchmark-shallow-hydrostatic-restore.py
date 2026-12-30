#!/usr/bin/env python3
"""Actual native SDK live authored world, exact high-tick checkpoint restores.
No synthetic ticks or replay shortcut; timing excludes creating source worlds.
"""
import argparse,ctypes as C,hashlib,json,pathlib,statistics,time,math
def main():
 p=argparse.ArgumentParser();p.add_argument('binary',type=pathlib.Path);p.add_argument('--output',type=pathlib.Path);p.add_argument('--max-tick',type=int,default=100000);a=p.parse_args()
 lib=C.CDLL(str(a.binary.resolve()));u64,u32,i32,u8=C.c_uint64,C.c_uint32,C.c_int32,C.c_uint8;ptr=C.POINTER(u8);sz=C.c_size_t
 def bind(n,r,*args):
  f=getattr(lib,n);f.restype=r;f.argtypes=args;return f
 enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
 ctx=bind('vloodx_session_create',u64,u32,u64);close=bind('vloodx_session_destroy',u32,u64);release=bind('vloodx_session_release',u32,u64,u64)
 pool=bind('vloodx_session_shallow_hydrostatic_pool_create',u64,u64,u32)
 step=bind('vloodx_world_step',u32,u64,u32)
 contract=bind('vloodx_world_contract',u64,u64,C.POINTER(u64),sz)
 checkpoint=bind('vloodx_world_save_checkpoint',u64,u64,ptr,sz);load=bind('vloodx_session_world_load',u64,u64,ptr,sz)
 assert enter()==0
 def tick(w):
  out=(u64*8)();assert contract(w,out,8)==8 and out[0]==7
  return out[3]
 def save(w):
  n=checkpoint(w,None,0);assert 0<n<16777216
  out=(u8*n)();assert checkpoint(w,out,n)==n
  return out,bytes(out)
 report={'binary_sha256':hashlib.sha256(a.binary.read_bytes()).hexdigest(),'design':'actual C native live step; scoped practical target, not engine limit; 5 independent session restore/load samples per checkpoint, exact bytes and tick; timing excludes live evolution and copy proof','cases':[]}
 try:
  for case in range(4):
   h=ctx(1,1048576);assert h;w=pool(h,case);assert w
   marks=[1000,10000] if case in (1,2) else [1000,10000,a.max_tick]
   marks=sorted(set(n for n in marks if n<=a.max_tick))
   for target in marks:
    before=tick(w);start=time.perf_counter_ns();blocked=False
    while tick(w)<target:
     k=min(5,target-tick(w))
     if step(w,k)!=1:blocked=True;break
    actual=tick(w);live_ms=(time.perf_counter_ns()-start)/1e6
    assert actual>=before
    buf,raw=save(w);timings=[]
    for _ in range(5):
     fresh=ctx(1,1048576);assert fresh
     t=time.perf_counter_ns();rw=load(fresh,buf,len(buf));timings.append((time.perf_counter_ns()-t)/1e6)
     assert rw and tick(rw)==actual and save(rw)[1]==raw
     assert close(fresh)==1
    row=dict(case=case,target=target,actual_tick=actual,step_rejected=blocked,live_elapsed_ms=live_ms,checkpoint_bytes=len(raw),checkpoint_sha256=hashlib.sha256(raw).hexdigest(),
      restore_ms=timings,p50_ms=statistics.median(timings),p95_ms=sorted(timings)[math.ceil(.95*len(timings))-1],p99_ms=max(timings))
    report['cases'].append(row);print(json.dumps(row),flush=True)
    if blocked:break
   assert release(h,w)==1 and close(h)==1
 finally:leave()
 if a.output:a.output.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()

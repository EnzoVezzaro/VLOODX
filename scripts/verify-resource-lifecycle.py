#!/usr/bin/env python3
"""Bounded native RSS/lifetime qualification for actual native SDK and MCP.

Measured values include Python/ctypes and caller buffers for the SDK process.
No RSS result is a hard native allocator quota or proof of OOM safety.
"""
import argparse
import ctypes as C
import gc
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import select
import signal
import statistics
import subprocess
import threading
import time

root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--cycles',type=int,default=24)
p.add_argument('--mcp-cycles',type=int,default=16)
p.add_argument('--sdk-peak-mib',type=int,default=768)
p.add_argument('--mcp-peak-mib',type=int,default=512)
p.add_argument('--steady-growth-mib',type=int,default=64)
args=p.parse_args()
assert 12<=args.cycles<=64 and 12<=args.mcp_cycles<=64
system=platform.system()
assert system in ('Linux','Darwin'), 'RSS measurement requires Linux or macOS.'
sdk_path=root/'build'/('libvloodx.dylib' if system=='Darwin' else 'libvloodx.so')
observed_peak={}
MiB=1024*1024
def mem(pid):
    if system=='Darwin':
        rss=int(subprocess.check_output(['ps','-o','rss=','-p',str(pid)],text=True).strip())*1024
        # BSD ps samples RSS. The current SDK host additionally exposes
        # exact lifetime peak RSS through getrusage (bytes on Darwin).
        high=max(rss,observed_peak.get(pid,0))
        if pid==os.getpid():high=max(high,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        observed_peak[pid]=high
        return dict(VmRSS=rss,VmHWM=high)
    values={}
    for line in Path(f'/proc/{pid}/status').read_text().splitlines():
        key,_,rest=line.partition(':')
        if key in ('VmRSS','VmHWM'): values[key]=int(rest.split()[0])*1024
    assert set(values)=={'VmRSS','VmHWM'}
    return values

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def verdict(rows,peak_limit):
    # Four early representative cycles warm the native allocator and pool.
    # Compare the next four post-close observations with the final four.
    early=statistics.median(r['after_rss'] for r in rows[4:8])
    tail=statistics.median(r['after_rss'] for r in rows[-4:])
    peak=max(r['high_water'] for r in rows)
    growth=tail-early
    return dict(peak_bytes=peak,peak_limit_bytes=peak_limit*MiB,
                warm_after_close_median_bytes=int(early),tail_after_close_median_bytes=int(tail),
                tail_growth_bytes=int(growth),steady_growth_limit_bytes=args.steady_growth_mib*MiB,
                pass_budget=bool(peak<=peak_limit*MiB and growth<=args.steady_growth_mib*MiB))

lib=C.CDLL(str(sdk_path))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
def bind(name,ret,*a):
    f=getattr(lib,name);f.restype=ret;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
session=bind('vloodx_session_create',u64,u32,u64)
stats=bind('vloodx_session_stats',u64,u64,C.POINTER(u64),C.c_size_t)
close=bind('vloodx_session_destroy',u32,u64)
release=bind('vloodx_session_release',u32,u64,u64)
grid=bind('vloodx_session_world_create',u64,u64,u32,u32,u32)
scenario=bind('vloodx_session_world_scenario',u64,u64,u32)
sparse=bind('vloodx_session_sparse_create',u64,u64,u64,u64,u64,u64)
mixed=bind('vloodx_session_mixed_create',u64,u64,f64,f64,f64,f64)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
step=bind('vloodx_world_step',u32,u64,u32)
tick=bind('vloodx_world_tick',u64,u64)
destroy=bind('vloodx_world_destroy',u32,u64)
resize=bind('vloodx_world_resize_blocks',u32,u64,u32)
sparse_put=bind('vloodx_sparse_put',u32,u64,u64,u64,u64,u32)
sparse_step=bind('vloodx_sparse_step',u32,u64,u32)
mixed_add=bind('vloodx_mixed_add_water',u32,u64,u64,*([f64]*6))
mixed_step=bind('vloodx_mixed_step',u32,u64,u32)
render=bind('vloodx_world_render_pixels_parallel',u64,u64,u32,u32,u32,u32,u32,i32,i32,u32,C.POINTER(u64),C.c_size_t,C.POINTER(u64),C.c_size_t)
invalid=2**64-1
def reservation(c):
    a=(u64*4)();assert stats(c,a,4)==4
    return tuple(a)

def frame(h,w,hh,go=None,interval=None):
    n=w*hh; pixels=(u64*n)(); meta=(u64*4)()
    before=tick(h)
    if go is not None:go.set()
    begin=time.monotonic_ns()
    count=render(h,w,hh,0,1,1000,0,0,1,pixels,n,meta,4)
    end=time.monotonic_ns()
    if interval is not None:interval.extend((begin,end))
    assert count==n
    assert tick(h)==before==meta[2] and any(px>>24 for px in pixels)
    return pixels   # explicitly retain caller bytes until live RSS sample

def sdk_test():
    assert enter()==0
    rows=[];cross=0
    start=mem(os.getpid())
    try:
        for i in range(args.cycles):
            a=b=large=0
            try:
                # One bounded context reaches exact handle and reservation cap.
                a=session(3,163840);assert a
                h=grid(a,32,32,64);s=sparse(a,10000,10000,10000,8);m=mixed(a,3,3,3,.1)
                assert h and s and m and reservation(a)==(3,3,163840,163840)
                assert grid(a,1,1,1)==0 and scenario(a,18)==0
                assert reservation(a)==(3,3,163840,163840)
                assert put(h,2,2,0,1)==1 and put(h,2,2,5,4)==1 and step(h,5)==1
                for k in range(8):
                    assert sparse_put(s,16*k,0,0,1)==1
                assert sparse_put(s,128,0,0,1)==0 and sparse_step(s,1)==1
                assert mixed_add(m,1,1.5,1.5,1.5,0,0,0)==1 and mixed_step(m,3)==1
                # Legacy child destruction retains reservation until owning reconciliation.
                assert destroy(h)==1 and tick(h)==invalid
                assert reservation(a)==(3,3,163840,163840)
                assert release(a,h)==1 and release(a,h)==0
                assert reservation(a)==(2,3,98304,163840)
                fresh=grid(a,32,32,64);assert fresh and tick(fresh)==0
                assert put(fresh,4,4,2,1)==1
                b=session(1,4096);assert b
                h2=grid(b,16,16,16);assert h2 and put(h2,6,6,0,1)==1
                assert release(b,fresh)==0 and reservation(b)==(1,1,4096,4096)
                assert tick(fresh)==0 and tick(h2)==0
                image=frame(fresh,320,240)
                peak_live=mem(os.getpid())['VmRSS']
                # Periodic full native terrain + two simultaneously resident large worlds.
                if i%4==0:
                    large=session(2,2097152);assert large
                    x=scenario(large,18);y=scenario(large,18);assert x and y
                    assert reservation(large)==(2,2,2097152,2097152)
                    assert grid(large,1,1,1)==0 and scenario(large,18)==0
                    assert resize(x,1250)==1 and step(x,2)==1 and tick(y)==0
                    ready=threading.Event();go=threading.Event();stop=threading.Event();errors=[];attempts=[]
                    def foreign():
                        try:
                            assert enter()==0
                            try:
                                ready.set();assert go.wait(10)
                                for _ in range(64):
                                    if stop.is_set():break
                                    t0=time.monotonic_ns()
                                    assert destroy(x)==0 and tick(x)==invalid and release(large,x)==0 and close(large)==0
                                    attempts.append((t0,time.monotonic_ns()))
                            finally:leave()
                        except BaseException as e:errors.append(e);ready.set()
                    worker=threading.Thread(target=foreign);worker.start()
                    assert ready.wait(10)
                    interval=[]
                    big=frame(x,1920,1080,go,interval)
                    t0,t1=interval;stop.set();worker.join(10)
                    assert not worker.is_alive() and not errors and attempts
                    cross+=sum(a0<t1 and a1>t0 for a0,a1 in attempts)
                    assert tick(x)==2 and tick(y)==0
                    peak_live=max(peak_live,mem(os.getpid())['VmRSS'])
                    del big
                    assert close(large)==1;large=0
                    assert tick(x)==invalid and tick(y)==invalid
                del image
                assert close(b)==1;b=0;assert tick(h2)==invalid and tick(fresh)==0
                assert close(a)==1;a=0
                assert tick(fresh)==invalid and sparse_step(s,1)==0 and mixed_step(m,1)==0
            finally:
                if large:assert close(large)==1
                if b:assert close(b)==1
                if a:assert close(a)==1
            gc.collect()
            now=mem(os.getpid())
            rows.append(dict(cycle=i,live_rss=peak_live,after_rss=now['VmRSS'],high_water=now['VmHWM']))
        assert cross>0,'No wrong-thread calls overlapped a native render interval'
        check=verdict(rows,args.sdk_peak_mib)
        return dict(initial_rss=start['VmRSS'],cycles=rows,foreign_calls_overlapping_render=cross,**check)
    finally:leave()

class MCP:
    def __init__(self):
        self.p=subprocess.Popen([root/'build/vloodx-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.i=0
        self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='resource-lifecycle',version='1')))
    def req(self,method,params):
        self.i+=1
        self.p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=self.i,method=method,params=params))+'\n')
        self.p.stdin.flush()
        while True:
            assert select.select([self.p.stdout],[],[],20)[0],'MCP response timeout'
            line=self.p.stdout.readline();assert line
            r=json.loads(line)
            if r.get('id')==self.i:return r
    def w(self,op,ok=True,**k):
        r=self.req('tools/call',dict(name='vloodx_world',arguments=dict(op=op,**k)))
        error=bool(r.get('error') or r.get('result',{}).get('isError'))
        assert error!=ok,(op,str(r)[:300]);return r.get('result',{}).get('structuredContent')
    def close(self):
        self.p.stdin.close()
        try:self.p.wait(10)
        except subprocess.TimeoutExpired:
            self.p.terminate();self.p.wait(10);raise
        assert self.p.returncode==0
        if system=='Linux':assert not Path(f'/proc/{self.p.pid}').exists()

def mcp_test():
    a,b=MCP(),MCP()
    rows=[]
    initial=mem(a.p.pid)
    try:
        b.w('create',width=8,depth=8,height=8)
        b.w('put',x=4,y=4,z=1,material=1)
        untouched=b.w('checkpoint')['text']
        for i in range(args.mcp_cycles):
            a.w('create',width=32,depth=32,height=16,compact=True)
            a.w('put',x=4,y=4,z=0,material=1);a.w('put',x=4,y=4,z=5,material=4)
            a.w('step',steps=5,compact=True)
            cp=a.w('checkpoint')['text']
            # Oversized create and malformed native edit preserve active state.
            a.w('create',False,width=65,depth=32,height=16)
            a.w('put',False,x=64,y=0,z=0,material=1)
            assert a.w('checkpoint')['text']==cp
            frame_data=a.w('frame',fw=320,fh=240,turn=1,detail=1)
            assert frame_data['tick']==5 and a.w('checkpoint')['text']==cp
            assert b.w('checkpoint')['text']==untouched
            live=mem(a.p.pid)
            a.w('create',width=8,depth=8,height=8,compact=True)
            now=mem(a.p.pid)
            rows.append(dict(cycle=i,live_rss=live['VmRSS'],after_rss=now['VmRSS'],high_water=now['VmHWM']))
        # Close A while B remains live; B continues independently.
        a.close();a=None
        assert b.w('checkpoint')['text']==untouched
        b.w('step',steps=1,compact=True)
        assert b.w('clock_inspect')['world_tick']==1
        check=verdict(rows,args.mcp_peak_mib)
        return dict(initial_rss=initial['VmRSS'],cycles=rows,independent_process_teardown=True,**check)
    finally:
        if a:a.close()
        b.close()

# Bound runtime if a native pipe stalls unexpectedly. No persistent server.
def timeout(*_):raise TimeoutError('resource lifecycle overall timeout')
signal.signal(signal.SIGALRM,timeout);signal.alarm(240)
try:
    sdk=sdk_test();mcp=mcp_test()
finally:signal.alarm(0)
result=dict(source_commit=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),
            platform=platform.platform(),machine=platform.machine(),sdk_sha256=sha(sdk_path),
            mcp_sha256=sha(root/'build/vloodx-mcp'),sdk=sdk,mcp=mcp,
            scope='Bounded process RSS including native allocator/cache and caller buffers; not hard memory caps or all-world qualification.',
            rss_measurement=('Linux /proc exact VmHWM' if system=='Linux' else 'macOS SDK getrusage lifetime peak bytes; MCP maximum sampled ps RSS, not process lifetime peak'),
            passed=sdk['pass_budget'] and mcp['pass_budget'])
print(json.dumps(result,indent=2,sort_keys=True))
raise SystemExit(0 if result['passed'] else 1)

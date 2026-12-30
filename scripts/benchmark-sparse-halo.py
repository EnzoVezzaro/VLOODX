#!/usr/bin/env python3
"""Exact independent native sparse halo C/MCP read parity and latency.

No simulation/geometry in Python: full native halo and C SDK/MCP outputs
are compared directly. Timing excludes native setup and checkpoint proof.
Both executables/libraries must be built with matched release settings.
"""
import argparse, ctypes as C, hashlib, importlib.util, json, math, pathlib
import statistics, subprocess, sys, time
ROOT=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('wire',ROOT/'benchmark-agent-grid-batch.py')
wire=importlib.util.module_from_spec(spec);spec.loader.exec_module(wire)
u64,u32,i32,u8=C.c_uint64,C.c_uint32,C.c_int32,C.c_uint8
DIM=(100000,100000,128);QUOTA=16
COORDS=[(0,0,0),(1,0,0),(0,1,0),(0,0,1),(1,1,1),(2,2,2),(3,3,2),(4,4,2),
(100,200,3),(101,200,3),(100,201,3),(100,200,4),(300,500,5),(301,500,5),(6249,6249,7),(6248,6249,7)]
CELLS=[(16*x+2,16*y+2,16*z+2,4 if k%2==0 else 8) for k,(x,y,z) in enumerate(COORDS)]
PAGED=COORDS[1]
# Real center, neighbor border, far addresses, known empty, negative and upper edge.
QUERIES=[(*c,2,2,2) for c in COORDS]+[(0,0,0,-1,0,0),(0,0,0,16,2,2),
(6249,6249,7,16,2,2),(6250-1,6250-1,7,0,0,16),(10,10,2,1,2,3)]
def digest(x):return hashlib.sha256(x).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def projection(x):
 c=x['cell']
 return [int(x['inside_world'])|2*int(x['available']),c['id'],c['material'],c['moved_tick']]
def percentile(x,q):return sorted(x)[max(0,math.ceil(q*len(x))-1)]
def qrows(n):return [QUERIES[(i*7)%len(QUERIES)] for i in range(n)]
def sparse(m,op,ok=True,**args):
 r=m.rpc('tools/call',dict(name='vloodx_chunks',arguments=dict(op=op,**args)))
 if ok:assert not r.get('error') and not r['result'].get('isError'),r;return r['result']['structuredContent']
 assert r.get('error') or r['result'].get('isError'),r
def sample(m,q):
 return sparse(m,'halo_sample',**dict(zip(('cx','cy','cz','lx','ly','lz'),q)))
def mcp_once(binary,n,qualify=False):
 with wire.MCP(binary) as m:
  sparse(m,'create',width=DIM[0],depth=DIM[1],height=DIM[2],max_chunks=QUOTA)
  for x,y,z,mat in CELLS:sparse(m,'put',x=x,y=y,z=z,material=mat)
  # Same explicit thermal state on both native host surfaces.
  x,y,z,_=CELLS[3]
  sparse(m,'heat',x=x,y=y,z=z,delta_mj=8000)
  sparse(m,'moisture',x=x,y=y,z=z,amount_mg=100)
  page=sparse(m,'evict_chunk',cx=PAGED[0],cy=PAGED[1],cz=PAGED[2])['text']
  before=sparse(m,'checkpoint')['text']
  # Independently obtain the legacy native complete halo for each selected coordinate.
  oracle={}
  for q in set(QUERIES) if qualify else ():
   c=q[:3]
   if c not in oracle:oracle[c]=sparse(m,'halo',cx=c[0],cy=c[1],cz=c[2])['samples']
   x,y,z=q[3:]
   assert len(oracle[c])==5832
   assert sample(m,q)==oracle[c][((z+1)*18+y+1)*18+x+1]
  sparse(m,'halo_sample',ok=False,cx=6250,cy=0,cz=0,lx=0,ly=0,lz=0)
  sparse(m,'halo_sample',ok=False,cx=0,cy=0,cz=0,lx=17,ly=0,lz=0)
  m.log.clear()
  start=time.perf_counter_ns()
  results=[sample(m,q) for q in qrows(n)]
  elapsed=time.perf_counter_ns()-start
  stage={k:sum(r[k] for r in m.log) for k in m.log[0]}
  assert sparse(m,'checkpoint')['text']==before
  sparse(m,'restore_chunk',text=page)
  restored=sample(m,(*PAGED,2,2,2));assert restored['available'] and restored['cell']['id']==2
  return dict(elapsed_ns=elapsed,server_peak_rss=m.rss(),**stage,
   checkpoint=digest(before.encode()),restored=projection(restored),full=digest(canon(results)),projected=digest(canon([projection(r) for r in results])))
def c_once(binary,n):
 lib=C.CDLL(str(binary.resolve()))
 def bind(name,rest,*args):
  f=getattr(lib,name);f.restype=rest;f.argtypes=args;return f
 enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
 create=bind('vloodx_sparse_create',u64,u64,u64,u64,u64)
 destroy=bind('vloodx_sparse_destroy',u32,u64)
 put=bind('vloodx_sparse_put',u32,u64,u64,u64,u64,u32)
 heat=bind('vloodx_sparse_heat',u32,u64,u64,u64,u64,C.c_int64)
 moisture=bind('vloodx_sparse_moisture',u32,u64,u64,u64,u64,u32)
 sample=bind('vloodx_sparse_halo_sample',u32,u64,u64,u64,u64,i32,i32,i32,C.POINTER(u64),C.c_size_t)
 save=bind('vloodx_sparse_save_checkpoint',u64,u64,C.POINTER(u8),C.c_size_t)
 evict=bind('vloodx_sparse_evict_chunk',u64,u64,u64,u64,u64,C.POINTER(u8),C.c_size_t)
 restore=bind('vloodx_sparse_restore_chunk',u32,u64,C.POINTER(u8),C.c_size_t)
 assert enter()==0
 h=create(*DIM,QUOTA);assert h
 def checkpoint():
  size=save(h,None,0);assert 0<size<=16777216
  out=(u8*size)();assert save(h,out,size)==size
  return bytes(out)
 try:
  for x,y,z,mat in CELLS:assert put(h,x,y,z,mat)==1
  x,y,z,_=CELLS[3];assert heat(h,x,y,z,8000)==1 and moisture(h,x,y,z,100)==1
  page=(u8*1048576)();size=evict(h,*PAGED,page,len(page));assert 0<size<=len(page)
  before=checkpoint()
  out=(u64*4)(11,22,33,44)
  for invalid in [(h,6250,0,0,0,0,0,out,4),(h,0,0,0,17,0,0,out,4),(h,0,0,0,0,0,0,out,3),(0,0,0,0,0,0,0,out,4)]:
   assert sample(*invalid)==0 and list(out)==[11,22,33,44]
  start=time.perf_counter_ns();results=[]
  for q in qrows(n):
   assert sample(h,*q,out,4)==1
   results.append(list(out))
  elapsed=time.perf_counter_ns()-start
  assert checkpoint()==before
  assert restore(h,page,size)==1 and sample(h,*PAGED,2,2,2,out,4)==1 and out[1]==2
  return dict(elapsed_ns=elapsed,checkpoint=digest(before),restored=list(out),projected=digest(canon(results)))
 finally:
  assert destroy(h)==1
  assert sample(h,0,0,0,0,0,0,out,4)==0
  leave()
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--baseline-mcp',type=pathlib.Path)
 p.add_argument('--candidate-mcp',type=pathlib.Path)
 p.add_argument('--baseline-sdk',type=pathlib.Path)
 p.add_argument('--candidate-sdk',type=pathlib.Path)
 p.add_argument('--rounds',type=int,default=12)
 p.add_argument('--sizes',nargs='+',type=int,default=[1,64,512])
 p.add_argument('--output',type=pathlib.Path)
 p.add_argument('--child-sdk',type=pathlib.Path)
 p.add_argument('--child-n',type=int)
 a=p.parse_args()
 if a.child_sdk:
  print(json.dumps(c_once(a.child_sdk,a.child_n)));return
 assert all((a.baseline_mcp,a.candidate_mcp,a.baseline_sdk,a.candidate_sdk))
 assert 1<=a.rounds<=100 and all(1<=n<=512 for n in a.sizes)
 bins={'baseline_mcp':a.baseline_mcp,'candidate_mcp':a.candidate_mcp,'baseline_sdk':a.baseline_sdk,'candidate_sdk':a.candidate_sdk}
 report={'binaries':{k:digest(v.read_bytes()) for k,v in bins.items()},'rounds':a.rounds,'sizes':{}}
 for n in a.sizes:
  modes=list(bins);traces={m:[] for m in modes};ref=None;full=None
  for rep in range(a.rounds+1):
   for m in modes if rep%2==0 else reversed(modes):
    r=mcp_once(bins[m],n,qualify=(rep==0 and n==a.sizes[0])) if m.endswith('mcp') else json.loads(subprocess.check_output([sys.executable,__file__,'--child-sdk',str(bins[m]),'--child-n',str(n)]))
    parity=(r['checkpoint'],r['projected'],r['restored'])
    if ref is None:ref=parity
    assert parity==ref,(m,parity,ref)
    if 'full' in r:
     if full is None:full=r['full']
     assert r['full']==full
    if rep:traces[m].append(r)
  summary={}
  for m,t in traces.items():
   xs=[r['elapsed_ns']/1e6 for r in t]
   summary[m]={'p50_ms':statistics.median(xs),'p95_ms':percentile(xs,.95),'p99_ms':percentile(xs,.99),'samples':len(xs)}
   for key in ('request_bytes','reply_bytes','server_peak_rss','wire_wait_ns','parse_ns','encode_ns'):
    if key in t[0]:summary[m][key]=statistics.median(r[key] for r in t)
  report['sizes'][n]={'parity':ref,'full_mcp':full,'summary':summary,'traces':traces}
  print(n,json.dumps(summary),flush=True)
 if a.output:a.output.write_text(json.dumps(report,indent=2)+'\n')
 print('PASS exact native C/MCP sparse halo samples/checkpoints/owner IDs and restoration; no FPS claim.')
if __name__=='__main__':main()

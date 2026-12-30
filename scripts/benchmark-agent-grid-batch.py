#!/usr/bin/env python3
"""Matched ordinary-agent authoring latency/bytes, not a render-FPS benchmark.

The old path invokes native put and obtains an intermediate snapshot per edit.
The candidate invokes native admission, one atomic batch, and the same final
snapshot. Exact initial/final checkpoint, actual native RGB/owner frame and
continuation must match. No timing includes native process startup or parity
validation; status request counts and final snapshot are INCLUDED.
"""
import argparse, hashlib, json, math, pathlib, select, statistics, subprocess, sys, time, tracemalloc
ROOT=pathlib.Path(__file__).resolve().parents[1]
def encoded(v):return json.dumps(v,separators=(',',':'),sort_keys=True).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def quantile(xs,q):return sorted(xs)[max(0,math.ceil(q*len(xs))-1)]
class MCP:
 def __init__(self,binary):
  self.p=subprocess.Popen([str(binary)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,bufsize=0)
  self.n=0;self.buffer=bytearray();self.log=[]
  self.rpc('initialize',{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'ordinary-grid-batch-qualification','version':'1'}})
 def close(self):
  self.p.stdin.close()
  try:self.p.wait(timeout=5)
  except subprocess.TimeoutExpired:self.p.terminate();self.p.wait(timeout=5)
  assert self.p.returncode==0 or self.p.returncode==-15,self.p.returncode
 def __enter__(self):return self
 def __exit__(self,*_):self.close()
 def readline(self):
  import os
  deadline=time.monotonic()+30
  while True:
   end=self.buffer.find(b'\n')
   if end>=0:
    line=bytes(self.buffer[:end+1]);del self.buffer[:end+1];return line
   remain=deadline-time.monotonic()
   assert remain>0 and select.select([self.p.stdout],[],[],remain)[0],'native MCP response timeout'
   chunk=os.read(self.p.stdout.fileno(),65536);assert chunk,'native MCP closed stdout'
   self.buffer.extend(chunk);assert len(self.buffer)<=4*1024*1024,'MCP packet over quota'
 def rpc(self,method,params):
  self.n+=1
  request=dict(jsonrpc='2.0',id=self.n,method=method,params=params)
  t=time.perf_counter_ns();wire=encoded(request)+b'\n';a=time.perf_counter_ns()
  self.p.stdin.write(wire);self.p.stdin.flush();line=self.readline();b=time.perf_counter_ns()
  reply=json.loads(line);c=time.perf_counter_ns();assert reply['id']==self.n
  self.log.append(dict(request_bytes=len(wire),reply_bytes=len(line),encode_ns=a-t,wire_wait_ns=b-a,parse_ns=c-b,rpc_ns=c-t))
  return reply
 def world(self,op,ok=True,**kwargs):
  r=self.rpc('tools/call',dict(name='vloodx_world',arguments=dict(op=op,**kwargs)))
  if ok:assert not r.get('error') and not r['result'].get('isError'),r;return r['result']['structuredContent']
  assert r.get('error') or r['result'].get('isError'),r
 def rss(self):
  try:
   fields={line.split(':',1)[0]:line.split(':',1)[1].strip() for line in pathlib.Path(f'/proc/{self.p.pid}/status').read_text().splitlines() if ':' in line}
   return int(fields['VmHWM'].split()[0])*1024
  except (OSError,KeyError):return None
 def setup(self):
  self.world('create',width=24,depth=24,height=4,compact=True)
  self.world('configure_grid',edge_dmm=2500,gravity_mm=9810,compact=True)
 def checkpoint(self):return self.world('checkpoint')['text']
def cells(n):
 return [dict(x=k%24,y=k//24,z=1,material=[1,4,2,3,5,12][k%6]) for k in range(n)]
def batch(m,items,status=None,ok=True,**override):
 s=status if status is not None else m.world('grid_put_batch_status')
 args=dict(grid_cells=items,expected_grid_tick=s['tick'],expected_grid_next_id=s['next_id'],expected_grid_profile={k:s[k] for k in ('width','depth','height','edge_dmm')})
 args.update(override);return m.world('grid_put_batch',ok=ok,**args)
def normalized(s):
 # Existing snapshot timing diagnostics are not physical state; everything else
 # is compared. Preserve the actual volume/material runs, bonds and environment.
 return {k:v for k,v in s.items() if k not in ('step_ns','surface_ns')}
def measure(binary,n,mode,profile_alloc=False):
 with MCP(binary) as m:
  m.setup();initial=m.checkpoint();items=cells(n)
  m.log.clear()
  if profile_alloc:tracemalloc.start()
  started=time.perf_counter_ns()
  if mode=='batch':
   receipt=batch(m,items)
   assert receipt==dict(tick='0',first_id='1',next_id=str(n+1),committed=n),receipt
  else:
   for cell in items:m.world('put',compact=mode=='compact',**cell)
  final=m.world('snapshot',compact=False) # identical requested final snapshot in every timed path
  elapsed=time.perf_counter_ns()-started
  peak=tracemalloc.get_traced_memory()[1] if profile_alloc else None
  if profile_alloc:tracemalloc.stop()
  stage={key:sum(r[key] for r in m.log) for key in m.log[0]}
  stats=dict(elapsed_ns=elapsed,rpc_count=len(m.log),**stage,server_peak_rss_bytes=m.rss(),client_traced_peak_bytes=peak)
  # Outside timed region: native checkpoint exact, both snapshot variants,
  # actual native frame payload, stable IDs, fixed-clock continuation.
  assert final['tick']==0 and final['occupied']==n
  checkpoint=m.checkpoint()
  full=m.world('snapshot');compact=m.world('snapshot',compact=True)
  frame=m.world('frame',fw=320,fh=240,turn=0,detail=1)
  assert frame['tick']==0 and not frame['delta']
  first=m.world('inspect',x=items[0]['x'],y=items[0]['y'],z=1)
  last=m.world('inspect',x=items[-1]['x'],y=items[-1]['y'],z=1)
  assert first['id']==1 and last['id']==n
  m.world('step',steps=1,compact=True)
  continued=m.checkpoint()
  parity=dict(initial=sha(initial.encode()),checkpoint=sha(checkpoint.encode()),full=sha(encoded(normalized(full))),compact=sha(encoded(normalized(compact))),frame=sha(frame['pixels'].encode()),visible=frame['visible_pixels'],continued=sha(continued.encode()))
  return stats,parity
def perspective_camera():return dict(width=3,height=3,origin_x_m=0.,origin_y_m=.875,origin_z_m=.875,forward_x=1.,forward_y=0.,forward_z=0.,up_x=0.,up_y=0.,up_z=1.,vertical_fov_deg=60.,near_m=0.,far_m=4.)

def malformed(binary):
 with MCP(binary) as m:
  m.setup();before=m.checkpoint();s=m.world('grid_put_batch_status')
  assert s['tick']=='0' and s['next_id']=='1' and s['max_cells']==512
  c=cells(2)
  for rows,extra in [
   ([],{}),([c[0],c[0]],{}),([c[0],dict(c[1],x=24)],{}),
   ([c[0],dict(c[1],material=0)],{}),(cells(513),{}),(c,dict(expected_grid_tick='1')),
   (c,dict(expected_grid_next_id='2')),(c,dict(expected_grid_tick='00')),
   (c,dict(expected_grid_next_id='18446744073709551616')),
   (c,dict(expected_grid_profile=dict(width=24,depth=24,height=4,edge_dmm=5000))),
  ]:
   batch(m,rows,status=s,ok=False,**extra);assert m.checkpoint()==before
  m.world('grid_put_batch',ok=False,grid_cells=c)
  assert m.checkpoint()==before
  # Explicit JSON null is not a valid required batch value.
  for name in ('grid_cells','expected_grid_tick','expected_grid_next_id','expected_grid_profile'):
   batch(m,c,status=s,ok=False,**{name:None});assert m.checkpoint()==before
  # Valid batch arguments cannot carry any camera-only key, even null.
  for extra in (dict(perspective=perspective_camera()),dict(pixel=dict(x=1,y=1)),dict(perspective=None),dict(pixel=None)):
   batch(m,c,status=s,ok=False,**extra);assert m.checkpoint()==before
  for wrong in (dict(hydrostatic_case_id=0),dict(hydrostatic_case_id=None),dict(obstacle=True),dict(obstacle=None)):
   batch(m,c,status=s,ok=False,**wrong);assert m.checkpoint()==before
  for val in (0,None):
   m.world('put',ok=False,x=0,y=0,z=1,material=1,hydrostatic_case_id=val,compact=True)
   assert m.checkpoint()==before
  r=batch(m,c,status=s);after=m.checkpoint()
  assert r['committed']==2 and r['next_id']=='3'
  batch(m,cells(3),status=s,ok=False);assert m.checkpoint()==after
  fresh=m.world('grid_put_batch_status')
  batch(m,[dict(x=4,y=4,z=1,material=4),c[0]],status=fresh,ok=False);assert m.checkpoint()==after
  m.world('step',steps=1,compact=True);after_step=m.checkpoint()
  batch(m,[dict(x=5,y=5,z=1,material=4)],status=fresh,ok=False);assert m.checkpoint()==after_step
  m.setup();old_profile=m.world('grid_put_batch_status')
  # No new IDs/ticks yet: metric reconfigure must still invalidate admission.
  m.world('configure_grid',edge_dmm=1250,gravity_mm=9810,compact=True)
  changed_profile=m.checkpoint()
  batch(m,[dict(x=0,y=0,z=1,material=4)],status=old_profile,ok=False)
  assert m.checkpoint()==changed_profile
  m.world('put',x=2,y=2,z=1,material=4,compact=True)
  old=m.world('grid_put_batch_status')
  m.world('resize_blocks',edge_dmm=1000,compact=True)
  unlike=m.checkpoint()
  m.world('grid_put_batch_status',ok=False)
  batch(m,[dict(x=0,y=0,z=1,material=4)],status=old,ok=False)
  assert m.checkpoint()==unlike
 print('PASS actual MCP atomic malformed, duplicate, occupied, quota, stale tick/ID and missing receipt precondition checks',flush=True)
def route_field_exclusivity(binary):
 # Each invalid invocation has all ordinary arguments of the valid request.
 # Paired fresh native sessions expose hidden transfer serial/offset changes
 # as well as world mutation, ownership and exact clock state.
 fields=[dict(grid_cells=[dict(x=0,y=0,z=1,material=1)]),
         dict(expected_grid_tick='99'),dict(expected_grid_next_id='99'),
         dict(expected_grid_profile=dict(width=24,depth=24,height=4,edge_dmm=2500)),
         dict(grid_cells=None),dict(expected_grid_tick=None),
         dict(expected_grid_next_id=None),dict(expected_grid_profile=None),
         dict(perspective=perspective_camera()),dict(pixel=dict(x=1,y=1)),dict(perspective=None),dict(pixel=None),
         dict(hydrostatic_case_id=0),dict(hydrostatic_case_id=None),
         dict(obstacle=True),dict(obstacle=None)]
 def same(a,b,op,**kw):
  for wrong in fields:b.world(op,ok=False,**kw,**wrong)
  x=a.world(op,**kw);y=b.world(op,**kw)
  assert x==y,(op,x,y)
  return x
 def export(a,b,p):
  tid=p['transfer_id']
  text=''.join(same(a,b,'checkpoint_export_chunk',transfer_id=tid,offset=o)['text']
               for o in range(0,p['bytes'],p['chunk_bytes']))
  assert sha(text.encode())==p['sha256']
  same(a,b,'checkpoint_transfer_abort',transfer_id=tid)
  return text
 def upload(a,b,text):
  p=same(a,b,'checkpoint_import_begin',bytes=len(text.encode()),sha256=sha(text.encode()))
  tid=p['transfer_id']
  for o in range(0,p['bytes'],p['chunk_bytes']):
   same(a,b,'checkpoint_import_append',transfer_id=tid,offset=o,text=text[o:o+p['chunk_bytes']])
  return tid
 with MCP(binary) as source:
  source.setup()
  source.world('put',x=1,y=1,z=1,material=4,compact=True)
  target=source.checkpoint()
 with MCP(binary) as a,MCP(binary) as b:
  a.setup();b.setup();before=a.checkpoint();assert b.checkpoint()==before and target!=before
  assert export(a,b,same(a,b,'checkpoint_prepare'))==before
  # Subsequent prepare must match monotonic serial, not just payload bytes.
  assert export(a,b,same(a,b,'checkpoint_prepare'))==before
  tid=upload(a,b,target)
  assert normalized(a.world('snapshot'))==normalized(b.world('snapshot'))
  same(a,b,'checkpoint_import_commit',transfer_id=tid)
  assert a.checkpoint()==b.checkpoint()==target
  tid=upload(a,b,before);same(a,b,'checkpoint_transfer_abort',transfer_id=tid)
  assert a.checkpoint()==b.checkpoint()==target
  assert export(a,b,same(a,b,'checkpoint_prepare'))==target
  for wrong in fields:
   b.world('grid_put_batch_status',ok=False,**wrong)
   b.world('snapshot',ok=False,**wrong)
  assert a.world('grid_put_batch_status')==b.world('grid_put_batch_status')
  assert a.checkpoint()==b.checkpoint()==target
 with MCP(binary) as a,MCP(binary) as b:
  for m in (a,b):
   m.world('create',width=8,depth=8,height=8)
   m.world('configure_grid',edge_dmm=2000,gravity_mm=9810)
   m.world('put',x=2,y=2,z=1,material=1)
   m.world('put',x=5,y=5,z=2,material=3)
   m.world('migrate_mixed',edge_dmm=1000)
   m.world('clock_configure',max_steps=2);m.world('advance_time',elapsed_ns=50000001)
  before=a.checkpoint();assert b.checkpoint()==before
  assert not same(a,b,'suspension_status')['suspended']
  p=same(a,b,'suspend_prepare');text=export(a,b,p);assert text==before
  tid=upload(a,b,text)
  assert same(a,b,'suspend_commit',transfer_id=tid,token=p['token'],text=p['receipt'])['suspended']
  assert same(a,b,'suspension_status')['suspended']
  tid=upload(a,b,text)
  assert not same(a,b,'resume_commit',transfer_id=tid)['suspended']
  assert a.checkpoint()==b.checkpoint()==before
  assert a.world('clock_inspect')==b.world('clock_inspect')
  a.world('advance_time',elapsed_ns=0);b.world('advance_time',elapsed_ns=0)
  continued=a.checkpoint();assert b.checkpoint()==continued
 with MCP(binary) as a,MCP(binary) as b:
  assert same(a,b,'suspension_load',text=p['receipt'])['suspended']
  assert same(a,b,'suspension_status')['suspended']
  tid=upload(a,b,text);assert not same(a,b,'resume_commit',transfer_id=tid)['suspended']
  assert a.checkpoint()==b.checkpoint()==before
  a.world('advance_time',elapsed_ns=0);b.world('advance_time',elapsed_ns=0)
  assert a.checkpoint()==b.checkpoint()==continued
 print('PASS batch-only field exclusivity (values and explicit null) before transfer/residency dispatch; serial, offset, checkpoint, dormant receipt, exact clock and continuation match control',flush=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--binary',type=pathlib.Path,default=ROOT/'build/vloodx-mcp')
 p.add_argument('--baseline',type=pathlib.Path,help='optional exact unpatched native MCP; default same binary old API')
 p.add_argument('--rounds',type=int,default=12)
 p.add_argument('--sizes',type=int,nargs='+',default=[1,64,512])
 p.add_argument('--output',type=pathlib.Path)
 p.add_argument('--validate-only',action='store_true',help='one matched ordinary parity per size; do not report latency statistics')
 args=p.parse_args();assert 1<=args.rounds<=100 and all(1<=n<=512 for n in args.sizes)
 base=(args.baseline or args.binary).resolve();candidate=args.binary.resolve()
 malformed(candidate)
 route_field_exclusivity(candidate)
 if args.validate_only:
  for n in args.sizes:
   _,a=measure(base,n,'full');_,b=measure(base,n,'compact');_,c=measure(candidate,n,'batch')
   assert a==b==c
   print(json.dumps(dict(edits=n,parity=a)),flush=True)
  print('PASS matched actual native ordinary batch correctness; timing not reported.',flush=True)
  return
 report=dict(test='ordinary authoring through native MCP stdio, exact equivalent final and continuation',baseline_binary_sha=sha(base.read_bytes()),candidate_binary_sha=sha(candidate.read_bytes()),machine=sys.platform,rounds=args.rounds,sizes={})
 for n in args.sizes:
  modes={'full':base,'compact':base,'batch':candidate};traces={m:[] for m in modes};reference=None
  # Equal startup/warmup and reversed order across paired repetitions.
  for rep in range(args.rounds+1):
   for m in (('full','compact','batch') if rep%2==0 else ('batch','compact','full')):
    stat,parity=measure(modes[m],n,m)
    if reference is None:reference=parity
    assert parity==reference,(n,m,parity,reference)
    if rep:traces[m].append(stat)
  alloc={}
  # Separate allocation-profile run: don't contaminate wall-clock samples.
  for m in modes:
   stat,parity=measure(modes[m],n,m,profile_alloc=True);assert parity==reference
   alloc[m]=stat['client_traced_peak_bytes']
  summary={}
  for m,rows in traces.items():
   summary[m]=dict(samples=len(rows),p50_ms=statistics.median(r['elapsed_ns'] for r in rows)/1e6,
    p95_ms=quantile([r['elapsed_ns'] for r in rows],.95)/1e6,p99_ms=quantile([r['elapsed_ns'] for r in rows],.99)/1e6,
    median_rpc_wait_ms=statistics.median(r['wire_wait_ns'] for r in rows)/1e6,
    median_client_encode_ms=statistics.median(r['encode_ns'] for r in rows)/1e6,
    median_client_parse_ms=statistics.median(r['parse_ns'] for r in rows)/1e6,
    median_request_bytes=statistics.median(r['request_bytes'] for r in rows),median_reply_bytes=statistics.median(r['reply_bytes'] for r in rows),
    rpc_calls=rows[0]['rpc_count'],server_peak_rss_bytes_median=statistics.median([r['server_peak_rss_bytes'] for r in rows if r['server_peak_rss_bytes'] is not None]) if any(r['server_peak_rss_bytes'] is not None for r in rows) else None,
    client_traced_peak_bytes_profile=alloc[m])
  report['sizes'][n]=dict(parity=reference,summary=summary,trace=traces)
  print(json.dumps(dict(edits=n,summary=summary,parity=reference)),flush=True)
 if args.output:args.output.write_text(json.dumps(report,indent=2)+'\n')
 print('PASS exact native authoring parity; these are agent operation latency/transport measurements, NOT FPS or an engine-wide speedup.',flush=True)
if __name__=='__main__':main()

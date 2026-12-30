#!/usr/bin/env python3
"""Real public native C, MCP and CLI perspective/ordinary grid authority parity."""
import ctypes as C
import hashlib,json,math,pathlib,struct,subprocess,sys,threading
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
P=C.POINTER;size=C.c_size_t
def bind(name,ret,*args):
 f=getattr(lib,name);f.restype=ret;f.argtypes=args;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_world_create',u64,u32,u32,u32)
destroy=bind('vloodx_world_destroy',u32,u64)
sparse_create=bind('vloodx_sparse_create',u64,u64,u64,u64,u64)
sparse_destroy=bind('vloodx_sparse_destroy',u32,u64)
configure=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
identity=bind('vloodx_world_id',u64,u64,i32,i32,i32)
tick=bind('vloodx_world_tick',u64,u64)
step=bind('vloodx_world_step',u32,u64,u32)
cap=bind('vloodx_sdk_capabilities',u64)
support=bind('vloodx_world_perspective_supported',u32,u64)
contract=bind('vloodx_world_contract',u64,u64,P(u64),size)
render=bind('vloodx_world_perspective_render',u64,u64,u32,u32,P(f64),size,u32,P(u64),size,P(u64),size)
pick=bind('vloodx_world_perspective_pick',u32,u64,u32,u32,P(f64),size,u32,u32,u32,P(u64),size,P(f64),size)
iso=bind('vloodx_world_render_pixels',u64,u64,u32,u32,u32,u32,u32,i32,i32,u32,P(u64),size)
checkpoint=bind('vloodx_world_save_checkpoint',u64,u64,P(C.c_uint8),size)
load=bind('vloodx_world_load_checkpoint',u64,P(C.c_uint8),size)
resize=bind('vloodx_world_resize_blocks',u32,u64,u32)
def save(h):
 n=checkpoint(h,None,0);assert n
 b=(C.c_uint8*n)();assert checkpoint(h,b,n)==n;return bytes(b)
def view(w=3,h=3,far=4.):
 return dict(width=w,height=h,origin_x_m=0.,origin_y_m=.875,origin_z_m=.875,forward_x=1.,forward_y=0.,forward_z=0.,up_x=0.,up_y=0.,up_z=1.,vertical_fov_deg=60.,near_m=0.,far_m=far,shadows=False,surface_materials=False)
def camera(v):return (f64*12)(*[v[k] for k in ('origin_x_m','origin_y_m','origin_z_m','forward_x','forward_y','forward_z','up_x','up_y','up_z','vertical_fov_deg','near_m','far_m')])
def bits(v):return struct.unpack('<Q',struct.pack('<d',v))[0]
def native_frame(h,v):
 a=camera(v);n=v['width']*v['height']*5;data=(u64*n)();meta=(u64*5)()
 assert render(h,v['width'],v['height'],a,12,0,None,0,None,0)==n
 assert render(h,v['width'],v['height'],a,12,0,data,n,meta,5)==n
 return list(data),list(meta)
def frame_words(f):
 return [value for p in f['samples'] for value in (p['rgb'],int(p['owner_id']),p['material'],int(p['depth_bits']),int(p['distance_bits']))]
class MCP:
 def __enter__(self):
  self.p=subprocess.Popen([root/'build/vloodx-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
  self.i=0;self.rpc('initialize',dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='native-perspective',version='1')));return self
 def __exit__(self,*_):self.p.stdin.close();self.p.terminate();self.p.wait(timeout=10)
 def rpc(self,method,params):
  self.i+=1;self.p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=self.i,method=method,params=params))+'\n');self.p.stdin.flush()
  raw=self.p.stdout.readline();assert raw
  self.max_packet=max(getattr(self,'max_packet',0),len(raw.encode()))
  reply=json.loads(raw);assert reply['id']==self.i;return reply
 def world(self,op,ok=True,**args):
  r=self.rpc('tools/call',dict(name='vloodx_world',arguments=dict(op=op,**args)))
  if ok:assert not r.get('error') and not r['result'].get('isError'),r;return r['result']['structuredContent']
  assert r.get('error') or r['result'].get('isError'),r
def cli(req,ok=True):
 p=subprocess.run([root/'build/vloodx','world'],input=json.dumps(req),text=True,capture_output=True,timeout=60)
 if ok:assert p.returncode==0,p.stderr;return json.loads(p.stdout)
 assert p.returncode==2 and not p.stdout,(p.returncode,p.stdout[:100],p.stderr)
def verify_reused_public_words(source):
 # Use the actual validated owning checkpoint independently; do not
 # modify the existing high-ID C/MCP/CLI parity fixture.
 raw=save(source);packed=(C.c_uint8*len(raw)).from_buffer_copy(raw)
 local=load(packed,len(raw));assert local and support(local)==1
 width,height=65,33;n=width*height*5;sentinel=0xfedcba9876543210
 direct=(u64*n)(*([sentinel]*n));meta=(u64*7)(*([sentinel]*7))
 oversized=(u64*(n+3))(*([sentinel]*(n+3)));oldmeta=(u64*7)(*([sentinel]*7))
 pointer=C.addressof(direct)
 def exact(v):
  a=camera(v);flags=int(v['shadows'])|2*int(v['surface_materials'])
  before=save(local);t=tick(local)
  direct[:]=[sentinel]*n;meta[:]=[sentinel]*7
  oversized[:]=[sentinel]*(n+3);oldmeta[:]=[sentinel]*7
  assert render(local,width,height,a,12,flags,direct,n,meta,7)==n
  assert render(local,width,height,a,12,flags,oversized,n+3,oldmeta,7)==n
  assert C.addressof(direct)==pointer and list(direct)==list(oversized)[:n]
  assert list(oversized)[n:]==[sentinel]*3 and list(meta)==list(oldmeta)
  assert list(meta)[:3]==[width,height,t] and list(meta)[5:]==[sentinel]*2
  assert all(direct[i]!=sentinel for i in range(n)) and save(local)==before and tick(local)==t
  return hashlib.sha256(struct.pack('<'+'Q'*n,*direct)).hexdigest()
 try:
  v=dict(view(width,height),shadows=True,surface_materials=True)
  first=exact(v)
  # Paused (no step) same reusable buffer repeatedly gives exact output,
  # then real camera movement without changing the owning tick/state.
  assert exact(v)==first and tick(local)==0
  shifted=dict(v,origin_y_m=.92,forward_y=.13,vertical_fov_deg=70.)
  second=exact(shifted);assert second!=first and tick(local)==0
  # Real ordinary model step, same reused address and complete overwrite.
  assert step(local,1)==1 and tick(local)==1
  third=exact(shifted)
  a=camera(shifted);flags=3
  direct[:]=[sentinel]*n;meta[:]=[sentinel]*7
  assert render(local,width,height,a,12,flags,direct,n-1,meta,7)==n
  assert render(local,width,height,a,12,flags,direct,n,meta,4)==0
  assert render(local,width,height,a,12,4,direct,n,meta,7)==0
  assert list(direct)==[sentinel]*n and list(meta)==[sentinel]*7
  rejected=[]
  def wrong():
   assert enter()==0
   try:rejected.append(render(local,width,height,a,12,flags,direct,n,meta,7))
   finally:leave()
  thread=threading.Thread(target=wrong);thread.start();thread.join()
  assert rejected==[0] and list(direct)==[sentinel]*n and list(meta)==[sentinel]*7
  # The existing resize migration rejects perspective after actual mode
  # change, not merely after camera zoom. Reuse remains untouched.
  assert resize(local,1250)==1 and support(local)==0
  assert render(local,width,height,a,12,flags,direct,n,meta,7)==0
  assert list(direct)==[sentinel]*n and list(meta)==[sentinel]*7
  return [first,second,third]
 finally:assert destroy(local)==1

assert enter()==0
h=0;control=0
try:
 assert cap()&(1<<39)
 h=create(8,8,8);assert h and configure(h,2500,9810)==1
 # An ordinary native-validated grid checkpoint with a large legal next ID.
 # Actual put allocates the IDs, not the test's frame decoder.
 packet=json.loads(save(h));data=json.loads(packet['payload']);data['next_id']=4294967312
 payload=json.dumps(data,separators=(',',':'));seed=json.dumps(dict(payload=payload,sha256=hashlib.sha256(payload.encode()).hexdigest()),separators=(',',':'))
 assert destroy(h)==1;h=0
 raw=seed.encode();buf=(C.c_uint8*len(raw)).from_buffer_copy(raw);h=load(buf,len(raw));assert h
 assert put(h,2,3,3,4)==1 and put(h,4,3,3,1)==1
 near=identity(h,2,3,3);assert near>2**32 and support(h)==1
 c=(u64*8)();assert contract(h,c,8)==8 and c[1]&(1<<25)
 initial=save(h);assert tick(h)==0
 v=view();pixels,meta=native_frame(h,v)
 assert save(h)==initial and tick(h)==0 # cold perspective does not rebuild legacy water caches
 old=(u64*(96*96))();assert iso(h,96,96,0,1,1000,0,0,0,old,len(old))==len(old)
 after_iso=save(h) # legacy isometric render may prime its own water cache
 assert native_frame(h,v)[0]==pixels
 assert meta[:3]==[3,3,0] and meta[3]>0 and meta[4]>=1
 assert pixels[20:25]==[pixels[20],near,4,bits(.5),bits(.5)]
 m=(u64*2)(91,92);out=(f64*8)(*[99.]*8);a=camera(v)
 assert pick(h,3,3,a,12,0,1,1,m,2,out,8)==2
 assert list(m)==[near,4] and list(out)==[.5,.5,.5,.875,.875,-1.,0.,0.]
 guard=(u64*2)(123,456);md=(u64*5)(*([987]*5))
 assert render(h,1920,1080,a,12,0,None,0,None,0)==1920*1080*5
 assert render(h,3,3,a,12,0,guard,2,md,5)==45 and list(guard)==[123,456] and list(md)==[987]*5
 buf=(u64*45)(*([555]*45));assert render(h,3,3,a,12,0,buf,45,md,4)==0
 assert list(buf)==[555]*45 and list(md)==[987]*5
 for bad in [dict(v,vertical_fov_deg=151),dict(v,far_m=0.),dict(v,near_m=-1.),dict(v,up_x=1.,up_z=0.),dict(v,origin_x_m=float('nan')),dict(v,far_m=1000.)]:
  b=camera(bad);assert render(h,3,3,b,12,0,buf,45,md,5)==0
 assert render(h,3,3,a,11,0,buf,45,md,5)==0 and render(h,3,3,a,12,4,buf,45,md,5)==0
 assert list(buf)==[555]*45 and list(md)==[987]*5
 other=sparse_create(64,64,64,8);assert other
 try:
  assert support(other)==0 and render(other,3,3,a,12,0,buf,45,md,5)==0
  assert list(buf)==[555]*45 and list(md)==[987]*5
 finally:assert sparse_destroy(other)==1
 m[:]=[91,92];out[:]=[99.]*8
 assert pick(h,3,3,a,12,0,3,1,m,2,out,8)==0
 miss=camera(view(far=.49));assert pick(h,3,3,miss,12,0,1,1,m,2,out,8)==1
 assert list(m)==[91,92] and list(out)==[99.]*8
 # Another registered host thread may not borrow this thread's handle.
 foreign=[]
 def wrong_thread():
  assert enter()==0
  try:foreign.extend([support(h),render(h,3,3,a,12,0,buf,45,md,5),pick(h,3,3,a,12,0,1,1,m,2,out,8)])
  finally:leave()
 t=threading.Thread(target=wrong_thread);t.start();t.join();assert foreign==[0,0,0]
 now=(u64*len(old))();assert iso(h,96,96,0,1,1000,0,0,0,now,len(now))==len(now)
 assert list(old)==list(now) and save(h)==after_iso and tick(h)==0
 reused_hashes=verify_reused_public_words(h)
 with MCP() as mcp:
  mcp.world('restore_checkpoint',text=seed)
  mcp.world('put',x=2,y=3,z=3,material=4);mcp.world('put',x=4,y=3,z=3,material=1)
  before=mcp.world('checkpoint')['text']
  frame=mcp.world('perspective_frame',perspective=v);assert frame_words(frame)==pixels
  hit=mcp.world('perspective_pick',perspective=v,pixel={'x':1,'y':1})['hit']
  assert int(hit['owner_id'])==near and hit['material']==4 and hit['distance_m']==.5 and hit['depth_m']==.5
  assert mcp.world('perspective_pick',perspective=view(far=.49),pixel={'x':1,'y':1})['hit'] is None
  mcp.world('perspective_frame',ok=False,perspective=dict(v,width=129));mcp.world('perspective_pick',ok=False,perspective=v,pixel={'x':3,'y':1})
  maximum=mcp.world('perspective_frame',perspective=view(128,96));assert len(maximum['samples'])==128*96
  assert mcp.max_packet<4*1024*1024
  assert mcp.world('checkpoint')['text']==before and mcp.world('world_contract')['tick']==0
  mcp.world('resize_blocks',edge_dmm=1250);mcp.world('perspective_frame',ok=False,perspective=v)
  mcp.world('perspective_pick',ok=False,perspective=v,pixel={'x':1,'y':1})
  max_packet=mcp.max_packet
 req=dict(checkpoint=seed,commands=[dict(op='put',x=2,y=3,z=3,material=4),dict(op='put',x=4,y=3,z=3,material=1)],save_checkpoint=True)
 plain=cli(req);from_cli=cli(dict(req,perspective=v,perspective_pixel={'x':1,'y':1}))
 assert plain['checkpoint']==from_cli['checkpoint'] and from_cli['contract']['tick']==0
 assert frame_words(from_cli['perspective_frame'])==pixels and from_cli['perspective_pick']['hit']==hit
 cli(dict(req,perspective=dict(v,width=129)),False)
 cli(dict(new_shallow_pool=False,perspective=v),False)
 assert resize(h,1250)==1 and support(h)==0 and render(h,3,3,a,12,0,None,0,None,0)==0
 assert destroy(h)==1;assert support(h)==0 and render(h,3,3,a,12,0,None,0,None,0)==0;h=0
 print(json.dumps(dict(status='PASS',native='C/MCP/CLI exact pixel words, stable ID, axial/radial depth, true pick, atomic rejects, registered thread ownership, unchanged tick/checkpoint/isometric output',width=3,height=3,owner=near,depth=.5,frame_sha256=hashlib.sha256(struct.pack('<'+'Q'*len(pixels),*pixels)).hexdigest(),max_json_packet_bytes=max_packet,workers=meta[4],reused_direct_word_hashes=reused_hashes)))
finally:
 if h:destroy(h)
 leave()

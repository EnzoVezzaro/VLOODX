import ctypes as C,time,sys,json
lib=C.CDLL(sys.argv[1]);P=C.c_void_p;U=C.c_uint;I=C.c_int;Z=C.c_size_t
for name,res,args in [('new',P,[U]),('free',None,[P]),('offer',I,[P,P,Z]),('accept',I,[P,P,Z]),('pump',I,[P]),('local',U,[P]),('remote',U,[P]),('send',I,[P,P,Z]),('recv',I,[P,P,Z])]:
 f=getattr(lib,'tf_ice_'+name);f.restype=res;f.argtypes=args
A=lib.tf_ice_new(1);B=lib.tf_ice_new(0);assert A and B
try:
 def offer(p):
  b=C.create_string_buffer(4096);n=lib.tf_ice_offer(p,b,len(b));assert n>0;return b.raw[:n]
 a,b=offer(A),offer(B);assert lib.tf_ice_accept(A,b,len(b))==0 and lib.tf_ice_accept(B,a,len(a))==0
 end=time.monotonic()+3
 while time.monotonic()<end:
  x,y=lib.tf_ice_pump(A),lib.tf_ice_pump(B);assert min(x,y)>=0
  if x==y==1:break
  time.sleep(.001)
 assert x==y==1
 assert lib.tf_ice_local(A)==lib.tf_ice_remote(B) and lib.tf_ice_local(B)==lib.tf_ice_remote(A)
 payload=b'Q'*1200;assert lib.tf_ice_send(A,payload,len(payload))==len(payload)
 out=C.create_string_buffer(2048);end=time.monotonic()+1
 while time.monotonic()<end:
  assert lib.tf_ice_pump(A)==lib.tf_ice_pump(B)==1
  n=lib.tf_ice_recv(B,out,len(out));assert n>=0
  if n:break
  time.sleep(.001)
 assert n==len(payload) and out.raw[:n]==payload
 print(json.dumps({'native_ice_c_bridge':True,'ports':[lib.tf_ice_local(A),lib.tf_ice_local(B)],'payload_bytes':n,'exact_payload':True,'scope':'same process two direct libnice loopback sockets; C shim ABI qualification, not QUIC'}))
finally:lib.tf_ice_free(A);lib.tf_ice_free(B)

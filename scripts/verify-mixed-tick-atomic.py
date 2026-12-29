#!/usr/bin/env python3
"""Accepted high finite checkpoint velocity fails native ordinary ground admission;
prior matter, owning stats and exact clock credit remain stable."""
import ctypes as C,json,hashlib,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
buf=C.POINTER(C.c_uint8);size=C.c_size_t
def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_world_create',u64,u32,u32,u32)
destroy=bind('vloodx_world_destroy',u32,u64)
cfg=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
migrate=bind('vloodx_world_migrate_mixed',u32,u64,u32)
step=bind('vloodx_world_step',u32,u64,u32)
save=bind('vloodx_world_save_checkpoint',u64,u64,buf,size)
load=bind('vloodx_world_load_checkpoint',u64,buf,size)
mixed_load=bind('vloodx_mixed_load_checkpoint',u64,buf,size)
mixed_destroy=bind('vloodx_mixed_destroy',u32,u64)
mixed_step=bind('vloodx_mixed_step',u32,u64,u32)
mixed_save=bind('vloodx_mixed_save_checkpoint',u64,u64,buf,size)
def get(fn,h):
    n=fn(h,None,0);assert n>0
    out=(C.c_uint8*n)();assert fn(h,out,n)==n
    return bytes(out)
def load_text(fn,text):
    b=text.encode();a=(C.c_uint8*len(b)).from_buffer_copy(b);return fn(a,len(b))
def seal(body):
    payload=json.dumps(body,separators=(',',':'),allow_nan=False)
    return json.dumps(dict(payload=payload,sha256=hashlib.sha256(payload.encode()).hexdigest()),separators=(',',':'))
def call(tool,reqs):
    init=[dict(jsonrpc='2.0',id=1,method='initialize',params=dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='mixed-atomic',version='1')))]
    messages=init+[dict(jsonrpc='2.0',id=i+2,method='tools/call',params=dict(name=tool,arguments=a)) for i,a in enumerate(reqs)]
    out=subprocess.run([root/'build/vloodx-mcp'],input='\n'.join(map(json.dumps,messages))+'\n',text=True,capture_output=True,check=True,timeout=60)
    r={v['id']:v['result'] for v in map(json.loads,out.stdout.splitlines()) if 'id' in v}
    return [r[i+2] for i in range(len(reqs))]
assert enter()==0
h=restored=standalone=0
try:
    h=create(16,16,16);assert h and cfg(h,1000,9810)==1
    for x,y,z,m in [(3,3,10,4),(12,12,5,4),(8,8,12,3)]:
        assert put(h,x,y,z,m)==1
    assert migrate(h,1000)==1 and step(h,1)==1
    outer=json.loads(json.loads(get(save,h))['payload'])
    assert outer['scanned']>0 and outer['last_moves']>0
    inner=json.loads(json.loads(outer['coupled'])['payload'])
    assert len(inner['solids'])==2
    inner['solids'][1]['velocity']['z']=-1000000.
    outer['coupled']=seal(inner)
    restored=load_text(load,seal(outer));assert restored
    standalone=load_text(mixed_load,outer['coupled']);assert standalone
    for handle,stepfn,savefn,tool in [(restored,step,save,'vloodx_world'),(standalone,mixed_step,mixed_save,'vloodx_mixed')]:
        before=get(savefn,handle)
        assert stepfn(handle,1)==0 and get(savefn,handle)==before
        r=call(tool,[dict(op='restore_checkpoint',text=before.decode()),dict(op='step',steps=1),dict(op='checkpoint'),dict(op='advance_time',elapsed_ns=25000000),dict(op='checkpoint'),dict(op='advance_time',elapsed_ns=0),dict(op='checkpoint')])
        assert not r[0].get('isError') and r[1].get('isError')
        for i in (2,4,6):assert r[i]['structuredContent']['text'].encode()==before
        for i in (3,5):
            p=r[i]['structuredContent']['plan']
            assert p['steps']==0 and p['committed_ticks']==0 and p['backlog_ticks']==3
        print(tool+' exact failed tick/clock credit PASS SHA256 '+hashlib.sha256(before).hexdigest())
finally:
    if standalone:assert mixed_destroy(standalone)==1
    if restored:assert destroy(restored)==1
    if h:assert destroy(h)==1
    leave()

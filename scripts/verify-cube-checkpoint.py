#!/usr/bin/env python3
"""Independent C/MCP continuation of ordinary dry native cube authority."""
import ctypes as C
import hashlib
import json
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parents[1]
lib = C.CDLL(str(root / 'build' / ('libvloodx.dylib' if sys.platform == 'darwin' else 'libvloodx.so')))
u32, u64, i32 = C.c_uint32, C.c_uint64, C.c_int32

def bind(name, ret, *args):
    f = getattr(lib, name); f.restype = ret; f.argtypes = args; return f

enter=bind('blood_thread_enter',i32)
leave=bind('blood_thread_leave',None)
create=bind('vloodx_world_create',u64,u32,u32,u32)
scenario=bind('vloodx_world_create_scenario',u64,u32)
destroy=bind('vloodx_world_destroy',u32,u64)
configure=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
resize=bind('vloodx_world_resize_blocks',u32,u64,u32)
step=bind('vloodx_world_step',u32,u64,u32)
tick=bind('vloodx_world_tick',u64,u64)
count=bind('vloodx_world_cube_count',u64,u64)
save=bind('vloodx_world_save_checkpoint',u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
load=bind('vloodx_world_load_checkpoint',u64,C.POINTER(C.c_uint8),C.c_size_t)

def checkpoint(h):
    n=save(h,None,0); assert 0<n<=16777216
    out=(C.c_uint8*n)(); assert save(h,out,n)==n
    return bytes(out)

def world(i,op,**kwargs):
    return {'jsonrpc':'2.0','id':i,'method':'tools/call','params':{'name':'vloodx_world','arguments':{'op':op,**kwargs}}}

def mcp(requests):
    init=[{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'cube-checkpoint','version':'1'}}},{'jsonrpc':'2.0','method':'notifications/initialized'}]
    out=subprocess.run([root/'build/vloodx-mcp'],input='\n'.join(map(json.dumps,init+requests))+'\n',text=True,capture_output=True,check=True,timeout=90)
    replies={r.get('id'):r for r in map(json.loads,out.stdout.splitlines())}
    for request in requests:
        r=replies[request['id']]; assert not r.get('error') and not r['result'].get('isError'),(request['id'],str(r)[:250])
    return {i:r['result'].get('structuredContent') for i,r in replies.items() if i and i>1}

def test(large):
    assert enter()==0
    a=b=0
    try:
        a=scenario(18) if large else create(8,8,8); assert a
        req=[world(2,'scenario',scenario=18,compact=True)] if large else [world(2,'create',width=8,depth=8,height=8),world(3,'configure_grid',edge_dmm=2500,gravity_mm=9810),world(4,'put',x=3,y=3,z=2,material=4),world(5,'put',x=3,y=3,z=4,material=2)]
        if not large:
            assert configure(a,2500,9810)==1 and put(a,3,3,2,4)==1 and put(a,3,3,4,2)==1
        assert resize(a,1250)==1 and step(a,3)==1
        n=count(a); assert n==(215448 if large else 2)
        original=checkpoint(a)
        buf=(C.c_uint8*len(original)).from_buffer_copy(original)
        b=load(buf,len(buf)); assert b and tick(b)==3 and count(b)==n and checkpoint(b)==original
        assert step(a,3)==1 and step(b,3)==1
        continued=checkpoint(a); assert checkpoint(b)==continued
        remote=mcp(req+[world(10,'resize_blocks',edge_dmm=1250,compact=True),world(11,'step',steps=3,compact=True),world(12,'checkpoint_supported'),world(13,'checkpoint')])
        assert remote[12]['supported'] and remote[13]['text'].encode()==original
        restored=mcp([world(20,'restore_checkpoint',text=original.decode(),compact=True),world(21,'step',steps=3,compact=True),world(22,'checkpoint')])
        assert restored[22]['text'].encode()==continued
        print(f'PASS native dry C/MCP checkpoint, bodies={n}, bytes={len(original)}, tick=6, exact SHA256={hashlib.sha256(continued).hexdigest()}')
    finally:
        if b: assert destroy(b)==1
        if a: assert destroy(a)==1
        leave()

test('--large' in sys.argv)

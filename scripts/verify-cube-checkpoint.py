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
contract=bind('vloodx_world_contract',u64,u64,C.POINTER(u64),C.c_size_t)

def matter_count(h):
    out=(u64*8)(); assert contract(h,out,8)==8
    return out[4]
save=bind('vloodx_world_save_checkpoint',u64,u64,C.POINTER(C.c_uint8),C.c_size_t)
load=bind('vloodx_world_load_checkpoint',u64,C.POINTER(C.c_uint8),C.c_size_t)

def checkpoint(h):
    n=save(h,None,0); assert 0<n<=16777216
    out=(C.c_uint8*n)(); assert save(h,out,n)==n
    return bytes(out)

def world(i,op,**kwargs):
    return {'jsonrpc':'2.0','id':i,'method':'tools/call','params':{'name':'vloodx_world','arguments':{'op':op,**kwargs}}}

def mcp(requests, expected_errors=()):
    init=[{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'cube-checkpoint','version':'1'}}},{'jsonrpc':'2.0','method':'notifications/initialized'}]
    out=subprocess.run([root/'build/vloodx-mcp'],input='\n'.join(map(json.dumps,init+requests))+'\n',text=True,capture_output=True,check=True,timeout=90)
    replies={r.get('id'):r for r in map(json.loads,out.stdout.splitlines())}
    for request in requests:
        assert request['id'] in replies, [(r.get('id'),str(r)[:200]) for r in replies.values() if r.get('error')]
        r=replies[request['id']]; assert not r.get('error'), (request['id'],str(r)[:250])
        assert bool(r['result'].get('isError')) == (request['id'] in expected_errors), (request['id'],str(r)[:250])
    return {i:r['result'].get('structuredContent') for i,r in replies.items() if i and i>1}

def chunk_export(requests, data, serial=1, start=100):
    limit=262144
    ops=[world(start,'checkpoint_prepare')]
    chunks=list(range(0,len(data),limit))
    ops += [world(start+1+i,'checkpoint_export_chunk',transfer_id=serial,offset=o) for i,o in enumerate(chunks)]
    ops += [world(start+1+len(chunks),'checkpoint_transfer_abort',transfer_id=serial)]
    return requests+ops,chunks

def export_check(replies, chunks, data, serial=1, start=100):
    manifest=replies[start]
    assert manifest['transfer_id']==serial and manifest['bytes']==len(data) and manifest['chunk_bytes']==262144
    assert manifest['sha256']==hashlib.sha256(data).hexdigest()
    copies=[]
    for i,o in enumerate(chunks):
        c=replies[start+1+i]
        assert c['transfer_id']==serial and c['offset']==o and c['next_offset']==min(len(data),o+262144)
        copies.append(c['text'])
    assert ''.join(copies).encode()==data

def chunk_roundtrip(req, original, continued):
    q,chunks=chunk_export(req,original)
    export_check(mcp(q),chunks,original)
    sha=hashlib.sha256(original).hexdigest()
    first=original[:262144].decode()
    # Import errors must leave live world untouched and preserve the valid transfer.
    commands=[world(2,'create',width=8,depth=8,height=8),
              world(3,'put',x=1,y=1,z=0,material=1),
              world(4,'checkpoint'),
              world(5,'checkpoint_import_begin',bytes=len(original),sha256=sha),
              world(6,'checkpoint_import_commit',transfer_id=1),
              world(7,'checkpoint_import_append',transfer_id=2,offset=0,text=first),
              world(8,'checkpoint_import_append',transfer_id=1,offset=1,text=first),
              world(9,'checkpoint_import_append',transfer_id=1,offset=0,text=first[:-1]),
              world(10,'step',steps=1),
              {'jsonrpc':'2.0','id':14,'method':'tools/call','params':{'name':'vloodx_journal','arguments':{'op':'publish'}}},
              world(15,'checkpoint_import_append',transfer_id=1,offset=0,text='\n'+first[1:]),
              world(11,'checkpoint_transfer_abort',transfer_id=1),
              world(12,'checkpoint'),
              world(13,'checkpoint_import_begin',bytes=len(original),sha256='0'*64)]
    for i,o in enumerate(chunks):
        commands.append(world(200+i,'checkpoint_import_append',transfer_id=2,offset=o,text=original[o:o+262144].decode()))
    commands += [world(299,'checkpoint_import_append',transfer_id=2,offset=0,text=first),world(300,'checkpoint_import_commit',transfer_id=2),world(301,'checkpoint'),
                 world(302,'checkpoint_import_begin',bytes=len(original),sha256=sha),
                 world(303,'checkpoint_import_append',transfer_id=2,offset=0,text=first)]
    for i,o in enumerate(chunks):
        commands.append(world(400+i,'checkpoint_import_append',transfer_id=3,offset=o,text=original[o:o+262144].decode()))
    commands += [world(500,'checkpoint_import_commit',transfer_id=3),world(501,'step',steps=3,compact=True)]
    q,continued_chunks=chunk_export(commands,continued,serial=4,start=600)
    replies=mcp(q,expected_errors=(6,7,8,9,10,14,15,299,300,303))
    assert replies[4]['text']==replies[12]['text']==replies[301]['text']
    export_check(replies,continued_chunks,continued,serial=4,start=600)

def test(large):
    assert enter()==0
    a=b=0
    try:
        a=scenario(18) if large else create(8,8,8); assert a
        req=[world(2,'scenario',scenario=18,compact=True)] if large else [world(2,'create',width=8,depth=8,height=8),world(3,'configure_grid',edge_dmm=2500,gravity_mm=9810),world(4,'put',x=3,y=3,z=2,material=4),world(5,'put',x=3,y=3,z=4,material=2)]
        if not large:
            assert configure(a,2500,9810)==1 and put(a,3,3,2,4)==1 and put(a,3,3,4,2)==1
        initial=matter_count(a)
        if large: assert initial>=200000
        else: assert initial==2
        assert resize(a,1250)==1 and step(a,3)==1
        n=count(a); assert n==initial and matter_count(a)==initial
        original=checkpoint(a)
        buf=(C.c_uint8*len(original)).from_buffer_copy(original)
        b=load(buf,len(buf)); assert b and tick(b)==3 and count(b)==n and checkpoint(b)==original
        assert step(a,3)==1 and step(b,3)==1
        continued=checkpoint(a); assert checkpoint(b)==continued
        req += [world(10,'resize_blocks',edge_dmm=1250,compact=True),world(11,'step',steps=3,compact=True)]
        if not large:
            remote=mcp(req+[world(12,'checkpoint_supported'),world(13,'checkpoint')])
            assert remote[12]['supported'] and remote[13]['text'].encode()==original
            restored=mcp([world(20,'restore_checkpoint',text=original.decode(),compact=True),world(21,'step',steps=3,compact=True),world(22,'checkpoint')])
            assert restored[22]['text'].encode()==continued
        chunk_roundtrip(req, original, continued)
        print(f'PASS native dry C/MCP checkpoint, bodies={n}, bytes={len(original)}, tick=6, exact SHA256={hashlib.sha256(continued).hexdigest()}')
    finally:
        if b: assert destroy(b)==1
        if a: assert destroy(a)==1
        leave()

test('--large' in sys.argv)

#!/usr/bin/env python3
"""Native grid water redistribution: actual C and independent stdio MCP."""
import ctypes as C
import hashlib, json, pathlib, subprocess, sys

root = pathlib.Path(__file__).resolve().parents[1]
lib = C.CDLL(str(root / 'build' / ('libvloodx.dylib' if sys.platform == 'darwin' else 'libvloodx.so')))
u32, u64, i32, u8 = C.c_uint32, C.c_uint64, C.c_int32, C.c_uint8
def bind(name, ret, *args):
    f = getattr(lib, name); f.restype = ret; f.argtypes = args; return f
enter = bind('blood_thread_enter', i32)
leave = bind('blood_thread_leave', None)
create = bind('vloodx_world_create', u64, u32, u32, u32)
destroy = bind('vloodx_world_destroy', u32, u64)
put = bind('vloodx_world_put', u32, u64, i32, i32, i32, u32)
erase = bind('vloodx_world_erase', u32, u64, i32, i32, i32)
step = bind('vloodx_world_step', u32, u64, u32)
save = bind('vloodx_world_save_checkpoint', u64, u64, C.POINTER(u8), C.c_size_t)
load = bind('vloodx_world_load_checkpoint', u64, C.POINTER(u8), C.c_size_t)
render = bind('vloodx_world_render_pixels', u64, u64, u32, u32, u32, u32, u32, i32, i32, u32, C.POINTER(u64), C.c_size_t)

def checkpoint(h):
    n = save(h, None, 0); assert 0 < n <= 16777216
    out = (u8*n)(); assert save(h, out, n) == n
    return bytes(out)

def payload(text):
    obj = json.loads(text)
    assert hashlib.sha256(obj['payload'].encode()).hexdigest() == obj['sha256']
    return json.loads(obj['payload'])

def mcp(ops):
    init = [{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'water-refill','version':'1'}}},{'jsonrpc':'2.0','method':'notifications/initialized'}]
    requests = [{'jsonrpc':'2.0','id':i+2,'method':'tools/call','params':{'name':'vloodx_world','arguments':dict(op=op,**args)}} for i,(op,args) in enumerate(ops)]
    out = subprocess.run([root/'build/vloodx-mcp'],input='\n'.join(map(json.dumps,init+requests))+'\n',text=True,capture_output=True,check=True,timeout=90)
    replies = {r.get('id'):r for r in map(json.loads,out.stdout.splitlines())}
    values=[]
    for req in requests:
        response=replies[req['id']]
        assert not response.get('error') and not response['result'].get('isError'), response
        values.append(response['result']['structuredContent'])
    return values

def ids(p):
    return sorted(c['id'] for c in p['cells'] if c['material']==3 and c['mode']==0)

def head(p):
    w=p['water']; return [s*256+v for s,v in zip(w['surface'],w['height_q'])]

assert enter()==0
h=restored=0
try:
    h=create(8,6,6); assert h
    ops=[('create',dict(width=8,depth=6,height=6))]
    for z in range(3):
        for y in range(6):
            for x in range(8):
                material=1 if z==0 else 3
                assert put(h,x,y,z,material)==1
                ops.append(('put',dict(x=x,y=y,z=z,material=material,compact=True)))
    assert step(h,1)==1
    ops.append(('step',dict(steps=1,compact=True)))
    assert erase(h,3,2,2)==1
    ops.append(('erase',dict(x=3,y=2,z=2,compact=True)))
    # Refresh geometry in both processes using the same native physics tick.
    assert step(h,1)==1
    ops.append(('step',dict(steps=1,compact=True)))
    before=checkpoint(h)
    ops.append(('checkpoint',{}))
    for _ in range(48):
        assert step(h,5)==1
        ops.append(('step',dict(steps=5,compact=True)))
    after=checkpoint(h)
    ops.append(('checkpoint',{}))
    result=mcp(ops)
    assert result[-50]['text'].encode()==before
    assert result[-1]['text'].encode()==after
    a,b=payload(before),payload(after)
    assert ids(a)==ids(b) and len(ids(b))==95
    heads=head(b); col=2*8+3; i=48+col
    assert max(heads)-min(heads)<=1 and heads[col]>740
    volume=sum(hh-256*(bed-1) for hh,bed in zip(heads,b['water']['bed']) if bed)
    assert volume==len(ids(b))*256
    assert sum(b['water']['height_q'])==0
    assert b['cells'][i]['id']==a['cells'][i]['id'] and b['cells'][i]['material']==3 and b['cells'][i+48]['material']==0
    px=(u64*(640*480))()
    assert render(h,640,480,0,1,1000,0,0,0,px,len(px))==len(px)
    owner=(i+1)*4
    count=sum((p>>24)==owner for p in px)
    assert count>0
    restored=load((u8*len(after)).from_buffer_copy(after),len(after)); assert restored
    assert checkpoint(restored)==after
    for s in [5,5,5,1]:
        assert step(h,s)==1 and step(restored,s)==1
    continued=checkpoint(h); assert checkpoint(restored)==continued
    fresh=mcp([('restore_checkpoint',dict(text=after.decode(),compact=True)),('step',dict(steps=5,compact=True)),('step',dict(steps=5,compact=True)),('step',dict(steps=5,compact=True)),('step',dict(steps=1,compact=True)),('checkpoint',{})])
    assert fresh[-1]['text'].encode()==continued
    print(json.dumps(dict(before_head_q=head(a)[col],after_head_q=heads[col],min_head_q=min(heads),max_head_q=max(heads),surviving_ids=len(ids(b)),actual_column_volume_q=volume,volume_balance_q=sum(b['water']['height_q']),owner_native_top_pixels=count,checkpoint_sha256=hashlib.sha256(after).hexdigest(),resumed_sha256=hashlib.sha256(continued).hexdigest(),c_mcp_exact=True),sort_keys=True))
finally:
    if restored: assert destroy(restored)==1
    if h: assert destroy(h)==1
    leave()

#!/usr/bin/env python3
"""Actual native material metadata + per-solver admission parity (C and MCP)."""
import ctypes as C,json,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
buf=C.POINTER(C.c_uint8)
def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',C.c_int32);leave=bind('blood_thread_leave',None)
catalog=bind('vloodx_material_catalog',C.c_uint64,buf,C.c_size_t)
profile=bind('vloodx_material_profile',C.c_uint64,C.c_uint32,buf,C.c_size_t)
def packet(fn,*a):
    n=fn(*a,None,0);assert 0<n<65536
    out=(C.c_uint8*n)();assert fn(*a,out,n)==n
    return json.loads(bytes(out))
p=subprocess.Popen([str(root/'build/vloodx-mcp')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
seq=0
def request(method,params):
    global seq;seq+=1
    p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=seq,method=method,params=params))+'\n');p.stdin.flush()
    while True:
        line=p.stdout.readline();assert line
        r=json.loads(line)
        if r.get('id')==seq:return r['result']
def call(tool,op,**kw):
    r=request('tools/call',dict(name=tool,arguments=dict(op=op,**kw)))
    assert not r.get('isError'),r
    return r['structuredContent']
assert enter()==0
try:
    request('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='material-catalog',version='1')))
    values=packet(catalog);assert values==call('vloodx_materials','list') and len(values['materials'])==28
    for m in values['materials']:
        assert packet(profile,m['id'])==m==call('vloodx_materials','get',id=m['id'])
    assert profile(29,None,0)==0 and profile(65536,None,0)==0
    def w(op,**kw):return call('vloodx_world',op,**kw)
    w('create',width=12,depth=12,height=12);w('configure_grid',edge_dmm=1000,gravity_mm=9810)
    for i,mid in enumerate((26,27,28)):w('put',x=3+i*2,y=3,z=0,material=mid)
    w('resize_blocks',edge_dmm=1000)
    for i,mid in enumerate((26,27,28)):
        m=packet(profile,mid);b=w('cube_inspect',index=i)
        assert b['density_kg_m3']==m['dry_bulk_density_kg_m3'] and abs(b['mass_kg']-m['dry_bulk_density_kg_m3']*.001)<1e-9
    print('PASS all 28 catalogue views C/MCP parity and actual native aluminum/copper/gypsum collider mass')
finally:leave();p.stdin.close();p.terminate();p.wait(timeout=10)

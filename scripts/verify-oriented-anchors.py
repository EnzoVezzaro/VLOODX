#!/usr/bin/env python3
"""Native C/MCP local anchor parity, invalid input and fresh restart."""
import ctypes as C
import hashlib
import json
import pathlib
import subprocess
import sys
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u64,u32,i32,f64,sz=C.c_uint64,C.c_uint32,C.c_int32,C.c_double,C.c_size_t
buf=C.POINTER(C.c_uint8); ds=C.POINTER(f64)
def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
create=bind('vloodx_world_create',u64,u32,u32,u32)
cfg=bind('vloodx_world_configure_grid',u32,u64,u32,u32)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
migrate=bind('vloodx_world_migrate_oriented',u32,u64,u32)
caps=bind('vloodx_sdk_capabilities',u64)
def packet(fn,*a):
    n=fn(*a,None,0);assert 0<n<16777216
    out=(C.c_uint8*n)();assert fn(*a,out,n)==n
    return bytes(out)
class MCP:
    def __init__(self):
        self.p=subprocess.Popen([str(root/'build/vloodx-mcp')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.seq=0
        self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='anchor-parity',version='1')))
    def req(self,method,params):
        self.seq+=1
        self.p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=self.seq,method=method,params=params))+'\n');self.p.stdin.flush()
        while True:
            line=self.p.stdout.readline();assert line
            r=json.loads(line)
            if r.get('id')==self.seq:return r['result']
    def call(self,name,op,expect=True,**kw):
        r=self.req('tools/call',dict(name=name,arguments=dict(op=op,**kw)))
        assert bool(r.get('isError'))!=expect,r
        return r.get('structuredContent')
    def close(self):
        self.p.stdin.close();self.p.terminate();self.p.wait(timeout=10)
def xyz(x,y,z):return dict(x=x,y=y,z=z)
def run(owning):
    pre='vloodx_world_owned_oriented_' if owning else 'vloodx_oriented_'
    world='vloodx_world_' if owning else pre
    tool='vloodx_world' if owning else 'vloodx_oriented'
    op='owned_oriented_' if owning else ''
    add=bind(pre+'anchor_add',u32,u64,u64,u64,u64,ds,sz,f64,f64)
    inspect=bind(pre+'anchor_inspect',u64,u64,u64,buf,sz)
    dist=bind(pre+'distance_inspect',u64,u64,u64,buf,sz)
    unlink=bind(pre+'distance_remove',u32,u64,u64)
    pin=bind(pre+'pin',u32,u64,u64,u32)
    snap=bind(pre+'snapshot',u64,u64,buf,sz)
    save=bind(world+'save_checkpoint',u64,u64,buf,sz)
    load=bind(world+'load_checkpoint',u64,buf,sz)
    destroy=bind(world+'destroy',u32,u64)
    step=bind(world+'step',u32,u64,u32)
    m=MCP();fresh=None;h=other=0
    try:
        listing=m.req('tools/list',{})
        schema=next(t['inputSchema'] for t in listing['tools'] if t['name']==tool)
        assert op+'anchor_add' in schema['properties']['op']['enum']
        assert schema['properties']['first_local']['required']==['x','y','z']
        if owning:
            h=create(16,16,16);assert h and cfg(h,1000,9810)==1
            m.call(tool,'create',width=16,depth=16,height=16);m.call(tool,'configure_grid',edge_dmm=1000,gravity_mm=9810)
            for x,y,z in ((6,5,10),(5,5,6)):
                assert put(h,x,y,z,4)==1;m.call(tool,'put',x=x,y=y,z=z,material=4)
            local=(f64*6)(0,0,0,.04,0,0);rest=.404
            assert add(h,9,1,2,local,6,rest,.0001)==0
            assert migrate(h,0)==1;m.call(tool,'migrate_oriented',allow_open_sides=False)
            s=json.loads(packet(snap,h))['state']['bodies']
            fixed=next(b['id'] for b in s if b['position']['z']>.8)
            moving=next(b['id'] for b in s if b['position']['z']<.8)
            assert m.call(tool,'world_contract')['operations']&131072
        else:
            native_create=bind('vloodx_oriented_create',u64,f64,f64,f64,u32)
            native_add=bind('vloodx_oriented_add',u32,u64,u64,ds,sz,u32)
            h=native_create(0,0,-9.81,1);assert h
            m.call(tool,'create',gravity=9.81,floor=True)
            for id,x,z in ((11,1.1,2.),(12,1.,1.5)):
                values=(f64*19)(x,1,z,0,0,0,.1,.1,.1,1000,1,0,0,0,0,0,0,.4,0)
                assert native_add(h,id,values,19,0)==1
                m.call(tool,'add',id=id,x=x,y=1,z=z,hx=.1,hy=.1,hz=.1,density=1000,axis_x=1,axis_y=0,axis_z=0,angle=0,friction=.4,restitution=0)
            fixed,moving=11,12
            local=(f64*6)(0,0,0,.1,0,0);rest=.5
        assert pin(h,fixed,1)==1
        m.call(tool,op+'pin',id=fixed,**({'pinned':True} if owning else {'fixed':True}))
        args=dict(id=9,first_id=fixed,second_id=moving,first_local=xyz(*local[:3]),second_local=xyz(*local[3:]),rest_m=rest,compliance_m_per_n=.0001)
        assert add(h,9,fixed,moving,local,6,rest,.0001)==1
        m.call(tool,op+'anchor_add',**args)
        initial=packet(save,h)
        cp_op='checkpoint'
        assert initial==m.call(tool,cp_op)['text'].encode()
        bad=(f64*6)(0,0,0,8,0,0)
        assert add(h,10,fixed,moving,bad,6,rest,.0001)==0
        assert add(h,10,fixed,moving,local,5,rest,.0001)==0
        assert add(h,9,fixed,moving,local,6,rest,.0001)==0
        assert pin(h,moving,1)==0
        m.call(tool,op+'anchor_add',expect=False,**dict(args,id=10,second_local=xyz(8,0,0)))
        m.call(tool,op+'anchor_add',expect=False,**{k:v for k,v in args.items() if k!='second_local'})
        m.call(tool,op+'pin',expect=False,id=moving,**({'pinned':True} if owning else {'fixed':True}))
        assert initial==packet(save,h)==m.call(tool,cp_op)['text'].encode()
        short=(C.c_uint8*8)(*[127]*8)
        wanted=inspect(h,9,None,0);assert wanted>8
        assert inspect(h,9,short,8)==wanted and bytes(short)==b'\x7f'*8
        assert inspect(h,42,short,8)==0 and bytes(short)==b'\x7f'*8
        for _ in range(12):
            assert step(h,5)==(1 if owning else 5)
            m.call(tool,'step',steps=5,**({'compact':True} if owning else {}))
        a=json.loads(packet(inspect,h,9))
        assert a==m.call(tool,op+'anchor_inspect',id=9)
        assert a['distance']==json.loads(packet(dist,h,9))
        assert a['second_local']==args['second_local'] and a['second_world']!=a['second_local']
        s=json.loads(packet(snap,h));assert s==m.call(tool,op+'snapshot')
        body=next(b for b in (s['state'] if owning else s)['bodies'] if b['id']==moving)
        assert abs(body['orientation']['y'])>1e-4
        cp=packet(save,h);assert cp==m.call(tool,cp_op)['text'].encode()
        data=(C.c_uint8*len(cp)).from_buffer_copy(cp);other=load(data,len(cp));assert other
        fresh=MCP();restore='restore_checkpoint' if owning else 'restore'
        fresh.call(tool,restore,text=cp.decode())
        for _ in range(12):
            assert step(h,5)==step(other,5)==(1 if owning else 5)
            m.call(tool,'step',steps=5,**({'compact':True} if owning else {}))
            fresh.call(tool,'step',steps=5,**({'compact':True} if owning else {}))
        cp=packet(save,h)
        assert cp==packet(save,other)==m.call(tool,cp_op)['text'].encode()==fresh.call(tool,cp_op)['text'].encode()
        assert unlink(h,9)==1;m.call(tool,op+'distance_remove',id=9)
        assert packet(save,h)==m.call(tool,cp_op)['text'].encode()
        print(('owning' if owning else 'standalone')+' native anchor C/MCP exact parity, SHA256 '+hashlib.sha256(cp).hexdigest())
    finally:
        if fresh:fresh.close()
        m.close()
        if other:assert destroy(other)==1
        if h:assert destroy(h)==1
assert enter()==0
try:
    assert caps()&(1<<30)
    run(False);run(True)
finally:leave()

#!/usr/bin/env python3
"""Native C/MCP angular constraint state, rejection and exact restart."""
import ctypes as C,hashlib,json,math,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u64,u32,i32,f64,sz=C.c_uint64,C.c_uint32,C.c_int32,C.c_double,C.c_size_t
buf=C.POINTER(C.c_uint8);ds=C.POINTER(f64)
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
def load_packet(fn,text):
    a=(C.c_uint8*len(text)).from_buffer_copy(text);return fn(a,len(text))
class MCP:
    def __init__(self):
        self.p=subprocess.Popen([str(root/'build/vloodx-mcp')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.seq=0
        self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='angular-parity',version='1')))
    def req(self,method,params):
        self.seq+=1;self.p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=self.seq,method=method,params=params))+'\n');self.p.stdin.flush()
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
    add=bind(pre+'angular_limit_add',u32,u64,u64,u64,u64,ds,sz,f64,f64)
    remove=bind(pre+'angular_limit_remove',u32,u64,u64)
    report=bind(pre+'angular_report',u64,u64,buf,sz)
    inspect=bind(pre+'angular_limit_inspect',u64,u64,u64,buf,sz)
    link=bind(pre+'distance_add',u32,u64,u64,u64,u64,f64,f64)
    rule=bind(pre+'link_limit_set',u32,u64,u64,f64,f64)
    pin=bind(pre+'pin',u32,u64,u64,u32)
    snap=bind(pre+'snapshot',u64,u64,buf,sz)
    save=bind(world+'save_checkpoint',u64,u64,buf,sz)
    load=bind(world+'load_checkpoint',u64,buf,sz)
    destroy=bind(world+'destroy',u32,u64)
    step=bind(world+'step',u32,u64,u32)
    restore='restore_checkpoint' if owning else 'restore'
    def state(h):return json.loads(packet(snap,h))
    def bodies(h):
        s=state(h);return (s['state'] if owning else s)['bodies']
    m=MCP();fresh=None;h=other=0
    try:
        schema=next(t['inputSchema'] for t in m.req('tools/list',{})['tools'] if t['name']==tool)
        assert op+'angular_limit_add' in schema['properties']['op']['enum']
        assert op+'angular_report' in schema['properties']['op']['enum']
        a=(1.,0.,0.);b=(math.cos(.201),math.sin(.201),0.)
        axes=(f64*6)(*a,*b)
        if owning:
            h=create(16,16,16);assert h and cfg(h,1000,9810)==1
            m.call(tool,'create',width=16,depth=16,height=16);m.call(tool,'configure_grid',edge_dmm=1000,gravity_mm=9810)
            for z in (10,6):
                assert put(h,5,5,z,4)==1;m.call(tool,'put',x=5,y=5,z=z,material=4)
            assert report(h,None,0)==0 and add(h,10,1,2,axes,6,.2,.001)==0
            assert migrate(h,0)==1;m.call(tool,'migrate_oriented',allow_open_sides=False)
            fixed=next(b['id'] for b in bodies(h) if b['position']['z']>.8)
            moving=next(b['id'] for b in bodies(h) if b['position']['z']<.8)
            rest=.4
            assert m.call(tool,'world_contract')['operations']&524288
        else:
            new=bind('vloodx_oriented_create',u64,f64,f64,f64,u32)
            add_body=bind('vloodx_oriented_add',u32,u64,u64,ds,sz,u32)
            h=new(0,0,-0.0,0);assert h
            m.call(tool,'create',gravity=0,floor=False)
            for id,x in ((11,.5),(12,1.5)):
                vals=(f64*19)(x,1,1,0,0,0,.1,.1,.1,1000,1,0,0,0,0,0,0,.4,0)
                assert add_body(h,id,vals,19,0)==1
                m.call(tool,'add',id=id,x=x,y=1,z=1,hx=.1,hy=.1,hz=.1,density=1000,friction=.4)
            fixed,moving,rest=11,12,1.
        assert pin(h,fixed,1)==1;m.call(tool,op+'pin',id=fixed,**({'pinned':True} if owning else {'fixed':True}))
        # Keep actual existing compliant connector and tensile-limit metadata.
        assert link(h,9,fixed,moving,rest,.002)==1
        m.call(tool,op+'distance_add',id=9,first_id=fixed,second_id=moving,rest_m=rest,compliance_m_per_n=.002)
        assert rule(h,9,10,1e12)==1
        m.call(tool,op+'link_limit_set',id=9,tensile_strain_limit=10,tensile_force_limit_n=1e12)
        legacy=packet(save,h);assert legacy==m.call(tool,'checkpoint')['text'].encode()
        args=dict(id=10,first_id=fixed,second_id=moving,first_local=xyz(*a),second_local=xyz(*b),max_angle_rad=.2,compliance_rad_per_nm=.001)
        assert add(h,10,fixed,moving,axes,6,.2,.001)==1;m.call(tool,op+'angular_limit_add',**args)
        assert remove(h,10)==1;m.call(tool,op+'angular_limit_remove',id=10)
        assert legacy==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        # Singular antiparallel axes are admitted as a row, but the actual
        # step rejects transactionally without selecting an arbitrary axis.
        bad=(f64*6)(1,0,0,-1,0,0)
        assert add(h,10,fixed,moving,bad,6,.2,0)==1
        m.call(tool,op+'angular_limit_add',**dict(args,second_local=xyz(-1,0,0),compliance_rad_per_nm=0))
        rejected=packet(save,h)
        assert step(h,1)==0;m.call(tool,'step',expect=False,steps=1)
        assert rejected==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        assert remove(h,10)==1;m.call(tool,op+'angular_limit_remove',id=10)
        assert legacy==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        assert add(h,10,fixed,moving,axes,6,.2,.001)==1;m.call(tool,op+'angular_limit_add',**args)
        active=packet(save,h)
        assert add(h,10,fixed,moving,axes,6,.2,.001)==0 and add(h,11,fixed,moving,axes,5,.2,.001)==0
        nonunit=(f64*6)(2,0,0,*b)
        assert add(h,11,fixed,moving,nonunit,6,.2,.001)==0 and remove(h,99)==0
        m.call(tool,op+'angular_limit_add',expect=False,**dict(args,id=11,first_local=xyz(2,0,0)))
        m.call(tool,op+'angular_limit_add',expect=False,**{k:v for k,v in args.items() if k!='compliance_rad_per_nm'})
        m.call(tool,op+'angular_limit_remove',expect=False,id=99)
        assert active==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        assert step(h,1)==1;m.call(tool,'step',steps=1)
        s=json.loads(packet(inspect,h,10));assert s==m.call(tool,op+'angular_limit_inspect',id=10)
        assert s['resisting_torque_nm']>0 and s['residual_rad']<1e-9
        assert s['first_local']==xyz(*a) and s['second_local']==xyz(*b)
        p=next(b for b in bodies(h) if b['id']==moving)
        assert p['angular_momentum']['z']<0
        assert state(h)==m.call(tool,op+'snapshot')
        r=json.loads(packet(report,h));assert r==m.call(tool,op+'angular_report')
        assert r['elastic_energy_j']>0 and len(r['limits'])==1
        short=(C.c_uint8*8)(*[127]*8);n=inspect(h,10,None,0)
        assert n>8 and inspect(h,10,short,8)==n and bytes(short)==b'\x7f'*8
        assert inspect(h,99,short,8)==0 and bytes(short)==b'\x7f'*8
        cp=packet(save,h);other=load_packet(load,cp);assert other
        fresh=MCP();fresh.call(tool,restore,text=cp.decode())
        for _ in range(12):
            assert step(h,5)==step(other,5)==(1 if owning else 5)
            m.call(tool,'step',steps=5,**({'compact':True} if owning else {}))
            fresh.call(tool,'step',steps=5,**({'compact':True} if owning else {}))
        cp=packet(save,h)
        assert cp==packet(save,other)==m.call(tool,'checkpoint')['text'].encode()==fresh.call(tool,'checkpoint')['text'].encode()
        assert remove(h,10)==1;m.call(tool,op+'angular_limit_remove',id=10)
        assert packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        assert m.call(tool,op+'failure_report')['active_limits'][0]['id']==9
        assert len(bodies(h))==2
        print(('owning' if owning else 'standalone')+' native angular cone C/MCP PASS SHA256 '+hashlib.sha256(cp).hexdigest())
    finally:
        if fresh:fresh.close()
        m.close()
        for handle in (other,h):
            if handle:assert destroy(handle)==1
assert enter()==0
try:
    assert caps()&(1<<34)
    run(False);run(True)
finally:leave()

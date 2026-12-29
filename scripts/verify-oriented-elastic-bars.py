#!/usr/bin/env python3
"""Actual native material profiles, axial bar C/MCP parity and atomic admission."""
import ctypes as C,hashlib,json,pathlib,subprocess,sys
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
profile=bind('vloodx_material_axial_elastic_profile',u64,u32,buf,sz)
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
        self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='elastic-bar-parity',version='1')))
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
def run(owning):
    pre='vloodx_world_owned_oriented_' if owning else 'vloodx_oriented_'
    world='vloodx_world_' if owning else pre
    tool='vloodx_world' if owning else 'vloodx_oriented'
    op='owned_oriented_' if owning else ''
    add=bind(pre+'elastic_bar_add',u32,u64,u64,u64,u64,*(() if owning else (u32,)),f64,f64)
    remove=bind(pre+'elastic_bar_remove',u32,u64,u64)
    report=bind(pre+'elastic_bar_report',u64,u64,buf,sz)
    inspect=bind(pre+'elastic_bar_inspect',u64,u64,u64,buf,sz)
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
    def addbar(h,id,first,second,area,rest):
        return add(h,id,first,second,*(() if owning else (12,)),area,rest)
    m=MCP();fresh=None;h=other=0
    try:
        schema=next(t['inputSchema'] for t in m.req('tools/list',{})['tools'] if t['name']==tool)
        assert op+'elastic_bar_add' in schema['properties']['op']['enum']
        if not owning:
            for material,e in ((1,50e9),(12,10e9),(20,200e9),(25,70e9)):
                p=json.loads(packet(profile,material));assert p==m.call('vloodx_materials','axial_elastic_profile',id=material)
                assert p['young_pa']==e and p['maximum_abs_strain']==1e-4 and p['version']==1
            short=(C.c_uint8*8)(*[127]*8)
            assert profile(8,short,8)==0 and bytes(short)==b'\x7f'*8
            m.call('vloodx_materials','axial_elastic_profile',expect=False,id=8)
        if owning:
            h=create(16,16,16);assert h and cfg(h,1000,9810)==1
            m.call(tool,'create',width=16,depth=16,height=16);m.call(tool,'configure_grid',edge_dmm=1000,gravity_mm=9810)
            for x,y,z,material in [(5,5,10,20),(5,5,6,20),(9,9,10,25)]:
                assert put(h,x,y,z,material)==1;m.call(tool,'put',x=x,y=y,z=z,material=material)
            assert report(h,None,0)==0 and addbar(h,10,1,2,.00002,.4)==0
            assert migrate(h,0)==1;m.call(tool,'migrate_oriented',allow_open_sides=False)
            fixed,moving,rest,area=1,2,.4,.00002
            e=200e9
            assert m.call(tool,'world_contract')['operations']&1048576
        else:
            new=bind('vloodx_oriented_create',u64,f64,f64,f64,u32)
            add_body=bind('vloodx_oriented_add',u32,u64,u64,ds,sz,u32)
            h=new(0,0,-9.81,1);assert h
            m.call(tool,'create',gravity=9.81,floor=True)
            for id,z in ((11,1.5),(12,1.0)):
                vals=(f64*19)(1,1,z,0,0,0,.05,.05,.05,600,1,0,0,0,0,0,0,.4,0)
                assert add_body(h,id,vals,19,0)==1
                m.call(tool,'add',id=id,x=1,y=1,z=z,hx=.05,hy=.05,hz=.05,density=600,friction=.4)
            fixed,moving,rest,area=11,12,.5,.00002
            e=10e9
        assert pin(h,fixed,1)==1;m.call(tool,op+'pin',id=fixed,**({'pinned':True} if owning else {'fixed':True}))
        legacy=packet(save,h);assert legacy==m.call(tool,'checkpoint')['text'].encode()
        args=dict(id=10,first_id=fixed,second_id=moving,area_m2=area,rest_m=rest)
        if not owning:args['material']=12
        # Reject unsupported owner mismatch or standalone material, impossible section and excessive initial strain.
        if owning:
            assert addbar(h,10,fixed,3,area,rest)==0
            m.call(tool,op+'elastic_bar_add',expect=False,**dict(args,second_id=3))
        else:
            assert add(h,10,fixed,moving,8,area,rest)==0
            m.call(tool,op+'elastic_bar_add',expect=False,**dict(args,material=8))
        assert addbar(h,10,fixed,moving,.1,rest)==0
        assert addbar(h,10,fixed,moving,area,rest-.01)==0
        m.call(tool,op+'elastic_bar_add',expect=False,**dict(args,area_m2=.1))
        m.call(tool,op+'elastic_bar_add',expect=False,**dict(args,rest_m=rest-.01))
        assert legacy==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        # Weak but valid material geometry is below qualified strain after gravity prediction.
        # The actual candidate must reject; no matter or model clock movement.
        assert addbar(h,10,fixed,moving,1e-8,rest)==1
        m.call(tool,op+'elastic_bar_add',**dict(args,area_m2=1e-8))
        weak=packet(save,h)
        assert step(h,1)==0;m.call(tool,'step',expect=False,steps=1)
        assert weak==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        assert remove(h,10)==1;m.call(tool,op+'elastic_bar_remove',id=10)
        assert legacy==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        assert addbar(h,10,fixed,moving,area,rest)==1;m.call(tool,op+'elastic_bar_add',**args)
        initial=packet(save,h)
        assert initial==m.call(tool,'checkpoint')['text'].encode()
        assert addbar(h,10,fixed,moving,area,rest)==0 and remove(h,99)==0 and rule(h,10,.1,1)==0
        m.call(tool,op+'elastic_bar_add',expect=False,**args)
        m.call(tool,op+'elastic_bar_add',expect=False,**{k:v for k,v in args.items() if k!='area_m2'})
        m.call(tool,op+'elastic_bar_remove',expect=False,id=99)
        m.call(tool,op+'link_limit_set',expect=False,id=10,tensile_strain_limit=.1,tensile_force_limit_n=1)
        assert initial==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        assert step(h,1)==1;m.call(tool,'step',steps=1)
        s=json.loads(packet(inspect,h,10));assert s==m.call(tool,op+'elastic_bar_inspect',id=10)
        assert s['young_pa']==e and s['axial_strain']>0
        assert abs(s['axial_stress_pa']-e*s['axial_strain'])<1e-9
        assert abs(s['axial_force_n']-area*s['axial_stress_pa'])<1e-9
        assert abs(s['elastic_energy_j']-.5*e*area*rest*s['axial_strain']**2)<1e-12
        assert abs(s['elastic_energy_j']-s['distance']['elastic_energy_j'])<1e-12
        r=json.loads(packet(report,h));assert r==m.call(tool,op+'elastic_bar_report')
        assert r['bars'][0]==s and r['elastic_energy_j']==s['elastic_energy_j']
        short=(C.c_uint8*8)(*[127]*8)
        assert inspect(h,10,short,8)>8 and bytes(short)==b'\x7f'*8
        assert inspect(h,99,short,8)==0 and bytes(short)==b'\x7f'*8
        cp=packet(save,h);other=load_packet(load,cp);assert other
        fresh=MCP();fresh.call(tool,restore,text=cp.decode())
        for _ in range(12):
            assert step(h,5)==step(other,5)==(1 if owning else 5)
            m.call(tool,'step',steps=5,**({'compact':True} if owning else {}));fresh.call(tool,'step',steps=5,**({'compact':True} if owning else {}))
        cp=packet(save,h)
        assert cp==packet(save,other)==m.call(tool,'checkpoint')['text'].encode()==fresh.call(tool,'checkpoint')['text'].encode()
        assert remove(h,10)==1;m.call(tool,op+'elastic_bar_remove',id=10)
        assert packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        assert m.call(tool,op+'elastic_bar_report')['bars']==[]
        print(('owning' if owning else 'standalone')+' material elastic bar C/MCP PASS SHA256 '+hashlib.sha256(cp).hexdigest())
    finally:
        if fresh:fresh.close()
        m.close()
        for handle in (other,h):
            if handle:assert destroy(handle)==1
assert enter()==0
try:
    assert caps()&(1<<35)
    run(False);run(True)
finally:leave()

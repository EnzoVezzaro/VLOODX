#!/usr/bin/env python3
"""Ordinary native elastic connector limit parity and exact restart."""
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
        self.req('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='connector-parity',version='1')))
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
    setlimit=bind(pre+'link_limit_set',u32,u64,u64,f64,f64)
    clear=bind(pre+'link_limit_clear',u32,u64,u64)
    report=bind(pre+'failure_report',u64,u64,buf,sz)
    components=bind(pre+'bond_components_v1',u64,u64,buf,sz)
    angular_add=bind(pre+'angular_limit_add',u32,u64,u64,u64,u64,ds,sz,f64,f64)
    angular_remove=bind(pre+'angular_limit_remove',u32,u64,u64)
    distance=bind(pre+'distance_add',u32,u64,u64,u64,u64,f64,f64)
    inspect=bind(pre+'distance_inspect',u64,u64,u64,buf,sz)
    pin=bind(pre+'pin',u32,u64,u64,u32)
    snap=bind(pre+'snapshot',u64,u64,buf,sz)
    save=bind(world+'save_checkpoint',u64,u64,buf,sz)
    load=bind(world+'load_checkpoint',u64,buf,sz)
    destroy=bind(world+'destroy',u32,u64)
    step=bind(world+'step',u32,u64,u32)
    restore='restore_checkpoint' if owning else 'restore'
    def link_add(handle,id,fixed,moving,rest):
        return distance(handle,id,fixed,moving,rest,.002)
    def state(handle):return json.loads(packet(snap,handle))
    def bodies(handle):
        s=state(handle);return (s['state'] if owning else s)['bodies']
    m=MCP();fresh=None;h=control=other=0
    try:
        schema=next(t['inputSchema'] for t in m.req('tools/list',{})['tools'] if t['name']==tool)
        assert op+'link_limit_set' in schema['properties']['op']['enum']
        assert op+'failure_report' in schema['properties']['op']['enum']
        assert op+'bond_components' in schema['properties']['op']['enum']
        if owning:
            h=create(16,16,16);assert h and cfg(h,1000,9810)==1
            m.call(tool,'create',width=16,depth=16,height=16);m.call(tool,'configure_grid',edge_dmm=1000,gravity_mm=9810)
            for z in (10,6):
                assert put(h,5,5,z,4)==1;m.call(tool,'put',x=5,y=5,z=z,material=4)
            assert report(h,None,0)==0 and components(h,None,0)==0
            m.call(tool,op+'bond_components',expect=False)
            assert setlimit(h,9,.1,.1)==0
            assert migrate(h,0)==1;m.call(tool,'migrate_oriented',allow_open_sides=False)
            fixed=next(b['id'] for b in bodies(h) if b['position']['z']>.8)
            moving=next(b['id'] for b in bodies(h) if b['position']['z']<.8)
            rest=.4
            assert m.call(tool,'world_contract')['operations']&262144
        else:
            new=bind('vloodx_oriented_create',u64,f64,f64,f64,u32)
            add=bind('vloodx_oriented_add',u32,u64,u64,ds,sz,u32)
            h=new(0,0,-9.81,1);assert h
            m.call(tool,'create',gravity=9.81,floor=True)
            for id,z in ((11,1.5),(12,1.0)):
                a=(f64*19)(1,1,z,0,0,0,.05,.05,.05,1000,1,0,0,0,0,0,0,.4,0)
                assert add(h,id,a,19,0)==1
                m.call(tool,'add',id=id,x=1,y=1,z=z,hx=.05,hy=.05,hz=.05,density=1000,friction=.4)
            fixed,moving,rest=11,12,.5
        assert pin(h,fixed,1)==1;m.call(tool,op+'pin',id=fixed,**({'pinned':True} if owning else {'fixed':True}))
        assert link_add(h,9,fixed,moving,rest)==1
        m.call(tool,op+'distance_add',id=9,first_id=fixed,second_id=moving,rest_m=rest,compliance_m_per_n=.002)
        legacy=packet(save,h);assert legacy==m.call(tool,'checkpoint')['text'].encode()
        before=json.loads(packet(components,h))
        assert before==m.call(tool,op+'bond_components') and before['tick']=='0'
        assert len(before['components'])==1
        whole=before['components'][0]
        assert whole['member_ids']==[str(i) for i in sorted((fixed,moving))]
        assert whole['fixed_members']==1 and whole['mass_kg']>0 and whole['volume_m3']>0
        assert packet(save,h)==legacy
        n=components(h,None,0);short=(C.c_uint8*8)(*[127]*8)
        assert n>8 and components(h,short,8)==n and bytes(short)==b'\x7f'*8

        control=load_packet(load,legacy);assert control
        assert setlimit(h,9,.1,.1)==1
        args=dict(id=9,tensile_strain_limit=.1,tensile_force_limit_n=.1)
        m.call(tool,op+'link_limit_set',**args)
        assert clear(h,9)==1;m.call(tool,op+'link_limit_clear',id=9)
        assert legacy==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        assert setlimit(h,9,.1,.1)==1;m.call(tool,op+'link_limit_set',**args)
        active=packet(save,h)
        assert active==m.call(tool,'checkpoint')['text'].encode()
        assert setlimit(h,9,.1,.1)==0 and setlimit(h,9,float('nan'),.1)==0 and clear(h,99)==0
        m.call(tool,op+'link_limit_set',expect=False,**args)
        m.call(tool,op+'link_limit_set',expect=False,id=9,tensile_strain_limit=.1)
        m.call(tool,op+'link_limit_clear',expect=False,id=99)
        assert active==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        assert step(h,1)==step(control,1)==1;m.call(tool,'step',steps=1,**({'compact':True} if owning else {}))
        # No additional impulse, movement or deletion on the trigger tick:
        # compare actual state to identical non-failing control.
        assert state(h)==state(control)==m.call(tool,op+'snapshot')
        r=json.loads(packet(report,h));assert r==m.call(tool,op+'failure_report')
        assert len(r['failures'])==1 and r['active_limits']==[]
        e=r['failures'][0]
        assert e['tick']==1 and e['id']==9 and e['first_id']==fixed and e['second_id']==moving
        assert e['signed_force_n']>.1 and e['dissipated_elastic_j']>0
        assert r['dissipated_elastic_j']==e['dissipated_elastic_j']
        assert len(bodies(h))==2 and inspect(h,9,None,0)==0 and inspect(control,9,None,0)>0
        broken=packet(save,h)
        assert broken==m.call(tool,'checkpoint')['text'].encode()
        observed=json.loads(packet(components,h))
        assert observed==m.call(tool,op+'bond_components') and observed['tick']=='1'
        parts=observed['components']
        assert len(parts)==2 and [p['member_ids'] for p in parts]==[[str(i)] for i in sorted((fixed,moving))]
        assert sum(p['fixed_members'] for p in parts)==whole['fixed_members']
        for key in ('mass_kg','volume_m3'):
            assert abs(sum(p[key] for p in parts)-whole[key])<1e-10
        still=json.loads(packet(components,control))
        assert len(still['components'])==1 and still['components'][0]['member_ids']==whole['member_ids']
        for key in ('momentum_x_kg_m_s','momentum_y_kg_m_s','momentum_z_kg_m_s','angular_x_kg_m2_s','angular_y_kg_m2_s','angular_z_kg_m2_s','kinetic_j'):
            assert abs(sum(p[key] for p in parts)-still['components'][0][key])<1e-9
        assert packet(save,h)==broken and m.call(tool,'checkpoint')['text'].encode()==broken

        assert link_add(h,9,fixed,moving,rest)==0 and setlimit(h,9,.1,.1)==0 and clear(h,9)==0
        m.call(tool,op+'distance_add',expect=False,id=9,first_id=fixed,second_id=moving,rest_m=rest,compliance_m_per_n=.002)
        m.call(tool,op+'link_limit_clear',expect=False,id=9)
        assert broken==packet(save,h)==m.call(tool,'checkpoint')['text'].encode()
        n=report(h,None,0);short=(C.c_uint8*8)(*[127]*8)
        assert n>8 and report(h,short,8)==n and bytes(short)==b'\x7f'*8
        other=load_packet(load,broken);assert other
        fresh=MCP();fresh.call(tool,restore,text=broken.decode())
        prev=next(b for b in bodies(h) if b['id']==moving)['velocity']['z']
        assert step(h,1)==step(other,1)==1
        m.call(tool,'step',steps=1,**({'compact':True} if owning else {}))
        fresh.call(tool,'step',steps=1,**({'compact':True} if owning else {}))
        now=next(b for b in bodies(h) if b['id']==moving)['velocity']['z']
        assert abs(now-(prev-9.81/120))<1e-9
        for _ in range(12):
            assert step(h,5)==step(other,5)==(1 if owning else 5)
            m.call(tool,'step',steps=5,**({'compact':True} if owning else {}))
            fresh.call(tool,'step',steps=5,**({'compact':True} if owning else {}))
        cp=packet(save,h)
        assert cp==packet(save,other)==m.call(tool,'checkpoint')['text'].encode()==fresh.call(tool,'checkpoint')['text'].encode()
        assert packet(report,h)==packet(report,other)
        end=json.loads(packet(components,h))
        assert end==json.loads(packet(components,other))==m.call(tool,op+'bond_components')==fresh.call(tool,op+'bond_components')
        # Angular-only coupling prevents a complete center-link graph claim.
        axes=(f64*6)(1,0,0,1,0,0)
        assert angular_add(h,10,fixed,moving,axes,6,.3,.001)==1
        m.call(tool,op+'angular_limit_add',id=10,first_id=fixed,second_id=moving,first_local=dict(x=1,y=0,z=0),second_local=dict(x=1,y=0,z=0),max_angle_rad=.3,compliance_rad_per_nm=.001)
        limited=packet(save,h)
        assert limited==m.call(tool,'checkpoint')['text'].encode()
        assert components(h,None,0)==0
        m.call(tool,op+'bond_components',expect=False)
        assert packet(save,h)==limited and m.call(tool,'checkpoint')['text'].encode()==limited
        assert angular_remove(h,10)==1
        m.call(tool,op+'angular_limit_remove',id=10)
        assert json.loads(packet(components,h))==m.call(tool,op+'bond_components')==end

        assert len(bodies(h))==2
        print(('owning' if owning else 'standalone')+' native ordinary connector C/MCP PASS mass_kg='+str(whole['mass_kg'])+' -> '+str([p['mass_kg'] for p in parts])+' SHA256 '+hashlib.sha256(cp).hexdigest())
    finally:
        if fresh:fresh.close()
        m.close()
        for handle in (other,control,h):
            if handle:assert destroy(handle)==1
assert enter()==0
try:
    assert caps()&(1<<33)
    run(False);run(True)
finally:leave()

#!/usr/bin/env python3
"""Actual native same-world isolated vertical hydrostatic owner: C/MCP/CLI."""
import ctypes as C
import hashlib,json,pathlib,subprocess,sys,threading
root=pathlib.Path(__file__).resolve().parents[1]
lib=C.CDLL(str(root/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so')))
u32,u64,i32,f64=C.c_uint32,C.c_uint64,C.c_int32,C.c_double
ptr=C.POINTER(C.c_uint8);sz=C.c_size_t
def bind(n,r,*a):
    f=getattr(lib,n);f.restype=r;f.argtypes=a;return f
enter=bind('blood_thread_enter',i32);leave=bind('blood_thread_leave',None)
cap=bind('vloodx_sdk_capabilities',u64)
ctx=bind('vloodx_session_create',u64,u32,u64);close=bind('vloodx_session_destroy',u32,u64);release=bind('vloodx_session_release',u32,u64,u64)
pool=bind('vloodx_session_shallow_hydrostatic_pool_create',u64,u64,u32)
old_pool=bind('vloodx_session_shallow_pool_create',u64,u64,u32)
body=bind('vloodx_world_shallow_hydrostatic_body',u64,u64,ptr,sz)
snapshot=bind('vloodx_world_shallow_snapshot',u64,u64,ptr,sz)
cell=bind('vloodx_world_shallow_cell',u64,u64,u64,u64,u64,ptr,sz)
pick=bind('vloodx_world_shallow_pick',u64,u64,*([f64]*7),ptr,sz)
report=bind('vloodx_world_shallow_report',u64,u64,ptr,sz)
remove=bind('vloodx_world_shallow_remove_water',u32,u64,u64,u64,u64)
lift=bind('vloodx_world_shallow_lift_static',u32,u64,u64,u64,u64,u64,u64)
put=bind('vloodx_world_put',u32,u64,i32,i32,i32,u32)
resize=bind('vloodx_world_resize_blocks',u32,u64,u32)
step=bind('vloodx_world_step',u32,u64,u32)
checkpoint=bind('vloodx_world_save_checkpoint',u64,u64,ptr,sz)
load=bind('vloodx_session_world_load',u64,u64,ptr,sz)
stats=bind('vloodx_session_stats',u64,u64,C.POINTER(u64),sz)
contract=bind('vloodx_world_contract',u64,u64,C.POINTER(u64),sz)
render=bind('vloodx_world_render_pixels',u64,u64,u32,u32,u32,u32,u32,i32,i32,u32,C.POINTER(u64),sz)
def arg(t):
    b=t.encode() if isinstance(t,str) else t
    return (C.c_uint8*len(b)).from_buffer_copy(b),len(b)
def get(fn,*a):
    n=fn(*a,None,0);assert 0<n<=16777216,(fn.__name__,n)
    b=(C.c_uint8*n)();assert fn(*a,b,n)==n;return bytes(b)
def obj(fn,*a):return json.loads(get(fn,*a))
def ledger(h):
    b=(u64*4)();assert stats(h,b,4)==4;return tuple(b)
def ccontract(h):
    b=(u64*8)();assert contract(h,b,8)==8
    return dict(zip(('kind','operations','native_hz','tick','matter_count','grid_cells','solid_body_limit','liquid_parcel_limit'),b))
def ticks(h,n):
    while n:
        k=min(n,5);assert step(h,k)==1;n-=k
def native_frame(h,turn=0):
    count=320*240;px=(u64*count)()
    assert render(h,320,240,turn,1,1000,0,0,1,px,count)==count;return list(px)
def decode(f):
    text=f['pixels'];assert not f['delta'] and len(text)%9==0
    def word(i):return sum((ord(text[i+j])-48)<<(6*j) for j in range(4))
    out=[]
    for i in range(0,len(text),9):out.extend([(word(i+5)<<24)|word(i+1)]*(ord(text[i])-47))
    assert len(out)==320*240;return out
def sha(x):return hashlib.sha256(x).hexdigest()
def cli(req,ok=True):
    r=subprocess.run([root/'build/vloodx','world'],input=json.dumps(req),capture_output=True,text=True,timeout=120)
    if ok:assert r.returncode==0 and not r.stderr,(r.returncode,r.stderr);return json.loads(r.stdout)
    assert r.returncode==2 and not r.stdout,(r.returncode,r.stdout[:100],r.stderr);return json.loads(r.stderr)
class MCP:
    def __enter__(self):
        self.p=subprocess.Popen([root/'build/vloodx-mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.i=0;self.req('initialize',dict(protocolVersion='2025-11-25',capabilities={},clientInfo=dict(name='hydrostatic-native',version='1')));return self
    def __exit__(self,*_):
        self.p.stdin.close();self.p.terminate();self.p.wait(timeout=10)
    def req(self,m,p):
        self.i+=1;self.p.stdin.write(json.dumps(dict(jsonrpc='2.0',id=self.i,method=m,params=p))+'\n');self.p.stdin.flush()
        while True:
            line=self.p.stdout.readline();assert line
            r=json.loads(line)
            if r.get('id')==self.i:return r
    def call(self,tool,op=None,ok=True,**a):
        args=dict(op=op,**a) if op is not None else a
        r=self.req('tools/call',dict(name=tool,arguments=args));err=bool(r.get('error') or r.get('result',{}).get('isError'))
        assert err!=ok,(op,str(r)[:1000]);return r.get('result',{}).get('structuredContent')
    def w(self,op,ok=True,**a):return self.call('vloodx_world',op,ok,**a)
    def ticks(self,n):
        while n:
            k=min(n,5);self.w('step',steps=k,compact=True);n-=k

ray=(.25,.25,.45,0.,0.,-1.,1.)
water_ray=(.205,.205,.45,0.,0.,-1.,1.)
def rayargs(p):
    return dict(zip(('origin_x_m','origin_y_m','origin_z_m','direction_x','direction_y','direction_z','limit_m'),p))
assert enter()==0
h=small=h2=0
try:
    assert cap()==(1<<40)-1
    small=ctx(1,136000);assert small and pool(small,0)==0 and pool(small,4)==0
    assert ledger(small)==(0,1,0,136000)
    old=old_pool(small,0);assert old and body(old,None,0)==0
    assert close(small)==1;small=0
    h=ctx(1,1048576);assert h
    for case in range(4):
        w=pool(h,case);assert w and ledger(h)==(1,1,136001,1048576)
        start=obj(body,w);identity=start['physics']['id'];owner=start['frame_owner_index']
        assert identity==34 and owner==126
        cc=ccontract(w);assert cc['kind']==7 and cc['operations']==((1<<21)|(1<<24)|(1<<4)|(1<<8)) and cc['native_hz']==120 and cc['tick']==0
        initial=get(checkpoint,w)
        with MCP() as m:
            tools=m.req('tools/list',{})['result']['tools'];schema=next(t['inputSchema'] for t in tools if t['name']=='vloodx_world')
            assert {'shallow_create_hydrostatic_pool','shallow_hydrostatic_body'}<=set(schema['properties']['op']['enum'])
            assert len(tools)==17 and any(t['name']=='vloodx_seeded' for t in tools) and len(schema['properties']['op']['enum'])==94
            assert 'owned_oriented_bond_components' in schema['properties']['op']['enum']
            assert schema['properties']['hydrostatic_case_id']['minimum']==0 and schema['properties']['hydrostatic_case_id']['maximum']==3
            assert schema['properties']['grid_cells']['maxItems']==512
            assert 'kind7' in next(c['limit'] for c in m.call('vloodx_capabilities')['tools'] if c['tool']=='vloodx_world')
            empty=m.w('checkpoint')['text'];clock=m.w('clock_inspect')
            for kw in ({},dict(hydrostatic_case_id=None),dict(hydrostatic_case_id=4)):
                m.w('shallow_create_hydrostatic_pool',False,**kw)
                assert m.w('checkpoint')['text']==empty and m.w('clock_inspect')==clock
            wrongs=[dict(grid_cells=[dict(x=0,y=0,z=1,material=1)]),dict(expected_grid_tick='0'),
                    dict(expected_grid_next_id='1'),dict(expected_grid_profile=dict(width=16,depth=16,height=16,edge_dmm=2500)),
                    dict(grid_cells=None),dict(expected_grid_tick=None),dict(expected_grid_next_id=None),dict(expected_grid_profile=None),
                    dict(obstacle=False),dict(obstacle=None),
                    dict(perspective=dict(width=3,height=3,origin_x_m=0.,origin_y_m=.875,origin_z_m=.875,forward_x=1.,forward_y=0.,forward_z=0.,up_x=0.,up_y=0.,up_z=1.,vertical_fov_deg=60.,near_m=0.,far_m=4.)),
                    dict(pixel=dict(x=1,y=1)),dict(perspective=None),dict(pixel=None)]
            for kw in wrongs:
                m.w('shallow_create_hydrostatic_pool',False,hydrostatic_case_id=case,**kw)
                assert m.w('checkpoint')['text']==empty and m.w('clock_inspect')==clock
            for val in (0,None):
                m.w('shallow_create_pool',False,obstacle=False,hydrostatic_case_id=val)
                assert m.w('checkpoint')['text']==empty and m.w('clock_inspect')==clock
            m.w('shallow_create_hydrostatic_pool',hydrostatic_case_id=case)
            assert m.w('shallow_hydrostatic_body')==start and m.w('world_contract')==cc
            for val in (0,None):
                m.w('shallow_hydrostatic_body',False,hydrostatic_case_id=val)
                assert m.w('checkpoint')['text'].encode()==initial
            assert m.w('checkpoint')['text'].encode()==initial
            assert cli(dict(new_shallow_hydrostatic_pool=case,save_checkpoint=True))['checkpoint'].encode()==initial
            assert cli(dict(new_shallow_hydrostatic_pool=4),False)['error']=='invalid_initial_world'
            assert cli(dict(new_shallow_hydrostatic_pool=case,new_shallow_pool=False),False)['error']=='invalid_initial_world'
            errs=[]
            def foreign():
                try:
                    assert enter()==0
                    try: assert body(w,None,0)==0 and pool(h,case)==0
                    finally:leave()
                except BaseException as e:errs.append(e)
            t=threading.Thread(target=foreign);t.start();t.join();assert not errs
            n=body(w,None,0);short=(C.c_uint8*8)(*([0xAB]*8));assert n>8 and body(w,short,8)==n and bytes(short)==bytes([0xAB]*8)
            ticks(w,12);m.ticks(12)
            saved12=get(checkpoint,w);assert saved12==m.w('checkpoint')['text'].encode()
            assert remove(w,2,2,1)==0 and lift(w,1,2,0,0,1)==0 and put(w,0,0,4,4)==0 and resize(w,2000)==0
            m.w('shallow_remove_water',False,x=2,y=2,z=1);m.w('shallow_lift_static',False,x=1,y=2,tx=0,ty=0,id=1)
            m.w('shallow_create_hydrostatic_pool',False,hydrostatic_case_id=case)
            assert get(checkpoint,w)==saved12 and m.w('checkpoint')['text'].encode()==saved12
            assert cli(dict(checkpoint=saved12.decode(),commands=[dict(op='shallow_remove_water',x=2,y=2,z=1)]),False)['error']=='native_edit_or_query_rejected'
            ticks(w,28);m.ticks(28);saved40=get(checkpoint,w)
            assert saved40==m.w('checkpoint')['text'].encode()
            cli40=cli(dict(new_shallow_hydrostatic_pool=case,commands=[dict(op='step',steps=40),dict(op='shallow_hydrostatic_body')],save_checkpoint=True,include_shallow_frame=True))
            assert cli40['checkpoint'].encode()==saved40 and cli40['shallow_hydrostatic_body']==obj(body,w)==cli40['observations'][0]['shallow_hydrostatic_body']
            assert native_frame(w)==decode(cli40['shallow_frame'])
            ticks(w,200);m.ticks(200)
            final=obj(body,w);p=final['physics'];s=obj(snapshot,w);water=obj(cell,w,2,2,1)
            assert p['id']==identity and p['tick']==240 and s['dynamics']['tick']==240 and s['dynamics']['volume_q']==256 and s['roots']==1
            assert p['water_volume_q']==128 and water['volume_q']==128 and len(water['fragments'])==1 and water['top_m']==final['surface_m']
            assert p['energy_ledger_residual_j']<1e-8 and p['body_momentum_residual_kg_ms']<1e-8 and p['fluid_vertical_equilibrium_residual_kg_ms']<1e-8 and p['equal_opposite_pressure_residual_kg_ms']<1e-8
            assert final==m.w('shallow_hydrostatic_body')
            b_hit=obj(pick,w,*ray);w_hit=obj(pick,w,*water_ray)
            assert b_hit==m.w('shallow_pick',**rayargs(ray)) and w_hit==m.w('shallow_pick',**rayargs(water_ray))
            assert w_hit['hit']['cell']['material']==3 and w_hit['hit']['cell']['volume_q']==128
            if case<2:
                assert b_hit['hit']['cell']['solid_id']==identity and b_hit['hit']['cell']['index']+1==owner
                assert abs(b_hit['hit']['distance_m']-(.45-final['top_m']))<1e-12
            else:
                assert b_hit['hit']['cell']['material']==3 and b_hit['hit']['cell']['solid_id']==0
                assert abs(b_hit['hit']['distance_m']-(.45-final['surface_m']))<1e-12
            if case==0:assert final['bottom_m']>start['bottom_m']
            if case==1:assert abs(p['bottom_m']-.035)<1e-10
            if case==2:assert abs(p['bottom_m']-.01)<1e-10 and abs(p['speed_ms'])<1e-10
            if case==3:assert p['contact'] and p['bottom_m']==0 and p['impacts']==1 and p['impact_loss_j']>0
            frames=[]
            for turn in range(4):
                frame=native_frame(w,turn);assert frame==decode(m.w('frame',fw=320,fh=240,turn=turn,detail=1))
                body_px=sum(q>>26==owner for q in frame);water_px=sum(q>>26==water['index']+1 for q in frame)
                assert water_px>0 and (body_px>0 if case<2 else body_px==0)
                frames.append(sha(b''.join(q.to_bytes(8,'little') for q in frame)))
            saved240=get(checkpoint,w);assert saved240==m.w('checkpoint')['text'].encode()
            cli240=cli(dict(new_shallow_hydrostatic_pool=case,commands=[dict(op='step',steps=240)],save_checkpoint=True))
            assert cli240['checkpoint'].encode()==saved240 and cli240['shallow_hydrostatic_body']==final
        assert release(h,w)==1 and body(w,None,0)==0
        # Fresh C/MCP/CLI after 12 native ticks. Explicit v2 schema; do not
        # admit private inner native state or a legacy v1 pseudo conversion.
        h2=ctx(1,1048576);assert h2
        payload=json.loads(json.loads(saved12)['payload'])
        assert payload['version']==2 and payload['authority']=='supported_shallow_hydrostatic_v1'
        private=payload['state'];assert load(h2,*arg(private))==0 and ledger(h2)==(0,1,0,1048576)
        def envelope(value):
            data=json.dumps(value,separators=(',',':'))
            return json.dumps(dict(payload=data,sha256=sha(data.encode())),separators=(',',':'))
        owned=json.loads(json.loads(private)['payload'])
        assert owned['version']==4 and owned['body_id']==identity and owned['body_cell']==12
        # Entire reconstructed outer legacy wrapper, not just a changed version.
        downgrade=envelope(dict(version=1,authority='supported_shallow_v1',state=private))
        # Strip body binding from the inner state too, recompute every digest.
        legacy=dict(owned);legacy.pop('body_id');legacy.pop('body_cell');legacy['version']=2
        old_inner=envelope(legacy)
        deep=envelope(dict(version=1,authority='supported_shallow_v1',state=old_inner))
        old_draft=envelope(dict(payload, state=old_inner))
        # Second isolated pocket has equal water mass. Its generic physical
        # checkpoint remains self-consistent, but violates public body ownership.
        body_packet=json.loads(json.loads(payload['body'])['payload']);body_packet['body']['cell']=14
        relocated=envelope(body_packet)
        wrong=envelope(dict(payload,body=relocated))
        both=envelope(dict(payload,state=envelope(dict(owned,body_cell=14)),body=relocated))
        # A positive cumulative flux scalar is not transport provenance.
        # Keep the actual disconnected native water/dynamics, forge flux=1,
        # then recompute the complete nested legacy envelope and checksum.
        forged_water=json.loads(json.loads(legacy['water'])['payload'])
        assert forged_water['tick']==12 and forged_water['flux_q']==0
        forged_water['flux_q']=1
        flux_inner=envelope(dict(legacy,water=envelope(forged_water)))
        forged_flux=envelope(dict(version=1,authority='supported_shallow_v1',state=flux_inner))
        invalids=[private,envelope(dict(payload,version=1)),downgrade,deep,old_draft,wrong,both,forged_flux]
        # Version3 edited dynamics with a fictitious tick-zero lift of
        # the wall at cell13. Its topology only connects pockets before
        # tick zero's edit; it cannot convey water during a native step.
        for flux in (1,128):
            water=json.loads(json.loads(legacy['water'])['payload']);water['flux_q']=flux
            dynamic=json.loads(json.loads(legacy['dynamics'])['payload'])
            assert dynamic['version']==1 and water['solids'][13]==28 and water['solids'][0]==0
            events=[{'kind':2,'tick':0,'from':0,'to':13,'solid_id':28,'removed_q':0,'momentum_x':0.,'momentum_y':0.,
                     'kinetic_j':0.,'potential_j':0.,'discarded_debt':0.}]
            edits=dict(initial_q=256,initial_removed_q=0,removed_q=0,removed_x=0.,removed_y=0.,removed_kinetic=0.,
                       removed_potential=0.,discarded_debt=0.,events=events,fragments=[])
            forged_edit=envelope(dict(version=2,state=dynamic,edits=edits))
            forged_inner=envelope(dict(legacy,version=3,initial_q=256,edit_count=1,water=envelope(water),dynamics=forged_edit))
            invalids.append(envelope(dict(version=1,authority='supported_shallow_v1',state=forged_inner)))
        for tick,flux,fix_tail in ((1,128,False),(1,128,True),(1,256,True),(2,256,True),(3,256,True),(3,512,True),(12,3072,True)):
            water=json.loads(json.loads(legacy['water'])['payload']);water['flux_q']=flux
            dynamic=json.loads(json.loads(legacy['dynamics'])['payload'])
            events=[{'kind':2,'tick':tick,'from':0,'to':13,'solid_id':28,'removed_q':0,'momentum_x':0.,'momentum_y':0.,
                     'kinetic_j':0.,'potential_j':0.,'discarded_debt':0.}]
            edits=dict(initial_q=256,initial_removed_q=0,removed_q=0,removed_x=0.,removed_y=0.,removed_kinetic=0.,
                       removed_potential=0.,discarded_debt=0.,events=events,fragments=[])
            forged_edit=envelope(dict(version=2,state=dynamic,edits=edits))
            grid=legacy['grid']
            if fix_tail:
                water['next_id']=34
                grid_data=json.loads(json.loads(grid)['payload']);grid_data['next_id']=34
                grid=envelope(grid_data)
            forged_inner=envelope(dict(legacy,version=3,initial_q=256,edit_count=1,grid=grid,water=envelope(water),dynamics=forged_edit))
            invalids.append(envelope(dict(version=1,authority='supported_shallow_v1',state=forged_inner)))
        if case==0:
            tiny=json.loads(json.loads(payload['body'])['payload'])
            tiny['body']['pressure_impulse_kg_ms']+=1e-10
            tiny['body']['fluid_pressure_impulse_kg_ms']-=1e-10
            tiny['body']['fluid_bed_impulse_kg_ms']+=1e-10
            invalids.append(envelope(dict(payload,body=envelope(tiny))))
        if case==3:
            dense=json.loads(json.loads(payload['body'])['payload']);db=dense['body']
            P=-db['body_gravity_impulse_kg_ms']
            db.update(bottom_m=.035,speed_ms=0.,contact=False,impacts=0,impact_loss_j=0.,support_impulse_kg_ms=0.,
                      pressure_impulse_kg_ms=P,fluid_pressure_impulse_kg_ms=-P,fluid_bed_impulse_kg_ms=P-db['fluid_gravity_impulse_kg_ms'])
            invalids.append(envelope(dict(payload,body=envelope(dense))))
        if case==2:
            # Rehash the exact canonical horizontal dynamics payload and
            # the body binding too, not merely an outer checksum.
            dyn_env=json.loads(owned['dynamics'])
            assert '"dry_projection":0' in dyn_env['payload']
            dyn_env['payload']=dyn_env['payload'].replace('"dry_projection":0','"dry_projection":1')
            dyn_env['sha256']=sha(dyn_env['payload'].encode())
            forged_dynamics=json.dumps(dyn_env,separators=(',',':'))
            forged_body=json.loads(json.loads(payload['body'])['payload'])
            forged_body['dynamics_sha']=sha(forged_dynamics.encode())
            invalids.append(envelope(dict(payload,state=envelope(dict(owned,dynamics=forged_dynamics)),body=envelope(forged_body))))
            for change in (dict(bottom_m=.015),dict(impacts=2)):
                neutral=json.loads(json.loads(payload['body'])['payload']);neutral['body'].update(change)
                invalids.append(envelope(dict(payload,body=envelope(neutral))))
            genesis=json.loads(json.loads(initial)['payload'])
            for z,contact in ((.015,False),(0.,True)):
                neutral=json.loads(json.loads(genesis['body'])['payload'])
                assert neutral['body']['bottom_m']==.01 and neutral['body']['tick']==0
                neutral['body']['bottom_m']=z
                neutral['body']['contact']=contact
                invalids.append(envelope(dict(genesis,body=envelope(neutral))))
        for invalid in invalids:
            assert load(h2,*arg(invalid))==0 and ledger(h2)==(0,1,0,1048576)
            assert cli(dict(checkpoint=invalid,save_checkpoint=True),False)['error']=='invalid_initial_world'
        restored=load(h2,*arg(saved12));assert restored and get(checkpoint,restored)==saved12
        with MCP() as m:
            for invalid in invalids:m.w('restore_checkpoint',False,text=invalid)
            m.w('restore_checkpoint',text=saved12.decode())
            ticks(restored,28);m.ticks(28)
            assert get(checkpoint,restored)==saved40==m.w('checkpoint')['text'].encode()
            assert cli(dict(checkpoint=saved12.decode(),commands=[dict(op='step',steps=28)],save_checkpoint=True))['checkpoint'].encode()==saved40
            for invalid in invalids:
                m.w('restore_checkpoint',False,text=invalid);assert m.w('checkpoint')['text'].encode()==saved40
        assert close(h2)==1;h2=0
        print(json.dumps(dict(case=case,id=identity,owner=owner,tick=240,volume_q=s['dynamics']['volume_q'],body_q=p['water_volume_q'],bottom_m=p['bottom_m'],pressure_residual=p['equal_opposite_pressure_residual_kg_ms'],energy_residual=p['energy_ledger_residual_j'],checkpoint12=sha(saved12),continued40=sha(saved40),checkpoint240=sha(saved240),frame_sha256=frames,exact_c_mcp_cli=True,forged_rejected=True),sort_keys=True))
    assert close(h)==1;h=0
finally:
    for c in (h,small,h2):
        if c:close(c)
    leave()

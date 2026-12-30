#!/usr/bin/env python3
"""Final native acceptance + matched benchmark, external host only.

Requires exact source checkouts and already-built release native binaries.
No alternate solver, no network service, no rendered substitute. Ordinary grid,
mixed, regionized and shallow owners are qualified separately, never represented
as a single unrestricted coupled world. This script does not build or publish.
"""
import argparse, ctypes as C, hashlib, importlib.util, json, math, os, pathlib
import platform, resource, statistics, struct, subprocess, sys, time, zlib

P=pathlib.Path
BASE="6eff0e539c7914252a9c4cf26974cd50af0b8ea7"
U64,U32,I32,F64,U8=C.c_uint64,C.c_uint32,C.c_int32,C.c_double,C.c_uint8
ptr=C.POINTER
SIZE=C.c_size_t

def sha(b):return hashlib.sha256(b).hexdigest()
def jsonbytes(v):return json.dumps(v,sort_keys=True,separators=(",",":")).encode()
def wordhash(words):return sha(struct.pack("<"+"Q"*len(words),*words))
def qsummary(ns):
    assert ns and all(n>=0 for n in ns)
    s=sorted(ns)
    return dict(count=len(s),p50_ms=statistics.median(s)/1e6,
        p95_ms=s[math.ceil(.95*len(s))-1]/1e6,p99_ms=s[math.ceil(.99*len(s))-1]/1e6,
        min_ms=s[0]/1e6,max_ms=s[-1]/1e6)
def git(root,*args):return subprocess.check_output(["git","-C",str(root),*args],text=True).strip()
def exact_root(root,commit):
    assert git(root,"rev-parse","HEAD")==commit,(root,commit)
    for args in (("diff","--quiet"),("diff","--cached","--quiet")):
        subprocess.run(["git","-C",str(root),*args],check=True)
def sdk_path(root):return root/"build"/("libvloodx.dylib" if sys.platform=="darwin" else "libvloodx.so")
def stamp(path):
    assert path.is_file(),path
    return dict(file=path.name,bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
def load_mcp(root):
    path=root/"scripts/benchmark-agent-grid-batch.py"
    spec=importlib.util.spec_from_file_location("final_mcp_client",path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod.MCP

class SDK:
    def __init__(self,path,perspective=False):
        self.library=C.CDLL(str(path.resolve()))
        def bind(name,r,*a):
            f=getattr(self.library,name);f.restype=r;f.argtypes=a;return f
        self.enter=bind("blood_thread_enter",I32);self.leave=bind("blood_thread_leave",None)
        self.cap=bind("vloodx_sdk_capabilities",U64)
        self.trap=bind("blood_last_trap_code",I32)
        self.create=bind("vloodx_world_create",U64,U32,U32,U32)
        self.destroy=bind("vloodx_world_destroy",U32,U64)
        self.configure=bind("vloodx_world_configure_grid",U32,U64,U32,U32)
        self.put=bind("vloodx_world_put",U32,U64,I32,I32,I32,U32)
        self.erase=bind("vloodx_world_erase",U32,U64,I32,I32,I32)
        self.identity=bind("vloodx_world_id",U64,U64,I32,I32,I32)
        self.material=bind("vloodx_world_material",U32,U64,I32,I32,I32)
        self.copy=bind("vloodx_world_copy_materials",U64,U64,ptr(U8),SIZE)
        self.tick=bind("vloodx_world_tick",U64,U64)
        self.hz=bind("vloodx_world_model_hz",U64,U64)
        self.step=bind("vloodx_world_step",U32,U64,U32)
        self.contract=bind("vloodx_world_contract",U64,U64,ptr(U64),SIZE)
        self.query=bind("vloodx_world_geometry_query",U32,U64,*([F64]*7),ptr(U64),SIZE,ptr(F64),SIZE)
        self.checkpoint=bind("vloodx_world_save_checkpoint",U64,U64,ptr(U8),SIZE)
        self.load=bind("vloodx_world_load_checkpoint",U64,ptr(U8),SIZE)
        if perspective:
            self.support=bind("vloodx_world_perspective_supported",U32,U64)
            self.render=bind("vloodx_world_perspective_render",U64,U64,U32,U32,ptr(F64),SIZE,U32,ptr(U64),SIZE,ptr(U64),SIZE)
            self.pick=bind("vloodx_world_perspective_pick",U32,U64,U32,U32,ptr(F64),SIZE,U32,U32,U32,ptr(U64),SIZE,ptr(F64),SIZE)
            self.scenario=bind("vloodx_world_create_scenario",U64,U32)
    def __enter__(self):
        assert self.enter()==0;return self
    def __exit__(self,*_):self.leave()
    def ok(self,v):
        assert v==1 and self.trap()==0,v
    def save(self,h):
        n=self.checkpoint(h,None,0);assert 0<n<=16777216 and self.trap()==0,n
        b=(U8*n)();assert self.checkpoint(h,b,n)==n and self.trap()==0
        raw=bytes(b);p=json.loads(raw);assert sha(p["payload"].encode())==p["sha256"]
        return raw
    def restore(self,raw):
        b=(U8*len(raw)).from_buffer_copy(raw)
        h=self.load(b,len(raw));assert h and self.trap()==0
        return h
    def info(self,h):
        b=(U64*8)();assert self.contract(h,b,8)==8 and self.trap()==0
        return list(b)
    def materials(self,h,w,d,z):
        n=w*d*z;b=(U8*n)()
        assert self.copy(h,b,n)==n and self.trap()==0;return bytes(b)
    def ticks(self,h,n):
        before=self.tick(h)
        while n:
            k=min(n,5);self.ok(self.step(h,k));n-=k;before+=k
            assert self.tick(h)==before
    def hit(self,h,ray):
        md=(U64*2)(*([0xfedcba9876543210]*2));co=(F64*7)(*([99.]*7))
        status=self.query(h,*ray,md,2,co,7);assert status in (0,1) and self.trap()==0
        if status==0:
            assert list(md)==[0xfedcba9876543210]*2 and list(co)==[99.]*7
            return None
        return dict(id=md[0],material=md[1],**dict(zip(("distance_m","x_m","y_m","z_m","nx","ny","nz"),co)))
    def frame(self,h,v):
        n=v["width"]*v["height"]*5;a=camera(v);b=(U64*n)();meta=(U64*5)()
        flags=int(v["shadows"])+2*int(v["surface_materials"])
        assert self.support(h)==1
        assert self.render(h,v["width"],v["height"],a,12,flags,None,0,None,0)==n
        assert self.render(h,v["width"],v["height"],a,12,flags,b,n,meta,5)==n and self.trap()==0
        assert list(meta)[:3]==[v["width"],v["height"],self.tick(h)]
        return b,list(meta)
    def selected(self,h,v,x,y):
        a=camera(v);m=(U64*2)(91,92);co=(F64*8)(*[99.]*8)
        flags=int(v["shadows"])+2*int(v["surface_materials"])
        status=self.pick(h,v["width"],v["height"],a,12,flags,x,y,m,2,co,8)
        assert status in (1,2) and self.trap()==0
        if status==1:
            assert list(m)==[91,92] and list(co)==[99.]*8;return None
        return dict(owner_id=str(m[0]),material=m[1],**dict(zip(
            ("depth_m","distance_m","x_m","y_m","z_m","nx","ny","nz"),co)))

def putrows(api,h,rows):
    for x,y,z,m in rows:api.ok(api.put(h,x,y,z,m))
def authored_rows(width=8):
    return [(x,y,0,1) for y in range(width) for x in range(width)]+[(2,3,1,4),(5,5,5,2)]
def commands(rows):return [dict(op="put",x=x,y=y,z=z,material=m) for x,y,z,m in rows]
def camera(v):return (F64*12)(*[v[k] for k in ("origin_x_m","origin_y_m","origin_z_m","forward_x","forward_y","forward_z","up_x","up_y","up_z","vertical_fov_deg","near_m","far_m")])
def ordinary_camera():
    return dict(width=33,height=33,origin_x_m=0.,origin_y_m=.875,origin_z_m=.375,
        forward_x=1.,forward_y=0.,forward_z=0.,up_x=0.,up_y=0.,up_z=1.,
        vertical_fov_deg=60.,near_m=0.,far_m=4.,shadows=False,surface_materials=False)
def frame_words(f):
    return [v for p in f["samples"] for v in (p["rgb"],int(p["owner_id"]),p["material"],int(p["depth_bits"]),int(p["distance_bits"]))]
def cli(root,request,ok=True):
    r=subprocess.run([str(root/"build/vloodx"),"world"],input=json.dumps(request),text=True,
        capture_output=True,timeout=120)
    if not ok:
        assert r.returncode==2 and not r.stdout,(r.returncode,r.stderr,r.stdout[:200]);return json.loads(r.stderr)
    assert r.returncode==0,r.stderr
    return json.loads(r.stdout)
def decode_runs(runs):
    assert len(runs)%2==0
    return bytes(v for n,m in zip(runs[::2],runs[1::2]) for v in [m]*n)
def act(root,library):
    MCP=load_mcp(root);rows=authored_rows();expr=commands(rows)
    profile=dict(width=8,depth=8,height=8,edge_dmm=2500,gravity_mm=9810)
    with SDK(library,True) as api,MCP(root/"build/vloodx-mcp") as m:
        h=fresh=0
        try:
            h=api.create(8,8,8);assert h;api.ok(api.configure(h,2500,9810))
            m.world("create",width=8,depth=8,height=8,compact=True)
            m.world("configure_grid",edge_dmm=2500,gravity_mm=9810,compact=True)
            putrows(api,h,rows)
            for row in expr:m.world("put",compact=True,**{k:v for k,v in row.items() if k!="op"})
            initial=api.save(h)
            assert initial==m.checkpoint().encode()==cli(root,dict(new_world=profile,commands=expr,save_checkpoint=True))["checkpoint"].encode()
            assert api.tick(h)==0 and api.info(h)[0]==1
            sand=api.identity(h,5,5,5);wall=api.identity(h,2,3,1);floor=api.identity(h,5,5,0)
            assert sand>0 and wall>0 and floor>0 and len({sand,wall,floor})==3
            hz=api.hz(h);assert hz>=8
            # Advance real native clock in one host and exactly the same
            # underlying fixed ticks in the other independent authorities.
            m.world("clock_configure",max_steps=8)
            clock0=m.world("clock_inspect")
            assert clock0["native_rate_hz"]==hz and clock0["world_tick"]==0
            elapsed=(8*1000000000+hz-1)//hz
            clock1=m.world("advance_time",elapsed_ns=elapsed)
            assert clock1["world_tick"]==8 and clock1["native_rate_hz"]==hz
            api.ticks(h,8)
            moved=api.save(h)
            c=cli(root,dict(checkpoint=initial.decode(),commands=[dict(op="step",steps=8)],save_checkpoint=True))
            assert moved==m.checkpoint().encode()==c["checkpoint"].encode()
            assert api.tick(h)==c["contract"]["tick"]==8 and api.hz(h)==c["contract"]["native_hz"]==hz
            assert decode_runs(c["grid_runs"])==api.materials(h,8,8,8)
            assert api.identity(h,5,5,1)==sand and api.identity(h,5,5,0)==floor
            assert api.material(h,5,5,1)==2 and api.material(h,5,5,0)==1
            assert api.identity(h,5,5,5)==0 and api.identity(h,2,3,1)==wall
            visible=0
            v=ordinary_camera()
            ray=(0.,.875,.375,1.,0.,0.,4.)
            direct=api.hit(h,ray)
            query=m.world("geometry_query",origin_x_m=0.,origin_y_m=.875,origin_z_m=.375,
                direction_x=1.,direction_y=0.,direction_z=0.,limit_m=4.)["hit"]
            assert direct==query and direct["id"]==wall and direct["material"]==4 and direct["distance_m"]==.5
            def parity(raw,expected):
                nonlocal visible
                words,meta=api.frame(h,v);visible=meta[3]
                assert visible>0 and api.tick(h)==8
                one=m.world("perspective_frame",perspective=v)
                p=m.world("perspective_pick",perspective=v,pixel=dict(x=16,y=16))["hit"]
                co=cli(root,dict(checkpoint=raw.decode(),perspective=v,perspective_pixel=dict(x=16,y=16),save_checkpoint=True))
                assert list(words)==frame_words(one)==frame_words(co["perspective_frame"])
                assert p==api.selected(h,v,16,16)==co["perspective_pick"]["hit"]
                assert co["checkpoint"].encode()==raw==api.save(h)==m.checkpoint().encode()
                assert meta[:4]==[one[k] for k in ("width","height","tick","visible_pixels")]
                if expected is None:assert p is None
                else:assert int(p["owner_id"])==expected and p["depth_m"]==p["distance_m"]==.5
                return wordhash(words),p
            before_frame,hit=parity(moved,wall)
            before_clock=m.world("clock_inspect")
            assert api.put(h,2,3,1,4)==0 and api.erase(h,7,7,7)==0
            m.world("put",ok=False,x=2,y=3,z=1,material=4,compact=True)
            m.world("erase",ok=False,x=7,y=7,z=7,compact=True)
            m.world("perspective_frame",ok=False,perspective=dict(v,far_m=0.))
            cli(root,dict(checkpoint=moved.decode(),commands=[dict(op="put",x=2,y=3,z=1,material=4)],save_checkpoint=True),False)
            assert api.save(h)==moved==m.checkpoint().encode() and m.world("clock_inspect")==before_clock
            api.ok(api.erase(h,2,3,1));m.world("erase",x=2,y=3,z=1,compact=True)
            edited=api.save(h)
            assert edited==m.checkpoint().encode()==cli(root,dict(checkpoint=moved.decode(),commands=[dict(op="erase",x=2,y=3,z=1)],save_checkpoint=True))["checkpoint"].encode()
            after_frame,miss=parity(edited,None)
            assert before_frame!=after_frame and miss is None
            # Use a fresh independent MCP process, native C handle and CLI
            # process loaded only from the actual authoritative checkpoint.
            fresh=api.restore(edited);assert api.save(fresh)==edited and api.tick(fresh)==8
            with MCP(root/"build/vloodx-mcp") as restarted:
                restarted.world("restore_checkpoint",text=edited.decode())
                assert restarted.checkpoint().encode()==edited
                for target in (h,fresh):api.ticks(target,4)
                restarted.world("step",steps=4,compact=True)
                final=api.save(h)
                assert final==api.save(fresh)==restarted.checkpoint().encode()==cli(root,dict(checkpoint=edited.decode(),commands=[dict(op="step",steps=4)],save_checkpoint=True))["checkpoint"].encode()
                assert api.tick(h)==api.tick(fresh)==12 and api.identity(fresh,5,5,1)==sand
            return dict(scope="ordinary 3D lattice; actual gravity, stable floor contact, native edits and optical reads",
                initial_sha256=sha(initial),settled_sha256=sha(moved),edited_sha256=sha(edited),restarted_sha256=sha(final),
                rates=dict(native_hz=hz,elapsed_ns=elapsed,scheduled=clock1,invalid_state_unchanged=True),
                sand_id=sand,floor_id=floor,wall_id=wall,contact_z=1,tick=12,frame_before=before_frame,
                frame_after=after_frame,perspective_hit=hit,visible_after_edit=visible,all_five_words_exact=True)
        finally:
            if fresh:api.ok(api.destroy(fresh))
            if h:api.ok(api.destroy(h))

def common_trial(api):
    # A fixed native ordinary workload shared by pre-close and final. Query
    # axis-aligned canonical quarter-metre planes (no changed oblique contract).
    rows=[(x,y,0,1) for y in range(16) for x in range(16)]
    rows += [(x,y,6,2) for y in range(1,16,2) for x in range(1,16,2)]
    h=restored=0
    try:
        h=api.create(16,16,16);assert h;api.ok(api.configure(h,2500,9810));putrows(api,h,rows)
        initial=api.save(h);rays=[((x+.5)*.25,(y+.5)*.25,4.5,0.,0.,-1.,10.) for y in range(1,16,2) for x in range(1,16,2)]
        receipts=[]
        start=time.perf_counter_ns()
        for ray in rays:receipts.append(api.hit(h,ray))
        query_ns=time.perf_counter_ns()-start
        assert len(receipts)==64 and all(q and q["material"]==2 for q in receipts)
        start=time.perf_counter_ns();api.ticks(h,20);physics_ns=time.perf_counter_ns()-start
        final=api.save(h)
        assert api.tick(h)==20 and api.hz(h)>0
        assert all(api.material(h,x,y,1)==2 for y in range(1,16,2) for x in range(1,16,2))
        buf=(U8*len(final)).from_buffer_copy(final)
        start=time.perf_counter_ns();restored=api.load(buf,len(final));restore_ns=time.perf_counter_ns()-start
        assert restored and api.trap()==0 and api.save(restored)==final and api.tick(restored)==20
        api.ticks(h,1);api.ticks(restored,1);continued=api.save(h);assert continued==api.save(restored)
        return dict(query_ns=query_ns,physics_ns=physics_ns,restore_ns=restore_ns,initial=sha(initial),
            query=sha(jsonbytes(receipts)),final=sha(final),continued=sha(continued),hz=api.hz(h),
            bytes=len(final),native_tick=21)
    finally:
        if restored:api.ok(api.destroy(restored))
        if h:api.ok(api.destroy(h))
def common_child(path,count):
    with SDK(path) as api:
        common_trial(api)  # untimed report only; complete warm-up not retained
        rows=[common_trial(api) for _ in range(count)]
    print(json.dumps(dict(library=stamp(path),samples=rows,peak_rss_platform_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))
def run_log(args,path,timeout=600,env=None):
    with path.open("wb") as out:
        r=subprocess.run([str(x) for x in args],stdout=out,stderr=subprocess.STDOUT,timeout=timeout,env=env)
    assert r.returncode==0,(args,str(path),r.returncode)
    return path.read_text()
def bench_common(args,root,out):
    result=[];oracle=None
    for block in range(args.common_blocks):
        for mode in ("baseline","final","final","baseline"):
            lib=sdk_path(args.baseline_root if mode=="baseline" else root)
            log=out/f"common-{block}-{len(result)}-{mode}.json"
            r=json.loads(run_log([sys.executable,P(__file__).resolve(),"--common-child",str(lib),"--child-trials",str(args.child_trials)],log))
            for row in r["samples"]:
                proof={k:v for k,v in row.items() if not k.endswith("_ns")}
                if oracle is None:oracle=proof
                assert proof==oracle,(mode,proof,oracle)
            result.append(dict(block=block,mode=mode,**r))
    stats={}
    for m in ("baseline","final"):
        rows=[row for run in result if run["mode"]==m for row in run["samples"]]
        stats[m]={k:qsummary([r[k] for r in rows]) for k in ("query_ns","physics_ns","restore_ns")}
    return dict(scope="64 native C ordinary metric queries, 20 fixed native grid ticks, one exact checkpoint restore; caller loop/ABI time, not global simulation throughput",
        exact=oracle,stats=stats,raw=result)
def fields(line):
    return {kv.split("=",1)[0]:kv.split("=",1)[1] for kv in line.split()[1:] if "=" in kv}
def bench_fhd(args,root,out,env):
    script=root/"docs/evidence/benchmarks/2026-12-29-native-perspective/public-abi-benchmark.py"
    assert script.is_file()
    result={}
    for scene in (12,17):
        runs=[];oracle=None
        for block in range(args.fhd_blocks):
            for mode in ("oversized","direct","direct","oversized"):
                path=out/f"fhd-{scene}-{block}-{len(runs)}-{mode}.log"
                log=run_log([sys.executable,script,sdk_path(root),mode,"--scene",scene,
                    "--frames",args.fhd_frames,"--width",1920,"--height",1080],path,timeout=600,env=env)
                rows=[fields(x) for x in log.splitlines() if x.startswith("FRAME ")]
                state=[fields(x) for x in log.splitlines() if x.startswith("STATE ")]
                audit=[fields(x) for x in log.splitlines() if x.startswith("AUDIT ")]
                workspace=[fields(x) for x in log.splitlines() if x.startswith("WORKSPACE ")]
                assert len(rows)==args.fhd_frames and len(state)==len(audit)==len(workspace)==1
                proof=dict(frames=[{k:v for k,v in x.items() if k not in ("physics_ns","render_ns")} for x in rows],
                    state=state,audit=[{k:v for k,v in x.items() if k!="peak_rss_kib"} for x in audit])
                if oracle is None:oracle=proof
                assert proof==oracle,(scene,mode,block)
                runs.append(dict(block=block,mode=mode,rows=rows,state=state,audit=audit,workspace=workspace,log=path.name,
                    stats={k:qsummary([int(x[k]) for x in rows]) for k in ("render_ns","physics_ns")}))
        stat={}
        for m in ("oversized","direct"):
            rows=[x for r in runs if r["mode"]==m for x in r["rows"]]
            stat[m]={k:qsummary([int(x[k]) for x in rows]) for k in ("render_ns","physics_ns")}
        result[str(scene)]=dict(exact=oracle,stats=stat,raw=runs)
    return dict(scope="same final native CPU C ABI full HD; direct exact buffer vs oversized compatibility copy; same scene/camera/ticks/quality; no presentation FPS",scenes=result)
def png_native(out,words,w,h):
    # Convert actual native RGB24 receipts to lossless RGB PNG; no rendering.
    rows=[];raw=bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            rgb=words[(y*w+x)*5];raw.extend(((rgb>>16)&255,(rgb>>8)&255,rgb&255))
    def chunk(t,b):return struct.pack(">I",len(b))+t+b+struct.pack(">I",zlib.crc32(t+b)&0xffffffff)
    out.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(raw,6))+chunk(b"IEND",b""))
def preview(root,out):
    with SDK(sdk_path(root),True) as api:
        h=api.scenario(17);assert h
        try:
            api.ticks(h,62)
            w,z=1920,1080
            origin=(8.15,3.9,3.4);forward=tuple(t-o for t,o in zip((6.05,4.,2.5),origin))
            v=dict(width=w,height=z,origin_x_m=origin[0],origin_y_m=origin[1],origin_z_m=origin[2],
                forward_x=forward[0],forward_y=forward[1],forward_z=forward[2],up_x=0.,up_y=0.,up_z=1.,
                vertical_fov_deg=62.,near_m=.03,far_m=70.,shadows=True,surface_materials=True)
            before=api.save(h);words,meta=api.frame(h,v);assert api.save(h)==before
            png_native(out/"native-spillway-1920x1080.png",words,w,z)
            return dict(tick=62,png=stamp(out/"native-spillway-1920x1080.png"),native_frame_sha256=sha(memoryview(words).cast("B")),checkpoint=sha(before),metadata=meta,scope="native RGB extraction outside measured benchmark")
        finally:api.ok(api.destroy(h))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--common-child",type=P);p.add_argument("--child-trials",type=int,default=4)
    p.add_argument("--root",type=P);p.add_argument("--main-sha")
    p.add_argument("--baseline-root",type=P);p.add_argument("--baseline-sha",default=BASE)
    p.add_argument("--output",type=P);p.add_argument("--common-blocks",type=int,default=4)
    p.add_argument("--fhd-blocks",type=int,default=1);p.add_argument("--fhd-frames",type=int,default=60)
    p.add_argument("--blood-threads",type=int,default=8);p.add_argument("--preview",action="store_true")
    a=p.parse_args();assert 1<=a.child_trials<=8
    if a.common_child:common_child(a.common_child,a.child_trials);return
    assert a.root and a.main_sha and a.baseline_root and a.output
    assert a.baseline_sha==BASE and a.main_sha!=BASE
    assert 1<=a.common_blocks<=8 and 1<=a.fhd_blocks<=4 and 16<=a.fhd_frames<=60 and 1<=a.blood_threads<=16
    root=a.root.resolve();a.baseline_root=a.baseline_root.resolve();out=a.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    exact_root(root,a.main_sha);exact_root(a.baseline_root,a.baseline_sha)
    env=dict(os.environ,BLOOD_THREADS=str(a.blood_threads));os.environ["BLOOD_THREADS"]=str(a.blood_threads)
    # Existing native release artifacts supplied by product builds; Git HEAD
    # and binary hashes identify inputs, not an assertion of build provenance.
    doctor=json.loads(subprocess.check_output([str(root/"build/vloodx"),"doctor"],text=True,timeout=30))
    report=dict(status="running",final_commit=a.main_sha,baseline_commit=a.baseline_sha,product=doctor,
        platform=platform.uname()._asdict(),python=sys.version,cpu_count=os.cpu_count(),blood_threads=a.blood_threads,
        inputs=dict(final=[stamp(root/"build"/x) for x in ("vloodx","vloodx-mcp","vloodx-lab")]+[stamp(sdk_path(root))],
            baseline_sdk=stamp(sdk_path(a.baseline_root))),
        scope="ordinary native world acceptance and independently supported mixed, hydrostatic and regional authorities; no unrestricted coupling, 60/120 FPS or global speed claim",
        tests={})
    def save_report(): (out/"report.json").write_text(json.dumps(report,indent=2,default=str)+"\n")
    save_report()
    tests=[
        ("native_lab_state_and_resolution","scripts/verify-engine-acceptance.py",[]),
        ("native_dry_cube_restart","scripts/verify-cube-checkpoint.py",[]),
        ("native_large_dry_chunk_restart","scripts/verify-cube-checkpoint.py",["--large"]),
        ("mixed_material_and_owning_restart","scripts/verify-mixed-checkpoint.py",[]),
        ("ordinary_native_constraints","scripts/verify-world-constraints.py",[]),
        ("regional_native_ranked_restart","scripts/verify-regionized-world.py",[]),
        ("supported_shallow_edits_and_restart","scripts/verify-shallow-host.py",[]),
        ("isolated_hydrostatic_four_cases","scripts/verify-shallow-hydrostatic-host.py",[]),
        ("perspective_public_native_words","scripts/verify-perspective-host.py",[]),
        ("agent_batch_1_64_512","scripts/benchmark-agent-grid-batch.py",["--validate-only","--sizes","1","64","512"])]
    try:
        report["unified_external"]=act(root,sdk_path(root));save_report()
        for name,script,extra in tests:
            path=out/(name+".log");start=time.perf_counter_ns()
            run_log([sys.executable,root/script,*extra],path,timeout=900,env=env)
            report["tests"][name]=dict(status="PASS",duration_ns=time.perf_counter_ns()-start,log=stamp(path))
            save_report();print(name,"PASS",flush=True)
        report["common_native"]=bench_common(a,root,out);save_report()
        report["fhd_native"]=bench_fhd(a,root,out,env);save_report()
        if a.preview:report["native_preview"]=preview(root,out);save_report()
        report["status"]="PASS";save_report()
    except BaseException as exc:
        report["status"]="FAIL";report["error"]=repr(exc);save_report();raise
    print(json.dumps(dict(status="PASS",evidence=str(out/"report.json"),scope=report["scope"])))
if __name__=="__main__":main()


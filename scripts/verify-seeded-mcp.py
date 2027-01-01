#!/usr/bin/env python3
"""Exercise actual native local MCP seeded authority, not a mock backend."""
import argparse
import ctypes as C
import hashlib
import json
import pathlib
import struct
import queue
import subprocess
import threading

ROOT = pathlib.Path(__file__).resolve().parents[1]


class Client:
    def __init__(self, server):
        self.process = subprocess.Popen(
            [str(server)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True, encoding="utf-8", bufsize=1,
        )
        self.lines = queue.Queue()
        def read():
            for line in self.process.stdout:
                self.lines.put(line)
            self.lines.put(None)
        threading.Thread(target=read, daemon=True).start()
        self.serial = 0
        self.request("initialize", {
            "protocolVersion": "2025-11-25", "capabilities": {},
            "clientInfo": {"name": "seeded-native-test", "version": "1"},
        })
        self.write({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def write(self, msg):
        self.process.stdin.write(json.dumps(msg, separators=(",", ":")) + "\n")
        self.process.stdin.flush()

    def request(self, method, params=None):
        self.serial += 1
        self.write({"jsonrpc": "2.0", "id": self.serial, "method": method, "params": params or {}})
        line = self.lines.get(timeout=30)
        assert line is not None, "native MCP exited"
        reply = json.loads(line)
        assert reply["id"] == self.serial, reply
        return reply["result"]

    def tool(self, op, fail=False, **kwargs):
        result = self.request("tools/call", {
            "name": "vloodx_seeded", "arguments": {"op": op, **kwargs},
        })
        assert bool(result.get("isError")) == fail, (op, str(result)[:200])
        return result.get("structuredContent")

    def close(self):
        self.process.stdin.close()
        try:
            assert self.process.wait(timeout=10) == 0
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
            raise


def digest(text):
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def export(c, operation, **kwargs):
    manifest = c.tool(operation, **kwargs)
    chunks = []
    for offset in range(0, manifest["bytes"], manifest["chunk_bytes"]):
        chunk = c.tool("export_chunk", transfer_id=manifest["transfer_id"], offset=offset)
        assert chunk["offset"] == offset and chunk["next_offset"] == offset + len(chunk["text"])
        chunks.append(chunk["text"])
    text = "".join(chunks)
    assert len(text) == manifest["bytes"] and digest(text) == manifest["sha256"]
    c.tool("transfer_abort", transfer_id=manifest["transfer_id"])
    return text


def import_data(c, kind, text, fail=False, commit_op=None, **extra):
    commit_op = commit_op or kind + "_import_commit"
    m = c.tool(kind + "_import_begin", bytes=len(text), sha256=digest(text))
    serial = m["transfer_id"]
    c.tool(commit_op, transfer_id=serial, fail=True, **extra)
    c.tool("import_append", transfer_id=serial, offset=1, text="x", fail=True)
    for off in range(0, len(text), m["chunk_bytes"]):
        chunk = text[off:off + m["chunk_bytes"]]
        r = c.tool("import_append", transfer_id=serial, offset=off, text=chunk)
        assert r["offset"] == off + len(chunk)
    return c.tool(commit_op, transfer_id=serial, fail=fail, **extra)


def region(c, bounds, packets, wrong_hash=False):
    plan_text = export(c, "region_prepare", bounds=bounds)
    plan = json.loads(plan_text)
    assert len(plan["incoming"]) == len(packets)
    request = {"schema_version": 1, "bounds": plan["bounds"], "world_version": plan["world_version"],
               "tick": plan["tick"], "token": plan["token"], "packets": packets}
    req = json.dumps(request, separators=(",", ":"), ensure_ascii=True)
    if wrong_hash:
        import_data(c, "region", req, fail=True, plan_sha256="0"*64)
    return plan, import_data(c, "region", req, plan_sha256=digest(plan_text))


def sdk_continue(path, packet):
    """Read the MCP checkpoint via the actual managed C SDK; step once."""
    lib = C.CDLL(str(path.resolve()))
    U, N, P = C.c_uint64, C.c_size_t, C.POINTER(C.c_uint8)
    def bind(name, restype, *argtypes):
        f = getattr(lib,name)
        f.restype, f.argtypes = restype, argtypes
        return f
    create=bind("vloodx_session_create", U, C.c_uint32,U)
    load=bind("vloodx_session_seeded_load", U,U,P,N)
    save=bind("vloodx_seeded_checkpoint", U,U,P,N)
    step=bind("vloodx_seeded_step", C.c_uint32,U)
    destroy=bind("vloodx_session_destroy", C.c_uint32,U)
    ctx=create(1,262144)
    assert ctx
    try:
        data=packet.encode("ascii")
        h=load(ctx,(C.c_uint8*len(data)).from_buffer_copy(data),len(data))
        assert h
        def cp():
            size=save(h,None,0)
            assert 0<size<=50331648
            buf=(C.c_uint8*size)()
            assert save(h,buf,size)==size
            return bytes(buf).decode("ascii")
        assert cp()==packet
        assert step(h)==1
        return cp()
    finally:
        assert destroy(ctx)==1


def sdk_seed_checkpoint(path, seed):
    """Create a valid full-u64 recipe through the actual C ABI, not forged JSON."""
    lib=C.CDLL(str(path.resolve()))
    U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
    def bind(name,result,*args):
        fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
    create=bind("vloodx_session_create",U,C.c_uint32,U)
    seeded=bind("vloodx_session_seeded_create_versioned",U,*([U]*13))
    save=bind("vloodx_seeded_checkpoint",U,U,P,N)
    destroy=bind("vloodx_session_destroy",C.c_uint32,U)
    ctx=create(1,262144);assert ctx
    try:
        h=seeded(ctx,2,seed,16,16,16,1,0,0,0,0,0,0);assert h
        n=save(h,None,0);assert 0<n<=50331648
        out=(C.c_uint8*n)();assert save(h,out,n)==n
        text=bytes(out).decode("ascii")
        assert json.loads(json.loads(text)["payload"])["recipe"]["seed"]==seed
        return text
    finally:
        assert destroy(ctx)==1


def sdk_reject_seeded_checkpoint(path, bad, good):
    lib=C.CDLL(str(path.resolve()))
    U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
    def bind(name,result,*args):
        fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
    create=bind("vloodx_session_create",U,C.c_uint32,U)
    load=bind("vloodx_session_seeded_load",U,U,P,N)
    destroy=bind("vloodx_session_destroy",C.c_uint32,U)
    ctx=create(1,262144);assert ctx
    def read(cp):
        data=cp.encode("ascii")
        return load(ctx,(C.c_uint8*len(data)).from_buffer_copy(data),len(data))
    try:
        assert read(bad)==0
        assert read(good) # Failed load did not consume admission reservation.
        return True
    finally:
        assert destroy(ctx)==1


def envelope(payload):
    text=json.dumps(payload,separators=(",",":"),ensure_ascii=True)
    return json.dumps({"payload":text,"sha256":digest(text)},separators=(",",":"),ensure_ascii=True)


def sdk_rock_relax(path,packet,probe,x,y,z):
    """Prove the C SDK uses the identical whole-component transaction."""
    lib=C.CDLL(str(path.resolve()))
    U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
    def bind(name,result,*args):
        f=getattr(lib,name);f.restype=result;f.argtypes=args;return f
    create=bind("vloodx_session_create",U,C.c_uint32,U)
    load=bind("vloodx_session_seeded_load",U,U,P,N)
    save=bind("vloodx_seeded_checkpoint",U,U,P,N)
    inspect=bind("vloodx_seeded_rock_probe_v1",U,*([U]*6),P,N)
    relax=bind("vloodx_seeded_rock_relax_v1",U,*([U]*8),C.POINTER(U),N)
    destroy=bind("vloodx_session_destroy",C.c_uint32,U)
    ctx=create(1,262144);assert ctx
    try:
        data=packet.encode("ascii")
        h=load(ctx,(C.c_uint8*len(data)).from_buffer_copy(data),len(data));assert h
        def text(fn,*args):
            n=fn(*args,None,0);assert 0<n<=50331648
            out=(C.c_uint8*n)();assert fn(*args,out,n)==n
            return bytes(out).decode("ascii")
        assert text(save,h)==packet
        sid=int(probe["seed_id"]);v=int(probe["world_version"]);t=int(probe["tick"])
        count=len(probe["cells"]);bound=max(8,count)
        actual=json.loads(text(inspect,h,x,y,z,sid,bound))
        assert actual["can_relax"] and [str(c["id"]) for c in actual["cells"]]==[c["id"] for c in probe["cells"]]
        assert relax(h,x,y,z,sid,v,t,bound,None,0)==4 and text(save,h)==packet
        out=(U*4)()
        assert relax(h,x,y,z,sid,v+1,t,bound,out,4)==0 and text(save,h)==packet
        assert relax(h,x,y,z,sid,v,t,bound,out,4)==4 and out[2]==count and out[3]==sid
        return text(save,h)
    finally:
        assert destroy(ctx)==1


def sdk_rock_shape(path,packet,sid,shape,overlap,words,origin=(5,5,13),cap=8):
    lib=C.CDLL(str(path.resolve()))
    U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
    def bind(name,result,*args):
        f=getattr(lib,name);f.restype=result;f.argtypes=args;return f
    create=bind("vloodx_session_create",U,C.c_uint32,U)
    load=bind("vloodx_session_seeded_load",U,U,P,N)
    save=bind("vloodx_seeded_checkpoint",U,U,P,N)
    inspect=bind("vloodx_seeded_rock_shape_v1",U,*([U]*7),P,N)
    query=bind("vloodx_seeded_rock_overlap_v1",U,*([U]*7),C.POINTER(C.c_double),N,P,N)
    destroy=bind("vloodx_session_destroy",C.c_uint32,U)
    ctx=create(1,262144);assert ctx
    try:
        data=packet.encode("ascii")
        h=load(ctx,(C.c_uint8*len(data)).from_buffer_copy(data),len(data));assert h
        def text(fn,*args):
            n=fn(*args,None,0);assert 0<n<=50331648
            out=(C.c_uint8*n)();assert fn(*args,out,n)==n
            return bytes(out).decode("ascii")
        base=(h,*origin,int(sid),cap,cap)
        assert json.loads(text(inspect,*base))==shape
        values=(C.c_double*len(words))(*words)
        assert json.loads(text(query,*base,values,len(words)))==overlap
        n=query(*base,values,len(words),None,0);short=(C.c_uint8*8)(*[127]*8)
        assert n>8 and query(*base,values,len(words),short,8)==n and bytes(short)==b"\x7f"*8
        assert query(*base,values,5,None,0)==0
        assert inspect(h,*origin,int(sid),cap,1,None,0)==0
        assert text(save,h)==packet
    finally:
        assert destroy(ctx)==1


def verify_adaptive_stone(c,sdk):
    # Actual connected shelf and porous columns, surrounded by known air.
    # The shape and query count exceed the native prefix admission threshold.
    c.tool("create",recipe=dict(version=1,seed=7,width=32,depth=16,height=16),
           bounds=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0),max_chunks=2)
    for z in range(4,10):
        for y in range(3,14):
            for x in range(3,14):
                cell=c.tool("inspect",x=x,y=y,z=z)
                if cell["id"]!="0":
                    c.tool("erase",x=x,y=y,z=z,id=cell["id"])
    cells={(x,y,z) for z in range(5,9) for y in range(4,13) for x in range(4,13)
           if z==5 or (x+y)%2==0}
    for x,y,z in sorted(cells):
        c.tool("put",x=x,y=y,z=z,material=1)
    origin=(4,4,5);sid=c.tool("inspect",x=4,y=4,z=5)["id"]
    kw=dict(x=4,y=4,z=5,id=sid,max_cells=256,max_boxes=256)
    checkpoint=export(c,"checkpoint_prepare")
    native=native_resident_cells(checkpoint)
    shape=c.tool("rock_shape",**kw)
    assert shape["cells"]==len(cells)==204 and len(shape["boxes"])==42 and not shape["unresolved"]
    assert sorted(i for b in shape["boxes"] for i in b["member_ids"])==sorted(str(native[p]["id"]) for p in cells)
    queries=[]
    for z in range(9,19):
        for y in range(7,23):
            for x in range(7,23):
                a,b,d=x*.25,y*.25,z*.25
                queries.append((a,b,d,a+.25,b+.25,d+.25))
    queries.extend([(-1e300,-1e300,-1e300,1e300,1e300,1e300),(1e299,1e299,1e299,1e300,1e300,1e300),
                    (1.5,2.,2.5,2.,2.5,3.),(1.5,2.,2.5,2.000000000000001,2.5,3.)])
    words=[v for q in queries for v in q]
    # Independent direct positive-volume test over actual native geometry.
    expected=[any(q[0]<(x+1)*.5 and q[3]>x*.5 and q[1]<(y+1)*.5 and q[4]>y*.5
                  and q[2]<(z+1)*.5 and q[5]>z*.5 for x,y,z in cells) for q in queries]
    assert expected[-4:]==[True,False,False,True]
    out=c.tool("rock_overlap",**kw,queries=words)
    assert out["cells"]==204 and out["boxes"]==42 and out["overlaps"]==expected
    assert len(queries)*len(shape["boxes"])>=100000
    assert out["tick"]==shape["tick"] and out["world_version"]==shape["world_version"]
    assert export(c,"checkpoint_prepare")==checkpoint
    if sdk:
        sdk_rock_shape(sdk,checkpoint,sid,shape,out,words,origin,256)
    # A broad all-hit batch is deliberately an early-hit fallback.
    broad=[1.5,1.5,2.0,7.0,7.0,5.0]*len(queries)
    broad_out=c.tool("rock_overlap",**kw,queries=broad)
    assert broad_out["overlaps"]==[True]*len(queries)
    assert broad_out["tick"]==out["tick"] and broad_out["world_version"]==out["world_version"]
    assert export(c,"checkpoint_prepare")==checkpoint
    if sdk:
        sdk_rock_shape(sdk,checkpoint,sid,shape,broad_out,broad,origin,256)

    c.tool("close",sha256=digest(checkpoint))
    print("PASS native adaptive compound C/MCP parity",len(queries),"queries",sum(expected),"hits",digest(checkpoint))


def native_resident_cells(packet):
    seeded=json.loads(json.loads(packet)["payload"])
    world=json.loads(json.loads(seeded["world"])["payload"])
    cx=(world["width"]+15)//16;cy=(world["depth"]+15)//16
    cells={}
    for chunk in world["chunks"]:
        key=chunk["key"]
        ox=(key%cx)*16;oy=(key//cx%cy)*16;oz=(key//(cx*cy))*16
        for row in chunk["occupied"]:
            i=row["index"]
            cells[(ox+i%16,oy+i//16%16,oz+i//256)]=row["cell"]
    return cells


def sdk_rock_batch(path, packet, version, tick, receipt):
    lib=C.CDLL(str(path.resolve()))
    U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
    def bind(name,result,*args):
        fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
    create=bind("vloodx_session_create",U,C.c_uint32,U)
    load=bind("vloodx_session_seeded_load",U,U,P,N)
    save=bind("vloodx_seeded_checkpoint",U,U,P,N)
    batch=bind("vloodx_seeded_rock_batch_step_v1",U,*([U]*5),C.POINTER(U),N)
    destroy=bind("vloodx_session_destroy",C.c_uint32,U)
    ctx=create(1,262144);assert ctx
    try:
        data=packet.encode("ascii")
        h=load(ctx,(C.c_uint8*len(data)).from_buffer_copy(data),len(data));assert h
        def cp():
            n=save(h,None,0);assert 0<n<=50331648
            out=(C.c_uint8*n)();assert save(h,out,n)==n
            return bytes(out).decode("ascii")
        assert cp()==packet
        sentinel=(U*1)(123456)
        assert batch(h,version,tick,512,514,sentinel,1)==10 and sentinel[0]==123456 and cp()==packet
        out=(U*10)()
        assert batch(h,version+1,tick,512,514,out,10)==0 and cp()==packet
        assert batch(h,version,tick,512,513,out,10)==0 and cp()==packet
        assert batch(h,version,tick,512,514,out,10)==10
        keys=("tick","world_version","components","examined_cells","stone_cells","anchored","unresolved","oversized","moved_components","moved_cells")
        assert tuple(out)==tuple(int(receipt[k]) for k in keys)
        return cp()
    finally:
        assert destroy(ctx)==1


def sdk_idle_rock_steps(path,packet,version,tick,receipts,max_cells,max_moves):
    lib=C.CDLL(str(path.resolve()))
    U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
    def bind(name,result,*args):
        fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
    create=bind("vloodx_session_create",U,C.c_uint32,U)
    load=bind("vloodx_session_seeded_load",U,U,P,N)
    save=bind("vloodx_seeded_checkpoint",U,U,P,N)
    batch=bind("vloodx_seeded_rock_batch_step_v1",U,*([U]*5),C.POINTER(U),N)
    destroy=bind("vloodx_session_destroy",C.c_uint32,U)
    ctx=create(1,262144);assert ctx
    try:
        data=packet.encode("ascii")
        h=load(ctx,(C.c_uint8*len(data)).from_buffer_copy(data),len(data));assert h
        keys=("tick","world_version","components","examined_cells","stone_cells","anchored","unresolved","oversized","moved_components","moved_cells")
        for receipt in receipts:
            out=(U*10)()
            assert batch(h,version,tick,max_cells,max_moves,out,10)==10
            assert tuple(out)==tuple(int(receipt[k]) for k in keys)
            version=int(out[1]);tick=int(out[0])
        n=save(h,None,0);assert 0<n<=50331648
        out=(C.c_uint8*n)();assert save(h,out,n)==n
        return bytes(out).decode("ascii")
    finally:
        assert destroy(ctx)==1


def verify_living_matter(server, sdk):
    c = Client(server)
    try:
        b = dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create", recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        assert c.tool("gravity_get")["gravity_m_s2"] == 9.81
        c.tool("gravity_set",fail=True)
        c.tool("gravity_set",fail=True,gravity_m_s2=-1)
        assert c.tool("gravity_set",gravity_m_s2=0)["gravity_m_s2"] == 0
        for i in range(8):
            pos=dict(x=4+i%2,y=4+(i//2)%2,z=4+i//4)
            cell=c.tool("inspect",**pos)
            if cell["material"]: c.tool("erase",**pos,id=cell["id"])
            c.tool("put",**pos,material=8 if i==4 else 11 if i==7 else 1)
        atom_xyz=dict(x=4,y=4,z=4,atom_level=1)
        start=export(c,"checkpoint_prepare")
        atom=c.tool("atom_region",**atom_xyz)
        assert atom["summary"]["atom_count"]==4096 and atom["summary"]["volume_m3"]==1.0
        assert len(atom["spans"])==8 and [a["material"] for a in atom["spans"]]==[1,1,1,1,8,1,1,11]
        c.tool("atom_region",x=4,y=4,z=4,fail=True)
        c.tool("atom_region",x=5,y=4,z=4,atom_level=1,fail=True)
        c.tool("atom_region",**atom_xyz,id="1",fail=True)
        assert export(c,"checkpoint_prepare")==start
        xyz=dict(x=7,y=7,z=12)
        old=c.tool("inspect",**xyz)
        if old["material"]: c.tool("erase",**xyz,id=old["id"])
        c.tool("put",**xyz,material=1)
        native=c.tool("inspect",**xyz)
        c.tool("fragment_break",fail=True,**xyz,id=native["id"],normal=[0,0,0])
        stats=c.tool("fragment_break",**xyz,id=native["id"],normal=[1,0,0])
        assert stats["pieces"]==8 and stats["volume_units"]==512 and stats["ticks"]=="0"
        assert c.tool("inspect",**xyz)["material"]==0
        assert c.tool("fragment_step")["ticks"]=="1"
        assert c.tool("fragment_stats")["volume_units"]==512
        water_xyz=dict(x=12,y=12,z=12)
        old=c.tool("inspect",**water_xyz)
        if old["material"]: c.tool("erase",**water_xyz,id=old["id"])
        c.tool("put",**water_xyz,material=3)
        liquid=c.tool("liquid_open",bounds=b)
        assert liquid["roots"]==1 and liquid["parcels"]==8 and liquid["mass_kg"]==125
        assert c.tool("inspect",**water_xyz)["material"]==0
        c.tool("liquid_open",bounds=b,fail=True)
        assert c.tool("liquid_step")["tick"]=="1"
        packet=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()))
            U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            grav=bind("vloodx_seeded_gravity_get",C.c_uint32,U,C.POINTER(C.c_double),N)
            setgrav=bind("vloodx_seeded_gravity_set",C.c_uint32,U,C.c_double)
            inspect=bind("vloodx_seeded_fragment_stats",U,U,C.POINTER(U),N)
            step=bind("vloodx_seeded_fragment_step",C.c_uint32,U)
            liquid_step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            liquid_stats=bind("vloodx_seeded_liquid_stats",U,U,C.POINTER(U),N)
            atom_region=bind("vloodx_seeded_atom_region",U,U,U,U,U,U,P,N)
            liquid_inject=bind("vloodx_seeded_liquid_inject",C.c_uint32,U,U,U,U)
            liquid_sources=bind("vloodx_seeded_liquid_injected_roots",C.c_uint32,U,C.POINTER(U),N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144)
            assert ctx
            try:
                raw=packet.encode("ascii")
                h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw))
                assert h
                length=atom_region(h,4,4,4,1,None,0)
                assert length>0
                short=(C.c_uint8*4)(9,9,9,9)
                assert atom_region(h,4,4,4,1,short,4)==length and bytes(short)==b"\x09"*4
                data=(C.c_uint8*length)()
                assert atom_region(h,4,4,4,1,data,length)==length
                assert json.loads(bytes(data))==atom
                assert atom_region(h,7,7,12,0,None,0)==0
                c.tool("atom_region",x=7,y=7,z=12,atom_level=0,fail=True)
                out=(C.c_double*1)()
                assert grav(h,out,1)==1 and out[0]==0
                assert setgrav(h,-1)==0
                assert setgrav(h,1.62)==1 and grav(h,out,1)==1 and out[0]==1.62
                assert c.tool("gravity_set",gravity_m_s2=1.62)["gravity_m_s2"]==1.62
                receipt=(U*4)()
                assert inspect(h,receipt,4)==4 and tuple(receipt)==(1,8,512,1)
                assert step(h)==1 and c.tool("fragment_step")["ticks"]=="2"
                liquid_receipt=(U*6)()
                assert liquid_stats(h,liquid_receipt,6)==6 and tuple(liquid_receipt[:4])==(1,8,1,1)
                assert liquid_step(h)==1 and c.tool("liquid_step")["tick"]=="2"
                c.tool("liquid_inject",fail=True)
                c.tool("liquid_inject",**water_xyz,fail=True)
                assert liquid_inject(h,12,12,12)==0
                source=(U*1)()
                assert liquid_sources(h,source,1)==1 and source[0]==0
                inject_xyz=dict(x=14,y=14,z=14)
                assert c.tool("inspect",**inject_xyz)["material"]==0
                assert liquid_inject(h,14,14,14)==1
                added=c.tool("liquid_inject",**inject_xyz)
                assert added["injected_roots"]==1 and added["mass_kg"]==250 and added["parcels"]==16
                assert liquid_sources(h,source,1)==1 and source[0]==1
                assert liquid_inject(h,14,14,14)==0
                c.tool("liquid_inject",**inject_xyz,fail=True)
                assert liquid_step(h)==1 and c.tool("liquid_step")["tick"]=="3"
                n=save(h,None,0)
                data=(C.c_uint8*n)()
                assert save(h,data,n)==n
                assert bytes(data).decode("ascii")==export(c,"checkpoint_prepare")
                print("PASS native atom region C/MCP exact mixed material spans, 4096 atoms, 1 m³, atomic short output and dynamic-matter rejection; V5 source continuation exact")
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()


def verify_metric_soil(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for y in range(6,10):
            for x in range(6,10):
                for z in range(3,9):
                    pos=dict(x=x,y=y,z=z)
                    cell=c.tool("inspect",**pos)
                    if cell["material"]: c.tool("erase",**pos,id=cell["id"])
                c.tool("put",x=x,y=y,z=4,material=8)
        c.tool("put",x=7,y=7,z=5,material=3)
        start=c.tool("liquid_open",bounds=b)
        assert start["parcels"]==8 and start["retained_parcels"]==0 and start["mass_kg"]==125
        for _ in range(40): c.tool("liquid_step")
        target=None
        for y in range(6,10):
            for x in range(6,10):
                pos=dict(x=x,y=y,z=4)
                found=c.tool("liquid_contact",**pos)["id"]
                if found!="0" and target is None: target=(pos,found)
        assert target, "native contact not found"
        host,pid=target
        packet=export(c,"checkpoint_prepare")
        c.tool("liquid_absorb",**host,id="0",fail=True)
        assert export(c,"checkpoint_prepare")==packet
        if sdk:
            lib=C.CDLL(str(sdk.resolve()))
            U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            contact=bind("vloodx_seeded_liquid_contact",U,U,U,U,U)
            absorb=bind("vloodx_seeded_liquid_absorb",C.c_uint32,U,U,U,U,U)
            release=bind("vloodx_seeded_liquid_release",C.c_uint32,U,U,U,U,U)
            soil=bind("vloodx_seeded_metric_soil",U,U,U,U,U,P,N)
            retained=bind("vloodx_seeded_liquid_retained",U,U,C.POINTER(U),N)
            erase=bind("vloodx_seeded_erase",C.c_uint32,U,U,U,U,U)
            wetting=bind("vloodx_seeded_liquid_wetting",C.c_uint32,U,U,U,C.POINTER(U),N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144)
            assert ctx
            try:
                raw=packet.encode("ascii")
                h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw))
                assert h
                hx,hy,hz=host["x"],host["y"],host["z"]
                assert contact(h,hx,hy,hz)==int(pid)
                assert absorb(h,int(pid),hx,hy,hz)==1
                got=c.tool("liquid_absorb",**host,id=pid)
                assert got["parcels"]==7 and got["retained_parcels"]==1 and got["retained_mass_kg"]==15.625 and got["mass_kg"]==125
                wet=c.tool("metric_soil",**host)
                assert wet["retained_parcels"]==1 and wet["water_mg"]==15625000
                n=soil(h,hx,hy,hz,None,0)
                data=(C.c_uint8*n)()
                assert soil(h,hx,hy,hz,data,n)==n and json.loads(bytes(data))==wet
                stats=(U*2)()
                assert retained(h,stats,2)==2 and stats[0]==1 and struct.unpack("d",struct.pack("Q",stats[1]))[0]==15.625
                def state():
                    n=save(h,None,0); buf=(C.c_uint8*n)()
                    assert save(h,buf,n)==n
                    return bytes(buf).decode("ascii")
                saved=state()
                assert saved==export(c,"checkpoint_prepare")
                n=(U*1)()
                c.tool("liquid_wetting",dt_ms=100,fail=True)
                assert wetting(h,100,100001,n,1)==0
                assert wetting(h,100,10000,n,1)==1 and c.tool("liquid_wetting",dt_ms=100,conductivity_um_s=10000)["moved"]==n[0]
                saved=state()
                assert saved==export(c,"checkpoint_prepare")
                assert wetting(h,100,10000,n,1)==1 and n[0]==0
                assert c.tool("liquid_wetting",dt_ms=100,conductivity_um_s=10000)["moved"]==0
                assert state()==saved==export(c,"checkpoint_prepare")
                assert absorb(h,int(pid),hx,hy,hz)==0
                c.tool("liquid_absorb",**host,id=pid,fail=True)
                c.tool("erase",**host,id="0",fail=True)
                assert state()==saved==export(c,"checkpoint_prepare")
                assert release(h,int(pid),hx,hy,hz-1)==1
                done=c.tool("liquid_release",x=hx,y=hy,z=hz-1,id=pid)
                assert done["parcels"]==8 and done["retained_parcels"]==0 and done["mass_kg"]==125
                assert state()==export(c,"checkpoint_prepare")
                print("PASS native metric soil C/MCP exact retain/release of water identity, 15.625 kg pore water, V6 checkpoint and total 125 kg")
                # Restore the original wet checkpoint in an independent context.
                other=Client(server)
                ctx2=create(1,262144)
                assert ctx2
                try:
                    import_data(other,"checkpoint",saved)
                    raw=saved.encode("ascii")
                    h2=load(ctx2,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw))
                    assert h2 and erase(h2,hx,hy,hz,int(wet["host"]))==1
                    other.tool("erase",**host,id=wet["host"])
                    n2=save(h2,None,0); buf2=(C.c_uint8*n2)()
                    assert save(h2,buf2,n2)==n2 and bytes(buf2).decode("ascii")==export(other,"checkpoint_prepare")
                    assert other.tool("inspect",**host)["material"]==0
                    assert retained(h2,stats,2)==2 and stats[0]==0
                    print("PASS wet-soil excavation C/MCP exact continuation, original water identity retained")
                finally:
                    other.close()
                    assert destroy(ctx2)==1
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()



def verify_liquid_expansion(server,sdk):
    c=Client(server)
    try:
        left=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        both=dict(left,x1=1)
        c.tool("create",recipe=dict(version=1,seed=7,width=32,depth=16,height=16),bounds=both,max_chunks=2)
        for x,y,z in [(15,7,12),(20,9,12)]:
            pos=dict(x=x,y=y,z=z)
            cell=c.tool("inspect",**pos)
            if cell["material"]: c.tool("erase",**pos,id=cell["id"])
            c.tool("put",**pos,material=3)
        assert c.tool("liquid_open",bounds=left)["mass_kg"]==125
        packet=export(c,"checkpoint_prepare")
        c.tool("liquid_expand",fail=True)
        c.tool("liquid_expand",bounds=left,fail=True)
        c.tool("liquid_expand",bounds=dict(both,x1=2),fail=True)
        assert export(c,"checkpoint_prepare")==packet
        got=c.tool("liquid_expand",bounds=both)
        assert got["mass_kg"]==250 and got["roots"]==2 and got["parcels"]==16 and got["injected_roots"]==0
        assert c.tool("inspect",x=20,y=9,z=12)["material"]==0
        assert c.tool("liquid_step")["tick"]=="1"
        after=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            expand=bind("vloodx_seeded_liquid_expand",C.c_uint32,U,U,U,U,U,U,U)
            step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(2,262144)
            assert ctx
            try:
                raw=packet.encode("ascii")
                h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                assert expand(h,0,0,0,0,0,0)==0 and expand(h,0,0,0,2,0,0)==0
                n=save(h,None,0);b=(C.c_uint8*n)();assert save(h,b,n)==n and bytes(b).decode("ascii")==packet
                assert expand(h,0,0,0,1,0,0)==1 and step(h)==1
                n=save(h,None,0);b=(C.c_uint8*n)();assert save(h,b,n)==n and bytes(b).decode("ascii")==after
                print("PASS native C/MCP bounded liquid expansion, existing plus adjacent root, 250 kg, exact checkpoint continuation")
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()


def verify_liquid_reframe(server,sdk):
    c=Client(server); direct=Client(server)
    try:
        both=dict(x0=0,y0=0,z0=0,x1=1,y1=0,z1=0)
        right=dict(both,x0=1); left=dict(both,x1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=32,depth=16,height=16),bounds=both,max_chunks=2)
        pos=dict(x=20,y=9,z=12);cell=c.tool("inspect",**pos)
        if cell["material"]: c.tool("erase",**pos,id=cell["id"])
        c.tool("put",**pos,material=3)
        assert c.tool("liquid_open",bounds=both)["mass_kg"]==125
        original=export(c,"checkpoint_prepare")
        import_data(direct,"checkpoint",original)
        direct.tool("liquid_reframe",bounds=left,fail=True)
        assert export(direct,"checkpoint_prepare")==original
        assert direct.tool("liquid_reframe",bounds=right)["mass_kg"]==125
        direct_after=export(direct,"checkpoint_prepare")
        assert json.loads(json.loads(direct_after)["payload"])["version"]==7
        plan_text=export(c,"region_prepare",bounds=right);plan=json.loads(plan_text)
        request=json.dumps(dict(schema_version=1,bounds=right,world_version=plan["world_version"],tick=plan["tick"],token=plan["token"],packets=[]),separators=(",",":"))
        import_data(c,"region",request,commit_op="region_import_commit_live",plan_sha256=digest(plan_text))
        assert c.tool("liquid_stats")["resident"] and c.tool("liquid_step")["tick"]=="1"
        live_after=export(c,"checkpoint_prepare")
        assert json.loads(json.loads(live_after)["payload"])["version"]==7
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            reframe=bind("vloodx_seeded_liquid_reframe",C.c_uint32,U,U,U,U,U,U,U)
            switch=bind("vloodx_seeded_region_switch_live",U,U,P,N,P,N)
            step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(2,524288);assert ctx
            try:
                raw=original.encode("ascii");buf=(C.c_uint8*len(raw)).from_buffer_copy(raw)
                h=load(ctx,buf,len(raw));other=load(ctx,buf,len(raw));assert h and other
                def state(handle):
                    n=save(handle,None,0);data=(C.c_uint8*n)();assert save(handle,data,n)==n
                    return bytes(data).decode("ascii")
                assert reframe(h,0,0,0,0,0,0)==0 and state(h)==original
                assert reframe(h,1,0,0,1,0,0)==1 and state(h)==direct_after
                data=request.encode("ascii");inp=(C.c_uint8*len(data)).from_buffer_copy(data)
                n=switch(other,inp,len(data),None,0);assert n>0 and state(other)==original
                short=(C.c_uint8*4)(9,9,9,9)
                assert switch(other,inp,len(data),short,4)==n and bytes(short)==b"\x09"*4 and state(other)==original
                out=(C.c_uint8*n)();assert switch(other,inp,len(data),out,n)>0
                assert step(other)==1 and state(other)==live_after
                print("PASS resident water V7 reframe and atomic live stream C/MCP exact checkpoint, short-buffer refusal, 125 kg active after paging")
            finally:
                assert destroy(ctx)==1
    finally:
        direct.close();c.close()


def verify_metric_solid_heat(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for x in range(5,9):
            for y in range(5,8):
                for z in range(9,12):
                    pos=dict(x=x,y=y,z=z);cell=c.tool("inspect",**pos)
                    if cell["material"]: c.tool("erase",**pos,id=cell["id"])
        a=dict(x=6,y=6,z=10);b=dict(x=7,y=6,z=10)
        c.tool("put",**a,material=1);c.tool("put",**b,material=1)
        initial=export(c,"checkpoint_prepare")
        assert c.tool("metric_heat_enable")["enabled"]
        t=c.tool("metric_heat_cell",**a);pid=int(t["id"])
        assert t["capacity_mj_k"]==266625000 and t["temperature_mc"]==20000
        before=export(c,"checkpoint_prepare")
        c.tool("metric_heat_add",**a,id=str(pid+1),delta_mj=5332500000,fail=True)
        c.tool("metric_heat_add",**a,id=str(pid),fail=True)
        assert export(c,"checkpoint_prepare")==before
        assert c.tool("metric_heat_add",**a,id=str(pid),delta_mj=5332500000)["temperature_mc"]==40000
        r=c.tool("metric_heat_step",dt_ms=1000)
        cold=c.tool("metric_heat_cell",**b)
        assert cold["heat_mj"]==30000 and r["total_mj"]=="5332500000" and r["residual_mj"]=="0"
        final=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            enable=bind("vloodx_seeded_metric_heat_enable",C.c_uint32,U)
            add=bind("vloodx_seeded_metric_heat_add",C.c_uint32,U,U,U,U,U,C.c_int64)
            step=bind("vloodx_seeded_metric_heat_step",C.c_uint32,U,U)
            cell=bind("vloodx_seeded_metric_heat_cell",U,U,U,U,U,P,N)
            stats=bind("vloodx_seeded_metric_heat_stats",U,U,P,N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                assert enable(h)==1
                assert add(h,6,6,10,pid+1,5332500000)==0
                assert add(h,6,6,10,pid,5332500000)==1 and step(h,1000)==1
                def receipt(fn,*args):
                    length=fn(h,*args,None,0);buf=(C.c_uint8*length)()
                    assert fn(h,*args,buf,length)==length
                    return json.loads(bytes(buf))
                assert receipt(cell,7,6,10)==cold and receipt(stats)==r
                length=save(h,None,0);buf=(C.c_uint8*length)();assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS native metric solid heat C/MCP exact 0.5m capacity, 30J transfer, stale refusal and checkpoint")
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_metric_coupled_heat(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for y in range(6,10):
            for x in range(6,10):
                for z in range(4,9):
                    pos=dict(x=x,y=y,z=z);cell=c.tool("inspect",**pos)
                    if cell["material"]: c.tool("erase",**pos,id=cell["id"])
                c.tool("put",x=x,y=y,z=4,material=1)
        c.tool("put",x=7,y=7,z=5,material=3)
        assert c.tool("liquid_open",bounds=b)["mass_kg"]==125
        assert c.tool("metric_heat_enable")["enabled"]
        pos=dict(x=7,y=7,z=4);pid=int(c.tool("metric_heat_cell",**pos)["id"])
        initial=export(c,"checkpoint_prepare")
        assert c.tool("metric_heat_add",**pos,id=str(pid),delta_mj=5332500000)["temperature_mc"]==40000
        for _ in range(10):
            for _ in range(12): c.tool("liquid_step")
            c.tool("liquid_thermal_step",dt_ms=100)
        receipt=c.tool("combined_heat_stats")
        assert int(receipt["water_mj"])>0 and receipt["total_mj"]=="5332500000" and receipt["residual_mj"]=="0"
        final=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            add=bind("vloodx_seeded_metric_heat_add",C.c_uint32,U,U,U,U,U,C.c_int64)
            step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            thermal=bind("vloodx_seeded_liquid_thermal_step",C.c_uint32,U,U,C.POINTER(U),N)
            stats=bind("vloodx_seeded_combined_heat_stats",U,U,P,N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                assert add(h,7,7,4,pid,5332500000)==1
                n=(U*1)()
                for _ in range(10):
                    for _ in range(12): assert step(h)==1
                    assert thermal(h,100,n,1)==1
                length=stats(h,None,0);buf=(C.c_uint8*length)()
                assert stats(h,buf,length)==length and json.loads(bytes(buf))==receipt
                length=save(h,None,0);buf=(C.c_uint8*length)();assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS native metric solid-water heat C/MCP exact gravity/contact, combined energy ledger and checkpoint")
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_metric_phase_solid_heat(server,sdk):
    for kind in (13,14):
        c=Client(server)
        try:
            b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
            c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
            for y in range(5,11):
                for x in range(5,11):
                    for z in range(4,10):
                        pos=dict(x=x,y=y,z=z);cell=c.tool("inspect",**pos)
                        if cell["material"]:c.tool("erase",**pos,id=cell["id"])
                    c.tool("put",x=x,y=y,z=4,material=1)
            if kind==14:
                c.tool("put",x=6,y=7,z=6,material=1)
                c.tool("gravity_set",gravity_m_s2=0)
            c.tool("put",x=7,y=7,z=7 if kind==13 else 6,material=3)
            c.tool("liquid_open",bounds=b);c.tool("metric_heat_enable")
            pid=13835058055282163713;delta=-6526250000 if kind==13 else 40495625000
            c.tool("liquid_heat",id=str(pid),delta_mj=delta)
            initial=export(c,"checkpoint_prepare")
            ticks=240 if kind==13 else 12
            for _ in range(ticks):c.tool("liquid_step")
            c.tool("liquid_thermal_step",dt_ms=100)
            receipt=c.tool("combined_heat_stats")
            assert receipt["residual_mj"]=="0" and (int(receipt["solid_mj"])<0 if kind==13 else int(receipt["solid_mj"])>0)
            final=export(c,"checkpoint_prepare")
            if sdk:
                lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
                def bind(name,restype,*args):
                    f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
                create=bind("vloodx_session_create",U,C.c_uint32,U)
                load=bind("vloodx_session_seeded_load",U,U,P,N)
                save=bind("vloodx_seeded_checkpoint",U,U,P,N)
                step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
                thermal=bind("vloodx_seeded_liquid_thermal_step",C.c_uint32,U,U,C.POINTER(U),N)
                stats=bind("vloodx_seeded_combined_heat_stats",U,U,P,N)
                destroy=bind("vloodx_session_destroy",C.c_uint32,U)
                ctx=create(1,262144);assert ctx
                try:
                    raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                    n=(U*1)()
                    for _ in range(ticks):assert step(h)==1
                    assert thermal(h,100,n,1)==1
                    length=stats(h,None,0);buf=(C.c_uint8*length)()
                    assert stats(h,buf,length)==length and json.loads(bytes(buf))==receipt
                    length=save(h,None,0);buf=(C.c_uint8*length)();assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                    print(f"PASS native metric phase {kind} solid C/MCP exact thermal contact and checkpoint")
                finally:
                    assert destroy(ctx)==1
        finally:
            c.close()

def verify_metric_fragment_heat(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for x in range(5,9):
            for y in range(5,8):
                for z in range(9,12):
                    pos=dict(x=x,y=y,z=z);cell=c.tool("inspect",**pos)
                    if cell["material"]:c.tool("erase",**pos,id=cell["id"])
        pos=dict(x=6,y=6,z=10);c.tool("put",**pos,material=1)
        c.tool("metric_heat_enable")
        sid=int(c.tool("metric_heat_cell",**pos)["id"])
        c.tool("metric_heat_add",**pos,id=str(sid),delta_mj=5332500003)
        initial=export(c,"checkpoint_prepare")
        fid=9223372036854775809
        c.tool("fragment_break",**pos,id=str(sid),normal=[1,0,0])
        assert c.tool("fragment_temperature",id=str(fid))["temperature_mc"]==40000
        c.tool("fragment_heat",id=str(fid),delta_mj=33328125)
        c.tool("fragment_break",x=0,y=0,z=0,id=str(fid),normal=[1,0,0])
        stale=export(c,"checkpoint_prepare")
        c.tool("fragment_heat",id=str(fid),delta_mj=1,fail=True)
        assert export(c,"checkpoint_prepare")==stale
        for _ in range(12):c.tool("fragment_step")
        thermal=c.tool("fragment_heat_stats")
        receipt=c.tool("combined_heat_stats")
        final=export(c,"checkpoint_prepare")
        assert thermal["live_entries"]==15 and thermal["residual_mj"]=="0"
        assert receipt["total_mj"]=="5365828128" and receipt["solid_removed_mj"]=="0" and receipt["residual_mj"]=="0"
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P,D=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8),C.c_double
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            cut=bind("vloodx_seeded_fragment_break",C.c_uint32,U,U,U,U,U,D,D,D)
            add=bind("vloodx_seeded_fragment_heat",C.c_uint32,U,U,C.c_int64)
            step=bind("vloodx_seeded_fragment_step",C.c_uint32,U)
            stats=bind("vloodx_seeded_fragment_heat_stats",U,U,P,N)
            total=bind("vloodx_seeded_combined_heat_stats",U,U,P,N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                assert cut(h,6,6,10,sid,1,0,0)==1
                assert add(h,fid,33328125)==1 and cut(h,0,0,0,fid,1,0,0)==1
                assert add(h,fid,1)==0
                for _ in range(12):assert step(h)==1
                def read(fn):
                    length=fn(h,None,0);buf=(C.c_uint8*length)();assert fn(h,buf,length)==length
                    return json.loads(bytes(buf))
                assert read(stats)==thermal and read(total)==receipt
                length=save(h,None,0);buf=(C.c_uint8*length)();assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS native metric warm fragment C/MCP exact signed enthalpy, subdivision, gravity, stale identity and V11 checkpoint")
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_metric_fragment_contact_heat(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for y in range(5,11):
            for x in range(5,11):
                for z in range(4,10):
                    pos=dict(x=x,y=y,z=z);cell=c.tool("inspect",**pos)
                    if cell["material"]:c.tool("erase",**pos,id=cell["id"])
                c.tool("put",x=x,y=y,z=4,material=1)
        pos=dict(x=7,y=7,z=7);c.tool("put",**pos,material=1);c.tool("metric_heat_enable")
        sid=int(c.tool("metric_heat_cell",**pos)["id"])
        c.tool("metric_heat_add",**pos,id=str(sid),delta_mj=5332500000)
        c.tool("fragment_break",**pos,id=str(sid),normal=[1,0,0])
        initial=export(c,"checkpoint_prepare")
        c.tool("fragment_thermal_step",dt_ms=100)
        for _ in range(20):
            for _ in range(12):c.tool("fragment_step")
            c.tool("fragment_thermal_step",dt_ms=100)
        contact=c.tool("fragment_contact_heat_stats");receipt=c.tool("combined_heat_stats")
        final=export(c,"checkpoint_prepare")
        assert int(contact["terrain_net_mj"])<0 and int(contact["contacts"])>0
        assert receipt["total_mj"]=="5332500000" and receipt["net_input_mj"]=="5332500000" and receipt["residual_mj"]=="0"
        assert c.tool("fragment_thermal_step",dt_ms=100)==contact and export(c,"checkpoint_prepare")==final
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            step=bind("vloodx_seeded_fragment_step",C.c_uint32,U)
            thermal=bind("vloodx_seeded_fragment_thermal_step",C.c_uint32,U,U,C.POINTER(U),N)
            stats=bind("vloodx_seeded_fragment_contact_heat_stats",U,U,P,N)
            total=bind("vloodx_seeded_combined_heat_stats",U,U,P,N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                n=(U*1)();assert thermal(h,100,n,1)==1 and n[0]==0
                for _ in range(20):
                    for _ in range(12):assert step(h)==1
                    assert thermal(h,100,n,1)==1
                def read(fn):
                    length=fn(h,None,0);buf=(C.c_uint8*length)();assert fn(h,buf,length)==length
                    return json.loads(bytes(buf))
                assert read(stats)==contact and read(total)==receipt
                assert thermal(h,100,n,1)==1 and n[0]==0
                length=save(h,None,0);buf=(C.c_uint8*length)();assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS native metric fragment terrain contact C/MCP exact timed transfer, combined ledger and V12 checkpoint")
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_metric_fragment_water_heat(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for y in range(5,11):
            for x in range(5,11):
                for z in range(4,10):
                    pos=dict(x=x,y=y,z=z);cell=c.tool("inspect",**pos)
                    if cell["material"]:c.tool("erase",**pos,id=cell["id"])
                c.tool("put",x=x,y=y,z=4,material=1)
        pos=dict(x=7,y=7,z=5);c.tool("put",**pos,material=1)
        c.tool("put",x=7,y=7,z=6,material=3);c.tool("liquid_open",bounds=b);c.tool("metric_heat_enable")
        sid=int(c.tool("metric_heat_cell",**pos)["id"])
        c.tool("metric_heat_add",**pos,id=str(sid),delta_mj=5332500000)
        c.tool("fragment_break",**pos,id=str(sid),normal=[1,0,0])
        initial=export(c,"checkpoint_prepare")
        for _ in range(10):
            for _ in range(12):
                c.tool("fragment_step");c.tool("liquid_step")
            c.tool("liquid_thermal_step",dt_ms=100)
        contact=c.tool("fragment_contact_heat_stats");receipt=c.tool("combined_heat_stats")
        final=export(c,"checkpoint_prepare")
        assert int(contact["water_net_mj"])<0 and int(contact["contacts"])>0
        assert receipt["total_mj"]=="5332500000" and receipt["net_input_mj"]=="5332500000" and receipt["residual_mj"]=="0"
        assert export(c,"checkpoint_prepare")==final
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            fstep=bind("vloodx_seeded_fragment_step",C.c_uint32,U)
            lstep=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            thermal=bind("vloodx_seeded_liquid_thermal_step",C.c_uint32,U,U,C.POINTER(U),N)
            stats=bind("vloodx_seeded_fragment_contact_heat_stats",U,U,P,N)
            total=bind("vloodx_seeded_combined_heat_stats",U,U,P,N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                n=(U*1)()
                for _ in range(10):
                    for _ in range(12):assert fstep(h)==1 and lstep(h)==1
                    assert thermal(h,100,n,1)==1
                def read(fn):
                    length=fn(h,None,0);buf=(C.c_uint8*length)();assert fn(h,buf,length)==length
                    return json.loads(bytes(buf))
                assert read(stats)==contact and read(total)==receipt
                assert thermal(h,100,n,1)==1 and n[0]==0
                length=save(h,None,0);buf=(C.c_uint8*length)();assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS native metric fragment-water C/MCP exact actual mixed contact, combined energy and V12 continuation")
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_liquid_thermal(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for y in range(6,10):
            for x in range(6,10):
                for z in range(4,9):
                    pos=dict(x=x,y=y,z=z);cell=c.tool("inspect",**pos)
                    if cell["material"]: c.tool("erase",**pos,id=cell["id"])
                c.tool("put",x=x,y=y,z=4,material=1)
        c.tool("put",x=7,y=7,z=5,material=3)
        assert c.tool("liquid_open",bounds=b)["mass_kg"]==125
        pid=13835058055282163713;heat=2615000000
        original=export(c,"checkpoint_prepare")
        c.tool("liquid_heat",id=str(pid),fail=True)
        c.tool("liquid_heat",id=str(pid),delta_mj=43614375001,fail=True)
        c.tool("liquid_heat",id="0",delta_mj=1,fail=True)
        assert export(c,"checkpoint_prepare")==original
        hot=c.tool("liquid_heat",id=str(pid),delta_mj=heat)
        assert hot["temperature_mc"]==60000 and hot["energy_mj"]==heat
        t=c.tool("liquid_thermal_step",dt_ms=100)
        assert t["contacts"]=="0" and t["total_energy_mj"]==heat
        for _ in range(12): c.tool("liquid_step")
        t=c.tool("liquid_thermal_step",dt_ms=100)
        assert int(t["contacts"])>0 and t["residual_mj"]==0 and t["total_energy_mj"]==heat
        cold=c.tool("liquid_temperature",id=str(pid));assert cold["energy_mj"]<heat
        final=export(c,"checkpoint_prepare")
        assert json.loads(json.loads(final)["payload"])["version"]==8
        assert c.tool("liquid_thermal_step",dt_ms=100)==t and export(c,"checkpoint_prepare")==final
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            add=bind("vloodx_seeded_liquid_heat",C.c_uint32,U,U,C.c_int64)
            step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            thermal=bind("vloodx_seeded_liquid_thermal_step",C.c_uint32,U,U,C.POINTER(U),N)
            temp=bind("vloodx_seeded_liquid_temperature",U,U,U,P,N)
            stats=bind("vloodx_seeded_liquid_thermal_stats",U,U,P,N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=original.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                assert add(h,pid,43614375001)==0 and add(h,pid,heat)==1
                n=(U*1)();assert thermal(h,100,n,1)==1 and n[0]==0
                for _ in range(12): assert step(h)==1
                assert thermal(h,100,n,1)==1 and n[0]>0
                def receipt(fn,*args):
                    length=fn(h,*args,None,0);buf=(C.c_uint8*length)()
                    assert fn(h,*args,buf,length)==length
                    return json.loads(bytes(buf))
                assert receipt(temp,pid)==cold and receipt(stats)==t
                length=save(h,None,0);buf=(C.c_uint8*length)();assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS native liquid V8 metric heat diffusion C/MCP exact conserved input and checkpoint bytes")
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_water_phase(server,sdk):
    c=Client(server); replay=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for y in range(5,11):
            for x in range(5,11):
                for z in range(4,10):
                    pos=dict(x=x,y=y,z=z);cell=c.tool("inspect",**pos)
                    if cell["material"]: c.tool("erase",**pos,id=cell["id"])
                c.tool("put",x=x,y=y,z=4,material=1)
        c.tool("put",x=7,y=7,z=7,material=3)
        assert c.tool("liquid_open",bounds=b)["mass_kg"]==125
        pid=13835058055282163713;freeze=-6526250000;latent=5218750000
        original=export(c,"checkpoint_prepare")
        c.tool("liquid_heat",id=str(pid),delta_mj=-2000000000)
        partial=c.tool("liquid_phase",id=str(pid))
        assert partial["phase"]==3 and partial["temperature_mc"]==0 and 0<partial["latent_solid_permille"]<1000
        partial_cp=export(c,"checkpoint_prepare")
        assert json.loads(json.loads(partial_cp)["payload"])["version"]==9
        c.tool("liquid_heat",id=str(pid),delta_mj=freeze+2000000000)
        frozen=c.tool("liquid_phase",id=str(pid))
        assert frozen["phase"]==13 and frozen["mass_kg"]==15.625 and frozen["temperature_mc"]==0
        assert abs(frozen["volume_m3"]*917-15.625)<1e-9
        frozen_cp=export(c,"checkpoint_prepare")
        assert json.loads(json.loads(frozen_cp)["payload"])["version"]==9
        import_data(replay,"checkpoint",frozen_cp)
        assert replay.tool("liquid_phase",id=str(pid))==frozen and export(replay,"checkpoint_prepare")==frozen_cp
        c.tool("liquid_heat",id=str(pid),delta_mj=latent-1)
        nsteps=0
        for _ in range(240):
            c.tool("liquid_step");nsteps+=1
            if nsteps%12==0:
                c.tool("liquid_thermal_step",dt_ms=100)
                if c.tool("liquid_phase",id=str(pid))["phase"]==3: break
        thawed=c.tool("liquid_phase",id=str(pid))
        stats=c.tool("liquid_thermal_stats")
        assert thawed["phase"]==3 and thawed["mass_kg"]==15.625
        assert stats["total_energy_mj"]==-1307500001 and stats["residual_mj"]==0
        final=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            heat=bind("vloodx_seeded_liquid_heat",C.c_uint32,U,U,C.c_int64)
            step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            thermal=bind("vloodx_seeded_liquid_thermal_step",C.c_uint32,U,U,C.POINTER(U),N)
            phase=bind("vloodx_seeded_liquid_phase",U,U,U,P,N)
            receipt=bind("vloodx_seeded_liquid_thermal_stats",U,U,P,N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=original.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                def read(fn,*a):
                    length=fn(h,*a,None,0);buf=(C.c_uint8*length)()
                    assert length and fn(h,*a,buf,length)==length
                    return bytes(buf).decode("ascii")
                assert heat(h,pid,-2000000000)==1 and read(save)==partial_cp
                assert json.loads(read(phase,pid))==partial
                assert heat(h,pid,freeze+2000000000)==1 and read(save)==frozen_cp
                assert json.loads(read(phase,pid))==frozen and heat(h,pid,latent-1)==1
                n=(U*1)()
                for k in range(1,nsteps+1):
                    assert step(h)==1
                    if k%12==0: assert thermal(h,100,n,1)==1
                assert json.loads(read(phase,pid))==thawed and json.loads(read(receipt))==stats and read(save)==final
                print(f"PASS native V9 phase C/MCP exact freeze, {nsteps} actual ticks, thermal contact thaw, checkpoint and conserved latent energy")
            finally:
                assert destroy(ctx)==1
    finally:
        c.close();replay.close()


def verify_vapor_phase(server,sdk):
    c=Client(server);replay=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for y in range(6,10):
            for x in range(6,10):
                for z in range(4,9):
                    pos=dict(x=x,y=y,z=z);cell=c.tool("inspect",**pos)
                    if cell["material"]:c.tool("erase",**pos,id=cell["id"])
                c.tool("put",x=x,y=y,z=4,material=1)
        c.tool("put",x=7,y=7,z=6,material=3)
        assert c.tool("liquid_open",bounds=b)["mass_kg"]==125
        pid=13835058055282163713;boil=40495625000;latent=35265625000
        original=export(c,"checkpoint_prepare")
        partial_heat=5230000000+latent//2
        c.tool("liquid_heat",id=str(pid),delta_mj=partial_heat)
        partial=c.tool("liquid_phase",id=str(pid));assert partial["phase"]==3 and partial["latent_vapor_permille"]==500
        partial_cp=export(c,"checkpoint_prepare")
        assert json.loads(json.loads(partial_cp)["payload"])["version"]==10
        c.tool("liquid_heat",id=str(pid),delta_mj=latent//2)
        vapor=c.tool("liquid_phase",id=str(pid));assert vapor["phase"]==14 and vapor["mass_kg"]==15.625 and 26<vapor["volume_m3"]<27
        gas_cp=export(c,"checkpoint_prepare")
        import_data(replay,"checkpoint",gas_cp)
        assert export(replay,"checkpoint_prepare")==gas_cp
        for _ in range(24):c.tool("liquid_step");replay.tool("liquid_step")
        moved=export(c,"checkpoint_prepare");assert moved==export(replay,"checkpoint_prepare")
        c.tool("liquid_heat",id=str(pid),delta_mj=-latent+1)
        for _ in range(12):c.tool("liquid_step")
        c.tool("liquid_thermal_step",dt_ms=100)
        condensed=c.tool("liquid_phase",id=str(pid));ledger=c.tool("liquid_thermal_stats")
        assert condensed["phase"]==3 and condensed["mass_kg"]==15.625 and ledger["residual_mj"]==0
        final=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N);save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            heat=bind("vloodx_seeded_liquid_heat",C.c_uint32,U,U,C.c_int64)
            step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            thermal=bind("vloodx_seeded_liquid_thermal_step",C.c_uint32,U,U,C.POINTER(U),N)
            phase=bind("vloodx_seeded_liquid_phase",U,U,U,P,N)
            stats=bind("vloodx_seeded_liquid_thermal_stats",U,U,P,N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=original.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                def read(fn,*a):
                    n=fn(h,*a,None,0);buf=(C.c_uint8*n)();assert n and fn(h,*a,buf,n)==n
                    return bytes(buf).decode("ascii")
                assert heat(h,pid,partial_heat)==1 and read(save)==partial_cp and json.loads(read(phase,pid))==partial
                assert heat(h,pid,latent//2)==1 and read(save)==gas_cp and json.loads(read(phase,pid))==vapor
                for _ in range(24):assert step(h)==1
                assert read(save)==moved and heat(h,pid,-latent+1)==1
                for _ in range(12):assert step(h)==1
                n=(U*1)();assert thermal(h,100,n,1)==1
                assert read(save)==final and json.loads(read(phase,pid))==condensed and json.loads(read(stats))==ledger
                print("PASS native V10 vapor C/MCP exact partial boiling, gas transport, ambient condensation, ledger and checkpoint")
            finally:
                assert destroy(ctx)==1
    finally:
        c.close();replay.close()


def verify_material_fracture(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=32,depth=16,height=16),bounds=b,max_chunks=2)
        cells=native_resident_cells(export(c,"checkpoint_prepare"))
        for (x,y,z),cell in sorted(cells.items(),key=lambda row:(row[0][2],row[0][1],row[0][0])):
            if z: c.tool("erase",x=x,y=y,z=z,id=str(cell["id"]))
        c.tool("metric_heat_enable")
        for y in range(6,10):
            for x in range(6,10):c.tool("put",x=x,y=y,z=4,material=8)
        c.tool("put",x=7,y=7,z=5,material=3);c.tool("liquid_open",bounds=b)
        for _ in range(40):c.tool("liquid_step")
        host=dict(x=7,y=7,z=4);pid=c.tool("liquid_contact",**host)["id"]
        assert pid!="0"
        c.tool("liquid_absorb",**host,id=pid)
        sid=c.tool("inspect",**host)["id"]
        c.tool("metric_heat_add",**host,id=sid,delta_mj=130000000)
        c.tool("liquid_heat",id=pid,delta_mj=65375000)
        initial=export(c,"checkpoint_prepare")
        c.tool("fragment_break",**host,id=sid,normal=[0,0,1])
        for _ in range(10):
            for _ in range(12):
                c.tool("fragment_step");c.tool("liquid_step")
            c.tool("liquid_thermal_step",dt_ms=100)
        final=export(c,"checkpoint_prepare")
        total=c.tool("combined_heat_stats");r=c.tool("fragment_stats");w=c.tool("liquid_stats")
        assert total["total_mj"]=="195375000" and total["residual_mj"]=="0"
        assert r["volume_units"]==512 and r["mass_kg"]==162.5 and w["mass_kg"]==125
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P,D=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8),C.c_double
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            cut=bind("vloodx_seeded_fragment_break",C.c_uint32,U,U,U,U,U,D,D,D)
            fstep=bind("vloodx_seeded_fragment_step",C.c_uint32,U)
            lstep=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            thermal=bind("vloodx_seeded_liquid_thermal_step",C.c_uint32,U,U,C.POINTER(U),N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                assert cut(h,7,7,4,int(sid),0,0,1)==1
                n=(U*1)()
                for _ in range(10):
                    for _ in range(12):assert fstep(h)==1 and lstep(h)==1
                    assert thermal(h,100,n,1)==1
                length=save(h,None,0);buf=(C.c_uint8*length)()
                assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS wet-soil fracture and 120 mixed ticks C/MCP exact checkpoint",digest(final))
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_dry_material_fracture(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        c.tool("metric_heat_enable")
        roots=[]
        for x,m in zip((3,6,9,12),(2,7,8,11)):
            pos=dict(x=x,y=7,z=12)
            old=c.tool("inspect",**pos)
            if old["material"]:c.tool("erase",**pos,id=old["id"])
            c.tool("put",**pos,material=m)
            sid=c.tool("inspect",**pos)["id"]
            c.tool("metric_heat_add",**pos,id=sid,delta_mj=8000000)
            roots.append((pos,sid))
        initial=export(c,"checkpoint_prepare")
        for pos,sid in roots:c.tool("fragment_break",**pos,id=sid,normal=[1,0,0])
        for _ in range(120):c.tool("fragment_step")
        stats=c.tool("fragment_stats");heat=c.tool("combined_heat_stats")
        final=export(c,"checkpoint_prepare")
        assert stats["pieces"]==32 and stats["volume_units"]==2048 and stats["mass_kg"]==818.75
        assert heat["total_mj"]=="32000000" and heat["residual_mj"]=="0"
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P,D=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8),C.c_double
            def bind(name,restype,*args):
                f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            cut=bind("vloodx_seeded_fragment_break",C.c_uint32,U,U,U,U,U,D,D,D)
            step=bind("vloodx_seeded_fragment_step",C.c_uint32,U)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                for pos,sid in roots:assert cut(h,pos["x"],pos["y"],pos["z"],int(sid),1,0,0)==1
                for _ in range(120):assert step(h)==1
                length=save(h,None,0);buf=(C.c_uint8*length)()
                assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS sand asphalt soil leaves C/MCP exact material fragments",digest(final))
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_atom_region_cut(server,sdk):
    c=Client(server)
    try:
        bounds=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=bounds,max_chunks=1)
        c.tool("metric_heat_enable")
        ids=[]
        for i,m in enumerate((1,2,6,7,8,9,11,8)):
            pos=dict(x=4+(i&1),y=4+((i//2)&1),z=12+((i//4)&1))
            prev=c.tool("inspect",**pos)
            if prev["material"]:c.tool("erase",**pos,id=prev["id"])
            c.tool("put",**pos,material=m)
            sid=c.tool("inspect",**pos)["id"]
            c.tool("metric_heat_add",**pos,id=sid,delta_mj=8000000)
            ids.append(sid)
        pos=dict(x=4,y=4,z=12,atom_level=1)
        atom=c.tool("atom_region",**pos)
        stats=c.tool("status")["stats"]
        initial=export(c,"checkpoint_prepare")
        args={**pos,"ids":ids,"normal":[1,0,0],"world_version":stats["dirty_version"],"tick":stats["tick"]}
        c.tool("status",ids=ids,fail=True)
        c.tool("fragment_cut_region",**{**args,"ids":ids[:-1]+[ids[0]]},fail=True)
        c.tool("fragment_cut_region",**{**args,"world_version":str(int(stats["dirty_version"])-1)},fail=True)
        c.tool("fragment_cut_region",**{k:v for k,v in args.items() if k!="atom_level"},fail=True)
        assert export(c,"checkpoint_prepare")==initial
        cut=c.tool("fragment_cut_region",**args)
        assert cut["pieces_added"]==64 and cut["root_ids"]==ids and cut["summary"]==atom["summary"]
        for _ in range(120):c.tool("fragment_step")
        assert c.tool("fragment_stats")["pieces"]==64
        heat=c.tool("combined_heat_stats")
        assert heat["total_mj"]=="64000000" and heat["residual_mj"]=="0"
        final=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P,D=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8),C.c_double
            def bind(name,result,*args):
                fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            fracture=bind("vloodx_seeded_fragment_cut_region_v1",C.c_uint32,U,U,U,U,U,U,U,C.POINTER(U),N,D,D,D)
            step=bind("vloodx_seeded_fragment_step",C.c_uint32,U)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                arr=(U*8)(*map(int,ids))
                wrong=(U*8)(*map(int,ids[:-1]+[ids[0]]))
                version=int(stats["dirty_version"]);tick=int(stats["tick"])
                assert fracture(h,4,4,12,1,version,tick,wrong,8,1,0,0)==0
                assert fracture(h,4,4,12,1,version,tick,arr,7,1,0,0)==0
                length=save(h,None,0);buf=(C.c_uint8*length)()
                assert save(h,buf,length)==length and bytes(buf).decode("ascii")==initial
                assert fracture(h,4,4,12,1,version,tick,arr,8,1,0,0)==1
                for _ in range(120):assert step(h)==1
                length=save(h,None,0);buf=(C.c_uint8*length)()
                assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS heterogeneous atom region C/MCP atomic physical refinement 4096 atoms 64 fragments",digest(final))
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_depressed_soil_contact(server,sdk):
    c=Client(server)
    try:
        bounds=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=32,depth=16,height=16),bounds=bounds,max_chunks=2)
        cells=native_resident_cells(export(c,"checkpoint_prepare"))
        for (x,y,z),cell in sorted(cells.items(),key=lambda row:(row[0][2],row[0][1],row[0][0])):
            if z:c.tool("erase",x=x,y=y,z=z,id=str(cell["id"]))
        for y in range(6,10):
            for x in range(6,10):c.tool("put",x=x,y=y,z=4,material=8)
        c.tool("put",x=7,y=7,z=5,material=3)
        initial=export(c,"checkpoint_prepare")
        for _ in range(14):c.tool("footfall",x=7,y=7,z=4)
        c.tool("liquid_open",bounds=bounds)
        for _ in range(120):c.tool("liquid_step")
        contact=c.tool("liquid_contact",x=7,y=7,z=4)["id"];assert contact!="0"
        c.tool("liquid_absorb",x=7,y=7,z=4,id=contact)
        for _ in range(24):c.tool("liquid_step")
        final=export(c,"checkpoint_prepare")
        wet=c.tool("metric_soil",x=7,y=7,z=4)
        assert wet["retained_parcels"]==1 and wet["water_mg"]==15625000
        assert c.tool("liquid_stats")["mass_kg"]==125
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,result,*args):
                fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            footfall=bind("vloodx_seeded_footfall",C.c_uint32,U,U,U,U)
            liquid_open=bind("vloodx_seeded_liquid_open",C.c_uint32,*([U]*7))
            step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            liquid_contact=bind("vloodx_seeded_liquid_contact",U,U,U,U,U)
            absorb=bind("vloodx_seeded_liquid_absorb",C.c_uint32,U,U,U,U,U)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                for _ in range(14):assert footfall(h,7,7,4)==1
                assert liquid_open(h,0,0,0,0,0,0)==1
                for _ in range(120):assert step(h)==1
                assert liquid_contact(h,7,7,4)==int(contact)
                assert absorb(h,int(contact),7,7,4)==1
                for _ in range(24):assert step(h)==1
                length=save(h,None,0);buf=(C.c_uint8*length)()
                assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS actual depressed soil contact, retained water and continuation C/MCP exact checkpoint",digest(final))
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_native_ambient_wind(server,sdk):
    import struct
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for (x,y,z),cell in native_resident_cells(export(c,"checkpoint_prepare")).items():
            if z:c.tool("erase",x=x,y=y,z=z,id=str(cell["id"]))
        c.tool("gravity_set",gravity_m_s2=0)
        c.tool("put",x=7,y=7,z=6,material=3);c.tool("liquid_open",bounds=b)
        c.tool("liquid_heat",id="13835058055282163713",delta_mj=40495625000)
        initial=export(c,"checkpoint_prepare")
        for fields in ({"dx":4},{"dx":7,"dy":0},{"dx":4,"dy":0,"z":1}):
            c.tool("liquid_wind_step",**fields,fail=True)
        assert export(c,"checkpoint_prepare")==initial
        receipts=[c.tool("liquid_wind_step",dx=4,dy=0) for _ in range(120)]
        assert sum(r["water_parcels"] for r in receipts)>0
        assert sum(r["vapor_parcels"] for r in receipts)==120
        assert sum(r["impulse_x_kg_m_s"] for r in receipts)>0
        assert c.tool("liquid_stats")["mass_kg"]==125
        final=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,result,*args):
                fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            step=bind("vloodx_seeded_liquid_wind_step",C.c_uint32,U,C.c_double,C.c_double,C.POINTER(U),N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                out=(U*5)(9,9,9,9,9)
                assert step(h,4,0,out,4)==0 and tuple(out)==(9,9,9,9,9)
                assert step(h,7,0,out,5)==0 and tuple(out)==(9,9,9,9,9)
                for r in receipts:
                    assert step(h,4,0,out,5)==1
                    assert tuple(out[:2])==(r["water_parcels"],r["vapor_parcels"])
                    for j,key in enumerate(("impulse_x_kg_m_s","impulse_y_kg_m_s","work_j")):
                        assert out[j+2]==struct.unpack("Q",struct.pack("d",r[key]))[0]
                length=save(h,None,0);buf=(C.c_uint8*length)()
                assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS prescribed ambient wind C/MCP exact impulses, work, water/vapor checkpoint",digest(final))
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_native_atmospheric_rain(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for (x,y,z),cell in native_resident_cells(export(c,"checkpoint_prepare")).items():
            if z:c.tool("erase",x=x,y=y,z=z,id=str(cell["id"]))
        c.tool("put",x=7,y=7,z=1,material=3);c.tool("liquid_open",bounds=b)
        initial=export(c,"checkpoint_prepare")
        c.tool("liquid_rain",x=1,fail=True)
        assert export(c,"checkpoint_prepare")==initial
        r=c.tool("liquid_rain");assert r["parcels"]==8 and r["mass_kg"]==125
        assert c.tool("liquid_stats")["mass_kg"]==250
        for _ in range(120):c.tool("liquid_step")
        final=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,result,*args):
                fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            rain=bind("vloodx_seeded_liquid_rain",C.c_uint32,U,C.POINTER(U),N)
            step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                out=(U*2)(9,9)
                assert rain(h,out,1)==0 and tuple(out)==(9,9)
                length=save(h,None,0);buf=(C.c_uint8*length)()
                assert save(h,buf,length)==length and bytes(buf).decode("ascii")==initial
                assert rain(h,out,2)==1 and tuple(out)==(int(r["root_id"]),int(r["first_parcel_id"]))
                for _ in range(120):assert step(h)==1
                length=save(h,None,0);buf=(C.c_uint8*length)()
                assert save(h,buf,length)==length and bytes(buf).decode("ascii")==final
                print("PASS distributed native rain C/MCP exact source and 120 actual steps",digest(final))
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_live_liquid_expand_stream(server,sdk):
    c=Client(server)
    try:
        allb=dict(x0=0,y0=0,z0=0,x1=2,y1=0,z1=0)
        left=dict(allb,x1=1);right=dict(allb,x0=1)
        c.tool("create",recipe=dict(version=1,seed=7,width=48,depth=16,height=16),bounds=allb,max_chunks=3)
        for (x,y,z),cell in native_resident_cells(export(c,"checkpoint_prepare")).items():
            if z:c.tool("erase",x=x,y=y,z=z,id=str(cell["id"]))
        c.tool("put",x=31,y=7,z=5,material=3);c.tool("put",x=33,y=9,z=5,material=3)
        out,_=region(c,left,[])
        c.tool("liquid_open",bounds=left)
        initial=export(c,"checkpoint_prepare")
        plan_text=export(c,"region_prepare",bounds=right);plan=json.loads(plan_text)
        request=json.dumps(dict(schema_version=1,bounds=right,world_version=plan["world_version"],tick=plan["tick"],token=plan["token"],packets=[out["outgoing"][0]["packet"]]),separators=(",",":"))
        import_data(c,"region",request,commit_op="region_import_commit_live_expand",plan_sha256=digest(plan_text))
        w=c.tool("liquid_stats");assert w["resident"] and w["mass_kg"]==250 and w["roots"]==2
        for _ in range(120):c.tool("liquid_step")
        final=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,result,*args):
                fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            switch=bind("vloodx_seeded_region_switch_live_expand",U,U,P,N,P,N)
            step=bind("vloodx_seeded_liquid_step",C.c_uint32,U)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(3,524288);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                data=request.encode("ascii");inp=(C.c_uint8*len(data)).from_buffer_copy(data)
                length=switch(h,inp,len(data),None,0);assert length>0
                short=(C.c_uint8*4)(9,9,9,9);assert switch(h,inp,len(data),short,4)==length and bytes(short)==b"\x09"*4
                n=save(h,None,0);buf=(C.c_uint8*n)();assert save(h,buf,n)==n and bytes(buf).decode("ascii")==initial
                result=(C.c_uint8*length)();assert switch(h,inp,len(data),result,length)>0
                for _ in range(120):assert step(h)==1
                n=save(h,None,0);buf=(C.c_uint8*n)();assert save(h,buf,n)==n and bytes(buf).decode("ascii")==final
                print("PASS native live expansion C/MCP exact adjacent water admission and 120-step continuation",digest(final))
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_native_compacted_clods(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for (x,y,z),cell in native_resident_cells(export(c,"checkpoint_prepare")).items():
            if z:c.tool("erase",x=x,y=y,z=z,id=str(cell["id"]))
        xyz=dict(x=7,y=7,z=4);c.tool("put",**xyz,material=8);root=c.tool("inspect",**xyz)["id"]
        initial=export(c,"checkpoint_prepare")
        for _ in range(14):c.tool("footfall",**xyz)
        r=c.tool("fragment_break",**xyz,id=root,normal=[1,0,0])
        assert r["mass_kg"]==162.5 and abs(r["volume_m3"]-.12)<1e-12
        ids=[str(9223372036854775808+i) for i in range(5,9)]
        c.tool("clod_surface",id=str(9223372036854775809),fail=True)
        surfaces=[c.tool("clod_surface",id=k) for k in ids]
        assert sum(x["fuel_mg"] for x in surfaces)==100 and sum(x["surface_units"] for x in surfaces)==64
        r=c.tool("fragment_break",x=0,y=0,z=0,id=ids[-1],normal=[0,0,1])
        assert r["pieces"]==15 and r["mass_kg"]==162.5
        for _ in range(120):c.tool("fragment_step")
        final=export(c,"checkpoint_prepare")
        assert json.loads(json.loads(final)["payload"])["version"]==13
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,result,*args):
                fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            footfall=bind("vloodx_seeded_footfall",C.c_uint32,U,U,U,U)
            split=bind("vloodx_seeded_fragment_break",C.c_uint32,U,U,U,U,U,C.c_double,C.c_double,C.c_double)
            surface=bind("vloodx_seeded_clod_surface",U,U,U,P,N)
            step=bind("vloodx_seeded_fragment_step",C.c_uint32,U)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                for _ in range(14):assert footfall(h,7,7,4)==1
                assert split(h,7,7,4,int(root),1,0,0)==1
                for k,expected in zip(ids,surfaces):
                    n=surface(h,int(k),None,0);assert n>0
                    out=(C.c_uint8*n)();assert surface(h,int(k),out,n)==n and json.loads(bytes(out))==expected
                assert split(h,0,0,0,int(ids[-1]),0,0,1)==1
                for _ in range(120):assert step(h)==1
                n=save(h,None,0);out=(C.c_uint8*n)()
                assert save(h,out,n)==n and bytes(out).decode("ascii")==final
                print("PASS native compacted clods C/MCP exact surface ownership and V13 checkpoint",digest(final))
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def verify_native_seeded_angular(server,sdk):
    c=Client(server)
    try:
        b=dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        c.tool("create",recipe=dict(version=1,seed=7,width=16,depth=16,height=16),bounds=b,max_chunks=1)
        for (x,y,z),cell in native_resident_cells(export(c,"checkpoint_prepare")).items():
            if z:c.tool("erase",x=x,y=y,z=z,id=str(cell["id"]))
        for x,y,z,m in [(7,7,1,12),(7,7,2,12),(7,7,3,12),(8,7,3,11)]:
            c.tool("put",x=x,y=y,z=z,material=m)
        root=c.tool("inspect",x=7,y=7,z=1)["id"]
        initial=export(c,"checkpoint_prepare")
        c.tool("angular_release",x=7,y=7,z=1,id=root,normal=[0,0,0],fail=True)
        assert export(c,"checkpoint_prepare")==initial
        r=c.tool("angular_release",x=7,y=7,z=1,id=root,normal=[-1,0,0])
        assert r["owners"]==4 and r["mass_kg"]==262.5 and r["tick"]==0
        released=export(c,"checkpoint_prepare")
        assert json.loads(json.loads(released)["payload"])["version"]==14
        c.tool("angular_impact",id=root,point=[3.75,3.75,.75],normal=[0,0,0],fail=True)
        assert export(c,"checkpoint_prepare")==released
        c.tool("angular_impact",id=root,point=[3.75,3.75,.75],normal=[-1,0,0],fail=True)
        assert export(c,"checkpoint_prepare")==released
        c.tool("angular_impact",id=root,point=[3.5,3.75,.65],normal=[-1,0,0])
        bend=0;rotation=0;contacts=0;energy=0
        for _ in range(120):
            r=c.tool("angular_step")
            bend=max(bend,r["maximum_bend_rad"]);rotation=max(rotation,r["rotation_rad"]);contacts+=r["contacts"];energy=max(energy,r["bending_energy_j"])
        assert r["tick"]==120 and r["failures"]>0 and r["mass_kg"]==262.5 and bend>1e-4 and rotation>.05 and contacts>0 and energy>0
        final=export(c,"checkpoint_prepare")
        if sdk:
            lib=C.CDLL(str(sdk.resolve()));U,N,P=C.c_uint64,C.c_size_t,C.POINTER(C.c_uint8)
            def bind(name,result,*args):
                fn=getattr(lib,name);fn.restype=result;fn.argtypes=args;return fn
            create=bind("vloodx_session_create",U,C.c_uint32,U)
            load=bind("vloodx_session_seeded_load",U,U,P,N)
            save=bind("vloodx_seeded_checkpoint",U,U,P,N)
            release=bind("vloodx_seeded_angular_release",C.c_uint32,U,U,U,U,U,C.c_double,C.c_double,C.c_double)
            impact=bind("vloodx_seeded_angular_impact",C.c_uint32,U,U,*([C.c_double]*6))
            step=bind("vloodx_seeded_angular_step",C.c_uint32,U)
            stats=bind("vloodx_seeded_angular_stats",U,U,P,N)
            destroy=bind("vloodx_session_destroy",C.c_uint32,U)
            ctx=create(1,262144);assert ctx
            try:
                raw=initial.encode("ascii");h=load(ctx,(C.c_uint8*len(raw)).from_buffer_copy(raw),len(raw));assert h
                assert release(h,7,7,1,int(root),-1,0,0)==1
                assert impact(h,int(root),3.75,3.75,.75,-1,0,0)==0
                assert impact(h,int(root),3.5,3.75,.65,-1,0,0)==1
                for _ in range(120):assert step(h)==1
                n=stats(h,None,0);out=(C.c_uint8*n)();assert stats(h,out,n)==n and json.loads(bytes(out))==r
                n=save(h,None,0);out=(C.c_uint8*n)();assert save(h,out,n)==n and bytes(out).decode("ascii")==final
                print("PASS native seeded angular release C/MCP exact bonded failure and 120-step V14",digest(final), "bend_rad",bend,"rotation_rad",rotation,"contacts",contacts,"elastic_j",energy)
            finally:
                assert destroy(ctx)==1
    finally:
        c.close()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--server", type=pathlib.Path, default=ROOT / "build/vloodx-mcp")
    p.add_argument("--sdk", type=pathlib.Path)
    args = p.parse_args()
    verify_living_matter(args.server,args.sdk)
    verify_metric_soil(args.server,args.sdk)
    verify_liquid_expansion(args.server,args.sdk)
    verify_liquid_reframe(args.server,args.sdk)
    verify_live_liquid_expand_stream(args.server,args.sdk)
    verify_metric_solid_heat(args.server,args.sdk)
    verify_metric_coupled_heat(args.server,args.sdk)
    verify_metric_phase_solid_heat(args.server,args.sdk)
    verify_metric_fragment_heat(args.server,args.sdk)
    verify_metric_fragment_contact_heat(args.server,args.sdk)
    verify_metric_fragment_water_heat(args.server,args.sdk)
    verify_material_fracture(args.server,args.sdk)
    verify_dry_material_fracture(args.server,args.sdk)
    verify_atom_region_cut(args.server,args.sdk)
    verify_depressed_soil_contact(args.server,args.sdk)
    verify_native_ambient_wind(args.server,args.sdk)
    verify_native_atmospheric_rain(args.server,args.sdk)
    verify_native_compacted_clods(args.server,args.sdk)
    verify_native_seeded_angular(args.server,args.sdk)
    verify_liquid_thermal(args.server,args.sdk)
    verify_water_phase(args.server,args.sdk)
    verify_vapor_phase(args.server,args.sdk)
    first = Client(args.server)
    second = None
    try:
        tools = {t["name"]:t for t in first.request("tools/list")["tools"]}
        assert "vloodx_seeded" in tools
        schema=tools["vloodx_seeded"]["inputSchema"]["properties"]
        assert "rock_batch_step" in schema["op"]["enum"] and schema["max_moves"]["maximum"]==65536
        caps = first.request("tools/call", {"name":"vloodx_capabilities","arguments":{}})["structuredContent"]
        assert any(t["tool"] == "vloodx_seeded" for t in caps["tools"])
        assert first.tool("status")["active"] is False
        first.tool("status", fail=True, x=0)
        first.tool("status", fail=True, path="/tmp/forbidden")
        first.tool("inspect", fail=True, x=0, y=0, z=0)
        a = dict(x0=0,y0=0,z0=0,x1=0,y1=0,z1=0)
        b = dict(x0=1,y0=0,z0=0,x1=1,y1=0,z1=0)
        recipe = dict(version=2,seed=849,width=131072,depth=131072,height=512)
        first.tool("create", fail=True, recipe=recipe, bounds=a, max_chunks=17)
        first.tool("create", fail=True, recipe={**recipe,"seed":9007199254740993},bounds=a)
        if args.sdk:
            unsafe=sdk_seed_checkpoint(args.sdk,9007199254740993)
            import_data(first,"checkpoint",unsafe,fail=True)
            assert first.tool("status")["active"] is False
            # Full-width counters are valid natively and must be exact in
            # JSON clients. Construct a signed, ordinary native checkpoint
            # with large metadata; the native load performs validation.
            safe=sdk_seed_checkpoint(args.sdk,9007199254740991)
            payload=json.loads(json.loads(safe)["payload"])
            inner=json.loads(json.loads(payload["world"])["payload"])
            inner.update(tick=9007199254740993,dirty=9007199254740995,scanned=3000,last_moves=2999)
            payload["world"]=envelope(inner)
            oversized=inner.copy();oversized["max_chunks"]=256
            bad={**payload,"world":envelope(oversized)}
            import_data(first,"checkpoint",envelope(bad),fail=True)
            assert first.tool("status")["active"] is False
            assert sdk_reject_seeded_checkpoint(args.sdk,envelope(bad),safe)
            exact=import_data(first,"checkpoint",envelope(payload))
            assert exact["recipe"]["seed"]==9007199254740991
            assert exact["stats"]["tick"]=="9007199254740993"
            assert exact["stats"]["dirty_version"]=="9007199254740995"
            assert exact["stats"]["scanned"]=="3000" and exact["stats"]["last_moves"]=="2999"
            # Every mutator returning the flat stats contract uses the same
            # exact encoding, not just the enclosing status response.
            stepped=first.tool("step")
            assert stepped["tick"]=="9007199254740994"
            assert stepped==first.tool("status")["stats"]
            cell=first.tool("inspect",x=0,y=0,z=0);assert cell["id"]!="0"
            changed=first.tool("erase",x=0,y=0,z=0,id=cell["id"])
            assert changed["tick"]==stepped["tick"] and int(changed["dirty_version"])>int(stepped["dirty_version"])
            assert changed==first.tool("status")["stats"]
            changed=first.tool("put",x=0,y=0,z=0,material=1)
            assert changed==first.tool("status")["stats"]
            assert all(isinstance(changed[k],str) for k in ("tick","dirty_version","scanned","last_moves"))
            canon=export(first,"checkpoint_prepare")
            first.tool("close",sha256=digest(canon))
            assert first.tool("status")["active"] is False
            print("PASS seeded MCP rejects unsafe C seed and preserves exact u64 status counters.")
        state = first.tool("create", recipe=recipe, bounds=a, max_chunks=2)
        assert state["recipe"] == recipe and state["stats"]["capacity"] == 131072*131072*512 and state["stats"]["max_chunks"] == 2 and state["pitch_m"] == .5
        first.tool("create", fail=True, recipe=recipe,bounds=a)
        original = first.tool("inspect", x=1,y=0,z=0)
        removed = first.tool("inspect", x=0,y=0,z=0)
        assert int(original["id"]) > 0 and int(removed["id"]) > 0
        first.tool("erase", fail=True,x=0,y=0,z=0,id=original["id"])
        first.tool("put", fail=True,x=0,y=0,z=0,material=1)
        first.tool("erase",x=0,y=0,z=0,id=removed["id"])
        assert first.tool("inspect",x=0,y=0,z=0)["id"] == "0"
        first.tool("put",x=0,y=0,z=0,material=2)
        new = first.tool("inspect",x=0,y=0,z=0)
        assert new["id"] not in ("0",removed["id"],original["id"])
        first.tool("erase",x=0,y=0,z=0,id=new["id"])
        # Carve a small ordinary walking pocket. The caller controls the
        # player pose; it must neither intersect solids nor advance the world.
        for z in range(12,16):
            for y in (4,5):
                for x in (4,5):
                    cell = first.tool("inspect", x=x,y=y,z=z)
                    if cell["id"] != "0":
                        first.tool("erase",x=x,y=y,z=z,id=cell["id"])
        player = dict(x=2.5,y=2.5,z=6.0,vx=0.0,vy=0.0,vz=0.0,grounded=False,unavailable=False)
        assert first.tool("player_probe",player=player)["mask"] == 0
        first.tool("player_put",player=player,x=4,y=4,z=12,material=1,fail=True)
        target=first.tool("inspect",x=3,y=3,z=15)
        if target["id"]!="0":
            first.tool("erase",x=3,y=3,z=15,id=target["id"])
        first.tool("player_put",player=player,x=3,y=3,z=15,material=8)
        assert first.tool("inspect",x=3,y=3,z=15)["material"]==8
        pose=first.tool("player_step",player=player,dx=0.0,dy=0.0)
        assert pose["grounded"] and abs(pose["z"]-6.0)<1e-8
        floor=first.tool("inspect",x=4,y=4,z=11)
        camera=dict(width=1,height=1,origin_x_m=2.25,origin_y_m=2.25,origin_z_m=7.75,
                    forward_x=0.0,forward_y=0.0,forward_z=-1.0,up_x=0.0,up_y=1.0,up_z=0.0,
                    vertical_fov_deg=60.0,near_m=0.05,far_m=6.0)
        hit=first.tool("pick",perspective=camera,pixel={"x":0,"y":0})
        assert hit["kind"] == 1 and hit["id"] == floor["id"] and hit["z"] == 11
        frame=first.tool("frame",perspective=camera)
        sample=frame["samples"][0]
        assert frame["visible"]==1 and frame["tick"]=="0" and sample["owner_id"]==hit["id"]
        assert int(sample["depth_bits"])==struct.unpack("<Q",struct.pack("<d",hit["depth_m"]))[0]
        assert int(sample["distance_bits"])==struct.unpack("<Q",struct.pack("<d",hit["distance_m"]))[0]
        large=first.tool("frame",perspective={**camera,"width":96,"height":64})
        assert len(large["samples"])==96*64 and large["tick"]=="0"
        first.tool("frame",perspective={**camera,"width":97},fail=True)
        first.tool("frame",perspective=camera,pixel={"x":0,"y":0},fail=True)
        outside={**camera,"origin_x_m":20.25}
        unknown=first.tool("frame",perspective=outside)
        assert unknown["unresolved"]==1 and unknown["samples"][0]["kind"]==2 and unknown["samples"][0]["owner_id"]=="0"

        assert first.tool("status")["stats"]["tick"] == "0"
        # A detached, three-cell stone mass in known, cleared space moves
        # as one explicit lattice relaxation. No per-voxel visual effect.
        for z in range(10,16):
            for y in range(4,8):
                for x in range(4,8):
                    cell=first.tool("inspect",x=x,y=y,z=z)
                    if cell["id"]!="0":
                        first.tool("erase",x=x,y=y,z=z,id=cell["id"])
        for x,y,z in ((5,5,13),(5,5,14),(6,5,14)):
            first.tool("put",x=x,y=y,z=z,material=1)
        sid=first.tool("inspect",x=5,y=5,z=13)["id"]
        first.tool("rock_probe",x=5,y=5,z=13,id=sid,max_cells=2,fail=True)
        probe=first.tool("rock_probe",x=5,y=5,z=13,id=sid,max_cells=8)
        assert probe["can_relax"] and len(probe["cells"])==3
        rock_before=export(first,"checkpoint_prepare")
        first.tool("rock_shape",x=5,y=5,z=13,id=sid,max_cells=8,fail=True)
        first.tool("rock_shape",x=5,y=5,z=13,id=sid,max_cells=8,max_boxes=1,fail=True)
        shape=first.tool("rock_shape",x=5,y=5,z=13,id=sid,max_cells=8,max_boxes=8)
        assert shape["cells"]==3 and shape["volume_m3"]==.375 and not shape["unresolved"]
        assert sorted(i for b in shape["boxes"] for i in b["member_ids"])==sorted(c["id"] for c in probe["cells"])
        words=[3.1,2.6,6.6,3.4,2.9,6.9, 2.6,2.6,6.6,2.9,2.9,6.9, 2.0,2.5,6.5,2.5,3.0,7.0, 3.1,2.6,7.1,3.4,2.9,7.4]
        kwargs=dict(x=5,y=5,z=13,id=sid,max_cells=8,max_boxes=8)
        overlap=first.tool("rock_overlap",**kwargs,queries=words)
        assert overlap["overlaps"]==[False,True,False,True] and overlap["cells"]==3
        first.tool("rock_overlap",**kwargs,queries=words[:5],fail=True)
        first.tool("rock_overlap",**kwargs,queries=[2,2,2,1,3,3],fail=True)
        first.tool("rock_overlap",**kwargs,fail=True)
        assert export(first,"checkpoint_prepare")==rock_before
        if args.sdk:
            sdk_rock_shape(args.sdk,rock_before,sid,shape,overlap,words)
            print("PASS exact C/MCP compound shapes and metric overlaps.")
        first.tool("rock_relax",x=5,y=5,z=13,id=sid,max_cells=8,world_version=str(int(probe["world_version"])+1),tick=probe["tick"],fail=True)
        assert export(first,"checkpoint_prepare")==rock_before
        moved=first.tool("rock_relax",x=5,y=5,z=13,id=sid,max_cells=8,world_version=probe["world_version"],tick=probe["tick"])
        assert moved["moved"]==3 and moved["translation_z_m"]==-.5
        for member in probe["cells"]:
            assert first.tool("inspect",x=member["x"],y=member["y"],z=member["z"]-1)["id"]==member["id"]
        rock_after=export(first,"checkpoint_prepare")
        if args.sdk:
            assert sdk_rock_relax(args.sdk,rock_before,probe,5,5,13)==rock_after
            print("PASS exact C/MCP whole-rock lattice relaxation.")
        first.tool("put",x=5,y=5,z=11,material=8)
        blocked=first.tool("rock_probe",x=5,y=5,z=12,id=sid,max_cells=8)
        assert blocked["blocked_below"] and not blocked["can_relax"]
        blocked_before=export(first,"checkpoint_prepare")
        first.tool("rock_relax",x=5,y=5,z=12,id=sid,max_cells=8,world_version=blocked["world_version"],tick=blocked["tick"],fail=True)
        assert export(first,"checkpoint_prepare")==blocked_before
        first.tool("step")
        before = export(first,"checkpoint_prepare")
        assert first.tool("status")["stats"]["tick"] == "2"
        # Transfer locks mutations, and invalid close/readback is non-destructive.
        exp = first.tool("checkpoint_prepare")
        first.tool("step",fail=True)
        first.tool("export_chunk",transfer_id=exp["transfer_id"],offset=1,fail=True)
        first.tool("transfer_abort",transfer_id=exp["transfer_id"])
        first.tool("close",sha256="0"*64,fail=True)
        assert export(first,"checkpoint_prepare") == before
        check=first.tool("region_import_begin",bytes=2,sha256="0"*64)
        first.tool("import_append",transfer_id=check["transfer_id"],offset=0,text="{}")
        first.tool("checkpoint_import_commit",transfer_id=check["transfer_id"],fail=True)
        first.tool("region_import_commit",transfer_id=check["transfer_id"],plan_sha256="0"*64,fail=True)
        assert export(first,"checkpoint_prepare") == before

        forward, receipt = region(first,b,[],wrong_hash=True)
        assert receipt["outgoing_pages"] == len(forward["outgoing"]) == 1
        assert first.tool("availability",x=1,y=0,z=0) == {"inside_world":True,"available":False,"paged":True}
        first.tool("inspect",x=1,y=0,z=0,fail=True)
        first.tool("put",x=1,y=0,z=0,material=1,fail=True)
        _,back = region(first,a,[forward["outgoing"][0]["packet"]])
        assert back["outgoing_pages"] == 1
        assert first.tool("inspect",x=1,y=0,z=0) == original
        assert first.tool("inspect",x=0,y=0,z=0)["id"] == "0"
        packet = export(first,"checkpoint_prepare")
        # Fresh independently started MCP process loads the exact state,
        # not generated history. Same native checkpoint and continuation.
        second = Client(args.server)
        import_data(second,"checkpoint",packet)
        assert export(second,"checkpoint_prepare") == packet
        assert second.tool("inspect",x=1,y=0,z=0) == original
        first.tool("step")
        second.tool("step")
        final = export(first,"checkpoint_prepare")
        assert export(second,"checkpoint_prepare") == final
        if args.sdk:
            assert sdk_continue(args.sdk,packet) == final
            print("PASS exact managed C SDK checkpoint and continuation.")
        first.tool("close",sha256=digest(final))
        assert first.tool("status")["active"] is False
        # Large actual stone component crosses the adaptive threshold;
        # no resident granular material exists, so neighbor sand wake is
        # provably vacuous. Verify the public transaction through both
        # native hosts, not just an internal fixture.
        high=dict(x0=4095,y0=4095,z0=24,x1=4095,y1=4095,z1=24)
        first.tool("create",recipe=recipe,bounds=high,max_chunks=2)
        for z in range(390,398):
            for y in range(65524,65532):
                for x in range(65524,65532):
                    first.tool("put",x=x,y=y,z=z,material=1)
        large_id=first.tool("inspect",x=65524,y=65524,z=390)["id"]
        large=first.tool("rock_probe",x=65524,y=65524,z=390,id=large_id,max_cells=512)
        assert len(large["cells"])==512 and large["can_relax"]
        before_large=export(first,"checkpoint_prepare")
        r=first.tool("rock_relax",x=65524,y=65524,z=390,id=large_id,max_cells=512,world_version=large["world_version"],tick=large["tick"])
        assert r["moved"]==512
        after_large=export(first,"checkpoint_prepare")
        if args.sdk:
            assert sdk_rock_relax(args.sdk,before_large,large,65524,65524,390)==after_large
        assert first.tool("inspect",x=65524,y=65524,z=389)["id"]==large_id
        print("PASS native adaptive stone query and whole mass 512-cell C/MCP parity",digest(after_large))
        for z in (395,396):
            assert first.tool("inspect",x=65521,y=65521,z=z)["id"]=="0"
            first.tool("put",x=65521,y=65521,z=z,material=1)
        small_id=first.tool("inspect",x=65521,y=65521,z=395)["id"]
        before_batch=export(first,"checkpoint_prepare")
        st=first.tool("status")["stats"]
        ver=st["dirty_version"];tick=st["tick"]
        first.tool("rock_batch_step",world_version=ver,tick=tick,max_cells=512,fail=True)
        first.tool("rock_batch_step",world_version=str(int(ver)+1),tick=tick,max_cells=512,max_moves=514,fail=True)
        first.tool("rock_batch_step",world_version=ver,tick=tick,max_cells=512,max_moves=513,fail=True)
        assert export(first,"checkpoint_prepare")==before_batch
        receipt=first.tool("rock_batch_step",world_version=ver,tick=tick,max_cells=512,max_moves=514)
        assert receipt["moved_components"]==2 and receipt["moved_cells"]==514 and int(receipt["tick"])==int(tick)+1
        assert first.tool("inspect",x=65524,y=65524,z=388)["id"]==large_id
        assert first.tool("inspect",x=65521,y=65521,z=394)["id"]==small_id
        after_batch=export(first,"checkpoint_prepare")
        old_cells=native_resident_cells(before_batch);new_cells=native_resident_cells(after_batch)
        source=[(x,y,z) for z in range(389,397) for y in range(65524,65532) for x in range(65524,65532)]
        source.extend([(65521,65521,395),(65521,65521,396)])
        assert len({old_cells[p]["id"] for p in source})==514
        for x,y,z in source:
            before=old_cells[(x,y,z)];after=new_cells[(x,y,z-1)]
            assert all(before[k]==after[k] for k in ("id","material","heat_mj","moisture_mg"))
            assert after["moved_tick"]==int(receipt["tick"])
        assert sorted(c["id"] for c in old_cells.values())==sorted(c["id"] for c in new_cells.values())
        if args.sdk:
            assert sdk_rock_batch(args.sdk,before_batch,int(ver),int(tick),receipt)==after_batch
        first.tool("close",sha256=digest(after_batch))
        print("PASS native simultaneous 514-cell stone batch C/MCP parity",digest(after_batch))
        # One actual settled native terrain chunk; repeated explicit batch
        # ticks still advance the physical clock and preserve exact matter.
        first.tool("create",recipe=recipe,bounds=a,max_chunks=1)
        before_idle=export(first,"checkpoint_prepare")
        stats=first.tool("status")["stats"]
        ver=int(stats["dirty_version"]);tick=int(stats["tick"])
        assert stats["active_cells"]==0
        idle_receipts=[]
        for i in range(4):
            out=first.tool("rock_batch_step",world_version=str(ver),tick=str(tick+i),max_cells=4096,max_moves=4096)
            assert int(out["tick"])==tick+i+1 and int(out["world_version"])==ver and out["moved_cells"]==0
            idle_receipts.append(out)
        after_idle=export(first,"checkpoint_prepare")
        assert native_resident_cells(before_idle)==native_resident_cells(after_idle)
        if args.sdk:
            assert sdk_idle_rock_steps(args.sdk,before_idle,ver,tick,idle_receipts,4096,4096)==after_idle
        first.tool("close",sha256=digest(after_idle))
        print("PASS repeated exact settled native C/MCP physical ticks",digest(after_idle))
        verify_adaptive_stone(first,args.sdk)
        print("PASS native seeded MCP: real edits, stale rejection, cold page round-trip, chunked checkpoint, fresh process and deterministic continuation",digest(final))
    finally:
        if second:
            second.close()
        first.close()


if __name__ == "__main__":
    main()

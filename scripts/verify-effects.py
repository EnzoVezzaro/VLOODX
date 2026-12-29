#!/usr/bin/env python3
"""Exercise artistic, in-memory voxel effects through actual native MCP."""
import importlib.util
import json
import pathlib
import statistics
import sys

root=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("studio",root/"studio/serve.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
lab=module.NativeLab()
def cmd(**kwargs):return lab.command(kwargs)["state"]
def counts(s):
    n=[0]*13
    for count,material in zip(s["runs"][::2],s["runs"][1::2]):n[material]+=count
    assert sum(n)==s["width"]*s["depth"]*s["height"]
    assert sum(n[1:])==s["occupied"]
    return n
results=[]
try:
    for scenario,kind,duration in ((6,1,24),(7,2,72),(8,3,56)):
        traces=[]
        record={"scenario":scenario,"effect":kind,"ticks":duration}
        for cached in (False,True):
            start=cmd(op="reset",scenario=scenario)
            record["occupied"]=start["occupied"]
            before=counts(start)
            s=cmd(op="effect",kind=kind)
            assert s["effect_kind"]==kind and s["effect_age"]==0
            trace=[]
            elapsed=[]
            for t in range(duration):
                s=cmd(op="step",cached=cached)
                assert s["effect_age"]==t+1
                assert counts(s)==before and s["removed"]==0
                trace.append((s["runs"],s["effect_moves"],s["effect_total"]))
                elapsed.append(s["step_ns"]/1e6)
            assert s["effect_total"]>0
            record["total_relocations"]=s["effect_total"]
            record["cached" if cached else "dense"]={"median_step_ms":statistics.median(elapsed),"max_step_ms":max(elapsed)}
            traces.append(trace)
            if kind==3:
                s=cmd(op="stop_effect")
            s=cmd(op="step",cached=cached)
            assert s["effect_moves"]==0
        assert traces[0]==traces[1],"solver parity"
        results.append(record)
        print(record)
    for scenario,origin in ((9,(26,0,32)),(10,(25,28,13))):
        traces=[]
        record={"scenario":scenario,"ticks":110}
        for cached in (False,True):
            initial=cmd(op="reset",scenario=scenario)
            record["occupied"]=initial["occupied"]
            before=counts(initial)
            x,y,z=origin
            first=cmd(op="inspect",x=x,y=y,z=z)
            assert first["mode"]==1 and first["id"]>0
            trace=[]
            broken=None
            for t in range(110):
                s=cmd(op="step",cached=cached)
                assert counts(s)==before and s["removed"]==0
                if t==1:
                    moved=cmd(op="inspect",x=x+2,y=y,z=z)
                    assert moved["mode"]==1 and moved["id"]==first["id"] and moved["material"]==first["material"]
                if s["assembly_state"]==2 and broken is None:
                    broken=t+1
                    assert s["assembly_fragments"]>0
                trace.append((s["runs"],s["assembly_state"],s["assembly_fragments"],s["assembly_moves"]))
            assert broken is not None and s["assembly_fragments"]>0
            record["first_contact_tick"]=broken
            record["independent_fragments"]=s["assembly_fragments"]
            traces.append(trace)
        assert traces[0]==traces[1]
        results.append(record)
        print(record)
    s=cmd(op="reset",scenario=7)
    s=cmd(op="effect",kind=2)
    s=cmd(op="stop_effect")
    s=cmd(op="step")
    assert s["effect_moves"]==0
    initial=cmd(op="reset",scenario=6)
    s=cmd(op="throw",x=32,y=32,z=16)
    assert s["orb_state"]==1
    for _ in range(16):s=cmd(op="step",cached=True)
    assert s["orb_state"]==2 and s["effect_kind"]==1 and s["effect_total"]>0
    assert counts(s)==counts(initial)
    print("PASS: three native effects and two micro assemblies, 760 executed steps, material conservation, exact state parity, stable IDs, contact fracture, click throw/contact, stop and completion.")
    if len(sys.argv)>1:pathlib.Path(sys.argv[1]).write_text(json.dumps(results,indent=2)+"\n")
finally:lab.close()

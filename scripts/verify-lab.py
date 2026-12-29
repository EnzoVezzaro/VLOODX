#!/usr/bin/env python3
"""Verify all live voxel scenarios against the native MCP transport."""
import importlib.util
import json
import pathlib
import statistics
import sys

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("vloodx_studio",ROOT/"studio/serve.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
lab=module.NativeLab()

def cmd(**kwargs): return lab.command(kwargs)["state"]
def counts(s):
    assert len(s["runs"])%2==0
    result=[0]*13
    for n,m in zip(s["runs"][::2],s["runs"][1::2]):
        assert n>0 and 0<=m<=12
        result[m]+=n
    assert sum(result)==s["width"]*s["depth"]*s["height"]
    assert sum(result[1:])==s["occupied"]
    return result

results=[]
try:
    for scenario in range(6):
        traces=[]
        timings={}
        first=None
        for cached in (False,True):
            s=cmd(op="reset",scenario=scenario)
            before=counts(s)
            if first is None:first=s
            assert s["runs"]==first["runs"]
            trace=[]
            measurements=[]
            visits=[]
            for t in range(21):
                s=cmd(op="step",cached=cached,steps=1)
                assert s["tick"]==t+1
                assert counts(s)==before
                trace.append((s["runs"],s["moves"]))
                if t>0:
                    measurements.append(s["step_ns"]/1e6)
                    visits.append(s["scanned"])
            traces.append(trace)
            timings["cached" if cached else "full"]={"median_ms":statistics.median(measurements),
                "min_ms":min(measurements),"max_ms":max(measurements),"median_scanned":statistics.median(visits),
                "samples_ms":measurements}
        assert traces[0]==traces[1],f"solver mismatch in {scenario}"
        results.append({"scenario":scenario,"grid":[first[k] for k in ("width","depth","height")],
                        "occupied":first["occupied"],**timings})
    s=cmd(op="reset",scenario=4)
    original=s["occupied"]
    before=cmd(op="inspect",x=5,y=5,z=1)
    assert before["id"]>0
    s=cmd(op="erase",x=5,y=5,z=1,radius=0)
    assert s["occupied"]==original-1 and s["removed"]==1
    assert cmd(op="inspect",x=5,y=5,z=1)["id"]==0
    s=cmd(op="paint",x=5,y=5,z=1,material=4)
    assert s["occupied"]==original
    assert cmd(op="inspect",x=5,y=5,z=1)["id"]!=before["id"]
    s=cmd(op="reset",scenario=3)
    # Remove only two pillar base cross-sections in a fictional voxel bridge fixture.
    for x0 in (7,40):
        for x in range(x0,x0+5):
            for y in range(8,15):
                s=cmd(op="erase",x=x,y=y,z=1,radius=0)
    remaining=s["occupied"]
    assert s["removed"]==70
    s=cmd(op="step",cached=True)
    assert s["moves"]>0 and s["occupied"]==remaining
    collapse_moves=s["moves"]
    for _ in range(6):
        s=cmd(op="step",cached=True)
        assert s["occupied"]==remaining
    def roll():
        start=cmd(op="reset",scenario=16)
        assert len(start["bodies"])==4
        for _ in range(20):
            result=cmd(op="step",steps=5)
        assert result["rigid_ticks"]==800
        assert abs(result["bodies"][0]["angle"])>1
        assert any(abs(b["x"]-11)>0.1 for b in result["bodies"][1:])
        return result["bodies"]
    assert roll()==roll()
    print("PASS: repeatable rolling impact and stack displacement")
    for invalid in ({"op":"step","steps":6},{"op":"erase","radius":4},{"op":"reset","scenario":18},{"op":"paint","material":255},{"op":"shell"}):
        try: lab.command(invalid)
        except ValueError: pass
        else: raise AssertionError(f"accepted invalid request {invalid}")
    print(f"PASS: 6 scenarios, 252 ticks, full/cached exact raster parity, conservation, individual city edit/identity, bridge support collapse ({collapse_moves} transfers), invalid requests.")
    for r in results:
        print(r["scenario"],r["grid"],r["occupied"],"full",r["full"]["median_ms"],"cached",r["cached"]["median_ms"],"visited",r["full"]["median_scanned"],r["cached"]["median_scanned"])
    if len(sys.argv)>1:pathlib.Path(sys.argv[1]).write_text(json.dumps(results,indent=2)+"\n")
finally:lab.close()

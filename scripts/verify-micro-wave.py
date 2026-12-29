#!/usr/bin/env python3
"""Native MCP contract for microcell edits and surface-wave packets."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"studio"))
from serve import NativeLab
lab=NativeLab()
def cmd(**kwargs):return lab.command(kwargs)["state"]
try:
    initial=cmd(op="reset",scenario=12)
    fine=cmd(op="micro_open",x=0,y=0,z=0)
    assert fine["stats"]["cell_um"]==2500
    assert fine["stats"]["occupied"]==initial["occupied"]*1_000_000
    assert fine["width"]==fine["height"]==100
    count=fine["stats"]["occupied"]
    assert fine["runs"]==[10_000,1]
    edited=cmd(op="micro_set",x=50,y=50,z=99,material=0)
    assert edited["stats"]["occupied"]==count-1
    assert edited["stats"]["overrides"]==1
    assert sum(edited["runs"][::2])==10000
    assert cmd(op="micro_slice",z=98)["runs"]==[10000,1]
    assert cmd(op="micro_set",x=50,y=50,z=99,material=1)["stats"]["occupied"]==count
    # A single override preserves the coarse envelope.
    assert cmd(op="snapshot")["occupied"]==initial["occupied"]
    dense=cmd(op="reset",scenario=12,divisions=1000)
    assert dense["runs"]==initial["runs"]
    top=cmd(op="micro_open",x=0,y=0,z=0)
    stats=top["stats"]
    assert stats["occupied"]==count*1000 and stats["cell_um"]==250
    assert stats["allocated_chunks"]==fine["stats"]["allocated_chunks"]
    for axis in ("width","depth","height"):
        assert stats[axis]*250==fine["stats"][axis]*2500
    cut=cmd(op="micro_set",x=999,y=999,z=999,material=0)
    assert cut["runs"]==[9999,1,1,0] and cut["stats"]["occupied"]==stats["occupied"]-1
    assert cmd(op="micro_slice",x=900,y=900,z=999)["runs"]==cut["runs"]
    assert cmd(op="micro_slice",x=800,y=900,z=999)["runs"]==[10000,1]
    assert cmd(op="micro_slice",x=900,y=900,z=998)["runs"]==[10000,1]
    print("PASS: 1000x same terrain, exact last-cell edit and adjacent pages")
    s=cmd(op="reset",scenario=12)
    assert s["water_balance_q"]==0
    assert cmd(op="step",steps=5)["water_amplitude_q"]>0
    traces=[]
    for _ in range(12):
        s=cmd(op="step",steps=5)
        assert s["water_balance_q"]==0 and 0<=s["water_amplitude_q"]<=128
        assert s["occupied"]==initial["occupied"]
        traces.append(s["water_runs"])
    assert len(set(tuple(x) for x in traces))>1
    demo=cmd(op="micro_demo")
    dcount=demo["stats"]["occupied"]
    assert demo["stats"]["active_particles"]>0
    middle=cmd(op="micro_demo_step",steps=12)
    assert middle["runs"]!=demo["runs"]
    end=cmd(op="micro_demo_step",steps=240)
    assert end["stats"]["active_particles"]==0
    assert end["stats"]["settled_particles"]==demo["stats"]["active_particles"]
    assert end["stats"]["occupied"]==dcount
    print("PASS: individual 2.5 mm grains settle under native 240 Hz gravity without loss")
    print("PASS: logical 100× fine storage, one exact native microcell edit, independent layers; dynamic native waves, bounded amplitude, conservation")
finally:lab.close()

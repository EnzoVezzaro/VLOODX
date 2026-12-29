#!/usr/bin/env python3
"""Native lab regression cases for actual support, swept contact and gravity."""
import importlib.util
import json
import pathlib
import sys
root=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("studio",root/"studio/serve.py")
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
lab=module.NativeLab()
def cmd(**args): return lab.command(args)["state"]
try:
    results=[]
    for cached in (False,True):
        s=cmd(op="reset",scenario=11)
        material_count=s["occupied"]
        assert s["loose_cells"]==3 and s["airborne_loose"]==3
        ids=[cmd(op="inspect",x=16,y=18+i,z=16+i*2)["id"] for i in range(3)]
        assert all(ids) and len(set(ids))==3
        for _ in range(20):s=cmd(op="step",steps=1,cached=cached)
        assert s["airborne_loose"]==0 and s["loose_cells"]==3
        assert s["occupied"]==material_count and s["removed"]==0
        results.append(s["runs"])
    assert results[0]==results[1]
    print("PASS: all three unbonded neighboring pixels fall; dense/active settlement identical")
    s=cmd(op="reset",scenario=6); total=s["occupied"]
    s=cmd(op="effect",kind=1)
    for _ in range(60):s=cmd(op="step",steps=5,cached=True)
    assert s["occupied"]==total and s["removed"]==0
    assert s["loose_cells"]>0 and s["airborne_loose"]==0, s["airborne_loose"]
    prism={"occupied":s["occupied"],"released":s["released_total"],"airborne_loose_after_300_ticks":s["airborne_loose"],"contacts":s["contacts"]}
    print("PASS: prism settles after artistic material event",prism)
    # Contact event on authored, fictional scene geometry: the marker must
    # actually touch an occupied voxel. Never infer impact from its timeout.
    s=cmd(op="reset",scenario=4);total=s["occupied"]
    s=cmd(op="throw",x=5,y=5,z=5)
    for _ in range(16):s=cmd(op="step",steps=1)
    assert s["orb_state"]==2 and s["orb_hit_id"]>0
    assert s["effect_kind"]==1 and s["released_total"]>0
    for _ in range(60):s=cmd(op="step",steps=5)
    assert s["occupied"]==total and s["removed"]==0
    assert s["airborne_loose"]==0
    city={"occupied":s["occupied"],"released":s["released_total"],"contact_voxel_id":s["orb_hit_id"],"airborne_loose_after_settlement":s["airborne_loose"],"contacts":s["contacts"]}
    print("PASS: real grid contact and detached building cells settle",city)
    if len(sys.argv)>1:pathlib.Path(sys.argv[1]).write_text(json.dumps({"gravity_regression":"3/3","prism":prism,"fictional_city":city},indent=2)+"\n")
finally:lab.close()

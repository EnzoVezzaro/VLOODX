#!/usr/bin/env python3
"""Exercise actual native MCP state transitions, not a frontend mock."""
import importlib.util
import pathlib
import sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"studio"))
spec=importlib.util.spec_from_file_location("physics_adapter",ROOT/"studio/serve-physics.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
lab=module.PhysicsLab()
def call(**args):
    return lab.command(args)["state"]
try:
    a=call(op="reset",mode="hydro")
    assert a["width"]==80 and a["height"]==64
    volume=a["volume_m3"]
    b=call(op="disturb",x=22,y=31)
    assert b["depth_m"]!=a["depth_m"]
    assert abs(b["volume_m3"]-volume)<1e-8
    for _ in range(10):
        b=call(op="step",steps=12)
        assert abs(b["volume_m3"]-volume)<1e-7 and min(b["depth_m"])>=0
    assert b["time_s"]>0 and any(abs(x)>0.001 for x in b["vx_ms"])
    a=call(op="reset",mode="particles")
    for _ in range(12):
        b=call(op="step",steps=12)
    assert b["positions"]!=a["positions"] and b["stats"]["particles"]==a["stats"]["particles"]
    assert b["stats"]["mass_kg"]==a["stats"]["mass_kg"]
    a=call(op="reset",mode="weather")
    assert call(op="wind",wind=-4000)["summary"]["wind_mm_s"]==-4000
    for _ in range(20):
        b=call(op="step",steps=12)
    assert b["summary"]["total_water"]==a["summary"]["total_water"]
    assert b["summary"]["precipitation"]>0
    a=call(op="reset",mode="earth")
    for _ in range(20):
        b=call(op="step",steps=12)
    assert b["positions"]!=a["positions"] and b["stats"]["mass_kg"]==a["stats"]["mass_kg"]
    assert b["stats"]["grain_contacts"]>0
    a=call(op="reset",mode="thermal")
    for _ in range(20):
        b=call(op="step",steps=12)
    assert b["summary"]["total_water_mg"]==a["summary"]["total_water_mg"]
    assert b["summary"]["total_mass_mg"]==a["summary"]["total_mass_mg"]
    assert b["summary"]["energy_residual_mj"]==0
    assert b["summary"]["vapor_mg"]!=a["summary"]["vapor_mg"]
    a=call(op="reset",mode="cfd")
    for _ in range(12):
        b=call(op="step",steps=8)
    assert b["analytical_valid"] and b["time_s"]>0
    assert b["mass_kg"]==a["mass_kg"]
    assert b["divergence_l2_s1"]<1e-8 and b["velocity_error_l2_ms"]<0.002
    b=call(op="disturb",x=30,y=30)
    assert not b["analytical_valid"] and b["divergence_l2_s1"]<1e-8
    print("PASS: native incompressible CFD analytical and interactive modes")
    print("PASS: native MCP shallow water, PBF, warm rain, granular earth, thermal phase dynamics")
finally:
    lab.close()

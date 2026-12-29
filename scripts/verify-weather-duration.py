#!/usr/bin/env python3
"""Native atmosphere only; no decorative timer or renderer drives the world."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"studio"))
from serve import NativeLab
lab=NativeLab()
try:
    for mode in (1,2,3,4,5):
        s=lab.command({"op":"reset","scenario":8,"divisions":4})["state"]
        initial_tick=s["tick"]
        s=lab.command({"op":"weather_start","kind":mode})["state"]
        h=s["environment"]["weather_hz"]
        assert s["environment"]["weather_ticks"]==10*h
        assert s["environment"]["weather_mode"]==mode
        for _ in range((10*h-5)//5):
            s=lab.command({"op":"step","steps":5,"compact":True})["state"]
        assert s["environment"]["weather_ticks"]==5
        if mode in (1,3): assert s["environment"]["supply_nl"]>0
        if mode in (2,3): assert s["wind"]
        if mode==4: assert s["environment"]["weather_wave_steps"]>0
        if mode==5: assert s["environment"]["weather_heat_mj"]>0
        assert s["water_balance_q"]==0
        s=lab.command({"op":"step","steps":5,"compact":True})["state"]
        assert s["tick"]==initial_tick+10*h
        assert s["environment"]["weather_ticks"]==0 and s["environment"]["weather_mode"]==0
        assert not s["wind"] and not s["rain_hits"]
        supply=s["environment"]["supply_nl"]
        wave=s["environment"]["weather_wave_steps"]
        heat=s["environment"]["weather_heat_mj"]
        s=lab.command({"op":"step","steps":1,"compact":True})["state"]
        assert s["environment"]["supply_nl"]==supply
        assert s["environment"]["weather_wave_steps"]==wave
        assert s["environment"]["weather_heat_mj"]==heat
        print("PASS native weather mode",mode,"clock",h,"duration 10 simulation seconds")
    compare=[]
    for wind in (False,True):
        lab.command({"op":"reset","scenario":12,"divisions":4})
        if wind: lab.command({"op":"weather_start","kind":2})
        for _ in range(4): s=lab.command({"op":"step","steps":5,"compact":True})["state"]
        compare.append(s["water_runs"])
    assert compare[0]!=compare[1]
    print("PASS native wind changes actual water field versus matched no-wind control")
finally:
    lab.close()

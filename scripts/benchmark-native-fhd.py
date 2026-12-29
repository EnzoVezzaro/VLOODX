#!/usr/bin/env python3
"""Measure the complete native step+render RPC at true 1920x1080, not CSS scaling."""
import sys, statistics, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"studio"))
from serve import NativeLab
for detail in (1,2,4,8):
    lab=NativeLab()
    try:
        lab.command({"op":"reset","scenario":13,"divisions":100})
        lab.command({"op":"weather_start","kind":3}) # natural rain in a native landscape
        base=0
        times=[]; raster=[]
        for _ in range(15):
            started=time.perf_counter_ns()
            lab.command({"op":"step","steps":1,"compact":True})
            frame=lab.command({"op":"frame","fw":1920,"fh":1080,"zoom":1000,"detail":detail,"base":base})["state"]
            base=frame["serial"]
            assert frame["width"]==1920 and frame["height"]==1080
            times.append((time.perf_counter_ns()-started)/1e6)
            raster.append(frame["raster_ns"]/1e6)
        median=statistics.median(times[1:])
        print(f"1920x1080 LOD {detail}: step + raster RPC {median:.2f} ms median, native raster {statistics.median(raster[1:]):.2f} ms; theoretical transaction rate {1000/median:.1f}/s")
    finally:
        lab.close()

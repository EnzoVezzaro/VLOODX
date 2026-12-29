#!/usr/bin/env python3
"""Native atomic step/frame and compact material-grid parity; natural scenes only."""
import pathlib
import sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"studio"))
from serve import NativeLab

def material_grid(snapshot):
    runs=snapshot["runs"]
    grid=bytearray()
    for i in range(0,len(runs),2):
        grid.extend(bytes([runs[i+1]])*runs[i])
    return grid

def without(value,keys):
    return {k:v for k,v in value.items() if k not in keys}

a,b=NativeLab(),NativeLab()
frames=0
try:
    for scene in (8,12,13,15,17):
        for lab in (a,b):
            lab.command({"op":"reset","scenario":scene,"divisions":4})
            lab.command({"op":"weather_start","kind":3})
        serial=0
        grid=bytearray()
        request={"op":"frame","fw":640,"fh":360,"detail":8,"base":0}
        for i in range(8):
            steps=i%3+1
            source=a.command({"op":"step","steps":steps,"compact":True})["state"]
            ref_frame=a.command(request)["state"]
            # Full RPC then compact deltas. A stale nonzero token on i=5
            # must return a new baseline, never guess at the prior material grid.
            base=serial if i!=5 else max(1,serial-1)
            packet=b.command(dict(request,op="step_frame",steps=steps,compact=i!=0,material_base=base))["state"]
            snapshot=packet["snapshot"]
            if packet["material_delta"]:
                assert packet["material_base"]==serial
                patch=packet["material_patch"]
                prev=-1
                for j in range(0,len(patch),2):
                    index,material=patch[j:j+2]
                    assert prev<index<len(grid) and 0<=material<=12
                    grid[index]=material
                    prev=index
            else:
                grid=material_grid(snapshot)
                assert i in (0,1,5)
            serial=packet["material_serial"]
            assert grid==material_grid(source),(scene,i,"material grid")
            omitted=("step_ns","surface_ns","runs","phase_marks","rain_hits","flow_samples","water_runs")
            assert without(snapshot,omitted)==without(source,omitted),(scene,i,"diagnostics")
            assert without(packet["frame"],("raster_ns","pack_ns"))==without(ref_frame,("raster_ns","pack_ns")),(scene,i,"native frame")
            frames+=1
    before=b.command({"op":"snapshot"})["state"]["tick"]
    for bad in ({"steps":6,"fw":960,"fh":540},{"steps":2,"fw":1930,"fh":1080}):
        try:
            b.command(dict(bad,op="step_frame"))
        except ValueError:
            pass
        else:
            raise AssertionError("invalid transaction accepted")
        assert b.command({"op":"snapshot"})["state"]["tick"]==before
    # Live catch-up is a separate bounded transaction. A twelve-tick catch-up
    # has exactly the same state and image as three valid four-tick advances.
    for lab in (a,b):
        lab.command({"op":"reset","scenario":8,"divisions":4})
        lab.command({"op":"weather_start","kind":1})
    for _ in range(3):
        expected=a.command({"op":"step","steps":4,"compact":True})["state"]
    view={"fw":640,"fh":360,"detail":8}
    actual=b.command(dict(view,op="step_live_frame",steps=12,compact=False))["state"]
    omitted=("step_ns","surface_ns","runs","phase_marks","rain_hits","flow_samples","water_runs")
    assert without(actual["snapshot"],omitted)==without(expected,omitted)
    assert material_grid(actual["snapshot"])==material_grid(expected)
    ref=a.command(dict(view,op="frame"))["state"]
    assert without(actual["frame"],("raster_ns","pack_ns"))==without(ref,("raster_ns","pack_ns"))
    before=b.command({"op":"snapshot"})["state"]["tick"]
    try:
        b.command(dict(view,op="step_live_frame",steps=31))
        raise AssertionError("oversized live batch accepted")
    except ValueError:
        pass
    assert b.command({"op":"snapshot"})["state"]["tick"]==before
    print(f"PASS {frames} exact native snapshots/material grids/frame packets, live 12-tick batch parity and invalid transaction leaves clock unchanged")
finally:
    a.close()
    b.close()

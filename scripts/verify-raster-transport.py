#!/usr/bin/env python3
"""Verify compact native-step packet parity without running another solver."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"studio"))
from serve import NativeLab
lab=NativeLab()
try:
    lab.command({"op":"reset","scenario":12,"divisions":4})
    for _ in range(6):
        packet=lab.command({"op":"step","steps":1,"cached":True,"compact":True})["state"]
        full=lab.command({"op":"snapshot"})["state"]
        assert packet["surface_runs"]==[] and full["surface_runs"]
        for k in ("tick","occupied","runs","phase_marks","water_balance_q","moves","scanned","loose_cells","airborne_loose","environment"):
            assert packet[k]==full[k],k
    fhd=lab.command({"op":"frame","fw":1920,"fh":1080,"zoom":1000,"detail":1,"base":0})["state"]
    assert fhd["width"]==1920 and fhd["height"]==1080 and fhd["visible_pixels"]>0
    lab.command({"op":"reset","scenario":16})
    f=lab.command({"op":"frame","fw":960,"fh":540,"zoom":1000,"detail":1,"base":0})["state"]
    assert f["visible_pixels"]>0
    lab.command({"op":"step","steps":1})
    f2=lab.command({"op":"frame","fw":960,"fh":540,"zoom":1000,"detail":1,"base":0})["state"]
    assert f2["pixels"]!=f["pixels"]
    micro=lab.command({"op":"micro_demo"})["state"]
    assert len(micro["rgb"])==micro["width"]*micro["height"] and len(set(micro["rgb"]))>1
    print("PASS native planar and microscope raster. ")
    print("PASS compact native step preserves authoritative voxel state and diagnostics; only legacy surface data omitted.")
finally:
    lab.close()

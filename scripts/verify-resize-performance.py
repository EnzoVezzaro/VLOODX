#!/usr/bin/env python3
"""Measure solver and renderer variance across fixed-count physical cube resizes."""
import argparse
import json
import pathlib
import subprocess
import sys

p=argparse.ArgumentParser()
p.add_argument("--binary",default="build/vloodx-resize-stress")
p.add_argument("--max-solver-regression",type=float,default=1.25,
               help="provisional worst-p95 / best-p95 ratio; no hidden quality changes")
p.add_argument("--json-out",default=None)
a=p.parse_args()
r=subprocess.run([str(pathlib.Path(a.binary).resolve())],capture_output=True,text=True,check=True)
print(r.stdout,end="")
rows=[dict(v.split("=",1) for v in line.split() if "=" in v)
      for line in r.stdout.splitlines() if line.startswith("edge_mm=")]
assert len(rows)==5 and {float(row["edge_mm"]) for row in rows}=={250,125,50,2.5,1}
bodies={int(row["bodies"]) for row in rows}
assert len(bodies)==1 and min(bodies)>=200000, "same actual dense scene count across every edge"
assert all(int(row["native_hz"])==60 and row["raster"]=="1920x1080" for row in rows)
assert len({row["actual_LOD"] for row in rows})==1
solver=[float(row["solver_p95_ms"]) for row in rows]
raster=[float(row["raster_p95_ms"]) for row in rows]
summary={"model_solver_p95_ratio":max(solver)/min(solver),
         "raster_p95_ratio":max(raster)/min(raster),"rows":rows,
         "note":"Same body count, native model rate, camera, framebuffer and detail; only physical edge and resulting motion/coverage differ. Raster visibility can legitimately change with geometry. This is native CPU, not displayed FPS."}
print(json.dumps(summary,indent=2))
if a.json_out:pathlib.Path(a.json_out).write_text(json.dumps(summary,indent=2)+"\n")
if summary["model_solver_p95_ratio"]>a.max_solver_regression:
    sys.exit("FAIL resize solver consistency target")
print("PASS provisional resize solver consistency budget")

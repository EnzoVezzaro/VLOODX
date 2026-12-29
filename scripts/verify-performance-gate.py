#!/usr/bin/env python3
"""Fail the native 1080p60 core gate if any representative scenario misses p95."""
import argparse
import pathlib
import subprocess
import sys
p = argparse.ArgumentParser()
p.add_argument("--binary", type=pathlib.Path, default=pathlib.Path("build/vloodx-world-stress"))
args = p.parse_args()
r = subprocess.run([str(args.binary.resolve())], check=True, capture_output=True, text=True)
print(r.stdout, end="")
rows = [line for line in r.stdout.splitlines() if line.startswith("scene=")]
expected={8,12,13,15,17,18}
try:
    ids=[int(row.split()[0].split("=")[1]) for row in rows]
    assert len(ids)==len(expected) and set(ids)==expected
    for row in rows:
        assert row.count("PASS_CORE_BUDGET")+row.count("FAIL_CORE_BUDGET")==1
        fields={part.split("=",1)[0]:part.split("=",1)[1] for part in row.split() if "=" in part}
        assert int(fields["tick"])==61 and int(fields["min_visible"])>0 and int(fields["actual_LOD"])>0
        assert (float(fields["p95_ms"])<=16.666667)==("PASS_CORE_BUDGET" in row)
except (AssertionError, KeyError, ValueError):
    sys.exit("incomplete or invalid stress matrix")
failed = [line.split()[0] for line in rows if "FAIL_CORE_BUDGET" in line]
if failed:
    sys.exit("FAIL fixed-quality native 1080p60 core budget: " + ", ".join(failed))
print("PASS native core budget only; actual display and delivery remain separate.")

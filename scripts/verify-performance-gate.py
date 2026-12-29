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
if len(rows) != 6:
    sys.exit("incomplete stress matrix")
failed = [line.split()[0] for line in rows if "FAIL_CORE_BUDGET" in line]
if failed:
    sys.exit("FAIL fixed-quality native 1080p60 core budget: " + ", ".join(failed))
print("PASS native core budget only; actual display and delivery remain separate.")

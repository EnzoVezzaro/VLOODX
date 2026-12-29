#!/usr/bin/env python3
"""Validate deterministic parity and summarize native Blood vs Rust timings."""
import json, platform, statistics, sys
from pathlib import Path

if len(sys.argv) not in (3,5):
    raise SystemExit("usage: compare_sparse_benchmarks.py BLOOD_JSON RUST_JSON [BLOOD_RSS_KB RUST_RSS_KB]")
blood = json.loads(Path(sys.argv[1]).read_text())
rust = json.loads(Path(sys.argv[2]).read_text())
if len(blood) < 5 or len(rust) < 5 or len(blood) != len(rust):
    raise SystemExit("expected the same number of at least five samples")
parity = ("occupied", "chunks", "active_chunks", "checksum", "query_checksum")
timings = ("build_ns", "query_ns", "edit_ns", "scan_ns")
for i, (a, b) in enumerate(zip(blood, rust)):
    mismatches = {k: (a.get(k), b.get(k)) for k in parity if a.get(k) != b.get(k)}
    if mismatches:
        raise SystemExit(f"sample {i} parity failure: {mismatches}")
    if any(int(a.get(k, 0)) <= 0 or int(b.get(k, 0)) <= 0 for k in timings):
        raise SystemExit(f"sample {i} contains a zero/invalid timing")
summary = {}
for key in timings:
    bm = statistics.median(int(x[key]) for x in blood)
    rm = statistics.median(int(x[key]) for x in rust)
    summary[key] = {
        "blood_median_ns": bm,
        "rust_median_ns": rm,
        "rust_over_blood": round(rm / bm, 4) if bm else None,
    }
rss = None
if len(sys.argv) == 5:
    rss = {"blood_max_rss_kb": int(Path(sys.argv[3]).read_text().strip()),
           "rust_max_rss_kb": int(Path(sys.argv[4]).read_text().strip())}
result = {
    "peak_rss": rss,
    "benchmark": "sparse-voxel-storage-v1",
    "environment": {"system": platform.platform(), "machine": platform.machine(), "python": platform.python_version()},
    "samples": len(blood),
    "parity": "passed",
    "final_state": {k: blood[-1][k] for k in parity},
    "timings": summary,
    "interpretation": "Single CI host and one implementation pair; timing ratios are observations, not universal language rankings.",
}
print(json.dumps(result, indent=2, sort_keys=True))

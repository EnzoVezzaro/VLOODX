#!/usr/bin/env python3
"""Check granular solver state parity and compare per-step timings."""
import json, platform, statistics, sys
from pathlib import Path
if len(sys.argv) not in (3,5): raise SystemExit("usage: compare_granular_benchmarks.py BLOOD_JSON RUST_JSON [BLOOD_RSS_KB RUST_RSS_KB]")
blood=json.loads(Path(sys.argv[1]).read_text());rust=json.loads(Path(sys.argv[2]).read_text())
if len(blood)<5 or len(rust)!=len(blood): raise SystemExit("expected five paired samples")
parity=("moves","scanned","occupied","active_cells","chunks","checksum")
timings=("median_step_ns","p95_step_ns","p99_step_ns","total_step_ns")
for i,(a,b) in enumerate(zip(blood,rust)):
 bad={k:(a.get(k),b.get(k)) for k in parity if a.get(k)!=b.get(k)}
 if bad: raise SystemExit(f"sample {i} physics parity failure: {bad}")
 if any(int(a.get(k,0))<=0 or int(b.get(k,0))<=0 for k in timings): raise SystemExit(f"sample {i} has invalid timing")
summary={}
for k in timings:
 bm=statistics.median(int(x[k]) for x in blood);rm=statistics.median(int(x[k]) for x in rust)
 summary[k]={"blood_median_ns":bm,"rust_median_ns":rm,"rust_over_blood":round(rm/bm,4) if bm else None}
rss=None
if len(sys.argv)==5:
 rss={"blood_max_rss_kb":int(Path(sys.argv[3]).read_text().strip()),"rust_max_rss_kb":int(Path(sys.argv[4]).read_text().strip())}
print(json.dumps({"peak_rss":rss,"benchmark":"sparse-granular-v1","environment":{"system":platform.platform(),"machine":platform.machine()},
 "samples":len(blood),"parity":"passed","final_state":{k:blood[-1][k] for k in parity},
 "timings":summary,"interpretation":"Matched scalar solver microbenchmark on one CI host; not a universal language ranking."},indent=2,sort_keys=True))

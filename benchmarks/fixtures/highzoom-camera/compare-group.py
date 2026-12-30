"""Compare native ABBA traces; timing fields excluded from exact-state checks."""
import json
import math
from pathlib import Path
import statistics
import sys

prefix = sys.argv[1]
reference = None
for label in ("A1", "B1", "B2", "A2"):
    lines = Path(f"{prefix}-{label}.jsonl").read_text().splitlines()
    trace = json.loads(lines[2].split(" ", 2)[2])
    assert len(trace) == 60
    for key in ("packed_digest", "owner_digest", "depth_digest"):
        assert len({row[key] for row in trace}) == 60
    stable = (lines[:2], [{key: value for key, value in row.items()
                           if not key.endswith("_ns")} for row in trace])
    if reference is None:
        reference = stable
    else:
        assert reference == stable, label
    timing = {}
    for key in ("solver_ns", "raster_ns", "total_ns"):
        values = sorted(row[key] for row in trace)
        timing[key] = (statistics.median(values) / 1e6,
                       values[math.ceil(0.95 * len(values)) - 1] / 1e6)
    print(label, timing, "8.333ms", sum(row["total_ns"] <= 8333000 for row in trace),
          "16.667ms", sum(row["total_ns"] <= 16667000 for row in trace))
print("PASS: 240 exact frames; 60 distinct frames per trace.")

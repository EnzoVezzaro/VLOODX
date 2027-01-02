#!/usr/bin/env python3
"""Offline NOAA ETOPO5 overview importer (not runtime terrain synthesis)."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    raw = a.source.read_bytes()
    expected = "471d3dd534144aa9a6551fe3e76320a06a45dade6fd8d45f7d6ad981d59f93c3"
    assert len(raw) == 18_662_400 and hashlib.sha256(raw).hexdigest() == expected
    grid = np.frombuffer(raw, dtype=">i2").reshape(2160,4320)
    assert np.all(grid[0] == -4290)
    # North to south, east from Greenwich; 1-degree native nodes.
    samples = grid[::12,::12].astype(int).reshape(-1).tolist()
    # NOAA's format description explicitly supplies the absent south-pole datum.
    samples.extend([2810]*360)
    assert len(samples) == 181*360
    pack = dict(version=1, source="NOAA ETOPO5 2004 archive", source_sha256=expected,
                step_deg=1, width=360, height=181, samples_m=samples)
    a.output.write_text(json.dumps(pack, separators=(",",":"))+"\n")
    print("pack", hashlib.sha256(a.output.read_bytes()).hexdigest(),
          "bytes", a.output.stat().st_size, "min", min(samples), "max", max(samples))
if __name__ == "__main__":
    main()

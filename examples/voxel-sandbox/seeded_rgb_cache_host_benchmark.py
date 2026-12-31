#!/usr/bin/env python3
"""Actual Tidefall native RGB requests: stationary unchanged vs moving lens."""
import argparse
import hashlib
import json
import time
from tempfile import TemporaryDirectory
from seeded_host import SeededWorld


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--disable-memo",action="store_true")
    args=parser.parse_args()
    result = []
    for scenario, frames in (("stationary_idle_ticks", 12), ("moving_camera", 8)):
        with TemporaryDirectory(prefix="tidefall-rgb-memo-") as tmp:
            with SeededWorld(tmp, seed=849, recipe_version=2) as w:
                if args.disable_memo:
                    w.render_rgb_memoized=None
                top = w.genesis_height(w.seed, *w.size, 65536, 65536)
                camera = [32768., 32768., top*.5+3., .764, -.55, -.140, 0., 0., 1., 65., .05, 45.]
                trace = hashlib.sha256()
                timing = []
                for i in range(frames):
                    w.step()
                    if scenario == "moving_camera":
                        camera[0] = 32768.+i*.12
                        camera[1] = 32768.+i*.06
                    start = time.perf_counter_ns()
                    data, meta = w.frame(1920,1080,camera)
                    timing.append(time.perf_counter_ns()-start)
                    trace.update(data)
                    trace.update(json.dumps(meta, separators=(",",":")).encode())
                result.append(dict(scenario=scenario,ns=timing,trace_sha256=trace.hexdigest(),
                                   checkpoint_sha256=hashlib.sha256(w.checkpoint()).hexdigest()))
    print(json.dumps(result))


if __name__ == "__main__":
    main()

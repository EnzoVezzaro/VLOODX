#!/usr/bin/env python3
"""Explicit scientific release gate for native ordinary hydrostatic measurements.

The native binary's success means it measured a conservative live simulation;
this gate separately rejects unqualified hydrostatic/float/sink behavior.
"""
import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--binary", type=Path)
    source.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.binary:
        result = subprocess.run([str(args.binary.resolve())], check=True, text=True, capture_output=True)
        raw = result.stdout
    else:
        raw = args.report.read_text()
    records = [json.loads(line) for line in raw.splitlines() if line.strip()]
    if len(records) != 9:
        raise ValueError("expected nine native tank records")
    expected = {(n, kind, density) for n in (4, 8, 12)
                for kind, density in (("water_only", None), ("body", 600.0), ("body", 1800.0))}
    observed = set()
    failures = []
    for case in records:
        spacing = float(case["spacing_m"])
        n = round(0.4 / spacing)
        kind = case["kind"]
        density = case.get("body_density_kg_m3")
        key = (n, kind, density)
        if key not in expected or key in observed or abs(spacing - 0.4/n) > 1e-12:
            raise ValueError(f"unexpected/duplicate case {key}")
        observed.add(key)
        if case["parcels"] != n*n*(3*n//4) or abs(case["water_volume_m3"] - .048) > 1e-10:
            raise ValueError(f"invalid actual tank fill {key}")
        for field in ("final_snapshot_sha256", "final_checkpoint_sha256"):
            if not re.fullmatch(r"[0-9a-f]{64}", case[field]):
                raise ValueError(f"missing native evidence digest {key}")
        samples = case["samples"]
        ticks = [s["tick"] for s in samples]
        if ticks != ([0, 120, 240, 360, 480] if kind == "water_only" else [120, 240, 360, 480]):
            raise ValueError(f"invalid model clock {key}")
        for s in samples:
            if any(not math.isfinite(x) for x in s.values() if isinstance(x, (int, float))):
                raise ValueError(f"nonfinite measurement {key}")
            if abs(s["mass_residual_kg"]) > 1e-8 or abs(s["water_mass_kg"] - 48.0) > 1e-8:
                raise ValueError(f"mass ledger failed {key}")
        final = samples[-1]
        if kind == "water_only":
            error = abs(final["surface_proxy_m"] - .3)
            threshold = max(.02, spacing*.5)
            qualifies = error <= threshold and final["mean_particle_speed_m_s"] <= .05
            reason = f"surface error {error:.6f}m (limit {threshold:.6f}), mean speed {final['mean_particle_speed_m_s']:.6f}m/s"
        elif density == 600.0:
            error = abs(final["window_mean_center_z_m"] - .29375)
            threshold = max(.02, spacing*.5)
            fraction_error = abs(final["estimated_submerged_fraction"] - .6)
            qualifies = (final["wall_free_window"] and error <= threshold and
                         fraction_error <= .20 and final["window_mean_speed_m_s"] <= .05)
            reason = f"center error {error:.6f}m, submerged fraction error {fraction_error:.6f}, mean speed {final['window_mean_speed_m_s']:.6f}m/s"
        else:
            error = abs(final["window_mean_center_z_m"] - .05)
            qualifies = error <= .002 and final["window_mean_speed_m_s"] <= .02
            reason = f"floor center error {error:.6f}m, mean speed {final['window_mean_speed_m_s']:.6f}m/s"
        if kind == "body" and qualifies != final["criterion_met"]:
            raise ValueError(f"native qualification flag mismatches recomputation {key}")
        print(f"{'PASS' if qualifies else 'FAIL'} {key}: {reason}")
        if not qualifies:
            failures.append(key)
    if observed != expected:
        raise ValueError("missing native tank cases")
    print(f"Hydrostatic physical qualification: {9-len(failures)}/9 passed")
    return bool(failures)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print(f"Invalid hydrostatic evidence: {exc}", file=sys.stderr)
        sys.exit(2)

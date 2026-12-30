"""Check complete strict SDK diagnostic logs independently of the runtime."""
import collections
import gzip
import json
import math
import re
import sys
from pathlib import Path

from run_sequence import BASE


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def stats(samples):
    ordered = sorted(samples)
    return [len(samples)] + [round(ordered[math.ceil(q * len(samples)) - 1] / 1e6, 4)
                             for q in (.5, .95, .99, 1)]


def audit(path):
    raw = Path(path).read_bytes()
    if raw.startswith(b"\x1f\x8b"):
        raw = gzip.decompress(raw)
    meta, *runs = map(json.loads, raw.splitlines())
    require(meta["baseline"] == BASE and meta["qualified"] is False, "provenance")
    paired = len(runs) == 50
    modes = ("cpu", "display", "direct") if paired else ("cpu", "display")
    pair = modes[-2:]
    order = [("grid", mode, duration) for mode in modes
             for duration in ("short", "restore")]
    order += [("rain", mode, duration) for duration in ["cold"] * 10 + ["warm"]
              for mode in (*pair, *reversed(pair))]
    require(len(runs) == len(order), "incomplete trace")
    ref = {}
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for expected, run in zip(order, runs):
        fixture, mode, duration = expected
        require((run["fixture"], run["mode"], run["duration"]) == expected, "order")
        rows = run["frames"]
        if run["exit"] != 0:
            stage = rows[-1].get("error_stage") if rows else "no frames"
            raise ValueError(f"{mode} {duration} {fixture} failed at {stage}")
        require(len(rows) == {"warm": 300, "short": 6}.get(duration, 1), "count")
        group = groups[duration + "/" + mode]
        if duration == "cold":
            group["process_ns"].append(run["process_ns"])
        previous = 0
        for i, row in enumerate(rows):
            tick = 2 if duration == "restore" else i + 1
            require(row["tick"] == tick and row["serial"] == i + 1 and row["accepted"]
                    and not row["fallback"] and "error_stage" not in row, "transaction")
            require(bool(row["warmup"]) == (duration == "warm" and i < 60), "warmup")
            key = fixture, tick
            signature = [row["packed_sha256"]]
            if fixture == "grid":
                signature += [row["checkpoint_sha256"], row["floor_id"]]
                require(row["floor_id"] > 0, "identity")
            require(re.fullmatch("[0-9a-f]{64}", signature[0]) and
                    ref.setdefault(key, signature) == signature, "parity")
            if mode in ("display", "direct"):
                n = 1920 * 1080 if fixture == "rain" else 322 * 240
                require(row["backend"] == "metal-display" and row["command_completed"]
                        and row["visible"] and row["presented"] and row["device"] == "Apple M2"
                        and row.get("verified_pixels", 0) == (n if mode == "display" else 0) and row["gpu_blit_ns"] > 0
                        and row["upload_bytes"] == 4 * n and row["readback_bytes"] == (4 * n if mode == "display" else 0), "transfer")
                stamp = row["presented_time_s"]
                require(stamp > previous, "presentation")
                if previous:
                    require(abs(row["present_interval_ns"] - (stamp - previous)*1e9) < 1, "interval")
                previous = stamp
            else:
                require(row["backend"] == "native-cpu" and not row["presented"], "reference")
            if fixture == "rain" and not row["warmup"]:
                for name, value in row.items():
                    if name.endswith("_ns"):
                        require(math.isfinite(value) and value >= 0, name)
                        group[name].append(value)
    return {"units": ["count", "p50_ms", "p95_ms", "p99_ms", "max_ms"],
            "unique_rain_packed_hashes": len({v[0] for k, v in ref.items() if k[0] == "rain"}),
            "diagnostic_only": True,
            "results": {key: {k: stats(v) for k, v in group.items()}
                        for key, group in groups.items() if group}}


if __name__ == "__main__":
    print(json.dumps(audit(sys.argv[1]), indent=2))

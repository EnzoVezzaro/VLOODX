"""Native SDK continuation and presentation diagnostics. Never emits qualification evidence."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import time

from metal_smoke import ROOT, sha

BASE = "787729ece8b82d22cd97db427cf5e318bfc821dd"


def check_sdk(sdk):
    if (sdk / "source.txt").read_text().strip() != BASE:
        raise ValueError("wrong reference revision")
    if "0.0.26" not in (sdk / "compiler.txt").read_text():
        raise ValueError("unexpected Blood version")
    hashes = {}
    for line in (sdk / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        if name in hashes:
            raise ValueError("duplicate SDK file")
        hashes[name] = digest
    files = ("libvloodx.dylib", "vloodx-sdk.h", "source.txt", "compiler.txt")
    if hashes != {name: sha(sdk / name) for name in files}:
        raise ValueError("SDK file hash mismatch")
    return hashes


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("sdk", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--target", choices=["cpu", "verify", "display"], default="cpu")
    parser.add_argument("--abba", action="store_true", help="run FHD rain diagnostic after grid gate")
    parser.add_argument("--paired-display", action="store_true",
                        help="compare verified and direct display with identical native workloads")
    parser.add_argument("--record-failures", action="store_true",
                        help="collect independent failed launches, never retry or qualify them")
    args = parser.parse_args()
    failures = []
    if args.paired_display and not args.abba:
        parser.error("--paired-display requires --abba")
    if args.abba and args.target != "display":
        parser.error("require confirmed display before rain series")
    sdk = args.sdk.resolve()
    hashes = check_sdk(sdk)
    host = ROOT / "sdk/macos"
    example = ROOT / "examples/sdk"
    source = ROOT / "benchmarks/gpu/sequence.m"
    with tempfile.TemporaryDirectory() as temp, args.output.open("x") as out:
        binary = Path(temp) / "sequence"
        subprocess.run(["clang", "-O2", "-Wall", "-Wextra", "-Werror", "-fobjc-arc",
                        "-I", sdk, "-I", host, "-I", example, source, host / "VloodxPresenter.m",
                        "-L", sdk, "-lvloodx", "-Wl,-rpath," + str(sdk), "-framework", "Metal",
                        "-framework", "QuartzCore", "-framework", "AppKit", "-o", binary], check=True)
        print(json.dumps(dict(baseline=BASE, sdk=hashes, host=sha(binary), qualified=False,
                              candidate=subprocess.check_output(["git", "rev-parse", "HEAD"],
                                                               cwd=ROOT, text=True).strip())), file=out)
        checkpoint = Path(temp) / "state"

        def collect(mode, duration, fixture):
            start = time.monotonic_ns()
            result = subprocess.run([binary, mode, duration, fixture, checkpoint],
                                    stdout=subprocess.PIPE, timeout=180, text=True)
            elapsed = time.monotonic_ns() - start
            rows = [json.loads(line) for line in result.stdout.splitlines()]
            print(json.dumps(dict(mode=mode, duration=duration, fixture=fixture, exit=result.returncode,
                                  process_ns=elapsed, frames=rows)), file=out, flush=True)
            if args.record_failures and result.returncode and rows and rows[-1].get("error_stage") in (
                    "presented_time", "occluded", "present_timeout"):
                failures.append((mode, duration, fixture, len(rows)))
                return None
            result.check_returncode()
            if len(rows) != {"short": 6, "cold": 1, "warm": 300, "restore": 1}[duration]:
                raise ValueError("incomplete trace")
            trace = []
            for idx, row in enumerate(rows, 2 if duration == "restore" else 1):
                if not row["accepted"] or row["tick"] != idx or row["fallback"]:
                    raise ValueError("invalid SDK frame")
                if mode in ("display", "direct") and not row["presented"]:
                    raise ValueError("display unconfirmed")
                trace.append((idx, row["packed_sha256"], row.get("checkpoint_sha256"), row.get("floor_id")))
            return trace

        expected = collect("cpu", "short", "grid")
        saved = checkpoint.read_bytes()
        for mode in dict.fromkeys(["cpu", args.target] + (["direct"] if args.paired_display else [])):
            live = collect(mode, "short", "grid") if mode != "cpu" else expected
            if live is None:
                checkpoint.write_bytes(saved)
            elif live != expected:
                raise ValueError("live packed pixels, ID or state mismatch")
            restored = collect(mode, "restore", "grid")
            if checkpoint.read_bytes() != saved or (restored is not None and restored != expected[1:2]):
                raise ValueError("fresh restore mismatch")
        if args.abba:
            for duration, cycles in (("cold", 10), ("warm", 1)):
                reference = None
                for _ in range(cycles):
                    pair = ("display", "direct") if args.paired_display else ("cpu", "display")
                    for mode in (*pair, *reversed(pair)):
                        rows = collect(mode, duration, "rain")
                        if rows is None:
                            continue
                        if reference is not None and rows != reference:
                            raise ValueError("rain frame mismatch")
                        reference = rows
        if failures:
            raise SystemExit(f"Failed presentation runs: {failures}")


if __name__ == "__main__":
    run()

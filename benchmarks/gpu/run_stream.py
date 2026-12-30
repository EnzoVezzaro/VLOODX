"""Opt-in macOS stream. Default checks two independent CPU worlds only."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from run_sequence import BASE, ROOT, check_sdk, sha


def validate(rows, args):
    if len(rows) != args.frames:
        raise ValueError("missing receipts")
    previous = 0
    camera = -1
    for i, row in enumerate(rows, 1):
        if (not row["accepted"] or row["serial"] != i or row.get("fallback")
                or not 1 <= row["outstanding"] <= 2
                or row["camera_index"] <= camera
                or row["camera_index"] != row["elapsed_ns"] * 120 // 10**9
                or row["missed_camera"] != row["camera_index"] + 1 - i
                or row["tick"] != row["elapsed_ns"] * row["model_hz"] // 10**9
                or row["workers"] < (2 if args.path == "required" else 1)):
            raise ValueError(f"clock, workers or ownership at receipt {i}")
        camera = row["camera_index"]
        if not args.live:
            if not row.get("packed_sha256"):
                raise ValueError("missing packed parity")
            if args.fixture in ("grid", "pond") and (not row.get("checkpoint_sha256")
                                           or row["floor_id"] != rows[0]["floor_id"]):
                raise ValueError("grid checkpoint or owner")
        if args.target != "cpu" and not row.get("command_completed"):
            raise ValueError("incomplete GPU command")
        if args.target in ("checked", "verify"):
            if row["verified_pixels"] != {"grid": 322*240, "pond": 512*512}.get(args.fixture, 1920*1080):
                raise ValueError("incomplete readback")
        if args.target in ("display", "checked"):
            if not (row["presented"] and row["visible"] and row["presented_time_s"] > previous
                    and row["sample_to_present_ns"] > 0):
                raise ValueError("missing ordered visible presentation")
            previous = row["presented_time_s"]
        elif row["presented"]:
            raise ValueError("unexpected display")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("sdk", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--target", choices=["cpu", "verify", "checked", "display"], default="cpu")
    parser.add_argument("--fixture", choices=["grid", "pond", "wet", "rain"], default="grid")
    parser.add_argument("--path", choices=["scalar", "parallel", "required"], default="parallel")
    parser.add_argument("--frames", type=int, default=6)
    parser.add_argument("--live", action="store_true", help="omit second world and parity checks")
    args = parser.parse_args()
    if not 1 <= args.frames <= 3600:
        parser.error("frames outside 1..3600")
    sdk = args.sdk.resolve()
    hashes = check_sdk(sdk)
    host = ROOT / "sdk/macos"
    example = ROOT / "examples/sdk"
    with tempfile.TemporaryDirectory() as temp, args.output.open("x") as out:
        def build(source):
            binary = Path(temp) / source.stem
            subprocess.run(["clang", "-O2", "-Wall", "-Wextra", "-Werror", "-fobjc-arc",
                            "-I", sdk, "-I", host, "-I", example, source, host / "VloodxPresenter.m",
                            "-L", sdk, "-lvloodx", "-Wl,-rpath," + str(sdk), "-framework", "Metal",
                            "-framework", "QuartzCore", "-framework", "AppKit", "-o", binary], check=True)
            return binary
        contract = build(ROOT / "benchmarks/gpu/stream_contract.m")
        subprocess.run([contract], check=True, timeout=10)
        if args.target == "verify":
            subprocess.run([contract, "metal"], check=True, timeout=10)
        binary = build(example / "metal_stream.m")
        command = [args.target, args.fixture, args.path, str(args.frames),
                   "live" if args.live else "parity"]
        print(json.dumps(dict(baseline=BASE, sdk=hashes, host=sha(binary), qualified=False,
                              command=command, candidate=subprocess.check_output(
                                  ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                              dirty=bool(subprocess.check_output(
                                  ["git", "status", "--porcelain"], cwd=ROOT)))), file=out, flush=True)
        result = subprocess.run([binary, *command], text=True, stdout=subprocess.PIPE, timeout=140)
        out.write(result.stdout)
        result.check_returncode()
        validate([json.loads(line) for line in result.stdout.splitlines()], args)


if __name__ == "__main__":
    main()

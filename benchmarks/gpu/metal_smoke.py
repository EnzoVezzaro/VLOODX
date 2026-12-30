"""Build just the optional SDK host. JSON output is a functional check only."""
import argparse
import hashlib
import json
import pathlib
import platform
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("sdk", type=pathlib.Path, help="directory containing generated header and dylib")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--cpu-only", action="store_true")
    group.add_argument("--present", action="store_true", help="open one native window")
    args = parser.parse_args()
    sdk = args.sdk.resolve()
    source = ROOT / "examples/sdk/metal_present.m"
    adapter = ROOT / "sdk/macos/VloodxPresenter.m"
    paths = (source, source.with_name("metal_host.h"), adapter, adapter.with_suffix(".h"), sdk / "libvloodx.dylib", sdk / "vloodx-sdk.h")
    evidence = dict(macOS=platform.mac_ver()[0], arch=platform.machine(),
                    sha256={p.name: sha(p) for p in paths}, samples=[], qualified=False)
    with tempfile.TemporaryDirectory() as folder:
        binary = pathlib.Path(folder) / "metal-present"
        subprocess.run(["clang", "-fobjc-arc", "-Wall", "-Wextra", "-Werror",
                        "-I", sdk, "-I", adapter.parent, source, adapter, "-L", sdk, "-lvloodx", "-Wl,-rpath," + str(sdk),
                        "-framework", "AppKit", "-framework", "Metal", "-framework",
                        "QuartzCore", "-o", binary], check=True)
        evidence["sha256"]["host"] = sha(binary)
        modes = ["cpu", "test-loss", "fallback"]
        if not args.cpu_only:
            modes.extend(["probe", "verify", "verify"])
        if args.present:
            modes.append("present")
        for mode in modes:
            args_run = ["--test-loss", "--allow-cpu-fallback"] if mode == "fallback" else ["--" + mode]
            process = subprocess.run([binary, *args_run], stdout=subprocess.PIPE, timeout=15)
            row = json.loads(process.stdout)
            row.pop("registry_id", None)
            row["exit"] = process.returncode
            evidence["samples"].append(row)
            base = evidence["samples"][0]
            ok = process.returncode == (3 if mode == "test-loss" else 0)
            if mode == "probe":
                ok &= bool(row["device"]) and not row["command_completed"]
            else:
                ok &= row["native_frame_intact"] and row["tick"] == 1 and row["owned_pixels"] > 0
                ok &= all(row[k] == base[k] for k in ("packed_sha256", "checkpoint_sha256"))
                ok &= bool(row["fallback"]) == (mode == "fallback")
                if mode in ("test-loss", "fallback"):
                    ok &= row.get("error_stage") == "device_or_queue"
                    ok &= row["backend"] == ("failed" if mode == "test-loss" else "native-cpu")
                ok &= bool(row["device_queried"]) == (mode in ("verify", "present"))
                gpu = mode in ("verify", "present")
                ok &= row["command_completed"] == gpu and row["presented"] == (mode == "present")
                if gpu:
                    ok &= row.get("verified_pixels") == 322 * 240
                    ok &= row["device"] == evidence["samples"][3]["device"]
                if mode == "present":
                    ok &= row.get("presented_time_s", 0) > 0
            row["passed"] = ok
    print(json.dumps(evidence, indent=2))
    return 0 if all(r["passed"] for r in evidence["samples"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())

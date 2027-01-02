#!/usr/bin/env python3
"""Verify two independent, directly connected native construction clients."""
import argparse
import json
import os
from pathlib import Path
import stat
import subprocess
import time

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("binary", type=Path)
    parser.add_argument("grid", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    assert not any(out.iterdir()), "Use a fresh output directory"
    processes = []
    try:
        for index in range(2):
            home = out / f"client-{index}"
            home.mkdir(mode=0o700)
            env = dict(os.environ, BLOOD_THREADS="2",
                       TIDEFALL_DIRECT_HOME=str(home),
                       TIDEFALL_DIRECT_INDEX=str(index),
                       TIDEFALL_EARTH_GRID=str(args.grid.resolve()))
            processes.append(subprocess.Popen([str(args.binary.resolve())], cwd=home,
                         env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
            if index == 0:
                time.sleep(2)
        results = []
        for index, proc in enumerate(processes):
            stdout, stderr = proc.communicate(timeout=90)
            assert proc.returncode == 0, (index, proc.returncode, stdout, stderr[-2000:])
            row = json.loads(stdout.strip())
            assert row["index"] == index
            assert row["events"] == row["claims"] == row["active"] == 2
            assert row["remote_visible"] and row["remote_avatar_pixels"] >= 20
            assert row["chat_received"] and row["local_stock"] == row["retired"] == 0
            assert row["durable"] and row["remote_durable_ack"] and row["replay_denied"]
            assert row["restart_local_active"] == 1 and row["restart_remote_dormant"]
            assert row["bytes"] > 0
            for filename in ("identity", "local.db"):
                path = out / f"client-{index}" / filename
                assert path.is_file() and stat.S_IMODE(path.stat().st_mode) == 0o600
            frame = out / f"client-{index}" / f"direct-game-{index}.ppm"
            assert frame.is_file() and frame.stat().st_size > 100000
            frame.rename(out / frame.name)
            results.append(row)
        assert results[0]["digest"] == results[1]["digest"]
        assert (out / "client-0/identity").read_bytes() != (out / "client-1/identity").read_bytes()
        (out / "receipts.json").write_text(json.dumps(results, indent=2) + "\n")
        print(json.dumps(results))
    finally:
        for proc in processes:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

if __name__ == "__main__":
    main()

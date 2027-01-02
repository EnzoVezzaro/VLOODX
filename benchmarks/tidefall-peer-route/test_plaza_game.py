"""Actual native loopback plaza clients; never inject world data or stock."""
import argparse
import hashlib
import json
import os
import resource
import secrets
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("binary", type=Path)
p.add_argument("chart", type=Path)
p.add_argument("count", type=int, choices=(8, 16))
p.add_argument("output", type=Path)
p.add_argument("--capture", action="store_true", help="60 actual native frames at actor 0 after convergence")
a = p.parse_args()
binary, chart, out = a.binary.resolve(), a.chart.resolve(), a.output.resolve()
out.mkdir(parents=True, exist_ok=False)
assert chart.is_file() and binary.is_file()
available = int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))
soft_fd, _ = resource.getrlimit(resource.RLIMIT_NOFILE)
if available < a.count * 64 * 1024 + 512 * 1024 or (soft_fd >= 0 and soft_fd < a.count * 4 + 64):
    print(json.dumps({"resource_gate": "refused", "available_kib": available, "count": a.count, "fd_limit": soft_fd}))
    raise SystemExit(2)
with tempfile.TemporaryDirectory(prefix="native-plaza-") as tmp:
    base = Path(tmp)
    run = secrets.token_hex(32)
    children = []
    peak = simultaneous = 0
    start = time.monotonic()
    try:
        for i in range(a.count):
            home = base / str(i)
            home.mkdir()
            with (home / "stdout.log").open("w") as stdout, (home / "stderr.log").open("w") as stderr:
                proc = subprocess.Popen(
                    [str(binary)], cwd=home, stdout=stdout, stderr=stderr,
                    env={**os.environ, "BLOOD_THREADS": "1", "TIDEFALL_EARTH_GRID": str(chart),
                         "TIDEFALL_DIRECT_HOME": str(home), "TIDEFALL_MESH_INDEX": str(i),
                         "TIDEFALL_GOSSIP_COUNT": str(a.count), "TIDEFALL_GOSSIP_GROUP": "0",
                         "TIDEFALL_GOSSIP_GROUPS": "1", "TIDEFALL_GOSSIP_RUN": run,
                         "TIDEFALL_PLAZA_MODE": "1", "TIDEFALL_PLAZA_CAPTURE": "1" if a.capture and i == 0 else "0"})
            children.append(proc)
        while any(c.poll() is None for c in children):
            if time.monotonic() - start > 240:
                raise TimeoutError("native plaza deadline")
            rss = running = 0
            for proc in children:
                if proc.poll() is None:
                    running += 1
                    try:
                        rss += int(next(x.split()[1] for x in Path(f"/proc/{proc.pid}/status").read_text().splitlines() if x.startswith("VmRSS:")))
                    except (OSError, StopIteration):
                        pass
            peak = max(peak, rss)
            simultaneous = max(simultaneous, running)
            if any(c.poll() not in (None, 0) for c in children):
                raise RuntimeError("native client failed before peer convergence")
            time.sleep(0.02)
        expected = a.count * 6
        rows = []
        for i, proc in enumerate(children):
            home = base / str(i)
            assert proc.returncode == 0, (i, proc.returncode, (home/"stderr.log").read_text())
            rows.append(json.loads((home/"stdout.log").read_text()))
        assert simultaneous == a.count
        assert len({(base/str(i)/"identity").read_bytes() for i in range(a.count)}) == a.count
        assert len({r["overlay"] for r in rows}) == len({r["physical"] for r in rows}) == len({r["total"] for r in rows}) == 1
        assert all(r["clients"] == r["members"] == r["chat_lines"] == a.count and
                   r["events"] == r["claims"] == r["active"] == expected and r["stock"] == 0 and
                   r["restart_local_active"] == 6 and r["remote_bodies"] == a.count-1 and
                   r["direct_links"] == 2 and r["rounds"] == a.count-1 and
                   r["ordinary_movement"] and r["local_durable"] and r["durable_neighbor_ack"]
                   for r in rows)
        assert sum(r["rendered"] for r in rows) == 2 and all(r["avatar_pixels"] >= 20 for r in rows if r["rendered"])
        for i in (0, a.count-1):
            home = base/str(i)
            for kind in ("ring-game", "plaza-game"):
                name = f"{kind}-{i}.ppm"
                shutil.copyfile(home/name, out/name)
        if a.capture:
            for i in range(60):
                name = f"plaza-native-{i}.ppm"
                source = base/"0"/name
                assert source.read_bytes().startswith(b"P6\n960 540\n255\n"), name
                shutil.copyfile(source, out/name)
        result = {"count": a.count, "root_events": expected, "placement_claims": expected,
                  "actual_native_clients": rows, "max_simultaneous": simultaneous,
                  "peak_sampled_rss_kib": peak, "wall_seconds": time.monotonic()-start,
                  "chart_sha256": hashlib.sha256(chart.read_bytes()).hexdigest(),
                  "native_capture_frames": 60 if a.capture else 0,
                  "scope": "original ground-level plaza on one measured 16m region; independent native process/identity, direct loopback sockets, no public Internet or model invocation"}
        (out/"receipt.json").write_text(json.dumps(result, indent=2)+"\n")
        print(json.dumps({k:v for k,v in result.items() if k != "actual_native_clients"}))
    finally:
        for c in children:
            if c.poll() is None:
                c.terminate()
        for c in children:
            try: c.wait(timeout=5)
            except subprocess.TimeoutExpired: c.kill(); c.wait()
        # Preserve failure logs as well as successful receipts.
        for i, c in enumerate(children):
            home = base/str(i)
            for name in ("stdout.log", "stderr.log"):
                if (home/name).exists():
                    shutil.copyfile(home/name, out/f"client-{i}-{name}")
            (out/f"client-{i}-exit.txt").write_text(f"{c.returncode}\n")

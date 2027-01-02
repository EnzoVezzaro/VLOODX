"""Bounded native Blood TCP load: all sockets stay open across idle and active phases."""
import argparse
import json
import os
import resource
import subprocess
import threading
import time

parser = argparse.ArgumentParser()
parser.add_argument("binary")
parser.add_argument("--counts", default="16,64,256,512,1024")
parser.add_argument("--mode", choices=["raw", "signed", "both"], default="both")
parser.add_argument("--delay-ms", type=int, default=0)
parser.add_argument("--idle-ms", type=int, default=1500)
args = parser.parse_args()
hz = os.sysconf("SC_CLK_TCK")

def snapshot(pid):
    try:
        fields = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()
        stat = dict(cpu_ticks=int(fields[11])+int(fields[12]), rss_kb=0, fd_count=len(os.listdir(f"/proc/{pid}/fd")))
        for line in open(f"/proc/{pid}/status"):
            if line.startswith("VmRSS:"):
                stat["rss_kb"] = int(line.split()[1])
        return stat
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        return None

def run(count, mode):
    rounds = 40 if mode == "raw" else 8
    common = [str(count), str(rounds), mode, str(args.idle_ms), str(args.delay_ms)]
    server = subprocess.Popen([args.binary, "server", *common],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    client = None
    samples = {"idle": [], "active": []}
    phase = "starting"
    stopped = threading.Event()
    lines = []
    timestamps = {}
    def read_server():
        nonlocal phase
        for line in server.stdout:
            line = line.strip()
            lines.append(line)
            if line == "connected":
                phase = "idle"; timestamps["idle"] = time.monotonic()
            if line == "active":
                phase = "active"; timestamps["active"] = time.monotonic()
    def sample():
        while not stopped.is_set():
            row = snapshot(server.pid)
            if row is not None and phase in samples:
                samples[phase].append((time.monotonic(), row))
            stopped.wait(0.005)
    reader = threading.Thread(target=read_server, daemon=True); reader.start()
    monitor = threading.Thread(target=sample, daemon=True); monitor.start()
    start = time.monotonic()
    try:
        end = start + 5
        while "ready" not in lines and time.monotonic() < end:
            time.sleep(0.005)
        if "ready" not in lines:
            raise RuntimeError(("listen failed", lines))
        client = subprocess.Popen([args.binary, "client", *common],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        out, err = client.communicate(timeout=90)
        reader.join(timeout=10)
        if reader.is_alive():
            raise RuntimeError(("server stdout not closed", lines))
        pid, status, usage = os.wait4(server.pid, 0)
        server.returncode = os.waitstatus_to_exitcode(status)
        if server.returncode != 0 or client.returncode != 0:
            return {"mode": mode, "connections": count, "error": True, "server_exit": server.returncode,
                    "client_exit": client.returncode, "server_lines": lines, "client_stdout": out,
                    "client_error": err, "server_error": server.stderr.read()}
        c = json.loads(out)
        s = json.loads(lines[-1])
        assert c["frames"] == s["frames"] == count*rounds and s["accepted"] == count
        def phase_metrics(name):
            vals = samples[name]
            if not vals:
                return {"samples": 0}
            ticks = vals[-1][1]["cpu_ticks"] - vals[0][1]["cpu_ticks"]
            wall = vals[-1][0] - vals[0][0]
            return {"samples": len(vals), "max_rss_kb": max(x[1]["rss_kb"] for x in vals),
                    "max_fds": max(x[1]["fd_count"] for x in vals),
                    "sample_cpu_s": ticks/hz, "sample_wall_s": wall,
                    "cpu_percent": (ticks/hz/wall*100 if wall else None)}
        return {"mode": mode, "connections": count, "rounds": rounds,
                "client": c, "server": s, "wall_s": time.monotonic()-start,
                "frames_per_second": c["frames"]/(c["active_ns"]/1e9),
                "server_cpu_s": usage.ru_utime+usage.ru_stime, "server_peak_rss_kb": usage.ru_maxrss,
                "idle": phase_metrics("idle"), "active": phase_metrics("active"),
                "delay_ms": args.delay_ms,
                "fd_limit": resource.getrlimit(resource.RLIMIT_NOFILE),
                "scope": "native loopback, single-thread round-robin batch"}
    except Exception as exc:
        return {"mode": mode, "connections": count, "error": str(exc), "server_lines": lines}
    finally:
        stopped.set(); monitor.join(timeout=1)
        for p in [client, server]:
            if p is not None and p.returncode is None:
                p.kill(); p.wait()

for count in map(int, args.counts.split(",")):
    assert 1 <= count <= 1024
    for mode in (["raw", "signed"] if args.mode == "both" else [args.mode]):
        result = run(count, mode)
        print(json.dumps(result), flush=True)
        if result.get("error"):
            raise SystemExit(1)

#!/usr/bin/env python3
"""Loopback-only transport for the separate live native Blood reference lab."""
import subprocess
import threading
import time
import serve

class PhysicsLab(serve.NativeLab):
    def __init__(self):
        self.proc = subprocess.Popen([serve.ROOT / "build/vloodx-physics-lab"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.lock = threading.Lock()
        self.n = 0
        self.rpc("initialize", {"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"vloodx-physics-studio","version":"0.1"}})
        self.send({"jsonrpc":"2.0","method":"notifications/initialized"})

    def command(self, args):
        with self.lock:
            start = time.perf_counter_ns()
            result = self.rpc("tools/call", {"name":"vloodx_physics","arguments":args})
            if result.get("isError"):
                raise ValueError(result["content"][0]["text"])
            return {"state":result["structuredContent"],"roundtrip_ms":(time.perf_counter_ns()-start)/1e6}

if __name__ == "__main__":
    serve.STUDIO = serve.STUDIO / "physics-ports"
    serve.NativeLab = PhysicsLab
    serve.main()

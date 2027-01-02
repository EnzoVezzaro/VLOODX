"""Native separate-process loopback protocol harness; never connects to the internet."""
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

def receive_exact(sock, size):
    out = bytearray()
    while len(out) < size:
        piece = sock.recv(size - len(out))
        if not piece:
            break
        out.extend(piece)
    return bytes(out)


binary = str(Path(sys.argv[1]).resolve())
assert subprocess.check_output([binary, "test"], text=True).strip() == "protocol tests passed"
server = subprocess.Popen([binary, "server"], stdout=subprocess.PIPE, text=True)
try:
    assert server.stdout.readline().strip() == "ready"
    got = []
    for name in ("peer", "peer", "peer", "far"):
        got.append(int(subprocess.check_output([binary, name], text=True, timeout=3)))
    assert got == [0, 1, 2, 0], got
    with socket.create_connection(("127.0.0.1", 43290), timeout=2) as bad:
        nonce = receive_exact(bad, 32)
        assert len(nonce) == 32
        bad.sendall(bytes(224))
        assert bad.recv(1) == b""
    with socket.create_connection(("127.0.0.1", 43290), timeout=2) as stalled:
        assert len(receive_exact(stalled, 32)) == 32
        start = time.monotonic()
        assert stalled.recv(1) == b""
        timeout_s = time.monotonic() - start
        assert 0.3 <= timeout_s <= 1.5, timeout_s
    assert server.wait(timeout=3) == 0
    print(json.dumps({"same_region_and_far": got, "malformed_wire_rejected": True,
                      "stalled_read_closed_ms": round(timeout_s * 1000, 2),
                      "server_exit": 0, "scope": "localhost only"}))
finally:
    if server.poll() is None:
        server.kill()
        server.wait()

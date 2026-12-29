#!/usr/bin/env python3
"""Local-only transport failure/backpressure tests; no simulation logic."""
import http.server
import pathlib
import socket
import subprocess
import sys
import threading
import time

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"studio"))
import serve

# A deliberately incomplete line is not a complete native RPC response.
lab=serve.NativeLab.__new__(serve.NativeLab)
lab.n=0
lab.output=bytearray()
lab.proc=subprocess.Popen([sys.executable,"-u","-c","import sys,time;sys.stdin.readline();sys.stdout.write('{');sys.stdout.flush();time.sleep(30)"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
serve.RPC_TIMEOUT_SECONDS=0.2
t=time.monotonic()
try:
    lab.rpc("test",{})
    raise AssertionError("partial response should time out")
except RuntimeError as e:
    assert "timed out" in str(e) and time.monotonic()-t<2
finally:
    lab.proc.kill()
    lab.proc.wait(timeout=2)
    lab.proc.stdin.close()
    lab.proc.stdout.close()

# Hold exactly 16 local adapter handlers using incomplete HTTP headers.
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200);self.send_header("Content-Length","2");self.end_headers();self.wfile.write(b"ok")
    def log_message(self,*args): pass
server=serve.BoundedHTTPServer(("127.0.0.1",0),H)
thread=threading.Thread(target=server.serve_forever,daemon=True)
thread.start()
addr=server.server_address
sockets=[]
try:
    for _ in range(16):
        s=socket.create_connection(addr,timeout=2)
        s.sendall(b"GET / HTTP/1.0\r\n")
        sockets.append(s)
    deadline=time.monotonic()+2
    while server.slots._value and time.monotonic()<deadline:time.sleep(.01)
    assert server.slots._value==0
    with socket.create_connection(addr,timeout=2) as overload:
        assert b"503 Service Unavailable" in overload.recv(1024)
    for s in sockets:s.close()
    sockets=[]
    deadline=time.monotonic()+2
    while server.slots._value<16 and time.monotonic()<deadline:time.sleep(.01)
    assert server.slots._value==16
    with socket.create_connection(addr,timeout=2) as healthy:
        healthy.sendall(b"GET / HTTP/1.0\r\n\r\n")
        assert b"200 OK" in healthy.recv(1024)
finally:
    for s in sockets:s.close()
    server.shutdown();server.server_close();thread.join(timeout=2)
print("PASS loopback adapter bounded concurrency, recovers after overload, rejects incomplete native response within total deadline.")

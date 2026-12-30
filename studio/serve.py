#!/usr/bin/env python3
"""Local-only HTTP adapter to the real native Blood MCP lab process."""
from __future__ import annotations
import argparse
import http.server
import json
import os
import pathlib
import secrets
import select
import subprocess
import sys
import threading
import time
import webbrowser

ROOT = pathlib.Path(__file__).resolve().parents[1]
STUDIO = ROOT / "studio"
RPC_TIMEOUT_SECONDS = 10.0
PAGES_LAB = "https://enzovezzaro.github.io/vloodx/lab/"

def engine_version():
    """Version of the engine this adapter starts: release manifest, else source manifest."""
    manifest = ROOT / "manifest.json"
    try:
        if manifest.exists():
            return str(json.loads(manifest.read_text())["version"])
        for line in (ROOT / "package.blood").read_text().splitlines():
            if line.strip().startswith("version:"):
                return line.split('"')[1]
    except (OSError, ValueError, KeyError, IndexError):
        pass
    return "unknown"

class NativeLab:
    def __init__(self):
        self.proc = subprocess.Popen([ROOT / "build/vloodx-lab"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self.lock = threading.Lock()
        self.n = 0
        self.output = bytearray()
        self.rpc("initialize", {"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"vloodx-studio","version":"0.1"}})
        self.send({"jsonrpc":"2.0","method":"notifications/initialized"})

    def send(self, msg):
        self.proc.stdin.write(json.dumps(msg,separators=(",",":"))+"\n")
        self.proc.stdin.flush()

    def rpc(self,method,params):
        self.n += 1
        self.send({"jsonrpc":"2.0","id":self.n,"method":method,"params":params})
        deadline=time.monotonic()+RPC_TIMEOUT_SECONDS
        limit=64*1024*1024
        while True:
            end=self.output.find(b"\n")
            if end>=0:
                if end>limit:
                    self.proc.kill()
                    raise RuntimeError("Native response exceeds limit")
                line=bytes(self.output[:end])
                del self.output[:end+1]
                break
            remaining=deadline-time.monotonic()
            if remaining<=0 or not select.select([self.proc.stdout],[],[],remaining)[0]:
                self.proc.kill()
                raise RuntimeError("Native engine response timed out")
            chunk=os.read(self.proc.stdout.fileno(),65536)
            if not chunk:
                raise RuntimeError("Native engine stopped")
            self.output.extend(chunk)
            if len(self.output)>limit:
                self.proc.kill()
                raise RuntimeError("Native response exceeds limit")
        reply=json.loads(line)
        if reply.get("id")!=self.n:
            raise RuntimeError("Unexpected native protocol response")
        if "error" in reply:
            raise ValueError(reply["error"]["message"])
        return reply["result"]

    def command(self,args):
        if not self.lock.acquire(timeout=2):
            raise RuntimeError("Native engine busy; retry after the current operation")
        try:
            started=time.perf_counter_ns()
            result=self.rpc("tools/call",{"name":"vloodx_lab","arguments":args})
            elapsed=(time.perf_counter_ns()-started)/1e6
            if result.get("isError"):
                raise ValueError(result["content"][0]["text"])
            return {"state":result["structuredContent"],"roundtrip_ms":elapsed}
        finally:
            self.lock.release()

    def close(self):
        if self.proc.poll() is None:
            self.proc.stdin.close()
            try: self.proc.wait(timeout=3)
            except subprocess.TimeoutExpired: self.proc.kill();self.proc.wait()

class BoundedHTTPServer(http.server.ThreadingHTTPServer):
    # Loopback only: independent of native simulation scheduling. Limit
    # concurrent socket handlers so a slow local client cannot accumulate
    # unbounded waiting threads, memory, or native commands.
    daemon_threads=True
    request_queue_size=16
    def __init__(self,*args,**kwargs):
        self.slots=threading.BoundedSemaphore(16)
        super().__init__(*args,**kwargs)
    def get_request(self):
        sock,client=super().get_request()
        sock.settimeout(5)
        return sock,client
    def process_request(self,request,client_address):
        if not self.slots.acquire(blocking=False):
            try:
                request.sendall(b"HTTP/1.0 503 Service Unavailable\r\nConnection: close\r\nContent-Length: 0\r\n\r\n")
            except OSError:
                pass
            self.shutdown_request(request)
            return
        try:
            super().process_request(request,client_address)
        except BaseException:
            self.slots.release()
            raise
    def handle_error(self,request,client_address):
        if isinstance(sys.exc_info()[1],(BrokenPipeError,ConnectionResetError,TimeoutError)):
            return
        super().handle_error(request,client_address)
    def process_request_thread(self,request,client_address):
        try:
            super().process_request_thread(request,client_address)
        finally:
            self.slots.release()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=4193)
    parser.add_argument("--allow-pages",action="store_true",help="Opt in to paired native Matter Lab access from the official Vloodx GitHub Pages origin")
    parser.add_argument("--open",action="store_true",help="Open Matter Lab in the default browser once the engine is ready (the hosted lab with --allow-pages)")
    args=parser.parse_args()
    if not (1024<=args.port<=65535): parser.error("port must be 1024..65535")
    lab=NativeLab()
    version=engine_version()
    token=secrets.token_urlsafe(24)
    hosts={f"127.0.0.1:{args.port}",f"localhost:{args.port}"}
    origins={"http://"+h for h in hosts}
    pages_origin="https://enzovezzaro.github.io"
    if args.allow_pages: origins.add(pages_origin)

    class Handler(http.server.BaseHTTPRequestHandler):
        def reply(self,status,body,content_type):
            self.send_response(status)
            self.send_header("Content-Type",content_type)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Referrer-Policy","no-referrer")
            if args.allow_pages and self.path in ("/api/lab","/api/pair") and self.headers.get("Origin")==pages_origin:
                self.send_header("Access-Control-Allow-Origin",pages_origin)
                self.send_header("Vary","Origin")
            self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(body)
        def do_GET(self):
            if self.headers.get("Host") not in hosts:
                return self.reply(403,b"Local host only","text/plain")
            if self.path=="/api/pair":
                # Automatic pairing for the hosted lab. Browsers only let the
                # official Pages origin read this response (CORS), so other
                # sites still cannot obtain the session token.
                if not args.allow_pages or self.headers.get("Origin")!=pages_origin:
                    return self.reply(403,b"Denied","text/plain")
                body=json.dumps({"token":token,"version":version,"port":args.port},separators=(",",":")).encode()
                return self.reply(200,body,"application/json")
            if self.path=="/":
                content=(STUDIO/"index.html").read_text().replace("__SESSION_TOKEN__",token)
                return self.reply(200,content.encode(),"text/html; charset=utf-8")
            files={"/lab-labels.mjs":("lab-labels.mjs","text/javascript"),"/native-frame.mjs":("native-frame.mjs","text/javascript"),"/lab.js":("lab.js","text/javascript"),"/depth.mjs":("depth.mjs","text/javascript"),"/style.css":("style.css","text/css")}
            files.update({
                "/brand.css": ("brand.css", "text/css"),
                "/brand.svg": (ROOT / "docs/brand/vloodx.svg", "image/svg+xml"),
                "/icon.svg": (ROOT / "docs/brand/favicon.svg", "image/svg+xml"),
                "/brand-motion.mp4": (ROOT / "docs/brand/crimson-native.mp4", "video/mp4"),
            })
            for thumbnail in (STUDIO / "thumbnails").glob("[0-9][0-9].webp"):
                if thumbnail.is_file():
                    name = f"thumbnails/{thumbnail.name}"
                    files[f"/{name}"] = (name, "image/webp")
            if self.path in files:
                f,typ=files[self.path]
                return self.reply(200,(STUDIO/f).read_bytes(),typ)
            self.reply(404,b"Not found","text/plain")
        def do_OPTIONS(self):
            method={"/api/lab":"POST","/api/pair":"GET"}.get(self.path)
            if not args.allow_pages or method is None or self.headers.get("Host") not in hosts or self.headers.get("Origin")!=pages_origin or self.headers.get("Access-Control-Request-Method")!=method:
                return self.reply(403,b"Denied","text/plain")
            requested={v.strip().lower() for v in self.headers.get("Access-Control-Request-Headers","").split(",") if v.strip()}
            if not requested <= {"content-type","x-vloodx-token"}:return self.reply(403,b"Denied","text/plain")
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin",pages_origin)
            self.send_header("Access-Control-Allow-Methods",method)
            self.send_header("Access-Control-Allow-Headers","Content-Type, X-Vloodx-Token")
            self.send_header("Access-Control-Allow-Private-Network","true")
            self.send_header("Vary","Origin")
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Length","0")
            self.end_headers()
        def do_POST(self):
            if self.path!="/api/lab" or self.headers.get("Host") not in hosts or self.headers.get("Origin") not in origins or not secrets.compare_digest(self.headers.get("X-Vloodx-Token",""),token):
                return self.reply(403,b"Denied","text/plain")
            try:
                n=int(self.headers.get("Content-Length","0"))
                if n<1 or n>4096 or self.headers.get("Content-Type")!="application/json":
                    raise ValueError("Expected bounded JSON body")
                data=json.loads(self.rfile.read(n))
                if not isinstance(data,dict): raise ValueError("Expected object")
                result=lab.command(data)
                self.reply(200,json.dumps(result,separators=(",",":")).encode(),"application/json")
            except (ValueError,KeyError,TypeError,json.JSONDecodeError) as exc:
                self.reply(400,json.dumps({"error":str(exc)}).encode(),"application/json")
            except (RuntimeError,BrokenPipeError,OSError) as exc:
                self.reply(503,json.dumps({"error":str(exc)}).encode(),"application/json")
        def log_message(self,fmt,*args):
            if args and str(args[0]).startswith("POST") and len(args)>1 and str(args[1])=="200":return
            super().log_message(fmt,*args)
    try:
        with BoundedHTTPServer(("127.0.0.1",args.port),Handler) as server:
            print(f"Vloodx {version} native studio: http://127.0.0.1:{args.port}",flush=True)
            if args.allow_pages:
                print(f"Hosted Matter Lab connects automatically: {PAGES_LAB}",flush=True)
                print(f"PAIRING TOKEN (manual fallback; paste only into {PAGES_LAB}): {token}",flush=True)
            if args.open:
                target=PAGES_LAB+("" if args.port==4193 else f"?port={args.port}") if args.allow_pages else f"http://127.0.0.1:{args.port}/"
                threading.Timer(0.3,lambda:webbrowser.open(target)).start()
            server.serve_forever()
    finally: lab.close()

if __name__=="__main__": main()

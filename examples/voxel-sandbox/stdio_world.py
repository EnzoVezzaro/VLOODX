"""External client for the release's isolated Blood MCP process."""
import json
import subprocess
from select import select
from native import ROOT, SIZE


class AgentWorld:
    def __enter__(self):
        self.proc = subprocess.Popen([ROOT / "bin/vloodx-mcp"], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, bufsize=0)
        self.serial = 0
        try:
            self.rpc("initialize", protocolVersion="2025-11-25", capabilities={},
                     clientInfo={"name":"tidefall", "version":"1"})
            self.proc.stdin.write(b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
            tools = self.rpc("tools/list")["tools"]
            if not any(t["name"] == "vloodx_world" for t in tools):
                raise RuntimeError("Missing world tool")
            self.call("create", width=SIZE[0], depth=SIZE[1], height=SIZE[2])
            return self
        except BaseException:
            self.__exit__()
            raise

    def __exit__(self, *exc):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        finally:
            self.proc.stdout.close()

    def rpc(self, method, **params):
        self.serial += 1
        request = dict(jsonrpc="2.0", id=self.serial, method=method, params=params)
        self.proc.stdin.write((json.dumps(request)+"\n").encode())
        if not select([self.proc.stdout], [], [], 5)[0]:
            raise TimeoutError(method)
        reply = json.loads(self.proc.stdout.readline(1048576))
        if reply.get("id") != self.serial or "error" in reply:
            raise RuntimeError(reply)
        return reply["result"]

    def call(self, op, point=None, **args):
        if point is not None:
            args.update(zip("xyz", point))
        result = self.rpc("tools/call", name="vloodx_world", arguments=dict(op=op, **args))
        if result.get("isError"):
            raise ValueError(result["content"])
        return result["structuredContent"]

    def inspect(self, point):
        cell = self.call("inspect", point)
        return cell["material"], cell["id"]

    def put(self, point, material):
        self.call("put", point, material=material)

    def erase(self, point):
        self.call("erase", point)

    def tick(self):
        self.call("step", steps=1)

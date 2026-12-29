#!/usr/bin/env python3
"""Exercise the compiled native stdio MCP server and compare with native CLI."""
import json
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parents[1]
server = root / "build/vloodx-mcp"
cli = root / "build/vloodx"
def message(i, method, params=None):
    return {"jsonrpc": "2.0", "id": i, "method": method, "params": params or {}}
def tool(i, arguments):
    return message(i, "tools/call", {"name": "vloodx_simulate", "arguments": arguments})

args = {"width": 48, "height": 32, "steps": 120}
requests = [
    message(1, "initialize", {"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"vloodx-test","version":"1"}}),
    {"jsonrpc":"2.0","method":"notifications/initialized"},
    message(2, "tools/list"),
    tool(3, args),
    tool(4, args),
    tool(5, {**args, "steps": 0}),
    tool(6, {**args, "width": 129}),
    tool(7, {**args, "path":"/tmp/unsafe"}),
    tool(8, {"width":48,"height":32,"steps":-1}),
    message(9, "resources/list"),
    message(10,"resources/read",{"uri":"vloodx://engine/contracts"}),
    message(11,"prompts/list"),
    message(12,"prompts/get",{"name":"verify-world","arguments":{}}),
    message(13,"resources/read",{"uri":"file:///etc/passwd"}),
    message(14,"prompts/get",{"name":"not-a-prompt","arguments":{}}),
]
result = subprocess.run([server], input="\n".join(map(json.dumps,requests))+"\n",
                        capture_output=True, text=True, check=True, timeout=30)
replies = {r["id"]:r for r in map(json.loads,result.stdout.splitlines()) if "id" in r}
assert replies[1]["result"]["protocolVersion"] == "2025-11-25"
assert {"tools","resources","prompts"} <= replies[1]["result"]["capabilities"].keys()
assert [t["name"] for t in replies[2]["result"]["tools"]] == ["vloodx_simulate"]
a,b,c = [replies[i]["result"]["structuredContent"] for i in (3,4,5)]
assert a == b
assert a["pixels"] != c["pixels"]
assert all(a[k]==c[k] for k in ("stone","sand","water"))
assert sum(a["pixels"].count(i) for i in (1,2,3)) == a["stone"]+a["sand"]+a["water"]
expected=json.loads(subprocess.check_output([cli,"simulate","48","32","120"],text=True))
assert a==expected
for i in (6,7,8):
    assert replies[i]["result"]["isError"]
assert replies[9]["result"]["resources"][0]["uri"]=="vloodx://engine/contracts"
assert "Grid cells" in replies[10]["result"]["contents"][0]["text"]
assert replies[11]["result"]["prompts"][0]["name"]=="verify-world"
assert replies[12]["result"]["messages"]
assert "error" in replies[13], replies[13]
assert "error" in replies[14], replies[14]
bad = subprocess.run([cli,"simulate","1024","1024","600"],capture_output=True, text=True, timeout=10)
assert bad.returncode == 2
print("PASS: MCP handshake, tool discovery, deterministic native CLI parity, conservation, invalid inputs, resources, prompts, denied unknown resource/prompt, CLI limits.")

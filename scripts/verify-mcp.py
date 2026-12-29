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
def world(i, op, **arguments):
    return message(i, "tools/call", {"name":"vloodx_world","arguments":{"op":op,**arguments}})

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
    world(15,"create",width=8,depth=8,height=8),
    *[world(20+x*3+y,"put",x=x+2,y=y+2,z=0,material=1) for x in range(3) for y in range(3)],
    world(30,"put",x=3,y=3,z=5,material=2),
    world(31,"inspect",x=3,y=3,z=5),
    world(32,"step",steps=5),
    world(33,"inspect",x=3,y=3,z=1),
    world(34,"create",width=65,depth=8,height=8),
    world(35,"step",steps=6),
    world(36,"put",x=3,y=3,z=1,material=2),
    world(37,"snapshot",path="/tmp/forbidden"),
    world(38,"erase",x=3,y=3,z=1),
    world(39,"inspect",x=3,y=3,z=1),
    world(40,"frame",fw=320,fh=240,turn=1,detail=1),
    world(41,"frame",fw=320,fh=240,turn=1,detail=1),
    world(42,"frame",fw=321,fh=240),
    world(43,"weather_start",mode=1),
    world(44,"step",steps=5),
    world(45,"weather_stop"),
    world(46,"weather_start",mode=4),
    world(47,"create",width=8,depth=8,height=8),
    world(48,"configure_grid",edge_dmm=2500,gravity_mm=9810),
    world(49,"put",material=1,x=2,y=2,z=0),
    world(50,"configure_grid",edge_dmm=1250,gravity_mm=9810),

]
result = subprocess.run([server], input="\n".join(map(json.dumps,requests))+"\n",
                        capture_output=True, text=True, check=True, timeout=30)
replies = {r["id"]:r for r in map(json.loads,result.stdout.splitlines()) if "id" in r}
assert replies[1]["result"]["protocolVersion"] == "2025-11-25"
assert {"tools","resources","prompts"} <= replies[1]["result"]["capabilities"].keys()
assert {t["name"] for t in replies[2]["result"]["tools"]} == {"vloodx_simulate","vloodx_world"}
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
before=replies[31]["result"]["structuredContent"];land=replies[33]["result"]["structuredContent"]
assert before["id"]>0 and land["id"]==before["id"] and land["material"]==2
assert replies[32]["result"]["structuredContent"]["tick"]==5
for i in (34,35,36,37):assert replies[i]["result"]["isError"]
assert replies[39]["result"]["structuredContent"]["material"]==0
print("PASS: bounded 3D agent scratch world, editable matter, stable native ID, invalid operations rejected.")
def result(i):
    return replies[i]["result"]["structuredContent"]
a,b=result(40),result(41)
assert a["width"]==320 and a["height"]==240 and a["tick"]==5
assert a["visible_pixels"]>0 and a["pixels"]==b["pixels"]
assert replies[42]["result"]["isError"]
assert result(43)["environment"]["weather_ticks"]==600
assert result(44)["environment"]["weather_ticks"]==595
assert result(44)["environment"]["supply_nl"]>0
assert result(45)["environment"]["weather_ticks"]==0
assert replies[46]["result"]["isError"]
assert result(48)["physical"] and result(48)["cell_mm"]==250
assert result(49)["tick"]==0 and replies[50]["result"]["isError"]
print("PASS: native MCP frame parity, bounded frame and weather inputs, actual rainfall and fresh metric grid.")
bad = subprocess.run([cli,"simulate","1024","1024","600"],capture_output=True, text=True, timeout=10)
assert bad.returncode == 2
print("PASS: MCP handshake, tool discovery, deterministic native CLI parity, conservation, invalid inputs, resources, prompts, denied unknown resource/prompt, CLI limits.")

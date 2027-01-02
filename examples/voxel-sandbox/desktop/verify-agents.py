#!/usr/bin/env python3
"""Exercise the actual macOS Tidefall binary as an MCP peer, without a model or save."""
import json
import subprocess
import sys
import uuid
from pathlib import Path

exe = Path(sys.argv[1] if len(sys.argv) > 1 else "dist/Tidefall.app/Contents/MacOS/Tidefall").resolve()


def request(i, op, **extra):
    return {"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {
        "name": "tidefall", "arguments": {"op": op, **extra}}}


hello = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
    "protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "qa", "version": "1"}}}
ready = {"jsonrpc": "2.0", "method": "notifications/initialized"}
listing = {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}


def run(view, messages):
    return subprocess.run([str(exe)], env={"TIDEFALL_AGENT_VIEW": json.dumps(view)},
                          input="\n".join(map(json.dumps, messages)) + "\n", text=True,
                          capture_output=True, timeout=5, check=False)


for grant in (False, True):
    view = dict(selected="STONE", count=1, surface="SOIL", allow_place=grant,
                read_receipt=str(uuid.uuid4()), plan_receipt=str(uuid.uuid4()))
    requests = [hello, ready, listing, request(3, "inspect"), request(4, "place"),
                request(5, "place", x=100), request(6, "erase")]
    result = run(view, requests)
    assert result.returncode == 0, result.stderr
    replies = {x.get("id"): x for x in map(json.loads, result.stdout.splitlines())}
    assert replies[1]["result"]["serverInfo"]["name"] == "tidefall"
    assert [x["name"] for x in replies[2]["result"]["tools"]] == ["tidefall"]
    assert view["read_receipt"] in json.dumps(replies[3])
    assert (view["plan_receipt"] in json.dumps(replies[4])) == grant
    assert replies[5]["result"]["isError"] and replies[6]["result"]["isError"]
    assert run(view, requests + [request(7, "inspect")]).returncode == 3
    print(f"grant={grant}: init/list/inspect/place/coordinate denial/erase denial/budget PASS")
assert run({"unexpected": "field"}, [hello]).returncode == 2
print("malformed snapshot rejection PASS")

# A companion is an actor, not a raw-world editing API.
for grant in (False, True):
    v = dict(selected="STONE", count=0, surface="SOIL", allow_place=grant,
             read_receipt=str(uuid.uuid4()), plan_receipt=str(uuid.uuid4()),
             companion_receipt=str(uuid.uuid4()), companion_selected="STONE",
             companion_surface="SOIL", companion_stock=[0]*14,
             companion_view=["SOIL 16DM"]*9)
    req = [hello, ready, request(3, "companion_inspect"),
           request(4, "companion", actions=["mine", "collect"]),
           request(5, "companion", actions=["teleport"]),
           request(6, "companion", actions=["mine"]*17)]
    result = run(v, req)
    assert result.returncode == 0
    replies = {x.get("id"): x for x in map(json.loads, result.stdout.splitlines())}
    assert v["read_receipt"] in json.dumps(replies[3])
    assert (v["companion_receipt"] + "/mine/collect" in json.dumps(replies[4])) == grant
    assert replies[5]["result"]["isError"] and replies[6]["result"]["isError"]
    print(f"companion grant={grant}: visible sample / action approval / teleport denial / budget PASS")

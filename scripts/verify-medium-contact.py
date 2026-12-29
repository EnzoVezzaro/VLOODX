#!/usr/bin/env python3
"""Compare actual native C and MCP read-only medium dry contact diagnostics."""
import json, subprocess, sys
mcp, consumer = sys.argv[1:]
requests=[]
def req(method,params):
    i=len(requests)+1; requests.append(dict(jsonrpc="2.0",id=i,method=method,params=params));return i
def world(op,**p):
    return req("tools/call",dict(name="vloodx_world",arguments=dict(op=op,**p)))
req("initialize",dict(protocolVersion="2025-03-26",capabilities={},clientInfo=dict(name="medium-contact",version="1")))
tools=req("tools/list",{})
world("create",width=24,depth=24,height=12)
world("configure_grid",edge_dmm=2500,gravity_mm=9810)
rejected=world("medium_cube_contacts")
points=[]
for y in range(5):
    for x in range(5):
        for z in range(5+(x+y)%4):
            world("put",x=2+x*3,y=2+y*3,z=z,material=4 if (x+y+z)%2==0 else 1)
            points.append((z,2+y*3,2+x*3,len(points)+1))
world("resize_blocks",edge_dmm=1250)
aligned=world("medium_cube_contacts")
for i,(z,y,x,idx) in enumerate(sorted(points)):
    xx=(x+.5)*250+13+y%3*7
    yy=(y+.5)*250+17+x%3*9
    world("cube_move",index=i,id=idx,x_mm=xx,y_mm=yy,z_mm=(z+.5)*250)
for _ in range(36):world("step",steps=5,compact=True)
report=world("medium_cube_contacts")
run=subprocess.run([mcp],input="".join(json.dumps(r)+"\n" for r in requests),text=True,capture_output=True,check=True)
replies={r["id"]:r for line in run.stdout.splitlines() if (r:=json.loads(line)).get("id")}
schema=next(t["inputSchema"] for t in replies[tools]["result"]["tools"] if t["name"]=="vloodx_world")
assert "medium_cube_contacts" in schema["properties"]["op"]["enum"]
assert replies[rejected]["result"]["isError"] and replies[aligned]["result"]["isError"]
actual=replies[report]["result"]["structuredContent"]
expected=json.loads(subprocess.check_output([consumer],text=True))
assert actual==expected,(actual,expected)
print(json.dumps(actual,sort_keys=True))

#!/usr/bin/env python3
"""Exercise the same native constrained World through the C host and local MCP.
No web renderer, separate particle solver, or nondeterministic external services.
"""
import argparse
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--mcp", type=Path, default=root / "build/vloodx-mcp")
parser.add_argument("--consumer", type=Path, default=root / "build/sdk-constrained-consumer")
args = parser.parse_args()

requests = []
labels = {}
def req(label, method, params=None):
    i = len(requests) + 1
    labels[label] = i
    requests.append({"jsonrpc":"2.0", "id":i, "method":method, "params":params or {}})
def world(label, op, **params):
    req(label,"tools/call",{"name":"vloodx_world","arguments":{"op":op,**params}})

req("init", "initialize", {"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"constraint-test","version":"1"}})
req("tools", "tools/list")
req("capabilities","tools/call",{"name":"vloodx_capabilities","arguments":{}})
world("create","create",width=12,depth=12,height=20)
world("configure","configure_grid",edge_dmm=2500,gravity_mm=9810)
world("grid_report_rejected","cube_constraints")
world("base","put",x=5,y=5,z=0,material=1)
world("bob","put",x=5,y=5,z=2,material=4)
world("anchor","put",x=5,y=5,z=5,material=12)
world("resize","resize_blocks",edge_dmm=1250)
world("unpinned","cube_pin_state",id=1)
world("pin_missing","cube_pin",id=1)
world("pin_base","cube_pin",id=1,pinned=True)
world("pin_anchor","cube_pin",id=3,pinned=True)
world("unknown_pin","cube_pin_state",id=9999)
world("pin_move_rejected","cube_move",id=1,index=0,x_mm=1375,y_mm=1375,z_mm=375)
world("missing_compliance","cube_distance_add",id=200,first_id=3,second_id=2,rest_m=1.25)
world("bad_endpoint","cube_distance_add",id=200,first_id=3,second_id=99,rest_m=1.25,compliance_m_per_n=.005)
world("add","cube_distance_add",id=200,first_id=3,second_id=2,rest_m=1.25,compliance_m_per_n=.005)
world("duplicate","cube_distance_add",id=200,first_id=3,second_id=2,rest_m=1.25,compliance_m_per_n=.005)
world("start_report","cube_constraints")
world("frame_before","frame_full",fw=240,fh=160,turn=0,detail=1)
world("clock_configure","clock_configure",max_steps=8)
world("clock_advance","advance_time",elapsed_ns=50_000_000)
for i in range(35):
    world(f"step{i}","step",steps=5,compact=True)
world("step_final","step",steps=2,compact=True)
world("end_report","cube_constraints")
world("inspect","cube_distance_inspect",id=200)
world("cube","cube_inspect",index=1)
world("frame_after","frame_full",fw=240,fh=160,turn=0,detail=1)
world("end_clock","clock_inspect")
world("remove","cube_distance_remove",id=200)
world("remove_twice","cube_distance_remove",id=200)
world("unpin_base","cube_pin",id=1,pinned=False)
world("unpin_anchor","cube_pin",id=3,pinned=False)
world("none","cube_constraints")

p = subprocess.run([str(args.mcp)],input="\n".join(map(json.dumps,requests))+"\n",capture_output=True,text=True,check=True,timeout=30)
responses = {r["id"]:r for r in map(json.loads,p.stdout.splitlines()) if "id" in r}
def result(label):
    response=responses[labels[label]]
    data=response["result"]
    assert not data.get("isError",False),(label,data)
    return data.get("structuredContent",data)
def rejected(label):
    r=responses[labels[label]]
    assert r.get("error") or r.get("result",{}).get("isError"), (label,r)

ops={"cube_pin","cube_pin_state","cube_distance_add","cube_distance_remove","cube_distance_inspect","cube_constraints"}
tools=result("tools")["tools"]
schema=next(t["inputSchema"] for t in tools if t["name"]=="vloodx_world")
assert ops <= set(schema["properties"]["op"]["enum"])
caps=result("capabilities")["tools"]
assert "distance links" in next(c["limit"] for c in caps if c["tool"]=="vloodx_world")
for label in ("grid_report_rejected","pin_missing","unknown_pin","pin_move_rejected","missing_compliance","bad_endpoint","duplicate","remove_twice"):
    rejected(label)
assert not result("unpinned")["pinned"]
assert result("pin_base")["pinned"] and result("pin_anchor")["pinned"]
link=result("add")["link"]
assert link["id"]==200 and link["first_id"]==3 and link["second_id"]==2
start=result("start_report")
assert start["tick"]==0 and start["native_rate_hz"]==60 and start["substep_hz"]==120 and start["active"]
assert start["report"]["pins"]==2 and start["report"]["links"]==1
clock=result("clock_advance")
assert clock["world_tick"]==3 and clock["native_rate_hz"]==60
end=result("end_report")
r=end["report"]
assert end["tick"]==180 and end["native_rate_hz"]==60 and end["substep_hz"]==120 and r["singular"]==0
assert abs(r["max_extension_m"]-.125)<1e-6 and r["max_residual_m"]<1e-6 and r["max_pair_overlap_m"]<1e-6 and r["max_pair_closing_mps"]<1e-5
final_link=result("inspect")["link"]
assert abs(final_link["signed_force_n"]-25)<1e-5
cube=result("cube")
assert cube["id"]==2 and cube["material"]==4 and abs(cube["z_mm"]-250)<1e-5
assert result("end_clock")["world_tick"]==180
none=result("none")
assert none["tick"]==180 and not none["active"] and none["report"]["pins"]==none["report"]["links"]==0

def hash_frame(f):
    assert f["width"]==240 and f["height"]==160 and not f["delta"]
    pixels=f["pixels"]
    assert len(pixels)%9==0
    def word(i):
        return sum((ord(pixels[i+j])-48) << (6*j) for j in range(4))
    h=14695981039346656037
    count=0
    for i in range(0,len(pixels),9):
        run=ord(pixels[i])-47
        assert 1<=run<=64
        packed=(word(i+5)<<24)|word(i+1)
        for _ in range(run):
            h=((h^packed)*1099511628211) & ((1<<64)-1)
        count+=run
    assert count==240*160
    return f"{h:016x}"
before=hash_frame(result("frame_before"))
after=hash_frame(result("frame_after"))
assert before!=after
c=json.loads(subprocess.check_output([str(args.consumer)],text=True).strip().splitlines()[-1])
assert c["tick"]==end["tick"] and c["native_rate_hz"]==end["native_rate_hz"] and c["substep_hz"]==end["substep_hz"]
assert c["frame_before"]==before and c["frame_after"]==after
for name,expected in {
    "length_m":final_link["length_m"],"force_n":final_link["signed_force_n"],
    "extension_m":r["max_extension_m"],"residual_m":r["max_residual_m"],
    "overlap_m":r["max_pair_overlap_m"],"closing_mps":r["max_pair_closing_mps"],
    "energy_j":r["elastic_energy_j"],"z_mm":cube["z_mm"]
}.items():
    assert c[name]==expected,(name,c[name],expected)
print("Native authoritative dry-cube constraint C/MCP parity: 180 ticks, pin/link IDs, exact SI report and RGB-owner framebuffer hashes",before,"->",after)

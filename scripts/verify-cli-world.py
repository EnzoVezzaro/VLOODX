#!/usr/bin/env python3
"""Native headless 3D batch CLI, direct checkpoint and MCP parity, no web runtime."""
import hashlib
import json
from pathlib import Path
import subprocess

root=Path(__file__).resolve().parents[1]
cli=root/"build/vloodx"
mcp=root/"build/vloodx-mcp"

def call(request,ok=True):
    data=json.dumps(request).encode() if isinstance(request,dict) else request
    r=subprocess.run([cli,"world"],input=data,capture_output=True,timeout=120)
    if ok:
        assert r.returncode==0,(r.returncode,r.stderr)
        assert not r.stderr,r.stderr
        return json.loads(r.stdout)
    assert r.returncode==2 and not r.stdout,(r.returncode,r.stdout[:100],r.stderr[:100])
    return json.loads(r.stderr)

def native_mcp(commands):
    req=[{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"headless-cli-parity","version":"1"}}},
         {"jsonrpc":"2.0","method":"notifications/initialized"}]
    for i,c in enumerate(commands,2):
        req.append({"jsonrpc":"2.0","id":i,"method":"tools/call","params":{"name":"vloodx_world","arguments":c}})
    p=subprocess.run([mcp],input="\n".join(map(json.dumps,req))+"\n",text=True,capture_output=True,check=True,timeout=120)
    replies={r["id"]:r["result"] for r in map(json.loads,p.stdout.splitlines()) if "id" in r}
    assert all(not replies[i].get("isError") for i in range(2,2+len(commands))),replies
    return [replies[i]["structuredContent"] for i in range(2,2+len(commands))]

def make_grid(commands,w=8,d=8,h=8):
    grid={"width":w,"depth":d,"height":h,"edge_dmm":2000,"gravity_mm":9810}
    result=call({"new_world":grid,"commands":commands,"save_checkpoint":True})
    prefix=[{"op":"create","width":w,"depth":d,"height":h},{"op":"configure_grid","edge_dmm":2000,"gravity_mm":9810}]
    return result,prefix

# Exact dense state parity, actual water/sand/stone and independent native
# checkpoint continuation in a fresh CLI process and product MCP process.
cmd=[{"op":"put","x":2,"y":2,"z":0,"material":1},
     {"op":"put","x":2,"y":2,"z":4,"material":2},
     {"op":"put","x":5,"y":5,"z":1,"material":3},
     {"op":"inspect","x":2,"y":2,"z":4},
     {"op":"step","steps":5},{"op":"inspect","x":2,"y":2,"z":1}]
grid,prefix=make_grid(cmd)
native=native_mcp(prefix+cmd+[{"op":"snapshot"},{"op":"world_contract"},{"op":"checkpoint"}])
assert grid["checkpoint"]==native[-1]["text"]
assert grid["contract"]==native[-2]
assert grid["grid_runs"]==native[-3]["runs"]
assert grid["observations"][0]["cell"]==native[len(prefix)+3]
assert grid["observations"][1]["cell"]==native[len(prefix)+5]
assert grid["ticks_committed"]==5
more=call({"checkpoint":grid["checkpoint"],"commands":[{"op":"step","steps":5}],"save_checkpoint":True})
continued=native_mcp([{"op":"restore_checkpoint","text":grid["checkpoint"]},{"op":"step","steps":5},{"op":"checkpoint"}])[-1]
assert more["checkpoint"]==continued["text"] and more["contract"]["tick"]==10
print("PASS native CLI dense grid + real water/sand, exact direct checkpoint and continuation parity with independent MCP.")

# Physical dry bodies (not a display zoom): actual native motion and
# renderer-independent inspected cube center/size/material.
dry_cmd=[{"op":"put","x":3,"y":3,"z":2,"material":4},{"op":"resize_blocks","edge_dmm":1000},
         {"op":"cube_inspect","index":0},{"op":"step","steps":3},{"op":"cube_inspect","index":0}]
dry,prefix=make_grid(dry_cmd)
native=native_mcp(prefix+dry_cmd+[{"op":"world_contract"},{"op":"checkpoint"}])
assert dry["checkpoint"]==native[-1]["text"] and dry["contract"]==native[-2]
assert dry["grid_runs"] is None and dry["contract"]["kind"]==2
assert dry["observations"][0]["cube"]==native[len(prefix)+2]
assert dry["observations"][1]["cube"]==native[len(prefix)+4]
assert dry["observations"][0]["cube"]["id"]==dry["observations"][1]["cube"]["id"]
assert dry["observations"][1]["cube"]["edge_mm"]==100
print("PASS native CLI independent dry physical body resize, stable ID and real position parity.")

# Same native mixed authority, ordinary soil and water, thermodynamic phase
# transition and matching persisted exact state from independent processes.
mixed_cmd=[{"op":"put","x":2,"y":2,"z":1,"material":8},{"op":"put","x":6,"y":6,"z":3,"material":3},
           {"op":"migrate_mixed","edge_dmm":1000}]
mixed,prefix=make_grid(mixed_cmd)
assert mixed["contract"]["kind"]==3 and mixed["mixed"]["physics_hz"]==120
water=mixed["mixed"]["water"][0]
heat={"op":"mixed_heat","id":water["id"],"delta_j":-water["enthalpy_j"]}
freeze=[heat,{"op":"step","steps":1}]
frozen=call({"checkpoint":mixed["checkpoint"],"commands":freeze+[{"op":"material","material":8}],"save_checkpoint":True})
native=native_mcp(prefix+mixed_cmd+freeze+[{"op":"mixed_snapshot"},{"op":"checkpoint"}])
assert frozen["checkpoint"]==native[-1]["text"] and frozen["mixed"]==native[-2]
assert any(s["id"]==water["id"] for s in frozen["mixed"]["solids"]) and frozen["mixed"]["freeze_count"]==1
assert frozen["observations"][0]["material"]["id"]==8
assert frozen["contract"]["native_hz"]==120 and frozen["ticks_committed"]==1
print("PASS native CLI owning mixed soil/water, real stable-ID phase transition and exact native MCP material/state parity.")

# Fail closed: no partial stdout, no path access or arbitrary command, no
# oversize budget, no incompatible native edit, no corrupted restore.
base={"new_world":{"width":8,"depth":8,"height":8}}
bad=[({}, "invalid_initial_world"),
     ({"new_world":{"width":65,"depth":1,"height":1}},"invalid_initial_world"),
     ({"new_world":{"width":64,"depth":64,"height":64}},"invalid_initial_world"),
     ({**base,"schema_version":2},"request_limit_or_schema"),
     ({**base,"path":"/tmp/anything"},"invalid_request"),
     ({**base,"commands":[{"op":"shell"}]},"native_edit_or_query_rejected"),
     ({**base,"commands":[{"op":"put","x":2,"y":2,"z":2,"material":1},{"op":"put","x":2,"y":2,"z":2,"material":2}]},"native_edit_or_query_rejected"),
     ({**base,"commands":[{"op":"step","steps":241}]},"tick_or_work_limit"),
     ({"new_world":{"width":64,"depth":32,"height":32},"commands":[{"op":"step","steps":129}]},"tick_or_work_limit"),
     ({**base,"commands":[{"op":"step","steps":1}]*513},"request_limit_or_schema"),
     ({"checkpoint":grid["checkpoint"]+"x"},"invalid_initial_world"),
     ({"checkpoint":grid["checkpoint"],"new_world":base["new_world"]},"invalid_initial_world"),
     ({"checkpoint":dry["checkpoint"],"commands":[{"op":"put","x":0,"y":0,"z":0,"material":1}]},"native_edit_or_query_rejected"),
     (b"\xff","invalid_utf8"),
     (b" "*(33554432+1),"input_limit")]
for request,error in bad:
    result=call(request,ok=False)
    assert result["error"]==error,(result,error)
print("PASS bounded input/commands/tick-work budget, strict schema, incompatible/unknown edits and corrupted restore rejected without partial stdout.")

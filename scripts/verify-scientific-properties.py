#!/usr/bin/env python3
"""Seeded headless native product-MCP conformance for ordinary physics.

Numerical tolerances target the documented bounded models, not general
continuum fidelity. No presentation code, alternate solver, or network service.
"""
import argparse
import hashlib
import json
import math
import random
import select
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Native:
    def __init__(self, binary):
        self.p = subprocess.Popen([binary], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  text=True, bufsize=1)
        self.i = 0
        self.rpc("initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                                "clientInfo": {"name": "scientific-properties", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def __enter__(self):
        return self

    def __exit__(self, *_):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=3)
        except (OSError, subprocess.TimeoutExpired):
            self.p.kill()
            self.p.wait()

    def send(self, message):
        self.p.stdin.write(json.dumps(message, separators=(",", ":"), allow_nan=False) + "\n")
        self.p.stdin.flush()

    def rpc(self, method, params):
        self.i += 1
        self.send({"jsonrpc": "2.0", "id": self.i, "method": method, "params": params})
        if not select.select([self.p.stdout], [], [], 30)[0]:
            raise TimeoutError(method)
        line = self.p.stdout.readline()
        if not line:
            raise RuntimeError("Native product MCP closed unexpectedly")
        response = json.loads(line)
        assert response["id"] == self.i, response
        if "error" in response:
            raise ValueError(response["error"])
        return response["result"]

    def cmd(self, tool, op, **args):
        result = self.rpc("tools/call", {"name": "vloodx_" + tool,
                                        "arguments": {"op": op, **args}})
        if result.get("isError"):
            raise ValueError((tool, op, result["content"]))
        return result["structuredContent"]

    def reject(self, tool, op, **args):
        try:
            self.cmd(tool, op, **args)
        except ValueError:
            return
        raise AssertionError(("invalid operation accepted", tool, op, args))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def finite(value):
    if isinstance(value, float):
        assert math.isfinite(value), value
    elif isinstance(value, dict):
        for x in value.values():
            finite(x)
    elif isinstance(value, list):
        for x in value:
            finite(x)


def elapsed_parts(rng, total=1_000_000_000):
    cuts = sorted({0, total, *[rng.randrange(1, total) for _ in range(7)]})
    return [b-a for a, b in zip(cuts, cuts[1:])]


def advance_clock(n, tool, parts, limit):
    n.cmd(tool, "clock_configure", max_steps=limit)
    for part in parts:
        status = n.cmd(tool, "advance_time", elapsed_ns=part)
        assert status["plan"]["steps"] <= limit
    while status["plan"]["backlog_ticks"]:
        status = n.cmd(tool, "advance_time", elapsed_ns=0)
        assert 0 < status["plan"]["steps"] <= limit
    return status


def explicit_steps(n, tool, total, limit, rng):
    while total:
        step = min(total, rng.randint(1, limit))
        n.cmd(tool, "step", steps=step)
        total -= step


def checkpoint(n, tool):
    return n.cmd(tool, "checkpoint")["text"]


def dense(seed, binary):
    rng = random.Random(seed ^ 0xD3A5E)
    cols = rng.sample([(x, y) for x in range(1, 7) for y in range(1, 7)], 6)
    # Metric pitch intentionally varies; output/display dimension is irrelevant.
    edge = rng.choice([250, 500, 1250, 2500, 5000])
    floors = [(x, y, 0, 1) for x, y in cols]
    grains = [(x, y, rng.randrange(2, 7), 2) for x, y in cols]
    cells = floors + grains
    rng.shuffle(cells)
    parts = elapsed_parts(rng)
    with Native(binary) as a, Native(binary) as b:
        for n in (a, b):
            n.cmd("world", "create", width=8, depth=8, height=8)
            n.cmd("world", "configure_grid", edge_dmm=edge, gravity_mm=9810)
            for x, y, z, m in cells:
                n.cmd("world", "put", x=x, y=y, z=z, material=m)
        start = checkpoint(a, "world")
        assert start == checkpoint(b, "world")
        a.reject("world", "configure_grid", edge_dmm=edge+1, gravity_mm=9810)
        a.reject("world", "put", x=8, y=1, z=1, material=2)
        assert checkpoint(a, "world") == start
        rate = a.cmd("world", "clock_inspect")["native_rate_hz"]
        assert 1 <= rate <= 1000
        status = advance_clock(a, "world", parts, rng.randint(1, 8))
        assert status["world_tick"] == status["plan"]["committed_ticks"] == rate
        assert status["plan"]["backlog_ticks"] == status["plan"]["interpolation_permille"] == 0
        explicit_steps(b, "world", rate, 5, rng)
        final = checkpoint(a, "world")
        assert final == checkpoint(b, "world"), (seed, edge, rate)
        old = json.loads(json.loads(start)["payload"])
        new = json.loads(json.loads(final)["payload"])
        # Inspect full authoritative payload, not only selected display pixels.
        prev = {c["id"]: c["material"] for c in old["cells"] if c["id"]}
        after = {c["id"]: c["material"] for c in new["cells"] if c["id"]}
        assert prev == after and len(after) == len(cells)
        assert new["tick"] == rate and new["edge_dmm"] == edge
        assert new["gravity_mm"] == 9810
        return {"ids": len(after), "edge_dmm": edge, "native_hz": rate,
                "clock_partition_count": len(parts), "checkpoint": digest(new)}


def assert_mixed(s, expected, *, require_contact=False):
    finite(s)
    solids, water = s["solids"], s["water"]
    all_bodies = solids + water
    assert len(all_bodies) == len(expected)
    assert len({b["id"] for b in all_bodies}) == len(expected)
    assert {b["id"] for b in all_bodies} == expected
    mass_limit = max(1e-8, abs(s["placed_mass_kg"])*1e-10)
    energy_limit = max(1e-5, abs(s["stored_energy_j"])*1e-10)
    assert abs(s["mass_residual_kg"]) <= mass_limit, s["mass_residual_kg"]
    assert abs(s["energy_residual_j"]) <= energy_limit, s["energy_residual_j"]
    assert abs(sum(b["mass_kg"] for b in all_bodies)
               - s["solid_mass_kg"] - s["water_mass_kg"]) <= mass_limit
    assert abs(sum(b["enthalpy_j"] for b in all_bodies) - s["stored_energy_j"]) <= energy_limit
    for body in all_bodies:
        assert body["mass_kg"] > 0 and 0 <= body["ice_fraction"] <= 1
        r = body["edge_m"]/2 if "edge_m" in body else body["nominal_edge_m"]*0.35
        assert r > 0
        for axis in "xyz":
            assert r-1e-7 <= body["position"][axis] <= s["bounds"][axis]-r+1e-7, (body, axis)
    if require_contact:
        assert s["solid_contacts"] + s["fluid_contacts"] > 0
    return abs(s["mass_residual_kg"]), abs(s["energy_residual_j"])


def mixed(seed, binary):
    rng = random.Random(seed ^ 0x51A9)
    edge = rng.choice([0.14, 0.16, 0.18, 0.2])
    # Small aligned two-cube stack with ordinary density contrast and
    # an independent water parcel above it. Zero initialization velocity.
    coords = [0.65 + rng.uniform(-0.025, 0.025) for _ in range(2)]
    bodies = [
        ("add_solid", dict(id=101, material=4, x=coords[0], y=coords[1], z=0.13,
                           edge=edge, density=rng.randrange(900, 1801))),
        ("add_solid", dict(id=102, material=4, x=coords[0], y=coords[1], z=0.5+edge,
                           edge=edge, density=rng.randrange(1200, 2401))),
        ("add_water", dict(id=201, x=coords[0], y=coords[1], z=1.16)),
        # Isolated parcel for a reversible enthalpy edit before any step.
        ("add_water", dict(id=202, x=1.65, y=1.6, z=1.35+rng.uniform(-0.03,0.03))),
    ]
    expected = {101,102,201,202}
    parts = elapsed_parts(rng)
    peak_mass = peak_energy = 0.0
    with Native(binary) as a, Native(binary) as b:
        for n in (a, b):
            n.cmd("mixed", "create", bx=2, by=2, bz=2, spacing=0.1)
            for op,args in bodies:
                initial = n.cmd("mixed",op,**args)
            assert_mixed(initial, expected)
        assert a.cmd("mixed","snapshot") == b.cmd("mixed","snapshot")
        start = a.cmd("mixed","snapshot")
        a.reject("mixed", "add_water", id=101, x=1.5, y=1.5, z=1.5)
        a.reject("mixed", "resize_all", edge=0.41)
        assert a.cmd("mixed","snapshot") == start
        # Freeze and thaw the isolated parcel with its exact model enthalpy
        # and latent heat. Verify ID/count and mass across each transition.
        parcel = next(w for w in start["water"] if w["id"] == 202)
        cool = -parcel["enthalpy_j"]
        warm = 334000.0001 * parcel["mass_kg"]
        for n in (a,b):
            n.cmd("mixed","heat",id=202,delta_j=cool)
            frozen = n.cmd("mixed","step",steps=1)
            assert any(s["id"]==202 and s["phase"]=="ice" for s in frozen["solids"]), frozen
            assert_mixed(frozen,expected)
            n.cmd("mixed","heat",id=202,delta_j=warm)
            thawed = n.cmd("mixed","step",steps=1)
            assert any(p["id"]==202 for p in thawed["water"]), thawed
            assert_mixed(thawed,expected)
        assert a.cmd("mixed","snapshot") == b.cmd("mixed","snapshot")
        status = advance_clock(a,"mixed",parts,rng.randint(2,16))
        assert status["world_tick"] == 122 and status["plan"]["committed_ticks"] == 120
        assert status["plan"]["backlog_ticks"] == status["plan"]["interpolation_permille"] == 0
        explicit_steps(b,"mixed",120,16,rng)
        sa, sb = a.cmd("mixed","snapshot"), b.cmd("mixed","snapshot")
        assert sa == sb
        peak_mass, peak_energy = assert_mixed(sa,expected,require_contact=True)
        # Continued settling, observe finite state and conservation at each
        # bounded batch; the exact numerical trajectory must replay.
        for _ in range(4):
            sa, sb = (n.cmd("mixed","step",steps=30) for n in (a,b))
            assert sa == sb
            mr,er = assert_mixed(sa,expected,require_contact=True)
            peak_mass=max(peak_mass,mr); peak_energy=max(peak_energy,er)
        # Two aligned solids may move under ordinary fluid contact; the
        # declared test here is a bounded overlap check at the settled end.
        s0,s1 = sorted(sa["solids"],key=lambda s:s["id"])
        reach=(s0["edge_m"]+s1["edge_m"])/2
        overlap=max(0,min(reach-abs(s0["position"][axis]-s1["position"][axis]) for axis in "xyz"))
        assert overlap <= 0.002, (seed, overlap)
        return {"ids": len(expected), "ticks": sa["ticks"], "solid_contacts": sa["solid_contacts"],
                "fluid_contacts": sa["fluid_contacts"], "peak_mass_residual_kg": peak_mass,
                "peak_energy_residual_j": peak_energy, "settled_overlap_m": overlap,
                "freeze_count": sa["freeze_count"], "thaw_count": sa["thaw_count"],
                "state": digest(sa)}


def sparse(seed,binary):
    rng=random.Random(seed ^ 0x5A2E)
    y,z=rng.randint(3,12),rng.randint(3,12)
    warm=dict(x=15,y=y,z=z)
    cold=dict(x=16,y=y,z=z)
    heat=rng.randint(20000,40000)
    moisture=rng.randint(1,100)
    with Native(binary) as a, Native(binary) as b:
        a.cmd("chunks","create",width=32,depth=16,height=16,max_chunks=4)
        a.cmd("chunks","put",material=8,**warm)
        a.cmd("chunks","put",material=4,**cold)
        a.cmd("chunks","heat",delta_mj=heat,**warm)
        a.cmd("chunks","moisture",amount_mg=moisture,**warm)
        wi,ci=(a.cmd("chunks","temperature",**p) for p in (warm,cold))
        ids=(wi["cell"]["id"],ci["cell"]["id"])
        assert ids[0] != ids[1] and min(ids)>0
        baseline=a.cmd("chunks","thermal_stats")
        assert baseline["total_heat_mj"]==heat and baseline["total_moisture_mg"]==moisture
        packet=a.cmd("chunks","evict_chunk",cx=0,cy=0,cz=0)["text"]
        assert a.cmd("chunks","is_paged",**warm)["paged"]
        a.reject("chunks","inspect",**warm)
        a.reject("chunks","put",material=4,**warm)
        a.cmd("chunks","thermal_step",steps=3,dt_ms=1000)
        assert a.cmd("chunks","temperature",**cold)["temperature_mc"]==ci["temperature_mc"]
        paged=a.cmd("chunks","thermal_stats")
        assert paged["paged_heat_mj"]==heat and paged["paged_moisture_mg"]==moisture
        assert paged["residual_heat_mj"]==paged["residual_moisture_mg"]==0
        manifest=checkpoint(a,"chunks")
        b.cmd("chunks","restore_checkpoint",text=manifest)
        assert checkpoint(b,"chunks")==manifest
        for n in (a,b):
            n.reject("chunks","restore_chunk",text="invalid page")
            assert checkpoint(n,"chunks")==manifest
            n.cmd("chunks","restore_chunk",text=packet)
            n.reject("chunks","restore_chunk",text=packet)
            assert (n.cmd("chunks","inspect",**warm)["id"], n.cmd("chunks","inspect",**cold)["id"])==ids
        assert checkpoint(a,"chunks")==checkpoint(b,"chunks")
        for n in (a,b):
            n.cmd("chunks","thermal_step",steps=5,dt_ms=1000)
            state=n.cmd("chunks","thermal_stats")
            assert state["total_heat_mj"]==heat and state["total_moisture_mg"]==moisture
            assert state["residual_heat_mj"]==state["residual_moisture_mg"]==0
            assert n.cmd("chunks","temperature",**cold)["temperature_mc"]>ci["temperature_mc"]
            assert n.cmd("chunks","temperature",**warm)["temperature_mc"]<wi["temperature_mc"]
        final=checkpoint(a,"chunks")
        assert final==checkpoint(b,"chunks")
        return {"ids": ids, "heat_mj":heat,"moisture_mg":moisture,
                "paged_and_restored":True,"exact_heat_and_moisture":True,
                "checkpoint":digest(json.loads(final))}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",type=Path,default=ROOT/"build"/"vloodx-mcp")
    p.add_argument("--seeds",type=int,default=6)
    args=p.parse_args()
    assert 1<=args.seeds<=64
    binary=args.binary.resolve()
    start=time.monotonic()
    for seed in range(args.seeds):
        r={"seed":seed,"dense":dense(seed,binary),"mixed":mixed(seed,binary),"sparse":sparse(seed,binary)}
        print(json.dumps(r,sort_keys=True),flush=True)
    print(json.dumps({"pass":True,"seeds":args.seeds,"checks":3*args.seeds,
                      "binary_sha256":hashlib.sha256(binary.read_bytes()).hexdigest(),
                      "elapsed_s":round(time.monotonic()-start,3)}),flush=True)


if __name__=="__main__":
    main()

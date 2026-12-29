#!/usr/bin/env python3
"""Compute the current release blockers from checked-in benchmark evidence.

This is a fail-closed evidence report, not a certification or a replacement
for independent tests. Historical summaries cannot authorize a new release.
"""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
import statistics
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--json", action="store_true", help="emit a machine-readable report")
p.add_argument("--require-ready", action="store_true", help="exit nonzero unless every production gate is qualified")
args = p.parse_args()
BUDGET_60 = 1000 / 60
BUDGET_120 = 1000 / 120

def git(*a):
    return subprocess.check_output(["git", "-C", str(root), *a], text=True).strip()

head = git("rev-parse", "HEAD")
gates = []

def record(name, status, requirement, **evidence):
    gates.append(dict(name=name, status=status, requirement=requirement, evidence=evidence))

def artifact(name):
    path = root / "benchmarks/results" / name
    b = path.read_bytes()
    return json.loads(b), dict(path=str(path.relative_to(root)), sha256=hashlib.sha256(b).hexdigest())

def same_source(revision):
    try:
        return git("rev-parse", f"{revision}^{{commit}}") == head
    except subprocess.CalledProcessError:
        return False

def finite_nonnegative(value):
    return isinstance(value, (int, float)) and math.isfinite(value) and value >= 0

# Actual recorded native benchmark rows, not a screenshot or FPS label.
try:
    data, ev = artifact("m2-native-integrated-0086d8e-2026-12-29.json")
    rows = data["landscape_rows"]
    assert set(row["scene"] for row in rows) == {8, 12, 13, 15, 17, 18} and len(rows) == 6
    assert all(row["bodies"] > 0 and row["min_visible"] > 0 and
               finite_nonnegative(row["combined_p95_ms"]) and 0 <= row["under_60"] <= 60 for row in rows)
    failures_60 = [row["scene"] for row in rows if row["combined_p95_ms"] > BUDGET_60 or row["under_60"] != 60]
    failures_120 = [row["scene"] for row in rows if row["combined_p95_ms"] > BUDGET_120]
    record("native_full_hd_landscape_60", "failed" if failures_60 else "partial",
           "All six fixed-quality scenes on exact candidate; repeated sustained traces, frame p95 <=16.667ms, disclose p99/max and deadline misses.",
           **ev, source=data["source_commit"], exact_head=same_source(data["source_commit"]),
           historical_missed_scenes=failures_60, maximum_sampled_p95_ms=max(row["combined_p95_ms"] for row in rows),
           note="60 short samples per scene; a native step+raster transaction is not actual display delivery.")
    record("native_matched_landscape_120", "failed" if failures_120 else "partial",
           "Repeated sustained combined traces at fixed visual/physical workload; p95 <=8.333ms and actual unique native render production >=120/s.",
           **ev, source=data["source_commit"], historical_missed_scenes=failures_120)
    resize = data["physical_resize_rows"]
    assert {row["edge_mm"] for row in resize} == {250, 125, 50, 2.5, 1}
    assert all(row["bodies"] == 215448 and row["min_visible"] > 0 and
               finite_nonnegative(row["combined_p95_ms"]) and 0 <= row["under_120"] <= 60 for row in resize)
    failures = [row["edge_mm"] for row in resize if row["combined_p95_ms"] > BUDGET_120 or row["under_120"] != 60]
    record("fixed_camera_resize_120", "failed" if failures else "partial",
           "Physical resizing does not change camera or lower quality; record constant IDs, actual coverage and fixed-scale matched performance.",
           **ev, historical_missed_edges_mm=failures,
           min_visible_by_edge={str(row["edge_mm"]):row["min_visible"] for row in resize},
           note="Shrunk geometry reduces real visible load; tiny-cube results cannot establish a matched dense-world speedup.")
except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
    record("native_landscape_resize_evidence", "unverified", "Complete valid raw target-hardware artifact.", error=str(exc))

# Repeated wet-strip native candidate; raw fixed-quality step+raster timings.
try:
    path=root/"benchmarks/results/m2-native-wet-strips-2026-12-29.log"
    raw=path.read_bytes()
    rows=[dict(re.findall(r"(\w+)=([^ ]+)",line)) for line in raw.decode().splitlines()]
    assert len(rows)==24
    runs=[rows[i:i+6] for i in range(0,24,6)]
    scenes={8,12,13,15,17,18}
    assert all({int(r["scene"]) for r in run}==scenes for run in runs)
    assert all(r["actual_LOD"]=="8" and int(r["tick"])==61 and int(r["min_visible"])>0 and "1920x1080" in line for r,line in zip(rows,raw.decode().splitlines()))
    for scene in scenes:
        matched=[r for r in rows if int(r["scene"])==scene]
        assert len({(r["occupied_rgb_sum"],r["count"],r["min_visible"]) for r in matched})==1
    candidate=runs[1]+runs[2]
    assert all(finite_nonnegative(float(r["p95_ms"])) for r in candidate)
    record("native_wet_landscape_matched_repeats","failed" if any(float(r["p95_ms"])>BUDGET_60 for r in candidate) else "partial",
           "All six native fixed-quality scenes, 60 actual measured transactions per repeat; longer traces and actual delivery still required.",
           path=str(path.relative_to(root)),sha256=hashlib.sha256(raw).hexdigest(),
           maximum_p95_ms=max(float(r["p95_ms"]) for r in candidate),
           misses_120=[int(r["scene"]) for r in candidate if float(r["p95_ms"])>BUDGET_120],
           note="Historical ABBA raw native step+raster runs, not displayed FPS.")
except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
    record("native_wet_landscape_matched_repeats","unverified","Complete matched actual raster artifact.",error=str(exc))

try:
    data, ev = artifact("m2-native-fluid-bitset-2026-12-29.json")
    candidate = [r for r in data["runs"] if r["variant"] == "candidate"]
    baseline = [r for r in data["runs"] if r["variant"] == "baseline"]
    assert len(candidate) == len(baseline) == 3
    assert all(finite_nonnegative(r["p95_ns"]) and r["thermal_contacts"] > 0 and r["fluid_contacts"] > 0 for r in candidate+baseline)
    hashes = {r["complete_checkpoint_sha256"] for r in candidate + baseline}
    assert len(hashes) == 1 and len(next(iter(hashes))) == 64
    assert all(r["mass_residual_kg"] == 0 and math.isfinite(r["energy_residual_j"]) for r in candidate+baseline)
    p95 = statistics.median(r["p95_ns"] / 1e6 for r in candidate)
    record("dense_mixed_native_physics_120", "failed" if any(r["p95_ns"]/1e6>BUDGET_120 for r in candidate) else "partial",
           "Real 5,120-element dense fixture at native 120Hz; p95 <=8.333ms without reducing matter, timestep or ledger accuracy; disclose p99, misses and every repetition.",
           **ev, source_description=data["candidate"], exact_head_unproven=True,
           median_p95_ms=p95, run_p95_ms=[r["p95_ns"]/1e6 for r in candidate],
           later_documented_m2_span_median_p95_ms=18.516, later_documented_span_scope="NATIVE-CUBE-CANDIDATE-SPANS.md; historical documentation only, no raw exact-head trace",
           model_tick_budget_ms=BUDGET_120, even_60_budget_missed=any(r["p95_ns"]/1e6>BUDGET_60 for r in candidate),
           checkpoint_identical=True, mass_residual_kg=0, energy_residual_j=max(abs(r["energy_residual_j"]) for r in candidate))
except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
    record("dense_mixed_native_physics_120", "unverified", "Valid repeat measurements and exact native state evidence.", error=str(exc))

# New exact geometry and candidate-span matched repeats, retaining each run.
try:
    data, ev = artifact("m2-native-raster-compact-2026-12-29.json")
    a = data["results"]
    for field, key, p95_key in (("world", "scene", "p95_ms"), ("resize", "edge_mm", "total_p95_ms")):
        before, after = a[field+"_before"], a[field+"_after"]
        assert len(before) == len(after) == 3
        assert all(len(r)==(6 if field=="world" else 5) for r in before+after)
        ids = {row[key] for row in before[0]}
        assert all({row[key] for row in r} == ids for r in before+after)
        misses60, misses120, medians = [], [], {}
        for k in sorted(ids):
            b = [next(row for row in run if row[key] == k) for run in before]
            c = [next(row for row in run if row[key] == k) for run in after]
            times = [float(row[p95_key]) for row in c]
            assert all(math.isfinite(x) and x >=0 for x in times)
            assert all(row["actual_LOD"] == "8" for row in b+c)
            if field=="world":
                assert len({row["occupied_rgb_sum"] for row in b+c}) == 1
                sample = "under_16_67"
            else:
                assert all(row["bodies"] == "215448" for row in b+c)
                sample = "under_60"
            if any(x>BUDGET_60 for x in times) or any(row[sample]!="60/60" for row in c): misses60.append(k)
            if any(x>BUDGET_120 for x in times): misses120.append(k)
            medians[k]=statistics.median(times)
        record("compact_"+field+"_matched_repeats", "failed" if misses60 else "partial",
               "Fixed native quality and physical workload; exact output; longer exact-head delivery trace still required.",
               **ev, historical_missed_60=misses60,historical_missed_120=misses120,
               candidate_median_p95_ms=medians, note="Three 60-tick runs per fixture; model plus native raster, not external display FPS.")
except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
    record("compact_raster_repeats", "unverified", "Valid compact native render evidence.", error=str(exc))

try:
    data, ev = artifact("m2-mixed-candidate-spans-2026-12-29.json")
    b,c = data["runs"]["before"],data["runs"]["after"]
    assert len(b)==len(c)==3 and len({r["complete_checkpoint_sha256"] for r in b+c})==1
    assert len({r["state_sha256"] for r in b+c})==1
    assert all(float(r["mass_residual_kg"])==0 and math.isfinite(float(r["energy_residual_j"])) for r in b+c)
    times=[int(r["p95_ns"])/1e6 for r in c]
    record("dense_mixed_spans_matched_repeats", "failed" if any(x>BUDGET_120 for x in times) else "partial",
           "Dense native 5,120 bodies at 120Hz fixed physical workload with identical checkpoints.",
           **ev, source=data["candidate"], exact_head=same_source(data["candidate"]),
           candidate_median_p95_ms=statistics.median(times), candidate_run_p95_ms=times,
           even_60_budget_missed=any(x>BUDGET_60 for x in times))
except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
    record("dense_mixed_spans_matched_repeats", "unverified", "Valid exact native dense repeat evidence.", error=str(exc))

try:
    data, ev = artifact("m2-mixed-live-bucket-refresh-2026-12-29.json")
    b,c = data["runs"]["before"],data["runs"]["after"]
    assert len(b)==len(c)==3 and len({r["complete_checkpoint_sha256"] for r in b+c})==1
    assert len({r["state_sha256"] for r in b+c})==1
    assert all(float(r["mass_residual_kg"])==0 and math.isfinite(float(r["energy_residual_j"])) for r in b+c)
    times=[int(r["p95_ns"])/1e6 for r in c]
    record("dense_mixed_live_bucket_matched_repeats", "failed" if any(x>BUDGET_120 for x in times) else "partial",
           "Native 120Hz 5,120-element dense physics model; no claim from visual interpolation.",
           **ev, exact_head_unproven=True, candidate_median_p95_ms=statistics.median(times),
           candidate_run_p95_ms=times, sampled_60_p95_pass=all(x<=BUDGET_60 for x in times))
except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
    record("dense_mixed_live_bucket_matched_repeats", "unverified", "Valid exact native dense repeat evidence.", error=str(exc))

try:
    data, ev = artifact("m2-native-pressure-neighbor-buffer-2026-12-29.json")
    b,c = data["runs"]["default"],data["runs"]["buffer"]
    assert len(b)==len(c)==3 and len({r["complete_checkpoint_sha256"] for r in b+c})==1
    assert len({r["state_sha256"] for r in b+c})==1
    assert all(float(r["mass_residual_kg"])==0 and math.isfinite(float(r["energy_residual_j"])) for r in b+c)
    times=[int(r["p95_ns"])/1e6 for r in c]
    record("dense_mixed_pressure_buffer_matched_repeats", "failed" if any(x>BUDGET_120 for x in times) else "partial",
           "Native 120Hz 5,120-element dense physics model, exact checkpoint/contact/conservation.",
           **ev, exact_head_unproven=True, candidate_median_p95_ms=statistics.median(times),
           candidate_run_p95_ms=times, sampled_60_p95_pass=all(x<=BUDGET_60 for x in times))
except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
    record("dense_mixed_pressure_buffer_matched_repeats", "unverified", "Valid exact dense repeat evidence.", error=str(exc))

for file in ("linux-native-resource-lifecycle-3eeeb58-2026-12-29.json","m2-native-resource-lifecycle-b132c38-2026-12-29.json"):
    try:
        data,ev=artifact(file)
        sdk,mcp=data["sdk"],data["mcp"]
        assert len(sdk["cycles"])==64 and len(mcp["cycles"])==32
        assert sdk["foreign_calls_overlapping_render"]>0 and mcp["independent_process_teardown"]
        samples={}
        for name,w in (("sdk",sdk),("mcp",mcp)):
            r=w["cycles"]
            peak=max(x["high_water"] for x in r)
            growth=statistics.median(x["after_rss"] for x in r[-4:])-statistics.median(x["after_rss"] for x in r[4:8])
            assert peak==w["peak_bytes"] and int(growth)==w["tail_growth_bytes"]
            samples[name]=dict(peak_bytes=peak,tail_growth_bytes=growth,bounded_budget=peak<=w["peak_limit_bytes"] and growth<=w["steady_growth_limit_bytes"])
        record("resource_lifecycle_"+data["machine"], "partial" if all(v["bounded_budget"] for v in samples.values()) else "failed",
               "Extended supported-host resource lifecycle; exact head and fault/memory pressure still required.",
               **ev,source=data["source_commit"],exact_head=same_source(data["source_commit"]),samples=samples,note=data["scope"])
    except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
        record("resource_lifecycle_"+file,"unverified","Valid native resource artifact.",error=str(exc))

try:
    # Most recent matched traces; still historical, never exact-head certification.
    newest = root / "benchmarks/results/m2-native-astra-jacobi-filter-600.json"
    prior = root / "benchmarks/results/m2-native-astra-liquid-final-pass-600.json"
    if newest.is_file() or prior.is_file():
        data,ev=artifact((newest if newest.is_file() else prior).name)
        matched=data["runs"] if "runs" in data else data["unprofiled"]
        rows=matched["after"]
        before=matched["before"]
        assert len(before)==3
        assert len({r["final_checkpoint_sha256"] for r in before+rows})==1
        assert len({r["final_state_sha256"] for r in before+rows})==1
    else:
        data,ev=artifact("m2-native-dense-600-tick-2026-12-29.json")
        rows=data["runs"]
    assert len(rows)==3 and len({r["final_checkpoint_sha256"] for r in rows})==1
    for r in rows:
        a=sorted(r["samples_ns"])
        assert len(a)==600 and r["physical_ticks"]==600 and r["model_hz"]==120 and r["solids"]+r["liquid"]==5120
        assert [r["p50_ns"],r["p95_ns"],r["p99_ns"],r["max_ns"]]==[a[299],a[569],a[593],a[599]]
        assert r["under_60"]==sum(x<=16666667 for x in a) and r["under_120"]==sum(x<=8333333 for x in a)
        assert r["mass_residual_kg"]==0 and math.isfinite(r["energy_residual_j"])
    times=[r["p95_ns"]/1e6 for r in rows]
    record("sustained_dense_native_physics", "failed" if any(x>BUDGET_120 for x in times) else "partial",
           "Sustained actual dense 120Hz native world, fixed state fidelity, every step retained.",
           **ev,candidate_p95_ms=times,under_60=[r["under_60"] for r in rows],under_120=[r["under_120"] for r in rows],
           note="Contact density evolves; 60-step warm transient does not represent sustained model throughput.")
except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
    record("sustained_dense_native_physics","unverified","Valid sustained actual native trace.",error=str(exc))

try:
    data, ev = artifact("m2-native-external-contract-d351-2026-12-29.json")
    cap = data["hardware_capture"]
    assert cap["input"] == [1920,1080] and cap["scaling"] is False and cap["duration_s"] > 0
    actual_fps = cap["decoded_frames"] / cap["duration_s"]
    assert math.isclose(actual_fps, cap["decoded_fps"], rel_tol=1e-8)
    assert cap["native_distinct_source_states"] + cap["held_samples"] == cap["measured_samples"]
    record("external_capture_1080p60", "failed" if actual_fps < 60 or cap["late_deadlines"] else "partial",
           "Exact-source real external full-HD output, decoded PTS/frame count, drops/held states and pacing measured independently of physics.",
           **ev, source=data["source"], exact_head=same_source(data["source"]), historical_decoded_fps=actual_fps,
           physical_model_hz=cap["native_model_hz"], distinct_source_states=cap["native_distinct_source_states"],
           held_samples=cap["held_samples"], measured_samples=cap["measured_samples"],
           note="Real historical 60Hz output; held samples are not fresh model states or fresh independent rendered frames.")
    sdk = data["sdk_render"][1]["parallel_ns"]
    assert finite_nonnegative(sdk["p95_ms"])
    record("sdk_fixed_state_pooled_readback", "partial", "Exact host ABI parity plus changing-view/state sustained trace, actual display refresh and no dropped state.",
           **ev, source=data["source"], historical_p95_ms=sdk["p95_ms"],
           note="Fixed-state readback is not combined moving-scene game throughput.")
except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
    record("external_capture_and_sdk_render", "unverified", "Complete actual native capture and SDK artifact.", error=str(exc))

# Current audited implementation boundaries. Each is intentionally open until
# the specified integrated fixture and exact-candidate artifact exist. Merely
# creating a filename or editing a boolean is not certification.
record("unified_streamed_native_authority", "open",
       "One owning streamed world with live mixed solid/liquid/thermal/retained matter across loaded/unloaded seams, correct identities, physical clocks and durable continued mixed state.",
       source_review="NATIVE-SPARSE-MIXED-BRIDGE.md and NATIVE-MIXED-COLD-LIQUID-PAGE.md: consuming stationary bridge and bounded isolated cold liquid/stone paging; no arbitrary active mixed streaming.")
record("integrated_orientation_constraints", "open",
       "Ordinary oriented contacts, support and elastic links within the same mixed streamed authority, no parallel active owner; bounded residual and checkpoint parity.",
       source_review="NATIVE-ORIENTED-ANGULAR-CONE.md: owning dry OBB angular cone and anchors tested; linked wet/mixed/streamed authority and general joints remain unqualified.")
try:
    path=root/"benchmarks/results/cloud-hydrostatic-qualification-2026-12-29.jsonl"
    raw=path.read_bytes()
    result=subprocess.run([sys.executable,str(root/"scripts/verify-hydrostatic-qualification.py"),"--report",str(path)],text=True,capture_output=True)
    assert result.returncode in (0,1) and "Hydrostatic physical qualification:" in result.stdout
    record("native_hydrostatic_float_sink","failed" if result.returncode==1 else "partial",
           "Actual native water-only fill, float and sink equilibrium across three physical spacings; validated measured pressure and momentum still required.",
           path=str(path.relative_to(root)),sha256=hashlib.sha256(raw).hexdigest(),computed_gate=result.stdout.strip().splitlines()[-1],
           note="Actual native measurement/conservation is not proof of hydrostatics; a failed qualification remains a release blocker.")
except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
    record("native_hydrostatic_float_sink","unverified","Valid actual native tank report.",error=str(exc))

record("scientific_material_validation", "open",
       "Declared operating regimes, independent analytic/convergence tests across spacing/timestep, mass/enthalpy ledgers with absolute and scale-aware relative tolerances, ordinary pressure/phase/soil exchanges.",
       source_review="NATIVE-LOCAL-VAPOR-THERMAL.md: local bounded vapor heat, not equilibrium humidity PDE or compressible gas CFD.")
record("process_resource_lifecycle", "open",
       "Measured RSS/peak scratch/frame/resident region budgets and teardown across combined worst supported workloads; runtime cancellation/backpressure and restart recovery on both platforms.",
       source_review="INTEGRATE.md: per-context reservation weights, not process RSS byte caps.")
record("end_to_end_game_runtime", "open",
       "An original playable sandbox consuming the published native SDK with actual movement, edits, input/entity/asset lifecycle, region traversal and checkpoint reload. Match hardware, workload, quality and visual distance with authorized external reference.",
       example_directory_present=(root/"examples/voxel-sandbox").is_dir(), note="Directory presence alone cannot qualify this gate.")
record("matched_high_refresh_game_benchmark", "open",
       "Uncapped changing-scene original game >120 unique produced frames/s, separately measured actual display refresh, matched Minecraft baseline on same M2 with repeated p50/p95/p99 and memory; physical timestep/active work reported separately.")
record("exact_candidate_release_artifacts", "open",
       "Exact reconciled main SHA CI and independent native macOS ARM64/Linux x64 package install/link/run/uninstall, verified checksums/provenance, actual published assets and Pages; stable API documentation and recovery path.",
       note="Repository source and historical release logs are not proof this exact candidate is distributed.")
record("exact_candidate_integrated_conformance", "open",
       "Independent exact-head native tests, SDK/MCP/CLI, seeded conformance, non-interference, checkpoint/region/API atomicity and scientific failure thresholds, both target platforms. Attach raw command log, binary hash and source hash.",
       note="This read-only reporter does not execute those tests or infer success from earlier commits.")

report = dict(schema=1, source_commit=head, historical_artifacts_only=True,
              ready=all(g["status"] == "qualified" for g in gates), gates=gates)
if args.json:
    print(json.dumps(report, indent=2, sort_keys=True))
else:
    print("Production qualification:", "READY" if report["ready"] else "BLOCKED", head)
    for g in gates:
        print(f'{g["status"].upper():10} {g["name"]}: {g["requirement"]}')
if args.require_ready and not report["ready"]:
    sys.exit(1)

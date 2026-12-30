#!/usr/bin/env python3
"""Read-only matched GPU benchmark evidence validator. Does NOT run a solver or measure a GPU."""
import argparse, collections, hashlib, json, math, pathlib, re, statistics, sys
BASE="787729ece8b82d22cd97db427cf5e318bfc821dd"
SHA=re.compile(r"^[0-9a-f]{64}$")
COMMIT=re.compile(r"^[0-9a-f]{40}$")
KINDS={"presentation","raster","compute"}
PARITY=("tick","state_sha256","rgb24_sha256","owner_sha256","depth_sha256","camera_sha256","frame_width","frame_height","actual_lod","active_matter","physical_matter","volume_ledger","committed_ticks","backlog_ticks","presented")
STAGES=("host_elapsed_ns","model_ns","native_raster_ns","raster_wall_ns","upload_ns","gpu_compute_ns","gpu_raster_ns","gpu_present_ns","readback_ns","present_wall_ns","present_interval_ns")
# Primary metric is measured wall latency, not sum of potentially overlapping spans.
METRIC={"presentation":"present_wall_ns","raster":"raster_wall_ns","compute":"model_ns"}

class GateError(ValueError):pass
def need(condition,message):
    if not condition:raise GateError(message)
def number(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) and x>=0
def integer(x):return isinstance(x,int) and not isinstance(x,bool) and x>=0
def digest(x):return isinstance(x,str) and SHA.fullmatch(x) is not None
def quantile(xs,q):
    s=sorted(xs);return s[max(0,math.ceil(q*len(s))-1)]
def stats(xs):
    return {"n":len(xs),"p50_ms":quantile(xs,.50)/1e6,"p95_ms":quantile(xs,.95)/1e6,"p99_ms":quantile(xs,.99)/1e6,"max_ms":max(xs)/1e6}
def load(path):
    p=pathlib.Path(path)
    need(p.stat().st_size<=128*1024*1024,"evidence exceeds 128 MiB")
    return json.loads(p.read_text())
def validate(doc,fixture_test=False):
    need(doc.get("schema_version")==1,"unknown schema")
    need(doc.get("baseline_commit")==BASE,"must compare exact 787729e native baseline")
    need(isinstance(doc.get("candidate_commit"),str) and COMMIT.fullmatch(doc["candidate_commit"]),"candidate source commit absent")
    need(doc.get("kind") in KINDS,"unknown candidate scope")
    need(doc.get("synthetic_fixture") is fixture_test,"synthetic fixture never qualifies hardware evidence")
    kind=doc["kind"];groups=collections.defaultdict(list)
    need(isinstance(doc.get("runs"),list) and 0<len(doc["runs"])<=2000,"invalid run list")
    hardware=None;adapter_identity=None;candidate_binary=None;baseline_binary=None
    for run in doc["runs"]:
        key=(run.get("workload"),run.get("temperature"))
        need(isinstance(key[0],str) and key[0] and key[1] in ("cold","warm"),"invalid workload/temperature")
        variant=run.get("variant");need(variant in ("A","B"),"invalid variant")
        need(integer(run.get("order")) and integer(run.get("cycle")),"invalid sequence index")
        need(digest(run.get("fixture_sha256")) and digest(run.get("initial_checkpoint_sha256")) and digest(run.get("binary_sha256")) and digest(run.get("environment_evidence_sha256")),"required evidence digests missing")
        need(run.get("source_commit")== (BASE if variant=="A" else doc["candidate_commit"]),"wrong source revision")
        need(run.get("actual_hardware") is True and run.get("emulated") is False,"emulated/unverified run")
        host=run.get("host")
        need(isinstance(host,dict) and all(host.get(k) for k in ("machine","gpu","os","power_mode","runtime","compiler","display")),"host identity/environment missing")
        if hardware is None:hardware=host
        need(host==hardware,"host/OS/power/runtime/display/compiler drift")
        binary=run["binary_sha256"]
        if variant=="A":
            if baseline_binary is None:baseline_binary=binary
            need(binary==baseline_binary,"baseline artifact changed")
        else:
            if candidate_binary is None:candidate_binary=binary
            need(binary==candidate_binary,"candidate artifact changed")
            adapter=run.get("adapter")
            need(isinstance(adapter,dict) and adapter.get("api") in ("webgpu","metal") and adapter.get("is_fallback") is False and adapter.get("hardware_corroborated") is True,"real GPU adapter proof required")
            need(all(adapter.get(k) for k in ("vendor","device","description","backend","limits","features","evidence_sha256")) and digest(adapter["evidence_sha256"]),"GPU adapter metadata/limits/features/evidence missing")
            need(not any(s in str(adapter).lower() for s in ("swiftshader","llvmpipe","software rasterizer","lavapipe","warp software")),"software GPU backend")
            if adapter_identity is None:adapter_identity=adapter
            need(adapter==adapter_identity,"candidate GPU changed")
            need(run.get("gpu_timestamp_supported") is True and run.get("gpu_timestamp_method") in ("webgpu_timestamp_query","metal_command_buffer","metal_counter_sampling"),"GPU duration requires real supported timestamp method")
        need(run.get("device_lost")==0 and run.get("validation_errors")==0 and run.get("fallback_frames")==0 and run.get("queue_drained") is True,"device loss/error/fallback or unfinished work")
        samples=run.get("samples")
        need(isinstance(samples,list) and len(samples)>0,"missing samples")
        need(len(samples)>=(1 if key[1]=="cold" else (3 if fixture_test else 240)),"insufficient warm trace or cold sample")
        if key[1]=="cold": need(run.get("fresh_process") is True and run.get("fresh_device") is True and len(samples)==1,"cold must be independent startup, not another hot frame")
        else:need(integer(run.get("warmup_count")) and run["warmup_count"] >= (1 if fixture_test else 60),"warmup insufficient")
        need(digest(run.get("final_checkpoint_sha256")) and digest(run.get("resume_checkpoint_sha256")) and run.get("resume_verified") is True,"fresh-process checkpoint continuation required")
        for i,s in enumerate(samples):
            need(s.get("index")==i and all(k in s for k in PARITY),"sample parity fields/index missing")
            need(all(digest(s[k]) for k in ("state_sha256","rgb24_sha256","owner_sha256","depth_sha256","camera_sha256")),"full state/RGB/owner/depth/camera hashes required")
            need(all(integer(s[k]) for k in ("tick","actual_lod","frame_width","frame_height","active_matter","physical_matter","committed_ticks","backlog_ticks")) and s["frame_width"]>0 and s["frame_height"]>0,"invalid sample counts")
            need(integer(s.get("upload_bytes")) and integer(s.get("readback_bytes")) and integer(s.get("peak_resident_bytes")),"I/O/memory accounting required")
            need(isinstance(s["volume_ledger"],(str,int)) and isinstance(s["presented"],bool),"ledger or presentation status missing")
            timings=s.get("times_ns")
            need(isinstance(timings,dict) and set(timings)==set(STAGES) and all(number(v) for v in timings.values()),"missing/invalid stage timing")
            need(timings["host_elapsed_ns"]>0 and timings["present_wall_ns"]>0,"nonpositive wall timing")
            need(timings["host_elapsed_ns"]>=timings["model_ns"] and timings["host_elapsed_ns"]>=timings["raster_wall_ns"] and timings["raster_wall_ns"]>=timings["native_raster_ns"],"stage exceeds complete operation wall time")
            need(timings[METRIC[kind]]>0,"primary wall metric missing")
            if variant=="B":
                target={"presentation":"gpu_present_ns","raster":"gpu_raster_ns","compute":"gpu_compute_ns"}[kind]
                need(timings[target]>0,"claimed GPU stage has no measured work")
                if kind=="presentation":
                    need(timings["gpu_compute_ns"]==0 and timings["gpu_raster_ns"]==0,"presentation-only candidate must not claim GPU compute/raster")
        groups[key].append(run)
    rows=[]
    for (workload,temperature),runs in sorted(groups.items()):
        runs.sort(key=lambda x:x["order"])
        orders=[r["order"] for r in runs];need(orders==list(range(len(runs))),"sequence not contiguous")
        need(len(runs)%4==0,"incomplete ABBA")
        cycles=collections.defaultdict(list)
        for r in runs:cycles[r["cycle"]].append(r)
        need(list(cycles)==list(range(len(cycles))),"ABBA cycle labels invalid")
        need(len(cycles)>=(1 if fixture_test or temperature=="warm" else 10),"cold p99 needs at least 20 independent samples per variant")
        canonical=runs[0];by={"A":[],"B":[]}
        for cycle,rs in cycles.items():
            need([r["variant"] for r in rs]==["A","B","B","A"],"must run ABBA without interleaving")
            for r in rs:
                need(r["fixture_sha256"]==canonical["fixture_sha256"] and r["initial_checkpoint_sha256"]==canonical["initial_checkpoint_sha256"],"fixture or starting world changed")
                need(r["final_checkpoint_sha256"]==canonical["final_checkpoint_sha256"] and r["resume_checkpoint_sha256"]==canonical["resume_checkpoint_sha256"],"checkpoint or continuation mismatch")
                need(len(r["samples"])==len(canonical["samples"]),"unequal sample count")
                for a,b in zip(canonical["samples"],r["samples"]):
                    need(all(a[k]==b[k] for k in PARITY),"same-frame physics/RGB/owner/depth/camera/presentation parity failed")
                by[r["variant"]].extend(r["samples"])
        need(all(x["presented"] for x in by["B"]),"candidate frame dropped; no equal-presented quality claim")
        metric=METRIC[kind]
        a=stats([s["times_ns"][metric] for s in by["A"]]);b=stats([s["times_ns"][metric] for s in by["B"]])
        ratio=a["p95_ms"]/b["p95_ms"]
        # Conservative threshold: tail improvement and both independent B runs
        # better than their adjacent A counterparts in every ABBA cycle.
        pairs=[]
        for rs in cycles.values():
            for aa,bb in ((rs[0],rs[1]),(rs[3],rs[2])):
                aa95=quantile([s["times_ns"][metric] for s in aa["samples"]],.95)
                bb95=quantile([s["times_ns"][metric] for s in bb["samples"]],.95)
                pairs.append(bb95<aa95)
        whole_a=stats([s["times_ns"]["host_elapsed_ns"] for s in by["A"]]);whole_b=stats([s["times_ns"]["host_elapsed_ns"] for s in by["B"]])
        improvement=ratio>=1.05 and b["p99_ms"]<=a["p99_ms"] and whole_b["p95_ms"]<=whole_a["p95_ms"] and whole_b["p99_ms"]<=whole_a["p99_ms"] and all(pairs)
        rows.append({"workload":workload,"temperature":temperature,"metric":metric,"A":a,"B":b,"p95_speedup":ratio,"improvement_gate":improvement,
          "stage_stats":{v:{k:stats([s["times_ns"][k] for s in by[v]]) for k in STAGES} for v in ("A","B")},
          "max_peak_resident_bytes":{v:max(s["peak_resident_bytes"] for s in by[v]) for v in ("A","B")},
          "sum_upload_bytes":{v:sum(s["upload_bytes"] for s in by[v]) for v in ("A","B")},
          "sum_readback_bytes":{v:sum(s["readback_bytes"] for s in by[v]) for v in ("A","B")}})
    workloads={r["workload"] for r in rows}
    need(all({r["temperature"] for r in rows if r["workload"]==w}=={"cold","warm"} for w in workloads),"each workload needs cold and warm evidence")
    return {"verdict":"SYNTHETIC_FIXTURE_ONLY" if fixture_test else "EVIDENCE_VALIDATED_NOT_AUTHENTICATED","scope":kind,"rows":rows,"all_improvement_gates_pass":all(r["improvement_gate"] for r in rows),
            "notice":"Validator checks reported raw trace structure/invariants; independently authenticate host/adapter evidence and binaries. Never a GPU measurement or engine-wide claim."}
def main():
    p=argparse.ArgumentParser();p.add_argument("evidence");p.add_argument("--fixture-test",action="store_true",help="synthetic validator self-test only; cannot qualify hardware");a=p.parse_args()
    try:print(json.dumps(validate(load(a.evidence),a.fixture_test),indent=2))
    except (GateError,KeyError,TypeError,ValueError,OverflowError) as e:print(json.dumps({"verdict":"REJECTED","reason":str(e)}),file=sys.stderr);return 2
    return 0
if __name__=="__main__":raise SystemExit(main())

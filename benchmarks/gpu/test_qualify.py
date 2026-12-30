#!/usr/bin/env python3
"""Synthetic fixtures only verify validator rejection/acceptance logic, never timings."""
import copy, hashlib, unittest
from qualify import BASE, STAGES, validate, GateError
H=lambda s:hashlib.sha256(s.encode()).hexdigest()

def fixture():
    doc={"schema_version":1,"baseline_commit":BASE,"candidate_commit":"a"*40,"kind":"presentation","synthetic_fixture":True,"runs":[]}
    host=dict(machine="SYNTHETIC_TEST",gpu="SYNTHETIC_TEST",os="test",power_mode="test",runtime="test",compiler="test",display="test")
    adapter=dict(api="webgpu",is_fallback=False,hardware_corroborated=True,vendor="test",device="test",description="test",backend="test",limits={"test":1},features=["timestamp-query"],evidence_sha256=H("none"))
    for temp in ("warm","cold"):
        for order,v in enumerate("ABBA"):
            r=dict(workload="test-workload",temperature=temp,variant=v,order=order,cycle=0,fixture_sha256=H("fixture"),initial_checkpoint_sha256=H("initial"),binary_sha256=H(v),environment_evidence_sha256=H("synthetic"),source_commit=BASE if v=="A" else doc["candidate_commit"],actual_hardware=True,emulated=False,host=host,adapter=adapter,gpu_timestamp_supported=True,gpu_timestamp_method="webgpu_timestamp_query",device_lost=0,validation_errors=0,fallback_frames=0,queue_drained=True,fresh_process=True,fresh_device=True,warmup_count=1,final_checkpoint_sha256=H("final"),resume_checkpoint_sha256=H("resume"),resume_verified=True,samples=[])
            for i in range(3 if temp=="warm" else 1):
                t={x:0 for x in STAGES};t.update(host_elapsed_ns=10000000 if v=="A" else 8000000,model_ns=2000000,native_raster_ns=2000000,raster_wall_ns=2000000,present_wall_ns=5000000 if v=="A" else 3000000,gpu_present_ns=1000000 if v=="B" else 0)
                r["samples"].append(dict(index=i,tick=i,state_sha256=H(f"s{i}"),rgb24_sha256=H(f"r{i}"),owner_sha256=H(f"o{i}"),depth_sha256=H(f"d{i}"),camera_sha256=H(f"c{i}"),frame_width=1920,frame_height=1080,actual_lod=8,active_matter=10,physical_matter=20,volume_ledger="0",committed_ticks=i,backlog_ticks=0,presented=True,upload_bytes=100,readback_bytes=100,peak_resident_bytes=1000,times_ns=t))
            doc["runs"].append(r)
    return doc

class Tests(unittest.TestCase):
    def test_positive_fixture(self):
        x=validate(fixture(),True);self.assertEqual(x["verdict"],"SYNTHETIC_FIXTURE_ONLY");self.assertTrue(x["all_improvement_gates_pass"])
    def test_no_hardware_from_fixture(self):
        with self.assertRaises(GateError):validate(fixture(),False)
    def test_owner_mismatch(self):
        x=fixture();x["runs"][1]["samples"][0]["owner_sha256"]=H("other")
        with self.assertRaises(GateError):validate(x,True)
    def test_emulation(self):
        x=fixture();x["runs"][1]["emulated"]=True
        with self.assertRaises(GateError):validate(x,True)
    def test_lost(self):
        x=fixture();x["runs"][1]["device_lost"]=1
        with self.assertRaises(GateError):validate(x,True)
    def test_allocation_is_not_compute(self):
        x=fixture();x["kind"]="compute"
        with self.assertRaises(GateError):validate(x,True)
    def test_order(self):
        x=fixture();x["runs"][1]["variant"]="A"
        with self.assertRaises(GateError):validate(x,True)
    def test_regression(self):
        x=fixture()
        for r in x["runs"]:
            if r["variant"]=="B":
                for s in r["samples"]:s["times_ns"]["host_elapsed_ns"]=12000000
        self.assertFalse(validate(x,True)["all_improvement_gates_pass"])
    def test_dropped(self):
        x=fixture();x["runs"][1]["samples"][0]["presented"]=False
        with self.assertRaises(GateError):validate(x,True)
    def test_state_or_restart(self):
        x=fixture();x["runs"][1]["resume_checkpoint_sha256"]=H("different")
        with self.assertRaises(GateError):validate(x,True)
if __name__=="__main__":unittest.main()

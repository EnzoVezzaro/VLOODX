#!/usr/bin/env python3
"""Matched local stdio MCP transport: native dry checkpoint, exact hashes and bytes."""
import argparse, hashlib, json, pathlib, queue, statistics, subprocess, threading, time

def sha(s):
    return hashlib.sha256(s.encode("ascii")).hexdigest()

class Client:
    def __init__(self,path):
        self.p=subprocess.Popen([str(path)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf-8",bufsize=1)
        self.q=queue.Queue()
        def read():
            for line in self.p.stdout:self.q.put(line)
            self.q.put(None)
        threading.Thread(target=read,daemon=True).start()
        self.i=0
        self.req("initialize",dict(protocolVersion="2025-03-26",capabilities={},clientInfo=dict(name="checkpoint-transfer-bench",version="1")))
    def req(self,method,params):
        self.i+=1
        self.p.stdin.write(json.dumps(dict(jsonrpc="2.0",id=self.i,method=method,params=params),separators=(",",":"))+"\n")
        self.p.stdin.flush()
        while True:
            line=self.q.get(timeout=90);assert line is not None
            r=json.loads(line)
            if r.get("id")==self.i:return r
    def world(self,op,fail=False,**a):
        r=self.req("tools/call",dict(name="vloodx_world",arguments=dict(op=op,**a)))
        assert bool(r.get("error") or r.get("result",{}).get("isError"))==fail,(op,str(r)[:240])
        return r.get("result",{}).get("structuredContent")
    def close(self):
        self.p.stdin.close()
        try:assert self.p.wait(timeout=10)==0
        except subprocess.TimeoutExpired:self.p.kill();self.p.wait();raise

def run(path,rounds):
    c=Client(path)
    try:
        c.world("scenario",scenario=18,compact=True)
        c.world("resize_blocks",edge_dmm=1250,compact=True)
        c.world("step",steps=3,compact=True)
        # Stable dry terrain: no timing-dependent clock advances during transfer.
        result=[]
        expected=None
        for i in range(rounds+1):
            m=c.world("checkpoint_prepare");serial=m["transfer_id"]
            t=time.perf_counter_ns()
            raw="".join(c.world("checkpoint_export_chunk",transfer_id=serial,offset=off)["text"]
                        for off in range(0,m["bytes"],m["chunk_bytes"]))
            export_ns=time.perf_counter_ns()-t
            assert len(raw)==m["bytes"] and sha(raw)==m["sha256"]
            if expected is None:expected=raw
            assert raw==expected
            c.world("checkpoint_transfer_abort",transfer_id=serial)
            u=c.world("checkpoint_import_begin",bytes=len(raw),sha256=sha(raw));sid=u["transfer_id"]
            # Invalid ASCII must fail without advancing admitted offset.
            first=raw[:u["chunk_bytes"]]
            c.world("checkpoint_import_append",fail=True,transfer_id=sid,offset=0,text="\n"+first[1:])
            c.world("checkpoint_import_append",fail=True,transfer_id=sid,offset=1,text=first)
            t=time.perf_counter_ns()
            for off in range(0,len(raw),u["chunk_bytes"]):
                part=raw[off:off+u["chunk_bytes"]]
                ack=c.world("checkpoint_import_append",transfer_id=sid,offset=off,text=part)
                assert ack["offset"]==off+len(part)
            append_ns=time.perf_counter_ns()-t
            c.world("checkpoint_import_commit",transfer_id=sid)
            if i:result.append(dict(export_ns=export_ns,append_ns=append_ns,bytes=len(raw),sha256=sha(raw)))
        return result
    finally:c.close()

def main():
    p=argparse.ArgumentParser();p.add_argument("base",type=pathlib.Path);p.add_argument("candidate",type=pathlib.Path);p.add_argument("--rounds",type=int,default=3);a=p.parse_args()
    rows=[]
    for label,path in [("base",a.base),("candidate",a.candidate),("candidate",a.candidate),("base",a.base)]:
        for row in run(path.resolve(),a.rounds):rows.append(dict(variant=label,**row)); print(json.dumps(rows[-1]),flush=True)
    assert len({(r["sha256"],r["bytes"]) for r in rows})==1
    for field in ["export_ns","append_ns"]:
        vals={k:statistics.median([r[field] for r in rows if r["variant"]==k]) for k in ["base","candidate"]}
        print(json.dumps(dict(metric=field,**vals,ratio=vals["base"]/vals["candidate"])))
if __name__=="__main__":main()

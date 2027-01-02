"""Launch a bootstrap peer and two separate native clients; no data forwarding."""
import json, os, subprocess, sys
from pathlib import Path
binary=str(Path(sys.argv[1]).resolve())
ps=[]
def start(role):
    p=subprocess.Popen([binary,role],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,"BLOOD_THREADS":"2"});ps.append(p);return p
try:
    b=start("bootstrap");assert b.stdout.readline().strip()=="ready"
    c=start("c");assert c.stdout.readline().strip()=="registered"
    a=start("a")
    bo,be=b.communicate(timeout=15);assert b.returncode==0,(bo,be,b.returncode)
    ao,ae=a.communicate(timeout=15);co,ce=c.communicate(timeout=15)
    assert a.returncode==c.returncode==0,(ao,ae,a.returncode,co,ce,c.returncode)
    rows=list(map(json.loads,[bo,ao,co]));assert rows[0]["direct_bytes"]==0 and all(r["world_data_at_bootstrap"]==0 for r in rows)
    assert all(r["direct"] and r["direct_bytes"]>0 for r in rows[1:])
    assert rows[1]["matching"]==1 and rows[2]["matching"]==0 and rows[1]["bootstrap_closed_before_direct"]
    print(json.dumps({"native_clients":rows,"bootstrap_is_peer_only":True,"scope":"three processes on loopback; no public Internet or NAT traversal"}))
finally:
    for p in ps:
        if p.poll() is None:p.kill();p.wait()

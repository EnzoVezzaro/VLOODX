"""Direct native peer ring. Harness launches processes only; no data path."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

binary = str(Path(sys.argv[1]).resolve())
counts = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "3,8,16").split(",")]
assert all(3 <= n <= 16 for n in counts)

def run(count, directory):
    clients=[]
    try:
        for i in range(count):
            clients.append(subprocess.Popen([binary,"gossip",str(i),str(count),str(directory/f"peer{i}.db")],
                                            stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,"BLOOD_THREADS":"2"}))
        receipts=[]
        for i,p in enumerate(clients):
            out,err=p.communicate(timeout=75)
            assert p.returncode==0,(i,p.returncode,out,err)
            receipts.append(json.loads(out))
        assert len({r["digest"] for r in receipts})==1
        assert len({r["chat_digest"] for r in receipts})==1
        assert len({r["total"] for r in receipts})==1
        assert all(r["actors"]==count and r["events"]==2*count and r["accepted"]==count+1 and r["held"]==count+1
                   and r["chat_lines"]==count and r["direct_links"]==2 and r["local_durable"] for r in receipts)
        disk=[(directory/f"peer{i}.db").read_bytes() for i in range(count)]
        assert all(d==disk[0] for d in disk)
        # Durable private actor identities remain distinct and never included
        # in benchmark output. Read only generated synthetic fixture files.
        identities=[(directory/f"peer{i}.db.identity").read_bytes() for i in range(count)]
        assert len(set(identities))==count and all(len(k)==64 for k in identities)
        return receipts,disk,identities
    finally:
        for p in clients:
            if p.poll() is None:
                p.kill();p.wait()

with tempfile.TemporaryDirectory() as tmp:
    for count in counts:
        directory=Path(tmp)/str(count);directory.mkdir()
        receipts,disk,identities=run(count,directory)
        result={"count":count,"native_clients":receipts,"equal_peer_dbs":True,
                "no_central_world_or_chat_server":True,"scope":"direct loopback ring synthetic square"}
        if count==3:
            restarted,disk2,identities2=run(count,directory)
            assert disk2==disk and identities2==identities
            assert all(r["digest"]==receipts[0]["digest"] for r in restarted)
            result["restart_idempotent"]=True
        print(json.dumps(result),flush=True)

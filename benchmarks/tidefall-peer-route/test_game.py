"""Actual two native Tidefall games discover one another via an unrelated peer.
The harness only starts processes, provides public fixture paths, and checks
receipts; it never relays chat, edits, poses or database bytes."""
import json, os, selectors, subprocess, sys, tempfile
from pathlib import Path
router,game,chart=map(lambda x:str(Path(x).resolve()),sys.argv[1:4])
pack=sys.argv[4]
conflict=os.environ.get("TIDEFALL_DIRECT_CONFLICT")=="1"
ps=[]
def ready(p,target):
    with selectors.DefaultSelector() as sel:
        sel.register(p.stdout,selectors.EVENT_READ)
        assert sel.select(15),f"timeout waiting for {target}"
        assert p.stdout.readline().strip()==target
try:
    with tempfile.TemporaryDirectory() as d:
        base=Path(d)
        b=subprocess.Popen([router,"bootstrap-game",pack],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,"BLOOD_THREADS":"2"});ps.append(b);ready(b,"ready")
        def client(index):
            home=base/str(index);home.mkdir()
            p=subprocess.Popen([game],cwd=home,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,"BLOOD_THREADS":"2","TIDEFALL_EARTH_GRID":chart,"TIDEFALL_DIRECT_HOME":str(home),"TIDEFALL_DIRECT_INDEX":str(index),"TIDEFALL_DIRECT_BOOTSTRAP":"1"});ps.append(p);return p
        c=client(0);ready(c,"registered")
        a=client(1)
        bo,be=b.communicate(timeout=20);ao,ae=a.communicate(timeout=40);co,ce=c.communicate(timeout=40)
        assert b.returncode==a.returncode==c.returncode==0,(b.returncode,bo,be,a.returncode,ao,ae,c.returncode,co,ce)
        br,ar,cr=map(json.loads,[bo,ao,co]);assert br["direct_bytes"]==br["world_data_at_bootstrap"]==0
        assert ar["digest"]==cr["digest"] and ar["bootstrap_closed_before_direct"]
        for r in (ar,cr):
            assert r["automatic_discovery"] and r["events"]==r["claims"]==2
            assert r["active"]==(1 if conflict else 2) and r.get("unfunded",0)==(1 if conflict else 0)
            assert r["remote_avatar_pixels"]>=20 and r["local_stock"]==r["retired"]==0
            assert r["durable"] and r["remote_durable_ack"] and r["replay_denied"] and r["restart_remote_dormant"]
        assert ar["restart_local_active"]+cr["restart_local_active"]==(1 if conflict else 2)
        for i in (0,1):
            assert (base/str(i)/"local.db").stat().st_mode&0o777==0o600
            assert (base/str(i)/"identity").stat().st_mode&0o777==0o600
        assert (base/"0/identity").read_bytes()!=(base/"1/identity").read_bytes()
        print(json.dumps({"router":br,"actual_game_clients":[ar,cr],"independent_databases":True,"same_root_conflict":conflict,"scope":"three processes on loopback, two actual Tidefall clients; no Internet/NAT claim"}))
        if len(sys.argv)>5:
            out=Path(sys.argv[5]);out.mkdir(parents=True,exist_ok=True)
            for i in (0,1): (out/f"automatic-direct-game-{i}.ppm").write_bytes((base/str(i)/f"direct-game-{i}.ppm").read_bytes())
finally:
    for p in ps:
        if p.poll() is None:p.kill();p.wait()

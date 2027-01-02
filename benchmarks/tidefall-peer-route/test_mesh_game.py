"""Actual 3-game native direct mesh bench. No data relayed by harness."""
import json, os, subprocess, sys, tempfile, time, resource, statistics
from pathlib import Path
binary,chart=map(lambda x:str(Path(x).resolve()),sys.argv[1:3]);ps=[]
try:
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);start=time.monotonic();peak=0;simultaneous=0
        for i in range(3):
            home=base/str(i);home.mkdir();p=subprocess.Popen([binary],cwd=home,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,"BLOOD_THREADS":"2","TIDEFALL_EARTH_GRID":chart,"TIDEFALL_DIRECT_HOME":str(home),"TIDEFALL_MESH_INDEX":str(i)});ps.append(p)
        while any(p.poll() is None for p in ps):
            assert time.monotonic()-start<90,"mesh deadline"
            rss=0;running=0
            for p in ps:
                if p.poll() is None:
                    running+=1
                    try:rss+=int(next(x.split()[1] for x in Path(f"/proc/{p.pid}/status").read_text().splitlines() if x.startswith("VmRSS:")))
                    except (OSError,StopIteration):pass
            peak=max(peak,rss);simultaneous=max(simultaneous,running);time.sleep(.02)
        rows=[]
        for p in ps:
            out,err=p.communicate();assert p.returncode==0,(p.returncode,out,err);rows.append(json.loads(out))
        assert len({r["digest"] for r in rows})==1 and simultaneous==3
        assert all(r["clients"]==r["members"]==r["events"]==r["claims"]==r["active"]==3 and r["contacts"]==r["chat_lines"]==r["remote_bodies"]==2 and r["local_durable"] and r["ordinary_movement"] and r["stock"]==r["expired_remote_bodies"]==0 and r["restart_local_active"]==1 for r in rows)
        assert len({(base/str(i)/"identity").read_bytes() for i in range(3)})==3
        times=sorted(t for r in rows for t in r["exchange_ns"]);usage=resource.getrusage(resource.RUSAGE_CHILDREN)
        print(json.dumps({"actual_game_clients":rows,"max_simultaneous":simultaneous,"peak_sampled_rss_kib":peak,"wall_seconds":time.monotonic()-start,"cpu_seconds":usage.ru_utime+usage.ru_stime,"exchange_p50_ns":statistics.median(times),"exchange_p95_ns":times[-1],"scope":"three native games direct triangle loopback; no public Internet"}))
        if len(sys.argv)>3:
            out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
            for i in range(3): (out/f"mesh-game-{i}.ppm").write_bytes((base/str(i)/f"mesh-game-{i}.ppm").read_bytes())
finally:
    for p in ps:
        if p.poll() is None:p.kill();p.wait()

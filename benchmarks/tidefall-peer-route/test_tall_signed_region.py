"""Two real, independent native Game processes with separate signed stores."""
import json, os, selectors, subprocess, sys, tempfile, time
from pathlib import Path

binary = Path(sys.argv[1]).resolve()
chart = Path(sys.argv[2]).resolve()
out = Path(sys.argv[3]).resolve()
out.mkdir(parents=True, exist_ok=True)
for mode in ("district", "nature"):
    dirs = [out / mode / str(i) for i in range(2)]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, TIDEFALL_EARTH_GRID=str(chart),
               TIDEFALL_TALL_OPT_IN="LOCAL_SIGNED_SLAB_ONLY", TIDEFALL_TALL_MODE=mode)
    started=time.monotonic()
    ps=[]
    try:
        a=subprocess.Popen([str(binary)], cwd=dirs[0], env=dict(env,TIDEFALL_DIRECT_INDEX="0",TIDEFALL_DIRECT_HOME=str(dirs[0])),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        ps.append(a)
        sel=selectors.DefaultSelector();sel.register(a.stdout,selectors.EVENT_READ)
        if not sel.select(timeout=60):
            raise RuntimeError("Native listener never announced readiness")
        line=a.stdout.readline().strip();sel.close()
        if not line.startswith("tall-listening "):
            raise RuntimeError(f"Listener failed: {line} exit={a.poll()} stderr={a.stderr.read() if a.poll() is not None else ''}")
        port=int(line.split()[1])
        assert 1024<=port<=65535
        b=subprocess.Popen([str(binary)],cwd=dirs[1],env=dict(env,TIDEFALL_DIRECT_INDEX="1",TIDEFALL_DIRECT_HOME=str(dirs[1]),TIDEFALL_DIRECT_PORT=str(port)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        ps.append(b)
        rs=[]
        for p in ps:
            stdout,stderr=p.communicate(timeout=180)
            if p.returncode:
                raise RuntimeError(f"{mode}: native client {p.returncode} stdout={stdout!r} stderr={stderr!r}")
            rs.append(json.loads(stdout))
        l,r=rs
        for key in ("manifest_root","digest","terrain_digest","ids","materials"):
            assert l[key]==r[key],key
        for i,row in enumerate(rs):
            assert row["height"]==512 and row["active"]==2 and row["stock"]==0
            assert row["visible_pixels"]>0 and row["dormant_pixels"]==0
            assert row["events"]==row["claims"]==2
            assert row["owner_rejoin"] and row["remote_lease_owner"] and row["checkpoint_verified"] and row["replay_denied"]
            assert (dirs[i]/"signed-local-proof.json").is_file() and (dirs[i]/"tall-visible.ppm").is_file()
        assert len(set(l["ids"]))==2
        assert (all(m in (7,9,10) for m in l["materials"]) if mode=="district" else all(m in (1,8) for m in l["materials"]))
        assert (dirs[0]/"identity").read_bytes()!=(dirs[1]/"identity").read_bytes()
        print(json.dumps(dict(mode=mode,wall_s=time.monotonic()-started,clients=rs)),flush=True)
    finally:
        for p in ps:
            if p.poll() is None:
                p.kill()
            p.wait()

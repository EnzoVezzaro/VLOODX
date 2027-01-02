"""Actual native games using the exact desktop automatic route worker.
No player connection command or peer keys configured. Loopback qualification,
not AppKit UI / real Internet proof. Worker and renderer code are native Blood.
"""
import json, os, selectors, subprocess, sys, tempfile, time
from pathlib import Path
router,game,chart=map(lambda x:str(Path(x).resolve()),sys.argv[1:4]);pack=sys.argv[4];ps=[]
try:
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);b=subprocess.Popen([router,'bootstrap-game',pack],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'BLOOD_THREADS':'2'});ps.append(b)
        with selectors.DefaultSelector() as sel:
            sel.register(b.stdout,selectors.EVENT_READ);assert sel.select(15) and b.stdout.readline().strip()=='ready'
        for slot in (0,1):
            home=base/str(slot);home.mkdir();p=subprocess.Popen([game],cwd=home,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'BLOOD_THREADS':'2','TIDEFALL_DIRECT_HOME':str(home),'TIDEFALL_EARTH_GRID':chart,'TIDEFALL_WAN_QUALIFY':'1','TIDEFALL_WAN_BOOTSTRAP':'127.0.0.1:39231','TIDEFALL_WAN_LISTEN':f'127.0.0.1:{39232+slot}'});ps.append(p)
        bo,be=b.communicate(timeout=25);assert b.returncode==0,(b.returncode,bo,be);rows=[]
        for p in ps[1:]:
            out,err=p.communicate(timeout=50);assert p.returncode==0,(p.returncode,out,err);rows.append(json.loads(out))
        assert rows[0]['actor']!=rows[1]['actor'] and rows[0]['overlay']==rows[1]['overlay'] and rows[0]['physical']==rows[1]['physical']
        assert all(r['automatic'] and r['contacts']>=3 and r['events']==r['claims']==r['active']==2 and r['remote_visible'] and r['local_durable'] and r['stock']==0 and r['avatar_pixels']>=20 for r in rows)
        print(json.dumps({'desktop_worker_game_clients':rows,'bootstrap':json.loads(bo),'scope':'same native desktop automatic worker and native renderer; headless loopback qualification only'}))
        if len(sys.argv)>5:
            out=Path(sys.argv[5]);out.mkdir(parents=True,exist_ok=True)
            for i in (0,1):(out/f'auto-desktop-{i}.ppm').write_bytes((base/str(i)/f'auto-desktop-{i}.ppm').read_bytes())
finally:
    for p in ps:
        if p.poll() is None:p.kill();p.wait()

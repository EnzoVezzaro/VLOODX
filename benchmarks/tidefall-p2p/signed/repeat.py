#!/usr/bin/env python3
"""Restart both native peers between every encounter; fixtures only, local TCP."""
import hashlib,json,math,pathlib,select,statistics,subprocess,tempfile,time
ROOT=pathlib.Path(__file__).resolve().parent
ROWS=[]
for run in range(1,9):
    with tempfile.TemporaryDirectory(prefix='tidefall-peer-') as tmp:
        paths=[str(pathlib.Path(tmp)/f'peer{i}.db') for i in range(2)]
        for phase in range(3):
            before=[hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() if pathlib.Path(p).exists() else None for p in paths]
            s=subprocess.Popen([str(ROOT/'signed-peer'),'server',paths[0],str(phase)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            try:
                assert select.select([s.stdout],[],[],15)[0], 'listener timeout'
                assert s.stdout.readline().strip()=='ready'
                c=subprocess.run([str(ROOT/'signed-peer'),'client',paths[1],str(phase)],capture_output=True,text=True,timeout=20,check=True)
                so,se=s.communicate(timeout=20); assert s.returncode==0,se
                sr,cr=json.loads(so),json.loads(c.stdout)
                assert sr['digest']==cr['digest'] and sr['claims']==cr['claims']==(1792 if phase<2 else 1820)
                expected=(8448,256,384)[phase]
                assert all(r['received_bytes']==r['sent_bytes']==expected for r in (sr,cr)), (sr,cr)
                after=[hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() for p in paths]
                assert (before==after)==(phase==1)
                ROWS.append({'run':run,'phase':phase,'server':sr,'client':cr,'before':before,'after':after})
            finally:
                if s.poll() is None: s.kill();s.wait()
            time.sleep(.1)
summary=[]
for phase in range(3):
    rows=[r for r in ROWS if r['phase']==phase]; lat=sorted(r['client']['round_ns']/1e6 for r in rows)
    assert len({r['client']['digest'] for r in rows})==1
    summary.append({'phase':phase,'runs':len(rows),'claims':rows[0]['client']['claims'],'bytes_per_direction':rows[0]['client']['sent_bytes'],'median_ms':statistics.median(lat),'p95_ms':lat[math.ceil(.95*len(lat))-1],'digest':rows[0]['client']['digest']})
(ROOT/'restart-raw.json').write_text(json.dumps(ROWS,indent=2)+'\n');(ROOT/'restart-summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))

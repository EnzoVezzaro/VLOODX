"""Two native peers; successful reservation/import/spend plus three failures."""
import json, os, selectors, subprocess, sys,tempfile
from pathlib import Path
binary,chart=map(lambda x:str(Path(x).resolve()),sys.argv[1:3])
def run(mode):
    ps=[]
    try:
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            for role in ('destination','source'):
                home=base/role;home.mkdir()
                if (mode,role)==('source-reservation-fail','source'):(home/'reserved.db.stage').write_text('block exclusive create')
                if (mode,role)==('destination-import-fail','destination'):(home/'imported.db.stage').write_text('block exclusive create')
                if (mode,role)==('destination-spend-fail','destination'):(home/'destination.db.stage').write_text('block exclusive create')
                p=subprocess.Popen([binary],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'BLOOD_THREADS':'2','TIDEFALL_PORTABLE_ROLE':role,'TIDEFALL_PORTABLE_HOME':str(home),'TIDEFALL_EARTH_GRID':chart});ps.append(p)
                if role=='destination':
                    with selectors.DefaultSelector() as sel:
                        sel.register(p.stdout,selectors.EVENT_READ);assert sel.select(10) and p.stdout.readline().strip()=='ready'
            results=[]
            for p in ps:
                out,err=p.communicate(timeout=30);results.append((p.returncode,out,err))
            if mode=='success':
                assert all(r[0]==0 for r in results),results;rows=[json.loads(r[1]) for r in results]
                assert len({r['token'] for r in rows})==len({r['digest'] for r in rows})==1
                assert all(r['source_reserved']==r['destination_after']==0 and r['destination_before']==r['active']==1 and r['replay_rejected'] and r['durable'] for r in rows)
                assert (base/'source/identity').read_bytes()!=(base/'destination/identity').read_bytes()
                assert (base/'source/destination.db').read_bytes()==(base/'destination/destination.db').read_bytes()
                assert not (base/'source/destination.pending').exists()
                return rows
            assert all(r[0]!=0 for r in results),results
            assert not (base/'source/destination.db').exists() and not (base/'destination/destination.db').exists()
            if mode=='source-reservation-fail':
                assert results[1][0]==21 and not (base/'destination/imported.db').exists() and not (base/'source/reserved.db').exists()
            elif mode=='destination-import-fail':
                assert results[0][0]==51 and (base/'source/reserved.db').is_file() and not (base/'destination/imported.db').exists()
            else:
                assert results[0][0]==63 and (base/'source/reserved.db').is_file() and (base/'source/destination.pending').is_file() and (base/'destination/imported.db').is_file()
            return {'case':mode,'destination_exit':results[0][0],'source_exit':results[1][0],'no_committed_spend':True}
    finally:
        for p in ps:
            if p.poll() is None:p.kill();p.wait()
rows=run('success')
failures=[run(x) for x in ('source-reservation-fail','destination-import-fail','destination-spend-fail')]
print(json.dumps({'peers':rows,'fail_closed':failures,'independent_identities':True,'scope':'connected single-hop native token reservation/import/spend; no global partition consensus or game UI claim'}))

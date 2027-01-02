#!/usr/bin/env python3
"""Run two ordinary native Earth clients without pairing, central state or nudging sockets."""
import argparse, json, os, subprocess
from pathlib import Path


def main():
    p=argparse.ArgumentParser()
    p.add_argument('binary',type=Path)
    p.add_argument('grid',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    assert not any(out.iterdir()), 'Use a fresh output directory'
    procs=[]
    try:
        for i in range(2):
            home=out/f'home-{i}';home.mkdir()
            # No peer addresses, keys, invite, or shared files are furnished.
            env=dict(os.environ,TIDEFALL_DISCOVERY_HOME=str(home),
                     TIDEFALL_EARTH_GRID=str(a.grid.resolve()),TIDEFALL_DISCOVERY_OUTPUT=str(out/f'peer-{i}'),
                     TIDEFALL_DISCOVERY_MOVE=str(i),TIDEFALL_DISCOVERY_OBSERVE=str(1-i))
            procs.append(subprocess.Popen([str(a.binary.resolve())],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True))
        completed=[]
        for proc in procs:
            stdout,stderr=proc.communicate(timeout=120)
            completed.append((proc.returncode,stdout,stderr))
        assert all(code==0 for code,_,_ in completed), completed
        results=[json.loads(stdout.strip()) for _,stdout,_ in completed]
        l,r=results
        assert l['pack']==r['pack']
        assert l['nearby']==r['nearby']==1 and l['avatar_pixels']>20 and r['avatar_pixels']>20
        assert l['remote_x_mm']==r['x_mm'] and l['remote_y_mm']==r['y_mm']
        assert r['remote_x_mm']==l['x_mm'] and r['remote_y_mm']==l['y_mm']
        assert l['expired'] and not r['expired']
        assert all(q['save_unchanged'] and not q['pair_file_present'] for q in results)
        assert all((out/f'home-{i}'/'.tidefall-peer-identity.json').exists() for i in range(2))
        assert all(not (out/f'home-{i}'/'.tidefall-peer-pair.json').exists() for i in range(2))
        (out/'receipts.json').write_text(json.dumps(results,indent=2)+'\n')
        print(json.dumps(results))
    finally:
        for proc in procs:
            if proc.poll() is None:proc.kill();proc.wait()


if __name__=='__main__':main()

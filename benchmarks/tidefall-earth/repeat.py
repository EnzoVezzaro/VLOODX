#!/usr/bin/env python3
"""Launch two native peers and check real durable state across restarts.
Python is the process/test harness only, no world or network simulation."""
import argparse, hashlib,json,secrets,select,subprocess
from pathlib import Path
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('binary',type=Path);p.add_argument('grid',type=Path);p.add_argument('output',type=Path);p.add_argument('--inventory',action='store_true');args=p.parse_args()
    binary=args.binary.resolve();grid=args.grid.resolve();out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    files=[out/'peer-a.json',out/'peer-b.json']
    assert not any(f.exists() for f in files)
    rows=[]
    for phase in range(4 if args.inventory else 3):
        nonce=secrets.token_hex(16)
        old=[sha(f) if f.exists() else None for f in files]
        server=subprocess.Popen([binary,'server',files[0],str(phase),nonce,grid],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            assert select.select([server.stdout],[],[],90)[0], 'server never ready'
            line=server.stdout.readline().strip();assert line=='ready', (line, server.poll(), server.stderr.read() if server.poll() is not None else '')
            client=subprocess.run([binary,'client',files[1],str(phase),nonce,grid],capture_output=True,text=True,timeout=120)
            so,se=server.communicate(timeout=120)
            assert server.returncode==client.returncode==0,(server.returncode,client.returncode,so,se,client.stdout,client.stderr)
            a,b=map(json.loads,[so.strip(),client.stdout.strip()])
            assert a['digest']==b['digest'] and a['pack']==b['pack']
            assert a['events']==b['events']==(2 if phase<2 else 4 if phase==2 else 5)
            assert a['accepted']==b['accepted']==(1 if phase<2 else 3 if phase==2 else 4)
            assert a['occupied']==b['occupied']
            if args.inventory:
                assert a['held']==b['held']==(0 if phase==3 else 1)
                assert a['total']==b['total']==36677
            assert a['sent']==b['received'] and a['received']==b['sent']
            if phase==1: assert old==[sha(f) for f in files] and a['same_prior'] and b['same_prior']
            rows.append([a,b]);print(json.dumps([a,b]),flush=True)
        finally:
            if server.poll() is None: server.kill();server.wait()
    (out/'receipts.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':main()

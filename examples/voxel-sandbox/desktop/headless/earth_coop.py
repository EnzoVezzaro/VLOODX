#!/usr/bin/env python3
"""Two independently running native Tidefall clients, fresh paired keys.
The Python harness only launches, pairs and checks clients; no gameplay
simulation, networking or ledger decisions occur in Python.
"""
import argparse, base64, json, os, secrets, select, subprocess
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PrivateFormat, PublicFormat, NoEncryption

def main():
    p=argparse.ArgumentParser()
    p.add_argument("binary",type=Path);p.add_argument("grid",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    assert not any(out.iterdir()), "refusing to overwrite previous trial evidence"
    keys=[Ed25519PrivateKey.generate() for _ in range(2)]
    nonce=secrets.token_hex(32)
    envs=[]
    for actor in range(2):
        envs.append(dict(os.environ,TIDEFALL_PEER_ACTOR=str(actor),
            TIDEFALL_PEER_SEED=base64.b64encode(keys[actor].private_bytes(Encoding.Raw,PrivateFormat.Raw,NoEncryption())).decode(),
            TIDEFALL_PEER_PUBLIC=base64.b64encode(keys[1-actor].public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)).decode(),
            TIDEFALL_PEER_NONCE=nonce,TIDEFALL_EARTH_GRID=str(a.grid.resolve()),
            TIDEFALL_PEER_OUTPUT=str(out/f"peer-{actor}")))
    binary=str(a.binary.resolve())
    def launch(envs):
        server=subprocess.Popen([binary],env=envs[0],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            assert select.select([server.stdout],[],[],120)[0],"server never ready"
            line=server.stdout.readline().strip()
            assert line=="ready",(line,server.poll(),server.stderr.read() if server.poll() is not None else "")
            client=subprocess.run([binary],env=envs[1],capture_output=True,text=True,timeout=180)
            if client.returncode!=0 and server.poll() is None: server.kill()
            so,se=server.communicate(timeout=180)
            assert server.returncode==client.returncode==0,(server.returncode,client.returncode,so,se,client.stdout,client.stderr)
            return list(map(json.loads,[so.strip(),client.stdout.strip()]))
        finally:
            if server.poll() is None:server.kill();server.wait()
    l,r=launch(envs)
    assert l['actor']==0 and r['actor']==1
    assert l['digest']==r['digest'] and l['source']==r['source'] and l['material']==r['material']
    assert l['stock']==r['stock']==l['held']==r['held']==0
    assert l['placed']==r['placed']==l['source']
    assert l['occupied']==r['occupied']==36677
    assert l['sent']==r['received'] and r['sent']==l['received']
    assert l['avatar_pixels']>20 and r['avatar_pixels']>20
    for n in range(2):
        assert all((out/f"peer-{n}.{suffix}").stat().st_size>0 for suffix in ["save","peer","ppm","final.save","final.peer"])
    (out/"receipts.json").write_text(json.dumps([l,r],indent=2)+"\n")
    next_nonce=secrets.token_hex(32)
    resumed=launch([dict(e,TIDEFALL_PEER_RESUME="1",TIDEFALL_PEER_PRIOR_NONCE=nonce,TIDEFALL_PEER_NONCE=next_nonce) for e in envs])
    assert all(x['same_save'] and x['events']==3 and x['digest']==l['digest'] for x in resumed)
    assert resumed[0]['sent']==resumed[1]['received'] and resumed[1]['sent']==resumed[0]['received']
    (out/"resume-receipts.json").write_text(json.dumps(resumed,indent=2)+"\n")
    print(json.dumps([l,r,resumed]),flush=True)
if __name__=="__main__":main()

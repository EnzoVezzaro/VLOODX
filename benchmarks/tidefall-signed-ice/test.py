"""Disposable local PKI, two native direct peer processes, no public bind."""
import json, os, selectors, subprocess, sys, tempfile, time, re, hashlib
from pathlib import Path
binary,chart=map(lambda x:str(Path(x).resolve()),sys.argv[1:3])
def run_openssl(args):subprocess.run(['openssl',*args],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
with tempfile.TemporaryDirectory() as d:
    base=Path(d);ca=base/'ca.pem';cakey=base/'ca.key';leaf=base/'leaf.pem';leafkey=base/'leaf.key';csr=base/'leaf.csr';wrong=base/'wrong.pem';wrongkey=base/'wrong.key'
    run_openssl(['req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-nodes','-days','1','-subj','/CN=Tidefall disposable test CA','-keyout',str(cakey),'-out',str(ca),'-addext','basicConstraints=critical,CA:TRUE','-addext','keyUsage=critical,keyCertSign'])
    run_openssl(['req','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-nodes','-subj','/CN=localhost','-keyout',str(leafkey),'-out',str(csr)])
    ext=base/'leaf.ext';ext.write_text('basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost,IP:127.0.0.1\n')
    run_openssl(['x509','-req','-in',str(csr),'-CA',str(ca),'-CAkey',str(cakey),'-CAcreateserial','-days','1','-extfile',str(ext),'-out',str(leaf)])
    run_openssl(['req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-nodes','-days','1','-subj','/CN=unrelated test CA','-keyout',str(wrongkey),'-out',str(wrong),'-addext','basicConstraints=critical,CA:TRUE','-addext','keyUsage=critical,keyCertSign'])
    alt=base/'alternate.pem';altkey=base/'alternate.key';altcsr=base/'alternate.csr'
    run_openssl(['req','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-nodes','-subj','/CN=localhost','-keyout',str(altkey),'-out',str(altcsr)])
    run_openssl(['x509','-req','-in',str(altcsr),'-CA',str(ca),'-CAkey',str(cakey),'-CAcreateserial','-days','1','-extfile',str(ext),'-out',str(alt)])
    leaf_digest=hashlib.sha256(subprocess.check_output(['openssl','x509','-in',str(leaf),'-outform','DER'])).hexdigest()
    assert subprocess.check_output(['openssl','verify','-CAfile',str(ca),str(alt)]).endswith(b': OK\n')
    assert hashlib.sha256(subprocess.check_output(['openssl','x509','-in',str(alt),'-outform','DER'])).hexdigest()!=leaf_digest
    replay_cipher=None
    def relay(home,name,text):
        tmp=home/(name+'.stage');tmp.write_text(text);tmp.replace(home/name)
    def ready(p):
        with selectors.DefaultSelector() as sel:
            sel.register(p.stdout,selectors.EVENT_READ);assert sel.select(15),'peer readiness deadline';line=p.stdout.readline().strip()
        assert line.startswith('ready '),line;actor=line.split()[1];assert len(actor)==64;return actor
    def scenario(kind):
        ps=[];server_home=base/f'{kind}-server';client_home=base/f'{kind}-client';server_home.mkdir();client_home.mkdir()
        env={**os.environ,'TIDEFALL_EARTH_GRID':chart,'BLOOD_THREADS':'2','TIDEFALL_SIGNAL_CA':str(ca)}
        try:
            presented=alt if kind=='same-ca-other-leaf' else leaf;presentedkey=altkey if kind=='same-ca-other-leaf' else leafkey
            server=subprocess.Popen([binary,'server',str(presented),str(presentedkey),'positive' if kind=='success' else 'negative'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**env,'TIDEFALL_QUIC_HOME':str(server_home),'TIDEFALL_SIGNAL_ADVERTISED_CERT':str(leaf)});ps.append(server)
            actor=ready(server)
            trust=wrong if kind=='wrong-ca' else ca;host='wrong.invalid' if kind=='wrong-host' else 'localhost';expected='11'*32 if kind=='wrong-actor' else actor
            fault={'wrong-scope':'scope','wrong-generation':'generation','wrong-recipient':'recipient'}.get(kind,'')
            client=subprocess.Popen([binary,'client',str(trust),host,expected],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**env,'TIDEFALL_QUIC_HOME':str(client_home),'TIDEFALL_SIGNAL_FAULT':fault});ps.append(client)
            client_actor=ready(client)
            hellos=[(server_home/'local.hello').read_text(),(client_home/'local.hello').read_text()]
            h0,h1=map(json.loads,hellos);assert h0['body']['actor']==actor and h1['body']['actor']==client_actor and h0['body']['current']['east_mm']==16000 and h1['body']['current']['east_mm']==0
            assert all('a=ice-pwd:' not in h and 'a=candidate:' not in h for h in hellos)
            relay(server_home,'expected.peer',client_actor);relay(server_home,'remote.hello',hellos[1]);relay(client_home,'remote.hello',hellos[0])
            end=time.monotonic()+5
            while time.monotonic()<end and not all((h/'local.box').exists() for h in [server_home,client_home]):
                if any(p.poll() is not None for p in ps):break
                time.sleep(.005)
            ciphertexts=[]
            for h in [server_home,client_home]:
                if (h/'local.box').exists():
                    box=(h/'local.box').read_text();assert re.fullmatch(r'[0-9a-f]+',box) and 'a=ice-pwd' not in box;ciphertexts.append(box)
            if len(ciphertexts)==2:
                server_box,client_box=ciphertexts
                if kind=='tampered-ciphertext':client_box=('0' if client_box[0]!='0' else '1')+client_box[1:]
                if kind=='old-session-replay':assert replay_cipher;client_box=replay_cipher
                relay(server_home,'remote.box',client_box);relay(client_home,'remote.box',server_box)
            co,ce=client.communicate(timeout=30);so,se=server.communicate(timeout=30)
            signal_bytes=sum(map(len,hellos))+sum(map(len,ciphertexts))
            if kind!='success':
                assert client.returncode!=0,(kind,co,ce,client.returncode,so,se,server.returncode)
                if server.returncode==0:assert json.loads(so)["accepted"]==0 and not json.loads(so)["durable"]
                assert not (server_home/'world.db').exists() and not (client_home/'world.db').exists(),kind
                if kind=='same-ca-other-leaf':assert client.returncode==67,(client.returncode,co,ce)
                assert kind=='same-ca-other-leaf' or client.returncode in (55,63,66), (kind,client.returncode)
                return {'case':kind,'client_exit':client.returncode,'server_exit':server.returncode,'no_durable_game_state':True,'signal_bytes':signal_bytes}
            assert client.returncode==server.returncode==0,(co,ce,client.returncode,so,se,server.returncode)
            c=json.loads(co);s=json.loads(so)
            assert c['signal_digest']==s['signal_digest'] and c['verified_leaf']==leaf_digest
            assert c['reliable']==s['accepted']==5 and c['poses_sent']==s['poses']==5 and c['poses_received']==3 and s['suppressed']==2
            assert c['replay_rejected'] and c['wrong_scope_rejected'] and c['wrong_actor_rejected'] and s['rejected_replay']==s['rejected_scope']==s['rejected_actor']==1
            assert c['ice_local_port']==s['ice_remote_port'] and c['ice_remote_port']==s['ice_local_port'] and c['ice_local_port']!=c['ice_remote_port']
            assert c['durable'] and s['durable'] and c['native']['digest']==s['digest'] and c['native']['held']==c['native']['active']==c['native']['unfunded']==1 and c['native']['events']==2
            assert (server_home/'world.db').read_bytes()==(client_home/'world.db').read_bytes()
            assert (server_home/'identity').read_bytes()!=(client_home/'identity').read_bytes()
            assert not (server_home/'local.offer').exists() and not (client_home/'local.offer').exists()
            return {'client':c,'peer_listener':s,'independent_game_stores':True,'signal_bytes':signal_bytes,'same_nominated_socket':True,'no_plaintext_ice_offer':True,'cross_region_owner_scope':True},ciphertexts[1]
        finally:
            for p in ps:
                if p.poll() is None:p.kill();p.wait()
    good,replay_cipher=scenario('success');bad=[scenario(x) for x in ('wrong-ca','wrong-host','wrong-actor','wrong-scope','wrong-generation','wrong-recipient','tampered-ciphertext','old-session-replay','same-ca-other-leaf')]
    print(json.dumps({'positive':good,'negative':bad,'openssl':subprocess.check_output(['openssl','version'],text=True).strip(),'scope':'private encrypted actor-bound ICE signal plus native sans-I/O QUIC, current owner region differs from requested region; no real WAN/NAT or production claim'}))

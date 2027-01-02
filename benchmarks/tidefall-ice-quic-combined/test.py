"""Disposable local PKI, two native direct peer processes, no public bind."""
import json, os, selectors, subprocess, sys, tempfile, time, re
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
    def scenario(kind):
        ps=[];server_home=base/f'{kind}-server';client_home=base/f'{kind}-client';server_home.mkdir();client_home.mkdir()
        env={**os.environ,'TIDEFALL_EARTH_GRID':chart,'BLOOD_THREADS':'2'}
        try:
            server=subprocess.Popen([binary,'server',str(leaf),str(leafkey),'positive' if kind=='success' else 'negative'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**env,'TIDEFALL_QUIC_HOME':str(server_home)});ps.append(server)
            with selectors.DefaultSelector() as sel:
                sel.register(server.stdout,selectors.EVENT_READ);assert sel.select(15),'server readiness deadline';line=server.stdout.readline().strip()
            assert line.startswith('ready '),line;actor=line.split()[1];assert len(actor)==64
            trust=wrong if kind=='wrong-ca' else ca;host='wrong.invalid' if kind=='wrong-host' else 'localhost';expected='11'*32 if kind=='wrong-actor' else actor
            client=subprocess.Popen([binary,'client',str(trust),host,expected],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**env,'TIDEFALL_QUIC_HOME':str(client_home)});ps.append(client)
            end=time.monotonic()+5
            while not (client_home/'local.offer').exists() and time.monotonic()<end:time.sleep(.01)
            assert (client_home/'local.offer').exists(),client.poll()
            offers=[(server_home/'local.offer').read_text(),(client_home/'local.offer').read_text()]
            for offer in offers:assert len([line for line in offer.splitlines() if line.startswith('a=candidate:')])==1 and '127.0.0.1' in offer and ' typ host' in offer
            for i,home in enumerate([server_home,client_home]):
                remote=offers[1-i]
                if kind=='wrong-ice':remote,n=re.subn(r'(?m)^a=ice-pwd:[^\r\n]+','a=ice-pwd:WrongCredential0123456789abcdef',remote);assert n==1
                tmp=home/'remote.offer.stage';tmp.write_text(remote);tmp.replace(home/'remote.offer')
            co,ce=client.communicate(timeout=30);so,se=server.communicate(timeout=30)
            if kind!='success':
                assert client.returncode!=0,(kind,co,ce,client.returncode)
                assert not (server_home/'world.db').exists() and not (client_home/'world.db').exists(),kind
                rec=json.loads(so) if so.strip() else None
                assert rec is None or (rec['accepted']==0 and not rec['durable'])
                return {'case':kind,'client_exit':client.returncode,'server_exit':server.returncode,'no_durable_game_state':True,'signaling_bytes':sum(map(len,offers))}
            assert client.returncode==server.returncode==0,(co,ce,client.returncode,so,se,server.returncode)
            c=json.loads(co);s=json.loads(so)
            assert c['reliable']==s['accepted']==5 and c['poses_sent']==s['poses']==5 and c['poses_received']==3 and s['suppressed']==2
            assert c['replay_rejected'] and c['wrong_scope_rejected'] and c['wrong_actor_rejected'] and s['rejected_replay']==s['rejected_scope']==s['rejected_actor']==1
            assert c['ice_local_port']==s['ice_remote_port'] and c['ice_remote_port']==s['ice_local_port'] and c['ice_local_port']!=c['ice_remote_port']
            assert c['durable'] and s['durable'] and c['native']['digest']==s['digest'] and c['native']['held']==c['native']['active']==c['native']['unfunded']==1 and c['native']['events']==2
            assert (server_home/'world.db').read_bytes()==(client_home/'world.db').read_bytes()
            assert (server_home/'identity').read_bytes()!=(client_home/'identity').read_bytes()
            return {'client':c,'peer_listener':s,'independent_game_stores':True,'signaling_bytes':sum(map(len,offers)),'same_nominated_socket':True}
        finally:
            for p in ps:
                if p.poll() is None:p.kill();p.wait()
    good=scenario('success');bad=[scenario(x) for x in ('wrong-ice','wrong-ca','wrong-host','wrong-actor')]
    print(json.dumps({'positive':good,'negative':bad,'openssl':subprocess.check_output(['openssl','version'],text=True).strip(),'scope':'direct nominated ICE socket with native sans-I/O QUIC, independent stores; application-level pose suppression; no public WAN/NAT or production security claim'}))

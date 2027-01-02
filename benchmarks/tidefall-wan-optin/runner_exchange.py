#!/usr/bin/env python3
"""Same-run artifact mailbox; only signed public Hello, public cert and encrypted box. No dispatch or credential export."""
import argparse,hashlib,io,ipaddress,json,os,re,socket,subprocess,sys,time,zipfile
from pathlib import Path

def canonical_actor(path):
    raw=path.read_bytes();assert len(raw)<=4096;obj=json.loads(raw);body=obj['body'];assert re.fullmatch(r'[0-9a-f]{64}',body['actor']);assert body['transport_mode']=='direct-ipv4-stun-only';assert 'a=ice-pwd' not in raw.decode() and 'a=candidate:' not in raw.decode();return body['actor']

def atomic(path,data):
    t=path.with_suffix(path.suffix+'.stage');t.write_bytes(data);os.chmod(t,0o600);t.replace(path)

def get_artifact(name,member,dest,wait=55):
    repo=os.environ['GITHUB_REPOSITORY'];run=os.environ['GITHUB_RUN_ID'];assert re.fullmatch(r'[0-9]+',run)
    assert re.fullmatch(r'wan-(cert|hello-(server|client)|box-(server|client)|receipt-(server|client))',name)
    end=time.monotonic()+wait
    while time.monotonic()<end:
        try:
            r=subprocess.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}/artifacts?per_page=100'],stderr=subprocess.DEVNULL,timeout=8);rows=json.loads(r)['artifacts']
            hits=[x for x in rows if x['name']==name and not x['expired'] and x.get('workflow_run',{}).get('id',int(run))==int(run)]
            if not hits:time.sleep(1);continue
            assert len(hits)==1 and hits[0]['size_in_bytes']<=128000
            raw=subprocess.check_output(['gh','api',f'repos/{repo}/actions/artifacts/{hits[0]["id"]}/zip'],stderr=subprocess.DEVNULL,timeout=8)
            assert len(raw)<=128000
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                assert z.namelist()==[member] and z.getinfo(member).file_size<=32768
                data=z.read(member)
            if name.startswith('wan-box-'):assert re.fullmatch(rb'[0-9a-f]{98,24672}',data)
            if name.startswith('wan-hello-'):assert b'a=ice-pwd' not in data and b'a=candidate:' not in data
            if name=='wan-cert':assert data.startswith(b'-----BEGIN CERTIFICATE-----') and b'PRIVATE KEY' not in data
            atomic(dest,data);return
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired):time.sleep(1)
    raise SystemExit('approved same-run mailbox deadline; no direct-path claim')

def wait_file(path,seconds=20):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if path.is_file() and path.stat().st_size>0:return
        time.sleep(.1)
    raise SystemExit('native fixture did not reach requested phase before deadline')

def stun_ip():
    # Only this approved DNS name/UDP port; no arbitrary endpoint flag.
    assert os.environ.get('TIDEFALL_PUBLIC_STUN_APPROVED')=='stun.cloudflare.com:3478'
    ips=sorted({r[4][0] for r in socket.getaddrinfo('stun.cloudflare.com',3478,socket.AF_INET,socket.SOCK_DGRAM)})
    allowed=[a for a in ips if ipaddress.IPv4Address(a).is_global and not ipaddress.IPv4Address(a).is_multicast]
    if not allowed:raise SystemExit('approved STUN did not resolve to global IPv4')
    return allowed[0]

def start(role,home,binary,chart):
    home.mkdir(exist_ok=True);os.chmod(home,0o700)
    env={k:os.environ[k] for k in ('PATH','LD_LIBRARY_PATH','TMPDIR') if k in os.environ};env.update({'HOME':str(home),'TIDEFALL_QUIC_HOME':str(home),'TIDEFALL_EARTH_GRID':str(chart),'BLOOD_THREADS':'2','TIDEFALL_WAN_OPT_IN':'DIRECT_IPV4_STUN_ONLY','TIDEFALL_WAN_STUN_IPV4':stun_ip(),'TIDEFALL_SIGNAL_CA':str(home/'certificate.pem')})
    if role=='server':args=[str(binary),'server',str(home/'certificate.pem'),str(home/'private.key'),'positive']
    else:
        expected=canonical_actor(home/'remote.hello');args=[str(binary),'client',str(home/'certificate.pem'),'localhost',expected]
    # No shell expansion, no IP/candidate logs or GitHub credentials in native env.
    process=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'worker',str(home),*args],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    atomic(home/'pid',str(process.pid).encode())
    wait_file(home/'local.hello',20);canonical_actor(home/'local.hello')

def worker(home,args):
    code=125
    try:
        with (home/'native.out').open('wb') as out,(home/'native.err').open('wb') as err:
            code=subprocess.run(args,env=dict(os.environ),stdout=out,stderr=err,timeout=200).returncode
    except (OSError,subprocess.TimeoutExpired):pass
    finally:atomic(home/'exit.status',str(code).encode())

def result(home,role):
    wait_file(home/'exit.status',25);assert (home/'exit.status').read_text()=='0','native direct path did not complete';wait_file(home/'native.out',10);end=time.monotonic()+2
    while time.monotonic()<end:
        lines=(home/'native.out').read_text().splitlines()
        if len(lines)>=2:
            if not lines[0].startswith('ready '):break
            try:r=json.loads(lines[-1]);break
            except json.JSONDecodeError:pass
        time.sleep(.05)
    else:raise SystemExit('direct native ICE/QUIC path not verified; no game claim')
    assert r['wan_distinct_observed'] is True and r['nominated_socket_checks']>5 and r['ice_local_port']==r['ice_remote_port']==0 and r['durable'] is True
    assert re.fullmatch(r'[0-9a-f]{64}',r['signal_digest'])
    if role=='server':assert r['accepted']==5 and r['rejected_replay']==r['rejected_scope']==r['rejected_actor']==1 and r['poses']==5 and r['suppressed']==2
    else:assert r['reliable']==5 and r['poses_sent']==5 and r['poses_received']==3 and r['replay_rejected'] and r['wrong_scope_rejected'] and r['wrong_actor_rejected'] and r['native']['total']==8192 and r['native']['held']==r['native']['active']==r['native']['unfunded']==1
    # Output only known receipt fields, no network addresses, keys, SDP, or database.
    safe={'role':role,'signal_digest':r['signal_digest'],'wan_distinct_observed':True,'retained_nominated_socket':True,'nominated_socket_checks':r['nominated_socket_checks'],'no_relay':True,'durable':True,'world_digest':r['digest'] if role=='server' else r['native']['digest'],'reliable':5,'redacted_ports':True}
    if role=='client':safe.update({'tls_leaf_digest':r['verified_leaf'],'handshake_ns':r['handshake_ns'],'p50_ns':r['p50_ns'],'max_ns':r['p99_ns'],'conserved_total':r['native']['total']})
    atomic(home/'receipt.json',json.dumps(safe,sort_keys=True).encode())

def compare(a,b):
    x,y=(json.loads(Path(p).read_text()) for p in (a,b));assert x['role']=='server' and y['role']=='client'
    assert x['signal_digest']==y['signal_digest'] and x['world_digest']==y['world_digest'] and x['wan_distinct_observed'] and y['wan_distinct_observed'] and y['conserved_total']==8192
    print(json.dumps({'direct_native_two_runner_pass':True,'distinct_observed_reflexive_addresses_both':True,'same_nominated_socket_retained':True,'same_signal_digest':x['signal_digest'],'same_world_digest':x['world_digest'],'no_relay':True,'conserved_total':y['conserved_total'],'client_p50_ns':y['p50_ns'],'client_max_ns':y['max_ns'],'scope':'two runner native signed record fixture; no full game UI or universal WAN claim'}))

if __name__=='__main__':
    a=sys.argv[1:];op=a.pop(0)
    if op=='fetch':get_artifact(a[0],a[1],Path(a[2]))
    elif op=='wait':wait_file(Path(a[0]))
    elif op=='set-expected':atomic(Path(a[1]),canonical_actor(Path(a[0])).encode())
    elif op=='start':start(a[0],Path(a[1]).resolve(),Path(a[2]).resolve(),Path(a[3]).resolve())
    elif op=='worker':worker(Path(a[0]),a[1:])
    elif op=='result':result(Path(a[0]),a[1])
    elif op=='compare':compare(a[0],a[1])
    else:raise SystemExit('unknown fixture operation')

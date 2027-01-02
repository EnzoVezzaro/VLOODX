"""Four native game identities, direct parked construction discovery, actual owner restart."""
import json,os,re,selectors,socket,subprocess,sys,tempfile
from pathlib import Path
binary,chart=map(lambda x:str(Path(x).resolve()),sys.argv[1:3]);ps=[]
def launch(base,role,home=None,ports=None):
    home=home or base/role;home.mkdir(exist_ok=True)
    env={**os.environ,'BLOOD_THREADS':'2','TIDEFALL_DIRECT_HOME':str(home),'TIDEFALL_EARTH_GRID':chart,'TIDEFALL_PARKED_ROLE':role}
    for k in ('DIRECTORY','WITNESS','REJOIN'):
        env.pop('TIDEFALL_PARKED_'+k+'_PORT',None)
    for k,port in (ports or {}).items():
        env['TIDEFALL_PARKED_'+k+'_PORT']=str(port)
    # Unbuffered binary stdout avoids a second readiness line being held in a
    # Python text buffer rather than visible to the next selector.
    p=subprocess.Popen([binary],cwd=home,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0,env=env);ps.append(p);return p

def port_ready(p,expected):
    with selectors.DefaultSelector() as s:
        s.register(p.stdout,selectors.EVENT_READ)
        if not s.select(20):raise AssertionError((expected,'readiness timeout',p.poll()))
        raw=p.stdout.readline().strip()
    m=re.fullmatch(expected.encode()+rb' ([0-9]{1,5})',raw)
    if not m:
        # On EOF, wait briefly for actual exit and capture only bounded native stderr.
        try:p.wait(timeout=.5)
        except subprocess.TimeoutExpired:pass
        err=p.stderr.read(4096).decode(errors='replace') if p.poll() is not None else ''
        raise AssertionError((expected,raw.decode(errors='replace'),p.poll(),err))
    port=int(m.group(1));assert 1024<=port<=65535
    return port

def finish(p,role):
    out,err=p.communicate(timeout=30);assert p.returncode==0,(role,p.returncode,out[:4096],err[:4096]);return json.loads(out)
blockers=[]
try:
    # Explicit regression mode only: keep all four former hard-coded ports
    # genuinely occupied until every native process and reconnect is complete.
    if os.environ.get('TIDEFALL_PARKED_BLOCK_LEGACY')=='1':
        for port in range(40820,40824):
            sock=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
            try:sock.bind(('127.0.0.1',port));sock.listen(1)
            except BaseException:sock.close();raise
            blockers.append(sock)
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);directory=launch(base,'directory')
        directory_port=port_ready(directory,'directory-listening')
        witness=launch(base,'witness',ports={'DIRECTORY':directory_port})
        witness_port=port_ready(witness,'witness-listening')
        owner=launch(base,'owner',ports={'DIRECTORY':directory_port,'WITNESS':witness_port})
        owner_port=port_ready(owner,'owner-listening')
        assert len({directory_port,witness_port,owner_port})==3
        assert port_ready(owner,'parked-ready')==owner_port
        w=finish(witness,'witness')
        # The old witness has exited before D starts. Directory knows only signed routes.
        newcomer=launch(base,'newcomer',ports={'DIRECTORY':directory_port})
        o=finish(owner,'owner');c=finish(directory,'directory')
        rejoin_port=port_ready(newcomer,'contest-ready')
        # Owner process exited; reconnect using same durable identity and old local DB.
        reconnect=launch(base,'reconnect',base/'owner',ports={'REJOIN':rejoin_port});r=finish(reconnect,'reconnect');n=finish(newcomer,'newcomer')
        assert o['actor']==w['owner']==n['owner']==c['owner']==r['actor']
        assert len({o['actor'],w['actor'],n['actor'],c['actor']})==4
        assert o['actual_ticks']>0 and o['scope_east']==16000 and n['scope_east']==0
        assert w['avatar_absent'] and n['avatar_absent'] and n['rendered']>=10 and n['contest_blocked'] and n['expired'] and n['reconnect_overlap_lost'] and r['reconnect_overlap_lost']
        assert n['digest']==r['digest'] and all(x['stock']==0 and x['durable'] for x in [o,w,c,n,r])
        for path in ['owner/region-A.db','owner/region-B.db','owner/rejoined.db','witness/region-A.db','newcomer/region-A.db','newcomer/contested.db','newcomer/reconciled.db','directory/local.db']:assert (base/path).is_file(),path
        print(json.dumps({'owner':o,'witness':w,'directory':c,'newcomer':n,'same_identity_rejoin':r,'actual_game_identities':4,'old_witness_exited_before_arrival':True,'owner_moved_online_before_arrival':True,'owner_process_exited_before_rejoin':True,'address_only_directory':True,'bound_loopback_ports':[directory_port,witness_port,owner_port,rejoin_port],'legacy_ports_held':len(blockers),'lease_expiry':'explicit synthetic monotonic test boundary','scope':'private native game loopback, no real public Internet or global completeness claim'}))
        if len(sys.argv)>3:Path(sys.argv[3]).write_bytes((base/'newcomer/parked-newcomer.ppm').read_bytes())
finally:
    for p in ps:
        if p.poll() is None:p.kill();p.wait()
    for sock in blockers:sock.close()

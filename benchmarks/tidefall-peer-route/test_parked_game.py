"""Four native game identities, direct parked construction discovery, actual owner restart."""
import json,os,selectors,subprocess,sys,tempfile
from pathlib import Path
binary,chart=map(lambda x:str(Path(x).resolve()),sys.argv[1:3]);ps=[]
def launch(base,role,home=None):
    home=home or base/role;home.mkdir(exist_ok=True)
    p=subprocess.Popen([binary],cwd=home,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'BLOOD_THREADS':'2','TIDEFALL_DIRECT_HOME':str(home),'TIDEFALL_EARTH_GRID':chart,'TIDEFALL_PARKED_ROLE':role});ps.append(p);return p

def line(p,expected):
    with selectors.DefaultSelector() as s:
        s.register(p.stdout,selectors.EVENT_READ)
        assert s.select(20),(expected,p.poll())
        out=p.stdout.readline().strip();assert out==expected,(expected,out,p.poll())

def finish(p,role):
    out,err=p.communicate(timeout=30);assert p.returncode==0,(role,p.returncode,out,err);return json.loads(out)
try:
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);directory=launch(base,'directory');witness=launch(base,'witness');owner=launch(base,'owner')
        line(owner,'parked-ready');w=finish(witness,'witness')
        # The old witness has exited before D starts. Directory knows only signed routes.
        newcomer=launch(base,'newcomer');o=finish(owner,'owner');c=finish(directory,'directory')
        line(newcomer,'contest-ready')
        # Owner process exited; reconnect using same durable identity and old local DB.
        reconnect=launch(base,'reconnect',base/'owner');r=finish(reconnect,'reconnect');n=finish(newcomer,'newcomer')
        assert o['actor']==w['owner']==n['owner']==c['owner']==r['actor']
        assert len({o['actor'],w['actor'],n['actor'],c['actor']})==4
        assert o['actual_ticks']>0 and o['scope_east']==16000 and n['scope_east']==0
        assert w['avatar_absent'] and n['avatar_absent'] and n['rendered']>=10 and n['contest_blocked'] and n['expired'] and n['reconnect_overlap_lost'] and r['reconnect_overlap_lost']
        assert n['digest']==r['digest'] and all(x['stock']==0 and x['durable'] for x in [o,w,c,n,r])
        for path in ['owner/region-A.db','owner/region-B.db','owner/rejoined.db','witness/region-A.db','newcomer/region-A.db','newcomer/contested.db','newcomer/reconciled.db','directory/local.db']:assert (base/path).is_file(),path
        print(json.dumps({'owner':o,'witness':w,'directory':c,'newcomer':n,'same_identity_rejoin':r,'actual_game_identities':4,'old_witness_exited_before_arrival':True,'owner_moved_online_before_arrival':True,'owner_process_exited_before_rejoin':True,'address_only_directory':True,'lease_expiry':'explicit synthetic monotonic test boundary','scope':'private native game loopback, no real public Internet or global completeness claim'}))
        if len(sys.argv)>3:Path(sys.argv[3]).write_bytes((base/'newcomer/parked-newcomer.ppm').read_bytes())
finally:
    for p in ps:
        if p.poll() is None:p.kill();p.wait()

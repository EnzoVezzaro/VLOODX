"""Three native games with actual ordinary movement across adjacent regions."""
import json, os, selectors, subprocess, sys, tempfile, time
from pathlib import Path
binary,chart=map(lambda x:str(Path(x).resolve()),sys.argv[1:3]);ps=[]
portable=os.environ.get("TIDEFALL_HANDOFF_PORTABLE")=="1"
try:
    with tempfile.TemporaryDirectory() as d:
        base=Path(d)
        def launch(role,ports=None):
            home=base/role;home.mkdir();env={**os.environ,'BLOOD_THREADS':'2','TIDEFALL_DIRECT_HOME':str(home),'TIDEFALL_EARTH_GRID':chart,'TIDEFALL_HANDOFF_ROLE':role}
            if ports:env.update({'TIDEFALL_HANDOFF_OBSERVER_PORT':str(ports['observer']),'TIDEFALL_HANDOFF_RESIDENT_PORT':str(ports['resident'])})
            p=subprocess.Popen([binary],cwd=home,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env);ps.append((role,p));return p
        def listener_port(role,p):
            with selectors.DefaultSelector() as sel:
                sel.register(p.stdout,selectors.EVENT_READ)
                assert sel.select(30),(role,'listener readiness deadline',p.poll())
                line=p.stdout.readline().strip()
            if not line.startswith('handoff-listening '):
                err=p.stderr.read() if p.poll() is not None else ''
                raise AssertionError((role,'listener failed',p.poll(),line,err))
            port=int(line.split()[1]);assert 1024<=port<=65535,(role,port);return port
        observer=launch('observer');resident=launch('resident')
        ports={'observer':listener_port('observer',observer),'resident':listener_port('resident',resident)}
        assert ports['observer']!=ports['resident'],ports
        launch('traveler',ports)
        rows={}
        for role,p in ps:
            out,err=p.communicate(timeout=90);assert p.returncode==0,(role,p.returncode,out,err);rows[role]=json.loads(out)
        t=rows['traveler'];o=rows['observer'];b=rows['resident']
        assert t['actor']==o['traveler']==b['traveler'] and t['world_x_after']>t['world_x_before'] and t['movement_ticks']>0
        assert t['old_db_durable'] and t['new_db_durable'] and t['parked_heartbeat'] and t['new_construction_visible']
        assert o['old_construction_visible'] and o['old_avatar_gone'] and o['parked_heartbeat'] and b['new_avatar_visible']
        assert all(r['stock']==0 and r['rendered_pixels']>=10 and r.get('portable_mode',False)==portable for r in rows.values())
        if portable:
            assert t['carried_token']!=0 and t['carried_token']==o['carried_token']==b['carried_token']
            assert t['source_stock_after_reservation']==t['destination_stock_after_build']==0 and t['destination_stock_before_build']==1
        assert (base/'traveler/region-A.db').is_file() and (base/'traveler/region-B.db').is_file()
        print(json.dumps({'actual_game_clients':rows,'cross_region_movement':True,'same_identity':True,'old_construction_remains_online':True,'portable_mode':portable,'native_listener_ports':ports,'listeners_ready_before_traveler':True,'scope':'ordinary local loopback movement handoff with one signed portable root' if portable else 'ordinary local loopback movement handoff with zero unspent stock; no Internet'}))
        if len(sys.argv)>3:
            out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
            for role,frame in [('traveler','handoff-traveler-B.ppm'),('observer','handoff-observer-A.ppm'),('resident','handoff-resident-B.ppm')]: (out/frame).write_bytes((base/role/frame).read_bytes())
finally:
    for _,p in ps:
        if p.poll() is None:p.kill();p.wait()

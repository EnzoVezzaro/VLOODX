"""Staged actual native game clients in adjacent 16m regions.
All processes remain alive at the readiness/neighbor barriers. Harness
exchanges no world data. Each region's native peer ring converges; adjacent
leaders directly exchange and independently replay exact signed native game
records. This is not yet ordinary player cross-region movement or Internet.
"""
import json, os, resource, secrets, statistics, subprocess, sys, tempfile, time
from pathlib import Path
binary,chart=map(lambda x:str(Path(x).resolve()),sys.argv[1:3]);counts=[int(x) for x in sys.argv[3].split(',')]
assert counts and all(32<=n<=500 for n in counts) and counts==sorted(counts)
repo=Path(__file__).resolve().parent
def read_int(p):
    try:return int(Path(p).read_text().strip())
    except (OSError,ValueError):return None
def resources():
    mem=int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
    limit=read_int('/sys/fs/cgroup/memory.max');used=read_int('/sys/fs/cgroup/memory.current')
    if limit is not None and used is not None:mem=min(mem,max(0,(limit-used)//1024))
    pidmax=read_int('/sys/fs/cgroup/pids.max');pidcur=read_int('/sys/fs/cgroup/pids.current')
    return {'available_kib':mem,'cgroup_pid_available':None if pidmax is None or pidcur is None else pidmax-pidcur,'fd_soft':resource.getrlimit(resource.RLIMIT_NOFILE)[0], 'cpu_count':os.cpu_count()}
def pctl(a,p):return sorted(a)[min(len(a)-1,int((len(a)-1)*p+.999999))]
# Conservative initial budget until a previous actual larger-stage receipt.
rss_budget=int(os.environ.get('TIDEFALL_CITY_RSS_BUDGET_KIB',48*1024))
for count in counts:
    res=resources();reserve=max(512*1024,int(res['available_kib']*.1));need=count*rss_budget+reserve
    # A recently exited stage can leave memory reclaim in flight. Recheck
    # an almost-sufficient host for at most 30 seconds; never lower the
    # measured 25% per-client margin or the independent reserve.
    checks=0
    while 0<need-res['available_kib']<=128*1024 and checks<15:
        time.sleep(2);checks+=1
        res=resources();reserve=max(512*1024,int(res['available_kib']*.1));need=count*rss_budget+reserve
    res['near_gate_rechecks']=checks
    if res['available_kib']<need or 0<=res['fd_soft']<count+64 or (res['cgroup_pid_available'] is not None and res['cgroup_pid_available']<count*3+32):
        print(json.dumps({'count':count,'resource_gate':'refused','rss_budget_kib_per_client':rss_budget,'needed_kib':need,'resources':res}),flush=True);sys.exit(2)
    groups=(count+15)//16;size=[count//groups+(i<count%groups) for i in range(groups)];assert min(size)>=3 and max(size)<=16
    ps=[];homes=[];meta=[];usage0=resource.getrusage(resource.RUSAGE_CHILDREN)
    try:
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);start=time.monotonic();peak=0;peak_pss=0;peak_private=0;peak_cgroup_delta=0;pss_samples=0;last_pss=0.;simultaneous=0;samples=0;run=secrets.token_hex(32)
            cg_base=read_int('/sys/fs/cgroup/memory.current');barriers=[]
            signals=[str(base/x) for x in ('go','bound-go','local-go','finish-go')]
            selected={(0,0),(groups//2,0),(groups-1,size[-1]-1)}
            for group,n in enumerate(size):
                for i in range(n):
                    home=base/f'{group}-{i}';home.mkdir();homes.append(home);meta.append((group,i))
                    with (home/'stdout.json').open('w') as out,(home/'stderr.log').open('w') as err:
                        p=subprocess.Popen([binary],cwd=home,stdout=out,stderr=err,env={**os.environ,'BLOOD_THREADS':'1','TIDEFALL_EARTH_GRID':chart,'TIDEFALL_DIRECT_HOME':str(home),'TIDEFALL_MESH_INDEX':str(i),'TIDEFALL_GOSSIP_COUNT':str(n),'TIDEFALL_GOSSIP_GROUP':str(group),'TIDEFALL_GOSSIP_GROUPS':str(groups),'TIDEFALL_GOSSIP_RUN':run,'TIDEFALL_CITY_START':signals[0],'TIDEFALL_CITY_BOUND':signals[1],'TIDEFALL_CITY_LOCAL':signals[2],'TIDEFALL_CITY_FINISH':signals[3],'TIDEFALL_CITY_RENDER':'1' if (group,i) in selected else '0'});ps.append(p)
            def sample(full=False):
                global peak,peak_pss,peak_private,peak_cgroup_delta,pss_samples,last_pss,simultaneous,samples
                rss=0;running=0;pss=0;private=0;seen=0
                now=time.monotonic();full=full or now-last_pss>=1.0
                for p in ps:
                    if p.poll() is None:
                        running+=1
                        try:rss+=int(next(x.split()[1] for x in Path(f'/proc/{p.pid}/status').read_text().splitlines() if x.startswith('VmRSS:')))
                        except (OSError,StopIteration):pass
                        if full:
                            try:
                                sm={line.split(':',1)[0]:int(line.split()[1]) for line in Path(f'/proc/{p.pid}/smaps_rollup').read_text().splitlines() if line.startswith(('Pss:', 'Private_Clean:', 'Private_Dirty:'))}
                                if 'Pss' in sm:pss+=sm['Pss'];private+=sm.get('Private_Clean',0)+sm.get('Private_Dirty',0);seen+=1
                            except (OSError,ValueError):pass
                peak=max(peak,rss);simultaneous=max(simultaneous,running);samples+=1
                if full:
                    last_pss=now
                    if seen==running and running==count:peak_pss=max(peak_pss,pss);peak_private=max(peak_private,private);pss_samples+=1
                cg=read_int('/sys/fs/cgroup/memory.current')
                if cg is not None and cg_base is not None:peak_cgroup_delta=max(peak_cgroup_delta,max(0,(cg-cg_base)//1024))
                return {"sampled_rss_kib":rss,"sampled_pss_kib":pss if seen==running and running==count else None,"sampled_private_kib":private if seen==running and running==count else None,"running":running}
            for stage,signal in zip(('ready','bound','local-ready','city-ready'),signals):
                while not all((h/stage).exists() for h in homes):
                    sample()
                    for p,h in zip(ps,homes):
                        if p.poll() is not None:raise RuntimeError((str(h),p.returncode,(h/'stdout.json').read_text(),(h/'stderr.log').read_text()))
                    if time.monotonic()-start>600:raise TimeoutError(stage)
                    time.sleep(.05)
                memory=sample(full=True);barriers.append({"stage":stage,**memory});assert all(p.poll() is None for p in ps),stage
                Path(signal).write_text('go')
            while any(p.poll() is None for p in ps):
                sample();assert time.monotonic()-start<620,'city finish deadline';time.sleep(.05)
            rows=[]
            for p,h,(group,index) in zip(ps,homes,meta):
                out=(h/'stdout.json').read_text();err=(h/'stderr.log').read_text();assert p.returncode==0,(h,p.returncode,out,err)
                r=json.loads(out);assert r['group']==group and r['index']==index and r['groups']==groups;rows.append(r)
            assert simultaneous==count and len({(h/'identity').read_bytes() for h in homes})==count
            for group,n in enumerate(size):
                rs=[r for r in rows if r['group']==group]
                assert len(rs)==n and len({r['overlay'] for r in rs})==len({r['physical'] for r in rs})==len({r['total'] for r in rs})==1
                assert all(r['clients']==r['members']==r['events']==r['claims']==r['active']==r['chat_lines']==n and r['remote_bodies']==n-1 and r['local_durable'] and r['durable_neighbor_ack'] and r['ordinary_movement'] and r['stock']==0 and r['restart_local_active']==1 and r['direct_links']==2 for r in rs)
                assert rs[0]['neighbor_links']==(group>0)+(group+1<groups)
                for neighbor in (group-1,group+1):
                    if 0<=neighbor<groups:assert (base/f'{group}-0'/f'neighbor-{neighbor}.db').is_file()
            assert len({(r['address']['east_mm'],r['address']['north_mm']) for r in rows})==groups
            assert sum(r['neighbor_links'] for r in rows)==2*(groups-1)
            assert sum(r['rendered'] for r in rows)==len(selected) and all(r['avatar_pixels']>=20 for r in rows if r['rendered'])
            times=[t for r in rows for t in r['round_ns']];usage=resource.getrusage(resource.RUSAGE_CHILDREN)
            result={'count':count,'max_simultaneous':simultaneous,'groups':groups,'peers_per_region':size,'peak_sampled_rss_kib':peak,'peak_sampled_pss_kib':peak_pss,'peak_sampled_private_kib':peak_private,'peak_cgroup_delta_kib':peak_cgroup_delta,'full_pss_samples':pss_samples,'barrier_samples':barriers,'samples':samples,'wall_seconds':time.monotonic()-start,'cpu_seconds':usage.ru_utime+usage.ru_stime-usage0.ru_utime-usage0.ru_stime,'round_p50_ns':statistics.median(times),'round_p95_ns':pctl(times,.95),'round_p99_ns':pctl(times,.99),'neighbor_links':sum(r['neighbor_links'] for r in rows),'neighbor_events':sum(r['neighbor_events'] for r in rows),'neighbor_bytes':sum(r['neighbor_bytes'] for r in rows),'disconnections':0,'actual_game_clients':rows,'resources':res,'scope':'adjacent measured chart native game groups with direct signed neighbor replay; no movement handoff or Internet claim'}
            basis=max(peak_pss,peak_private,peak_cgroup_delta) if pss_samples else peak
            rss_budget=max(20*1024,int(basis/count*1.25))
            result["next_stage_budget_kib_per_client"]=rss_budget;result["measurement_basis"]="PSS/private/cgroup delta" if pss_samples else "RSS fallback"
            print(json.dumps(result),flush=True)
            if len(sys.argv)>4:
                out=Path(sys.argv[4]);out.mkdir(parents=True,exist_ok=True)
                for group,i in selected:(out/f'city-{count}-{group}-{i}.ppm').write_bytes((base/f'{group}-{i}'/f'ring-game-{i}.ppm').read_bytes())
    finally:
        for p in ps:
            if p.poll() is None:p.kill();p.wait()

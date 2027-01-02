"""Resource-gated actual native game ring, no data relay or generated state."""
import json, os, subprocess, sys, tempfile, time, resource, statistics, secrets
from pathlib import Path
binary,chart=map(lambda x:str(Path(x).resolve()),sys.argv[1:3]);counts=[int(x) for x in sys.argv[3].split(',')]
assert all(3<=n<=16 for n in counts)
def percentile(a,p): return sorted(a)[min(len(a)-1,int((len(a)-1)*p+.999999))]
for count in counts:
    ps=[];available=int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
    soft_fd,_=resource.getrlimit(resource.RLIMIT_NOFILE)
    if available<count*64*1024+512*1024 or (soft_fd!=resource.RLIM_INFINITY and soft_fd<count*4+64):
        print(json.dumps({'count':count,'resource_gate':'refused','available_kib':available,'fd_soft_limit':soft_fd}));sys.exit(2)
    usage0=resource.getrusage(resource.RUSAGE_CHILDREN)
    try:
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);start=time.monotonic();peak=0;simultaneous=0;run=secrets.token_hex(32)
            for i in range(count):
                home=base/str(i);home.mkdir();p=subprocess.Popen([binary],cwd=home,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'BLOOD_THREADS':'2','TIDEFALL_EARTH_GRID':chart,'TIDEFALL_DIRECT_HOME':str(home),'TIDEFALL_MESH_INDEX':str(i),'TIDEFALL_GOSSIP_COUNT':str(count),'TIDEFALL_GOSSIP_RUN':run});ps.append(p)
            while any(p.poll() is None for p in ps):
                assert time.monotonic()-start<180,'ring deadline'
                rss=0;running=0
                for p in ps:
                    if p.poll() is None:
                        running+=1
                        try:rss+=int(next(x.split()[1] for x in Path(f'/proc/{p.pid}/status').read_text().splitlines() if x.startswith('VmRSS:')))
                        except (OSError,StopIteration):pass
                peak=max(peak,rss);simultaneous=max(simultaneous,running);time.sleep(.02)
            rows=[]
            for p in ps:
                out,err=p.communicate();assert p.returncode==0,(p.returncode,out,err);rows.append(json.loads(out))
            assert len({r['overlay'] for r in rows})==len({r['physical'] for r in rows})==len({r['total'] for r in rows})==1 and simultaneous==count
            assert all(r['clients']==r['members']==r['events']==r['claims']==r['active']==r['chat_lines']==count and r['remote_bodies']==count-1 and r['local_durable'] and r['durable_neighbor_ack'] and r['ordinary_movement'] and r['stock']==0 and r['restart_local_active']==1 and r['direct_links']==2 and r['rounds']==count-1 for r in rows)
            assert len({(base/str(i)/'identity').read_bytes() for i in range(count)})==count
            assert sum(r['rendered'] for r in rows)==2 and all(r['avatar_pixels']>=20 for r in rows if r['rendered'])
            times=[t for r in rows for t in r['round_ns']];usage=resource.getrusage(resource.RUSAGE_CHILDREN)
            print(json.dumps({'actual_game_clients':rows,'count':count,'max_simultaneous':simultaneous,'peak_sampled_rss_kib':peak,'wall_seconds':time.monotonic()-start,'cpu_seconds':usage.ru_utime+usage.ru_stime-usage0.ru_utime-usage0.ru_stime,'round_p50_ns':statistics.median(times),'round_p95_ns':percentile(times,.95),'round_p99_ns':percentile(times,.99),'scope':'actual native game clients on one direct ring within one 16m chart; no public Internet'}),flush=True)
            if len(sys.argv)>4:
                out=Path(sys.argv[4]);out.mkdir(parents=True,exist_ok=True)
                for i in (0,count-1):(out/f'ring-{count}-game-{i}.ppm').write_bytes((base/str(i)/f'ring-game-{i}.ppm').read_bytes())
    finally:
        for p in ps:
            if p.poll() is None:p.kill();p.wait()

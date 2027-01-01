#!/usr/bin/env python3
"""Launch native Blood processes, collect raw output/RSS, compare exact digests."""
import pathlib, subprocess, os, time, json, statistics as stat, math, platform, glob
root=pathlib.Path('runs');root.mkdir(exist_ok=True)
def start(tag,*args):
    out=(root/(tag+'.jsonl')).open('w');err=(root/(tag+'.err')).open('w')
    p=subprocess.Popen(['./p2p-bench',*args],stdout=out,stderr=err)
    out.close();err.close();return p
def finish(p,tag):
    until=time.monotonic()+30
    while True:
        pid,status,usage=os.wait4(p.pid,os.WNOHANG)
        if pid:break
        if time.monotonic()>until:
            p.kill();p.wait();raise RuntimeError('timeout '+tag)
        time.sleep(.01)
    p.returncode=os.waitstatus_to_exitcode(status)
    assert p.returncode==0,(tag,p.returncode,(root/(tag+'.err')).read_text())
    (root/(tag+'.rss')).write_text(str(usage.ru_maxrss)+'\n')
for r in range(1,4):
    tag=f'cpu-{r}';finish(start(tag),tag)
    tag=f'server-{r}';server=start(tag,'server')
    for _ in range(200):
        if (root/(tag+'.jsonl')).read_text().startswith('ready'):break
        time.sleep(.02)
    else:
        server.kill();server.wait();raise RuntimeError('server not ready')
    client_tag=f'client-{r}';client=start(client_tag,'client')
    try:finish(client,client_tag);finish(server,tag)
    finally:
        if server.returncode is None:server.kill();server.wait()
cpu={};net={};hashes={}
for f in root.glob('*.jsonl'):
    for line in f.read_text().splitlines():
        if line=='ready':continue
        d=json.loads(line);k=(d.get('regions',1024),d.get('contact_regions',d.get('span')))
        if 'peer' in d:
            hashes.setdefault(k,set()).add(d['digest'])
            if d['peer']==1:net.setdefault(k,[]).extend(d['round_ns'])
        else:cpu.setdefault(k,[]).append(d)
summary=[]
for k,ds in sorted(cpu.items()):
    def med(field):return stat.median([x for d in ds for x in d[field]])/1000
    a,b,c=map(med,['full_scan_ns','indexed_window_ns','serialize_decode_merge_ns'])
    assert len({d['digest'] for d in ds})==1
    row=dict(regions=k[0],contact=k[1],scan_us=a,index_us=b,sync_us=c,lookup_ratio=a/b,wire_ratio=ds[0]['full_wire_bytes_per_peer']//ds[0]['window_wire_bytes_per_peer'])
    if k in net:
        n=sorted(net[k]);assert len(hashes[k])==1 and hashes[k]=={ds[0]['digest']}
        row.update(tcp_client_rtt_us=stat.median(n)/1000,tcp_p95_us=n[math.ceil(.95*len(n))-1]/1000,network_samples=len(n))
    summary.append(row)
result=dict(platform=platform.platform(),rss_kib={f.name:int(f.read_text()) for f in sorted(root.glob('*.rss'))},summary=summary)
print(json.dumps(result,indent=2))

#!/usr/bin/env python3
"""Opt-in native checkpoint transport proof and matched host compression timings.

No alternate solver; all fixtures are actual ordinary native SDK checkpoints.
The zlib baseline is Tidefall's existing host codec and is used only on trusted
fixture bytes. Malformed inputs are sent only to the new bounded native codec.
"""
import argparse
import ctypes as C
import hashlib
import json
import math
import os
import pathlib
import resource
import statistics
import subprocess
import sys
import time
import zlib

ROOT=pathlib.Path(__file__).resolve().parents[1]
MAX=16777216
U,I,H,B,N=C.c_uint32,C.c_int32,C.c_uint64,C.c_uint8,C.c_size_t
BP=C.POINTER(B)

def sha(x):return hashlib.sha256(x).hexdigest()
def summary(ns):
    s=sorted(ns)
    return dict(n=len(s),p50_ms=statistics.median(s)/1e6,
                p95_ms=s[math.ceil(.95*len(s))-1]/1e6,p99_ms=s[math.ceil(.99*len(s))-1]/1e6)

class SDK:
    def __init__(self,lib):
        d=C.CDLL(str(lib))
        def bind(name,ret,*args):
            f=getattr(d,name);f.restype=ret;f.argtypes=args;return f
        self.enter=bind('blood_thread_enter',I)
        self.leave=bind('blood_thread_leave',None)
        self.create=bind('vloodx_world_create',H,U,U,U)
        self.configure=bind('vloodx_world_configure_grid',U,H,U,U)
        self.put=bind('vloodx_world_put',U,H,I,I,I,U)
        self.id=bind('vloodx_world_id',H,H,I,I,I)
        self.step=bind('vloodx_world_step',U,H,U)
        self.destroy=bind('vloodx_world_destroy',U,H)
        self.save=bind('vloodx_world_save_checkpoint',H,H,BP,N)
        self.load=bind('vloodx_world_load_checkpoint',H,BP,N)
        self.scenario=bind('vloodx_world_create_scenario',H,U)
        self.resize=bind('vloodx_world_resize_blocks',U,H,U)
        self.count=bind('vloodx_world_cube_count',H,H)
        self.screate=bind('vloodx_sparse_create',H,H,H,H,H)
        self.sput=bind('vloodx_sparse_put',U,H,H,H,H,U)
        self.sstep=bind('vloodx_sparse_step',U,H,U)
        self.sdestroy=bind('vloodx_sparse_destroy',U,H)
        self.ssave=bind('vloodx_sparse_save_checkpoint',H,H,BP,N)
        self.sload=bind('vloodx_sparse_load_checkpoint',H,BP,N)
        self.codec=bind('vloodx_checkpoint_codec_version',U)
        self.bound=bind('vloodx_checkpoint_compress_bound',H,H)
        self.compress=bind('vloodx_checkpoint_compress',H,BP,N,BP,N)
        self.dsize=bind('vloodx_checkpoint_decompress_size',H,BP,N)
        self.decompress=bind('vloodx_checkpoint_decompress',H,BP,N,BP,N)
    def fixture(self,name):
        if name=='sparse':
            h=self.screate(1_000_000,64,64,32);assert h
            for x in (15,16,1000,999_950):
                for y in range(8):
                    assert self.sput(h,x,y,0,1)==1
                    assert self.sput(h,x,y,3,2)==1
            assert self.sstep(h,3)==1
            return h,self.ssave,self.sload,self.sstep,self.sdestroy
        if name=='large':
            h=self.scenario(18);assert h and self.resize(h,1250)==1 and self.step(h,3)==1
            assert self.count(h)>=200000
        elif name=='district':
            # Only authoring from Tidefall's actual deterministic blueprint; all
            # placements then go through the same native public SDK.
            sys.path.insert(0,str(ROOT/'examples/voxel-sandbox'))
            os.environ.setdefault('TIDE_SDK',str(ROOT))
            from coast import EXTENT,blueprint
            h=self.create(*EXTENT);assert h and self.configure(h,5000,9810)==1
            for (x,y,z),m in blueprint((0,0)):assert self.put(h,x,y,z,m)==1
            assert self.step(h,3)==1
        else:
            h=self.create(16,16,16);assert h and self.configure(h,2500,9810)==1
            for x in range(16):
                for y in range(16):assert self.put(h,x,y,0,1)==1
            assert self.put(h,3,3,6,2)==1 and self.step(h,3)==1
        return h,self.save,self.load,self.step,self.destroy

def array(b):return (B*len(b)).from_buffer_copy(b)
def untouched(buf,value=0xa5):return bytes(buf)==bytes([value])*len(buf)

def run(lib,fixture,mode,samples):
    sdk=SDK(lib);assert sdk.enter()==0
    h=restored=0
    try:
        assert sdk.codec()==1 and sdk.bound(0)==0 and sdk.bound(MAX+1)==0
        h,save,load,step,destroy=sdk.fixture(fixture)
        # Existing API's known maximum permits one native serialization rather
        # than the legacy NULL-size query + second serialization. Reuse it.
        raw_buf=(B*MAX)();n=save(h,raw_buf,MAX);assert 0<n<=MAX
        original=C.string_at(raw_buf,n);raw_sha=sha(original)
        assert save(h,None,0)==n
        limit=sdk.bound(n);assert n<=limit<=MAX+39
        compressed=(B*limit)() if mode in ("validate","lz4") else None
        decoded=(B*n)() if mode in ("validate","lz4") else None
        if mode=='validate':
            small=(B*23)(*([0xa5]*23));assert sdk.compress(raw_buf,n,small,23)==limit and untouched(small)
            C.memset(compressed,0xa5,limit)
            k=sdk.compress(raw_buf,n,compressed,limit);assert 0<k<=limit and C.string_at(C.addressof(compressed)+k,limit-k)==b"\xa5"*(limit-k)
            packet=C.string_at(compressed,k);assert sdk.dsize(compressed,k)==n
            assert sdk.decompress(compressed,k,small,23)==n and untouched(small)
            C.memset(decoded,0xa5,n);assert sdk.decompress(compressed,k,decoded,n)==n and bytes(decoded)==original
            invalid=[packet[:-1],packet+b'\0',packet+packet,bytes([packet[0]^1])+packet[1:],packet[:-1]+bytes([packet[-1]^1])]
            for case in invalid:
                bad=array(case);C.memset(decoded,0xa5,n)
                assert sdk.decompress(bad,len(bad),decoded,n)==0 and untouched(decoded)
            # A forged declared length is rejected before decompressing.
            forged=bytearray(packet);forged[6:14]=(MAX+1).to_bytes(8,'little')
            bad=array(forged);assert sdk.dsize(bad,len(bad))==0
            assert sdk.decompress(bad,len(bad),small,23)==0 and untouched(small)
            restored=load(array(original),n);assert restored and save(restored,raw_buf,MAX)==n and C.string_at(raw_buf,n)==original
            # Decode actual native output again, and restore through the native
            # authoritative loader. Compare independent continuation exactly.
            assert destroy(restored)==1;restored=0
            assert sdk.decompress(compressed,k,decoded,n)==n
            restored=load(decoded,n);assert restored
            assert step(h,3)==1 and step(restored,3)==1
            na=save(h,raw_buf,MAX);a=C.string_at(raw_buf,na);nb=save(restored,raw_buf,MAX);b=C.string_at(raw_buf,nb);assert a==b
            print(json.dumps(dict(fixture=fixture,mode=mode,raw_bytes=n,packed_bytes=k,raw_sha256=raw_sha,continued_sha256=sha(a),malformed='atomic rejection',rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))
            return
        rows=[]
        for i in range(samples+1):
            # Warm first iteration equally, no timing of state assertions/hash.
            t=time.perf_counter_ns();length=save(h,raw_buf,MAX);t1=time.perf_counter_ns();assert length==n
            if mode=='lz4':
                k=sdk.compress(raw_buf,n,compressed,limit);t2=time.perf_counter_ns();assert 0<k<=limit
                assert sdk.decompress(compressed,k,decoded,n)==n;t3=time.perf_counter_ns()
                result=bytes(decoded)
            elif mode=='zlib':
                packet=zlib.compress(C.string_at(raw_buf,n),1);t2=time.perf_counter_ns();k=len(packet)
                result=zlib.decompress(packet);t3=time.perf_counter_ns()
            else:
                packet=C.string_at(raw_buf,n);t2=time.perf_counter_ns();k=len(packet)
                result=packet;t3=time.perf_counter_ns()
            assert result==original and sha(result)==raw_sha
            load_start=time.perf_counter_ns();restored=load(array(result),n);t4=time.perf_counter_ns();assert restored
            m=save(restored,raw_buf,MAX);assert m==n and C.string_at(raw_buf,m)==original
            assert destroy(restored)==1;restored=0
            if i:rows.append(dict(save_ns=t1-t,encode_ns=t2-t1,decode_ns=t3-t2,load_api_plus_host_ns=t4-load_start,packed_bytes=k))
        # Measure the existing exact double-save path separately, retaining
        # full bytes and same world. No timer wraps world authoring or hashes.
        codec_peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        double=[]
        for _ in range(samples):
            t=time.perf_counter_ns();size=save(h,None,0);buf=(B*size)();assert save(h,buf,size)==size;t1=time.perf_counter_ns()
            assert bytes(buf)==original;double.append(t1-t)
        print(json.dumps(dict(fixture=fixture,mode=mode,raw_bytes=n,raw_sha256=raw_sha,rows=rows,double_save_ns=double,
              summary={k:summary([r[k] for r in rows]) for k in ('save_ns','encode_ns','decode_ns','load_api_plus_host_ns')},
              peak_rss_codec_phase=codec_peak,peak_rss_including_double_save=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))
    finally:
        if restored:assert destroy(restored)==1
        if h:assert destroy(h)==1
        sdk.leave()

def main():
    p=argparse.ArgumentParser();p.add_argument('--lib',type=pathlib.Path,default=ROOT/'build'/('libvloodx.dylib' if sys.platform=='darwin' else 'libvloodx.so'));p.add_argument('--fixture',choices=['common','district','sparse','large'],default='common');p.add_argument('--mode',choices=['validate','lz4','zlib','raw','paired'],default='validate');p.add_argument('--samples',type=int,default=4);p.add_argument('--output',type=pathlib.Path)
    a=p.parse_args();assert 1<=a.samples<=32
    if a.mode!='paired':return run(a.lib.resolve(),a.fixture,a.mode,a.samples)
    assert a.output and not a.output.exists()
    rows=[]
    # Fresh process each leg; no hidden exclusions. Raw measured separately.
    for mode in ('raw','zlib','lz4','lz4','zlib'):
        cmd=[sys.executable,__file__,'--lib',str(a.lib.resolve()),'--fixture',a.fixture,'--mode',mode,'--samples',str(a.samples)]
        rows.append(json.loads(subprocess.check_output(cmd,text=True)))
    assert len({r['raw_sha256'] for r in rows})==1
    with a.output.open('x') as f:json.dump(dict(scope='same native SDK checkpoint; no FPS or broad speed claim',rows=rows),f,indent=2)
    print(json.dumps([dict(mode=r['mode'],raw_bytes=r['raw_bytes'],packed_bytes=r['rows'][0]['packed_bytes'],summary=r['summary'],peak_rss_codec_phase=r['peak_rss_codec_phase'],peak_rss_including_double_save=r['peak_rss_including_double_save']) for r in rows],indent=2))

if __name__=='__main__': main()

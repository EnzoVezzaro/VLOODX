"""Direct native RGB24 host benchmark. Run ABBA against two SDK builds."""
import hashlib
import json
import time
from tempfile import TemporaryDirectory
from seeded_host import SeededWorld

def main():
    results=[]
    with TemporaryDirectory(prefix="tidefall-hierarchy-") as tmp:
        with SeededWorld(tmp,seed=849,recipe_version=2) as w:
            top=w.genesis_height(w.seed,*w.size,65536,65536)
            camera=[32768.,32768.,top*.5+3.,.764,-.55,-.140,0.,0.,1.,65.,.05,45.]
            before=w.checkpoint()
            for width in (320,640,1920):
                height=width*9//16
                camera[0]=32768.;camera[1]=32768.
                w.frame(width,height,camera)
                timing=[];trace=hashlib.sha256()
                for i in range(6):
                    camera[0]=32768.+i*.12;camera[1]=32768.+i*.06
                    start=time.perf_counter_ns()
                    data,meta=w.frame(width,height,camera)
                    timing.append(time.perf_counter_ns()-start)
                    trace.update(data)
                    trace.update(json.dumps(meta).encode())
                results.append(dict(width=width,height=height,ns=timing,trace_sha256=trace.hexdigest(),checkpoint_sha256=hashlib.sha256(before).hexdigest()))
            assert w.checkpoint()==before
    print(json.dumps(results))

if __name__=="__main__":
    main()

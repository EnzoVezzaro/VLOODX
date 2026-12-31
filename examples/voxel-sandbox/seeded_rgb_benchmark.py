"""Compare existing six-word+swizzle and native RGB24 display transport."""
import hashlib
import json
import statistics
import time
from tempfile import TemporaryDirectory
from seeded_host import SeededWorld

def main():
    out=[]
    with TemporaryDirectory(prefix="tidefall-rgb-") as tmp:
        with SeededWorld(tmp,seed=849,recipe_version=2) as w:
            top=w.genesis_height(w.seed,*w.size,65536,65536)
            camera=[32768.,32768.,top*.5+3.,.764,-.55,-.140,0.,0.,1.,65.,.05,45.]
            before=w.checkpoint()
            for width in (320,640,1920):
                height=width*9//16
                base=[];direct=[];trace=hashlib.sha256()
                w.frame(width,height,camera);w.frame_reference(width,height,camera)
                for i in range(6):
                    camera[0]=32768.+i*.12;camera[1]=32768.+i*.06
                    outputs={}
                    for key,fn,times in ((("legacy",w.frame_reference,base),("rgb",w.frame,direct)) if i%2==0 else (("rgb",w.frame,direct),("legacy",w.frame_reference,base))):
                        t=time.perf_counter_ns()
                        data,meta=fn(width,height,camera)
                        times.append(time.perf_counter_ns()-t)
                        outputs[key]=(bytes(data),meta)
                    assert outputs["legacy"]==outputs["rgb"]
                    trace.update(outputs["rgb"][0])
                out.append(dict(width=width,height=height,legacy_ns=base,rgb_ns=direct,legacy_median_ms=statistics.median(base)/1e6,rgb_median_ms=statistics.median(direct)/1e6,legacy_transport_bytes=width*height*48,rgb_transport_bytes=width*height*3,trace_sha256=trace.hexdigest(),checkpoint_sha256=hashlib.sha256(before).hexdigest()))
            assert w.checkpoint()==before
    print(json.dumps(out))
if __name__=="__main__":
    main()

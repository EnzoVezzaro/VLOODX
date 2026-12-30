"""Paired native traversal through two districts with jump and checkpoint return."""
from pathlib import Path
from tempfile import TemporaryDirectory
import array
import json
import platform
import math
from time import monotonic_ns as ns
from native import ROOT, World, RELEASE, H
from coast import EXTENT, author, View
from journey import Journey, Controller
from tidefall import digest, rgb


def audit(view):
    """Independent native audit after timed calls. No sampled PASS."""
    w = view.world
    first = view.frame()
    n = len(first)
    second = (H*(n+1))()
    info = (H*5)()
    if w.render(w.handle,view.w,view.h,view.camera(),12,3,second,n+1,info,5)!=n:
        raise RuntimeError("Oversized reference rejected")
    if list(info)!=list(view.info):
        raise RuntimeError("Repeat metadata diverged")
    report = (H*18)()
    if w.audit(w.handle,view.w,view.h,view.camera(),12,3,first,n,view.info,5,
               second,n,n//5,report,18)!=18 or report[1]!=3 or report[2]!=0:
        raise RuntimeError(list(report))
    return list(report)


def traverse(width,height):
    with World(EXTENT) as world, Controller() as controller, TemporaryDirectory() as tmp:
        count = author(world)
        player = Journey(world,controller,tmp)
        player.body[:3] = (22,13.75,2)
        view = View(world,width,height)
        rows = []
        # Fixed model ticks. Four 120 Hz contact steps for each 30 Hz world step.
        for i in range(64):
            begin = ns()
            key = player.key
            previous = player.loads
            world.tick()
            player.refresh()
            stepped = ns()
            for k in range(4):
                if not player.move(1 if i<24 else -1,0,i==1 and k==0):
                    raise RuntimeError(("blocked",i,player.key))
            player.prefetch()
            moved = ns()
            view.pos = (*player.body[:2],player.body[2]+1.6)
            view.yaw = -.52 - i*.043
            view.pitch = -.27
            hit = view.target()
            words = view.frame()
            rendered = ns()
            pixels = controller.pixels(words)
            end = ns()
            if pixels!=rgb(words) or words[5*((height//2)*width+width//2)+1]!=(hit[2] if hit else 0):
                raise RuntimeError("Pixel or selection mismatch")
            # Outside all timers. Localize differences between platforms without
            # accepting approximate depths or replacing the full frame signature.
            channels = {}
            for j,name in enumerate(("rgb","id","material","depth","distance")):
                channels[name] = digest(array.array("Q",words[j::5]))
            rows.append(dict(camera=[x.hex() for x in view.camera()],rgb=digest(pixels),
                channels=channels,index=i,local_tick=view.info[2],key=player.key,
                transition=key!=player.key,cache_hit=key!=player.key and previous==1,body=list(player.body),workers=view.info[4],
                step_copy_ns=stepped-begin,move_stream_ns=moved-stepped,
                pick_raster_ns=rendered-moved,pack_ns=end-rendered,producer_ns=end-begin,
                packed=digest(words)))
        if player.loads!=2 or player.key!=(0,0):
            raise RuntimeError(("seams",player.loads))
        receipt = audit(view) if world.audit else None
        return dict(rows=rows,checkpoint=digest(world.checkpoint()),count=count,audit=receipt)


def record(path,width,height):
    runs = [traverse(width,height) for _ in range(2)]
    def signature(r):
        return r["checkpoint"],[(item["body"],item["key"],item["packed"]) for item in r["rows"]]
    if signature(runs[0])!=signature(runs[1]):
        raise RuntimeError("Nondeterministic traversal")
    summary = {}
    for kind in ("all","within","seam","first","return"):
        rows = [item for r in runs for item in r["rows"]
                if kind=="all" or (kind=="within" and not item["transition"])
                or (item["transition"] and kind in ("seam","return" if item["cache_hit"] else "first"))]
        stats = {"samples":len(rows),"under_120_budget":sum(r["producer_ns"]*120<=10**9 for r in rows)}
        for field in ("step_copy","move_stream","pick_raster","pack","producer"):
            series = sorted(row[field+"_ns"] for row in rows)
            stats[field+"_ms"] = [series[math.ceil(len(series)*q/100)-1]/1e6 for q in (50,95,99)]
        summary[kind] = stats
    data = dict(sdk=RELEASE,platform=platform.platform(),size=[width,height],display=False,
                lib_sha256=digest(next((ROOT/"lib").glob("libvloodx.*")).read_bytes()),
                quantiles=[50,95,99],summary=summary,runs=runs)
    with Path(path).open("x") as f:
        json.dump(data,f,indent=2)
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("path")
    parser.add_argument("--width",type=int,default=480)
    parser.add_argument("--height",type=int,default=270)
    args = parser.parse_args()
    if not (96<=args.width<=1920 and 96<=args.height<=1080):
        parser.error("Unsupported size")
    record(args.path,args.width,args.height)

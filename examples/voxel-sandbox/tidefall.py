"""Native Blood SDK client. pygame presents RGB and collects input only."""
import argparse
from contextlib import nullcontext
import hashlib
import json
import math
import os
import platform
import tempfile
from expedition import Expedition, save, restore
from journey import Controller, Journey
from pathlib import Path
from time import monotonic_ns as now

from coast import author, View, EXTENT, PALETTE
from native import World, RELEASE, ROOT


def rgb(words):
    data = memoryview(words).cast("B")
    out = bytearray(len(words)//5*3)
    for k in range(3):
        out[k::3] = data[2-k::40]  # little endian ABI, five u64 per pixel
    return out


def digest(data):
    return hashlib.sha256(data).hexdigest()


def run_trace(width, height, frames):
    with World(EXTENT) as world, Controller() as controller, tempfile.TemporaryDirectory() as cache:
        count = author(world)
        view = View(world,width,height)
        rows = []
        for i in range(frames):
            if i>=2:
                t = (i-2)/max(1,frames-3)
                view.pos = (3.25+17*t,2.0,5.0+math.sin(t*math.pi))
                view.yaw,view.pitch = .42+2.1*t,-.27
            start = now()
            hit = view.target()
            selected = now()
            words = view.frame()
            rendered = now()
            pixels = controller.pixels(words)
            end = now()
            if pixels != rgb(words):
                raise RuntimeError("Pack parity")
            center = ((height//2)*width + width//2)*5
            if words[center+1] != (hit[2] if hit else 0):
                raise RuntimeError("Pick/frame mismatch")
            action = "travel"
            if i < 2:
                if not view.edit(hit, 2 if i else 0):
                    raise RuntimeError("Edit rejected")
                action = "place sand" if i else "excavate"
                point = hit[1] if i else hit[0]
                if world.inspect(point)[0] != (2 if i else 0):
                    raise RuntimeError("Edit readback mismatch")
            before = now()
            world.tick()
            after = now()
            rows.append(dict(tick=i,action=action,owner=words[center+1],
                workers=view.info[4],visible=view.info[3],pick_ns=selected-start,
                raster_ns=rendered-selected,pack_ns=end-rendered,step_ns=after-before,
                frame_sha256=digest(words),rgb_sha256=digest(pixels)))
        return dict(size=[width,height],initial_cells=count,extent=EXTENT,
                    model_hz=world.hz(world.handle),checkpoint=digest(world.checkpoint()),rows=rows)


def benchmark(args):
    runs = [run_trace(args.width,args.height,args.frames) for _ in range(2)]
    a,b = runs
    if a["checkpoint"]!=b["checkpoint"] or any(x["frame_sha256"]!=y["frame_sha256"]
            for x,y in zip(a["rows"],b["rows"])):
        raise RuntimeError("Replay diverged")
    stats = {}
    for key in ("pick_ns","raster_ns","pack_ns","step_ns"):
        times = sorted(r[key] for run in runs for r in run["rows"])
        stats[key[:-3]+"_ms"] = {str(q): times[math.ceil(q*len(times)/100)-1]/1e6
                               for q in (50,95,99)}
    lib = ROOT/"lib"/("libvloodx.dylib" if platform.system()=="Darwin" else "libvloodx.so")
    record = dict(sdk=RELEASE,lib_sha256=digest(lib.read_bytes()),host=platform.platform(),
                  replay_equal=True,display=False,percentiles=stats,runs=runs)
    with Path(args.trace).open("x") as out:
        json.dump(record,out,indent=2)
    print(json.dumps(stats,indent=2))


def play(args):
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    import pygame as pg
    pack = nullcontext()
    if args.metal_pack:
        from metal_pack import MetalPack
        pack = MetalPack(args.metal_pack, args.width * args.height)
    pg.display.init()
    pg.font.init()
    try:
        with World(EXTENT) as world, Controller() as controller, tempfile.TemporaryDirectory() as cache, pack as metal:
            author(world)
            view = View(world,args.width,args.height)
            player = Journey(world,controller,cache)
            view.yaw,view.pitch = -.58,-.12
            profile = []
            jump = False
            screen = pg.display.set_mode((1152,648),pg.RESIZABLE)
            pg.display.set_caption("TIDEFALL   /   Coral Reach")
            font = pg.font.Font(None,23)
            bold = pg.font.Font(None,31)
            from functools import lru_cache
            @lru_cache(maxsize=128)
            def glyph(text,color,large):
                return (bold if large else font).render(text,True,color)
            def label(text,x,y,color="white",large=False):
                screen.blit(glyph(text,color,large),(x,y))
            def panel(box):
                pg.draw.rect(screen,"#12262e",box,border_radius=7)
            clock = pg.time.Clock()
            hz = world.hz(world.handle)
            if hz!=30:
                raise RuntimeError("Unexpected Vloodx model rate")
            slot = 0
            hit = None
            captured = False
            paused = False
            tick = substep = 0
            debt = 0
            game = Expedition(player, view, args.creative)
            materials = [m for m in PALETTE if args.creative or m != 3]
            if args.save and args.save.exists():
                slot, tick, substep = restore(args.save, game)
                if slot >= len(materials):
                    raise ValueError("Invalid selection")
            mining = False
            started = last = now()
            notice = "K   Save     ·     Click to look" if args.save else "Click to look"
            while True:
                stamp = now()
                delta = stamp-last
                last = stamp
                if not paused:
                    debt += delta*120
                for e in pg.event.get():
                    if e.type==pg.QUIT or (e.type==pg.KEYDOWN and e.key==pg.K_ESCAPE):
                        return
                    if e.type==pg.WINDOWFOCUSLOST or (e.type==pg.KEYDOWN and e.key==pg.K_TAB):
                        captured = mining = jump = False
                        game.cancel()
                        pg.event.set_grab(False)
                        pg.mouse.set_visible(True)
                    if e.type==pg.KEYDOWN:
                        if e.key==pg.K_SPACE and captured and not paused:
                            jump = True
                        if e.key==pg.K_p:
                            paused = not paused
                            mining = jump = False
                            game.cancel()
                        if e.key in (pg.K_F5,pg.K_k):
                            if args.save:
                                try:
                                    save(args.save, game, slot, tick, substep)
                                    notice = "Saved"
                                except OSError as error:
                                    notice = "Save failed"
                                    print(f"Save failed: {error}")
                                last = now()
                            else:
                                notice = "Launch with --save NAME.tide"
                        if e.key==pg.K_c and not paused and captured:
                            notice = game.craft()
                        if e.key==pg.K_q:
                            slot = 6 if slot<6 else 0
                        if pg.K_1<=e.key<=pg.K_6:
                            slot = min(len(materials)-1, (slot//6)*6+e.key-pg.K_1)
                    if e.type==pg.MOUSEWHEEL:
                        slot = (slot-e.y)%len(materials)
                    if e.type==pg.MOUSEBUTTONUP and e.button==1:
                        mining = False
                        game.cancel()
                    if e.type==pg.MOUSEBUTTONDOWN and e.button in (1,3) and not paused:
                        if not captured:
                            captured = True
                            pg.event.set_grab(True)
                            pg.mouse.set_visible(False)
                            pg.mouse.get_rel()
                            notice = "K   Save expedition" if args.save else "Exploring"
                        elif e.button==1 and not args.creative:
                            mining = True
                        else:
                            notice = game.use(hit,materials[slot] if e.button==3 else 0)
                            hit = view.target()
                keys = pg.key.get_pressed()
                if captured:
                    dx,dy = pg.mouse.get_rel()
                    view.yaw -= dx*.003
                    view.pitch = max(-1.5,min(1.5,view.pitch-dy*.003))
                forward = (keys[pg.K_w]-keys[pg.K_s]) if captured else 0
                right = (keys[pg.K_d]-keys[pg.K_a]) if captured else 0
                norm = max(1,math.hypot(forward,right))
                ca,sa = math.cos(view.yaw),math.sin(view.yaw)
                if args.pacing:
                    # A measured, time-based look sweep. Same live world, HUD and window.
                    view.yaw = -.58 + (stamp-started)*.6/1e9
                steps = 0 if paused else min(32,debt//10**9)
                for _ in range(steps):
                    if substep==0:
                        world.tick()
                        player.refresh()
                        tick += 1
                    if not player.move((forward*ca+right*sa)/norm,
                                       (forward*sa-right*ca)/norm,jump):
                        notice = "Blocked"
                    jump = False
                    substep = (substep+1)%4
                    debt -= 10**9
                if steps:
                    player.prefetch()
                view.pos = (player.body[0],player.body[1],player.body[2]+1.6)
                hit = view.target()
                if captured and mining and steps:
                    notice = game.use(hit,ticks=steps)
                    if notice=="Collected":
                        hit = view.target()
                start = now()
                words = view.frame()
                ms = (now()-start)/1e6
                raster_end = now()
                surface = pg.image.frombuffer(metal.bgrx(words) if metal else controller.bgra(words),(view.w,view.h),"BGRA")
                surface.set_alpha(None)
                sw,sh = screen.get_size()
                scale = min(sw/view.w,sh/view.h)
                area = pg.Rect(0,0,int(scale*view.w),int(scale*view.h))
                area.center = screen.get_rect().center
                if area!=screen.get_rect():
                    screen.fill("#101b24")
                if screen.get_masks()[:3]==surface.get_masks()[:3] and screen.get_bitsize()==32:
                    pg.transform.scale(surface,area.size,screen.subsurface(area))
                else:
                    screen.blit(pg.transform.scale(surface,area.size),area)
                panel((16,16,275,62))
                label("TIDEFALL",30,26,"#ffbf74",True)
                label(f"CORAL REACH   /   {player.key[0]} · {player.key[1]}",30,54)
                panel((sw-274,16,258,62))
                label(f"{view.w}×{view.h}   ·   {ms:.1f} ms raster",sw-260,27)
                label(f"{'PAUSED' if paused else str(hz)+' Hz'}   ·   tick {tick}   ·   lag {debt//10**9}",sw-260,52,"#78e2cd")
                pg.draw.circle(screen,"#14232b",area.center,6,3)
                pg.draw.circle(screen,"white",area.center,5,2)
                if hit:
                    panel((sw//2-80,sh//2+17,160,28))
                    label(f"#{hit[2]}    {hit[3]:.2f} m",sw//2-66,sh//2+23)
                if paused:
                    panel((sw//2-103,sh//2-74,206,34))
                    label("PAUSED    P to resume",sw//2-86,sh//2-66,"#ffbf74")
                if game.required:
                    panel((sw//2-53,sh//2+53,106,9))
                    pg.draw.rect(screen,"#ffbf74",(sw//2-50,sh//2+56,
                        100*game.elapsed//game.required,3))
                # Original material swatches. Terrain and targeting always
                # come from the SDK. The interface draws no world geometry.
                colors = ("", "#89969e", "#f5ce84", "#4cadc7", "#c36b51",
                          "#edddbe", "#b5e8ec", "#515c6a", "#92654b",
                          "#de8651", "#c9c3b1", "#78b56a", "#ae7344")
                page = slot//6
                shown = materials[6*page:6*page+6]
                start_x = sw//2-55*len(shown)
                for i,mat in enumerate(shown):
                    x = start_x+110*i
                    active = mat==materials[slot]
                    panel((x,sh-109,105,62))
                    if active:
                        pg.draw.rect(screen,"#ffbf74",(x,sh-109,105,62),2,border_radius=7)
                    pg.draw.rect(screen,colors[mat],(x+10,sh-96,15,15),border_radius=3)
                    label(str(i+1),x+33,sh-96,"#a7c1be")
                    label("+" if args.creative else str(game.slots[mat]),x+73,sh-96,
                          "#ffbf74" if active else "white")
                    label(PALETTE[mat],x+10,sh-74)
                panel((sw//2-328,sh-42,656,32))
                label("WASD  Move    Space  Jump    L/R  Dig / Build    Q  More    P  Pause    Tab  Cursor"
                      if captured else "Click to look    ·    Left to dig    ·    Right to build    ·    Esc exits" if args.creative
                      else "Click to look    ·    Hold left to gather    ·    Right to build    ·    Esc exits",sw//2-314,sh-34)
                panel((16,91,275,62))
                label("CREATIVE" if args.creative else "QUARRY TOOL" if game.slots[0]
                      else "C    Tool   2 stone + 1 wood",30,102,"#ffbf74")
                label(notice,30,128,"#c4e4dc")
                before_flip = now()
                pg.display.flip()
                if args.pacing:
                    flipped = now()
                    if pg.display.get_driver() in ("dummy","offscreen"):
                        raise RuntimeError("Window backend required")
                    profile.append(dict(gpu_pack_ns=metal.gpu_ns.value if metal else None,model_ticks=tick,workers=view.info[4],begin=stamp,
                        raster_ns=raster_end-start,ui_pack_ns=before_flip-raster_end,
                        flip_ns=flipped-before_flip,total_ns=flipped-stamp,returned=flipped))
                    if len(profile)==args.frames:
                        intervals = sorted(b["returned"]-a["returned"] for a,b in zip(profile,profile[1:]))
                        report = dict(packer="metal-mps" if metal else "blood-cpu",sdk=RELEASE,host=platform.platform(),driver=pg.display.get_driver(),
                            window=screen.get_size(),raster=[view.w,view.h],rows=profile,
                            lib_sha256=digest(next((ROOT/"lib").glob("libvloodx.*")).read_bytes()),
                            rate=(len(intervals)*1e9)/sum(intervals),
                            p95_ms=intervals[math.ceil(.95*len(intervals))-1]/1e6,
                            under_budget=sum(ns*120<=10**9 for ns in intervals))
                        with Path(args.pacing).open("x") as f:
                            json.dump(report,f,indent=2)
                        print({k:v for k,v in report.items() if k!="rows"})
                        return
                if args.snapshot:
                    pg.image.save(screen,args.snapshot)
                    return
                clock.tick(120)
    finally:
        pg.quit()


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--width",type=int,default=480)
    p.add_argument("--height",type=int,default=270)
    p.add_argument("--frames",type=int,default=60)
    p.add_argument("--metal-pack",metavar="DYLIB",help="strict optional Metal color packing on macOS")
    p.add_argument("--creative",action="store_true",help="instant edits and unlimited materials")
    p.add_argument("--save",type=Path,help="trusted .tide world to load and save with F5")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--trace")
    mode.add_argument("--snapshot")
    mode.add_argument("--pacing")
    args = p.parse_args()
    if not (96<=args.width<=1920 and 96<=args.height<=1080 and 4<=args.frames<=3600):
        p.error("Use 96..1920 × 96..1080, 4..3600 frames")
    if args.save and (args.save.suffix!=".tide" or args.trace or args.snapshot or args.pacing):
        p.error("Use --save NAME.tide for interactive play only")
    if args.trace and args.metal_pack:
        p.error("--trace does not present frames")
    benchmark(args) if args.trace else play(args)

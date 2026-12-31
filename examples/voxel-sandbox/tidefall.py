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
            from interface import Menu, hud
            from controls import Controls, Feedback
            controls=Controls()
            clock=pg.time.Clock()
            hz=world.hz(world.handle)
            if hz!=30:
                raise RuntimeError("Unexpected Vloodx model rate")
            interactive=not args.pacing and not args.snapshot
            surface=None
            sound=Feedback(controller) if interactive else None
            stride=0.0
            playing=not interactive
            creative=args.creative
            slot=tick=substep=debt=0
            hit=None
            mining=jump=debug=False
            tap=None
            notice=""
            expires=0
            game=Expedition(player,view,creative)
            materials=[m for m in PALETTE if creative or m!=3]
            view.yaw,view.pitch=.22,-.04

            def message(value):
                nonlocal notice,expires
                notice=value
                expires=now()+1800000000

            def grab(active):
                controls.reset()
                pg.event.set_grab(active)
                pg.mouse.set_visible(not active)
                pg.mouse.get_rel()
                pg.event.clear(pg.MOUSEMOTION)

            def write_save():
                nonlocal last
                try:
                    save(args.save,game,slot,tick,substep)
                    message("Saved   /   "+args.save.name)
                except OSError as error:
                    message("Save failed")
                    print(f"Save failed: {error}")
                last=now()

            def open_menu(initial):
                grab(False)
                if initial:
                    outlook=View(world,args.width,args.height)
                    outlook.pos=(3,2,5)
                    outlook.yaw,outlook.pitch=.58,-.25
                    backing=pg.image.frombuffer(controller.bgra(outlook.frame()),(args.width,args.height),"BGRA")
                    backing.set_alpha(None)
                    items=[("new","Play expedition"),("creative","Creative coast")]
                    if args.creative:
                        items.reverse()
                    if args.save.exists():
                        items.insert(0,("load","Continue journey"))
                    caption="Hunt three lost crystals along the coast."
                else:
                    backing=surface if surface is not None else screen.copy()
                    items=[("resume","Resume"),("save","Save journey")]
                    caption="Paused   /   "+("Creative" if game.creative else "Expedition")
                items.extend([("help","Controls"),("quit","Quit")])
                return Menu(backing,items,caption)

            if interactive and not args.save:
                folder=Path.home()/".local"/"share"/"tidefall"
                folder.mkdir(parents=True,exist_ok=True)
                args.save=folder/("creative.tide" if creative else "island.tide")
            menu=open_menu(True) if interactive else None
            started=last=now()
            while True:
                if menu:
                    action=None
                    for event in controls.events(True):
                        result=menu.event(event,screen)
                        if result=="quit":return
                        if result and not action:action=result
                    if action=="help":
                        menu.help=True
                    elif action=="save":
                        write_save()
                        menu.items[1]=("save",notice)
                    elif action:
                        if not playing:
                            if action=="load":
                                # The archive owns the game mode. Never resume a
                                # finite inventory as an unlimited one by accident.
                                import zipfile
                                with zipfile.ZipFile(args.save) as archive:
                                    if archive.getinfo("journey.json").file_size>4096:
                                        raise ValueError("Invalid journey")
                                    game.creative=json.loads(archive.read("journey.json"))["creative"]
                                slot,tick,substep=restore(args.save,game)
                            else:
                                game.creative=action=="creative"
                                if args.save.exists():
                                    # A fresh game never replaces the previous save.
                                    args.save=args.save.with_name(f"{args.save.stem}-{now()}.tide")
                            materials=[m for m in PALETTE if game.creative or m!=3]
                            if slot>=len(materials):
                                raise ValueError("Invalid selection")
                            playing=True
                        menu=None
                        sound.play(2)
                        grab(True)
                        message("WASD   Move     E   Gather     F   Build     Esc   Menu")
                        last=now()
                        debt=0
                        continue
                    menu.draw(screen)
                    pg.display.flip()
                    clock.tick(24 if pg.key.get_focused() else 6)
                    continue
                stamp=now()
                delta=stamp-last
                last=stamp
                debt+=delta*120
                place=dig=False
                for e in controls.events(False):
                    if e.type==pg.QUIT:return
                    if interactive and (e.type==pg.WINDOWFOCUSLOST or
                            (e.type==pg.KEYDOWN and e.key in (pg.K_ESCAPE,pg.K_TAB,pg.K_p))):
                        mining=jump=False
                        tap=None
                        game.cancel()
                        menu=open_menu(False)
                        break
                    if e.type==pg.KEYDOWN:
                        if e.key==pg.K_SPACE:jump=True
                        if e.key==pg.K_F3:debug=not debug
                        if interactive and e.key in (pg.K_F5,pg.K_k):write_save()
                        if e.key==pg.K_c:
                            crafted=game.craft()
                            if sound and crafted=="Quarry tool made":sound.play(3)
                            message(crafted)
                        if e.key==pg.K_q:slot=6 if slot<6 else 0
                        if e.key==pg.K_LEFTBRACKET:slot=(slot-1)%len(materials)
                        if e.key==pg.K_RIGHTBRACKET:slot=(slot+1)%len(materials)
                        if pg.K_1<=e.key<=pg.K_6:
                            slot=min(len(materials)-1,(slot//6)*6+e.key-pg.K_1)
                        if e.key==pg.K_e:dig=True
                        if e.key==pg.K_f:place=True
                    if e.type==pg.MOUSEWHEEL:
                        slot=(slot-e.y)%len(materials)
                    if e.type==pg.MOUSEBUTTONUP and e.button==1:mining=False
                    if e.type==pg.MOUSEBUTTONDOWN:
                        if e.button==1:mining=dig=True
                        if e.button==3:place=True
                if menu:continue
                forward,right,sprint=controls.sample(view,delta/1e9)
                norm=max(1,math.hypot(forward,right))
                if args.pacing:
                    view.yaw=-.58+(stamp-started)*.6/1e9
                    view.pitch=-.12
                ca,sa=math.cos(view.yaw),math.sin(view.yaw)
                grounded=player.body[6]
                old_pos=tuple(player.body[:2])
                steps=min(32,debt//10**9)
                for _ in range(steps):
                    if substep==0:
                        world.tick()
                        player.refresh()
                        tick+=1
                    if not player.move((forward*ca+right*sa)/norm,
                                       (forward*sa-right*ca)/norm,jump,sprint):
                        message("Blocked")
                    jump=False
                    substep=(substep+1)%4
                    debt-=10**9
                if steps:player.prefetch()
                if sound and player.body[6]:
                    stride+=min(.5,math.dist(old_pos,player.body[:2]))
                    if not grounded or stride>=1.55:
                        sound.play(0)
                        stride=0.0
                view.pos=(player.body[0],player.body[1],player.body[2]+1.6)
                hit=view.target()
                owner=(player.key,hit[2]) if hit else None
                if dig:
                    tap=owner
                    if not hit:message("Out of reach")
                if tap!=owner:
                    tap=None
                    game.cancel()
                if place:
                    tap=None
                    placed=game.use(hit,materials[slot])
                    message(placed)
                    if sound and placed=="Placed":sound.play(2)
                    hit=view.target()
                elif (dig or tap or mining or pg.K_e in controls.held) and (dig or steps):
                    picked=world.inspect(hit[0])[0] if hit else 0
                    result=game.use(hit,ticks=steps)
                    if result!="Gathering":
                        tap=None
                        if sound and result in ("Collected","Removed"):sound.play(1)
                        if sound and result.startswith(("Quartz","Reef")):sound.play(3)
                        if result=="Collected" and picked in materials:
                            slot=materials.index(picked)
                            result="+1   "+PALETTE[picked]
                        message(result)
                        hit=view.target()
                start=now()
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
                status=(f"{ms:.1f} ms    {hz} Hz    tick {tick}    {player.key}" if debug else "")
                hud(screen,game,materials,slot,hit,notice if stamp<expires else "",status)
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
        pg.event.set_grab(False)
        pg.mouse.set_visible(True)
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

"""Experimental native open-world survey, with real edits and durable travel.

The camera is free-flight for this milestone; no player-body physics or
survival/inventory simulation is claimed. Python handles input and display.
"""
import argparse
import math
import os
from pathlib import Path
import time

from seeded_host import SeededWorld, window_at

PITCH = .5


def camera_for(position, yaw, pitch, far=45.0):
    cp = math.cos(pitch)
    return (*position, math.cos(yaw)*cp, math.sin(yaw)*cp, math.sin(pitch), 0, 0, 1, 65, .05, far)


def resident_camera(world):
    b = world.bounds
    lo = tuple(b[i]*8.0 for i in range(3))
    hi = tuple(min((b[i+3]+1)*8.0, world.size[i]*PITCH) for i in range(3))
    x, y = (lo[0]+hi[0])*.5, (lo[1]+hi[1])*.5
    z = hi[2]-.25
    # Native vertical pick locates real current ground, including edits.
    camera=(x,y,z,0,0,-1,0,1,0,60,0,max(.1,z-lo[2]))
    hit, geom=world.pick(1,1,camera,0,0)
    if hit[0]==1:
        z=max(lo[2]+.25,min(hi[2]-.25,z-geom[0]+3.0))
    return [x,y,z]


def native_player_spawn(world):
    if world.player_state is not None:
        if world.player_probe(world.player_state[:3]) != 1:
            raise RuntimeError("Saved player intersects occupied or unavailable space.")
        return world.player_state
    b=world.bounds
    lo=tuple(b[i]*8.0 for i in range(3))
    hi=tuple(min((b[i+3]+1)*8.0,world.size[i]*PITCH) for i in range(3))
    x,y=(lo[0]+hi[0])*.5,(lo[1]+hi[1])*.5
    z=hi[2]-.25
    for dx,dy in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(2,2),(-2,-2),(2,-2),(-2,2)]:
        camera=(x+dx,y+dy,z,0,0,-1,0,1,0,60,0,max(.1,z-lo[2]))
        hit,geom=world.pick(1,1,camera,0,0)
        if hit[0]==1:
            feet=(x+dx,y+dy,z-geom[0])
            if world.player_probe(feet)==1:
                return (*feet,0.0,0.0,0.0,0.0,0.0)
    raise RuntimeError("No clear native walking position in resident terrain.")


def walking_window(size, state, dx, dy):
    # Prepare a bounded window containing the entire current native body
    # and the next intended direction. The native controller remains the
    # only authority for collision and displacement.
    lower=(min(state[0],state[0]+dx*.7)-.28,
           min(state[1],state[1]+dy*.7)-.28,
           state[2]-.6)
    upper=(max(state[0],state[0]+dx*.7)+.28,
           max(state[1],state[1]+dy*.7)+.28,
           state[2]+2.4)
    counts=tuple((n+15)//16 for n in size)
    span=(2,2,4)
    lo=[];hi=[]
    for i in range(3):
        first=max(0,min(counts[i]-1,math.floor(lower[i]/8.0)))
        last=max(0,min(counts[i]-1,math.floor(upper[i]/8.0)))
        extent=min(span[i],counts[i])
        start=max(0,min(counts[i]-extent,first-(1 if i==2 else 0)))
        if start+extent-1<last:
            start=last-extent+1
        if start>first:
            raise RuntimeError("Native body does not fit resident window.")
        lo.append(start);hi.append(start+extent-1)
    return (*lo,*hi)


def play(args):
    os.environ["PYGAME_HIDE_SUPPORT_PROMPT"]="1"
    import pygame as pg
    pg.init()
    screen=pg.display.set_mode((1152,648),pg.RESIZABLE)
    pg.display.set_caption("TIDEFALL / World survey")
    font=pg.font.Font(None,24)
    clock=pg.time.Clock()
    try:
        with SeededWorld(args.folder,seed=args.seed) as world:
            if args.walk:
                world.player_state=native_player_spawn(world)
                position=[world.player_state[0],world.player_state[1],world.player_state[2]+1.62]
            else:
                position=resident_camera(world)
            # Choose a downhill opening outlook from the pure recipe.
            # This affects only the initial camera, never physical terrain.
            def outlook(angle):
                x=max(0,min(world.size[0]-1,int(position[0]/PITCH+64*math.cos(angle))))
                y=max(0,min(world.size[1]-1,int(position[1]/PITCH+64*math.sin(angle))))
                return world.genesis_height(world.seed,*world.size,x,y)
            yaw=min((i*math.pi/4 for i in range(8)),key=outlook)
            pitch=-.14
            material=1
            pg.event.set_grab(True)
            pg.mouse.set_visible(False)
            stamp=time.monotonic_ns()
            debt=0
            phase=0
            jump_requested=False
            notice=""
            running=True
            while running:
                now=time.monotonic_ns()
                delta=now-stamp;stamp=now
                debt+=delta*(120 if args.walk else 30)
                camera=camera_for(position,yaw,pitch)
                for event in pg.event.get():
                    if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:
                        running=False
                    elif event.type==pg.MOUSEMOTION:
                        yaw+=event.rel[0]*.003
                        pitch=max(-1.45,min(1.45,pitch-event.rel[1]*.003))
                    elif event.type==pg.KEYDOWN:
                        if pg.K_1<=event.key<=pg.K_8:
                            material=event.key-pg.K_1+1
                        elif event.key==pg.K_F5:
                            world.save();notice="Saved"
                        elif args.walk and event.key==pg.K_SPACE:
                            jump_requested=True
                    elif event.type==pg.MOUSEBUTTONDOWN and event.button in (1,3):
                        camera=camera_for(position,yaw,pitch)
                        hit, normal=world.pick(args.width,args.height,camera,args.width//2,args.height//2)
                        if hit[0]==1 and normal[1]<=6:
                            point=tuple(hit[1:4])
                            if event.button==1:
                                notice="Excavated" if world.erase(point,hit[4]) else "Edit refused"
                            elif args.walk:
                                notice="Placement while walking not yet enabled"
                            else:
                                target=tuple(point[i]+int(normal[2+i]) for i in range(3))
                                if target!=point and all(v>=0 for v in target):
                                    notice="Placed" if world.put(target,material) else "Placement refused"
                        elif hit[0]==2:
                            notice="Region not loaded"
                if not running:
                    break
                keys=pg.key.get_pressed()
                if args.walk:
                    f=keys[pg.K_w]-keys[pg.K_s];r=keys[pg.K_d]-keys[pg.K_a]
                    length=max(1.0,math.hypot(f,r))
                    dx=(math.cos(yaw)*f-math.sin(yaw)*r)/length
                    dy=(math.sin(yaw)*f+math.cos(yaw)*r)/length
                    for _ in range(min(12,debt//1_000_000_000)):
                        state=world.player_state
                        # Request a neighbor before the bounded body reaches
                        # an unavailable frontier; the native step still
                        # owns collision, velocity and gravity.
                        target=walking_window(world.size,state,dx,dy)
                        if target!=world.bounds:
                            world.travel(target)
                        result=world.player_step(dx,dy,jump_requested,keys[pg.K_LSHIFT])
                        jump_requested=False
                        position=[result[0],result[1],result[2]+1.62]
                        phase+=1
                        if phase==4:
                            world.step();phase=0
                        debt-=1_000_000_000
                else:
                    # Free-flight optical navigation only. Do not alter physics
                    # or claim the camera is a colliding player character.
                    dt=min(.1,delta/1e9)
                    speed=8.0 if keys[pg.K_LSHIFT] else 3.0
                    f=keys[pg.K_w]-keys[pg.K_s];r=keys[pg.K_d]-keys[pg.K_a]
                    z=keys[pg.K_SPACE]-keys[pg.K_LCTRL]
                    length=math.sqrt(f*f+r*r+z*z)
                    if length:
                        dx=(math.cos(yaw)*f-math.sin(yaw)*r)*speed*dt/length
                        dy=(math.sin(yaw)*f+math.cos(yaw)*r)*speed*dt/length
                        dz=z*speed*dt/length
                        candidate=[max(.25,min(world.size[i]*PITCH-.25,position[i]+v)) for i,v in enumerate((dx,dy,dz))]
                        cell=tuple(int(v/PITCH) for v in candidate)
                        target=window_at(world.size,cell)
                        if target!=world.bounds:
                            world.travel(target)
                        position=candidate
                    # Explicit fixed host cadence; never consume render frames as
                    # time steps or silently discard accumulated native ticks.
                    for _ in range(min(4,debt//1_000_000_000)):
                        world.step();debt-=1_000_000_000
                camera=camera_for(position,yaw,pitch)
                before=time.monotonic_ns()
                pixels,meta=world.frame(args.width,args.height,camera)
                elapsed=(time.monotonic_ns()-before)/1e6
                image=pg.image.frombuffer(pixels,(args.width,args.height),"RGB")
                screen.blit(pg.transform.scale(image,screen.get_size()),(0,0))
                sw,sh=screen.get_size()
                pg.draw.line(screen,(255,255,255),(sw//2-7,sh//2),(sw//2+7,sh//2),1)
                pg.draw.line(screen,(255,255,255),(sw//2,sh//2-7),(sw//2,sh//2+7),1)
                lines=("TIDEFALL / WORLD SURVEY",f"{position[0]:.1f}, {position[1]:.1f}, {position[2]:.1f} m  |  tick {meta[2]}  |  {elapsed:.1f} ms",
                       f"Live {meta[3]}  /  Distant preview {meta[5]}  /  Unresolved {meta[4]}  |  pending ticks {debt//1_000_000_000}",
                       ("WASD / Shift   Walk    Space   Jump    Mouse   Look    L click   Dig    F5   Save" if args.walk else "WASD / Space / Ctrl   Fly    Mouse   Look    L/R click   Edit    F5   Save"),notice)
                y=12
                for line in lines:
                    if line:
                        text=font.render(line,True,(238,241,242),(24,31,38))
                        screen.blit(text,(12,y));y+=text.get_height()+3
                pg.display.flip()
                if args.snapshot:
                    pg.image.save(screen,args.snapshot)
                    if args.walk:
                        world.save()
                    return
                clock.tick(120)
            world.save()
    finally:
        pg.event.set_grab(False)
        pg.mouse.set_visible(True)
        pg.quit()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--folder",type=Path,required=True,help="new or existing seeded world directory")
    p.add_argument("--seed",type=int,default=849)
    p.add_argument("--width",type=int,default=320)
    p.add_argument("--height",type=int,default=180)
    p.add_argument("--snapshot",type=Path)
    p.add_argument("--walk",action="store_true",help="experimental native colliding player controller")
    args=p.parse_args()
    if not 0<=args.seed<2**64 or not 96<=args.width<=1920 or not 96<=args.height<=1080:
        p.error("Use a uint64 seed and 96..1920 by 96..1080 view")
    play(args)

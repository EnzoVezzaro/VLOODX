"""Tidefall interface. The coast behind the menu is a live SDK frame."""
from functools import lru_cache
import pygame as pg
from coast import PALETTE

INK = "#0a1d27"
IVORY = "#fff5d7"
SUN = "#ffbc56"
AQUA = "#71e7cb"
DIM = "#a4c4c9"
GLYPH = {
 'T':(31,31,4,4,4,4,4), 'I':(15,15,6,6,6,15,15),
 'D':(30,31,19,19,19,31,30), 'E':(31,31,24,30,24,31,31),
 'F':(31,31,24,30,30,24,24), 'A':(14,31,27,27,31,27,27),
 'L':(24,24,24,24,24,31,31)
}
COLORS = ("", "#9ba9b3", "#f7cd78", "#3baacc", "#d4724c", "#eddebd",
          "#b6eced", "#626778", "#a97149", "#ea834b", "#c4c3be", "#69b766", "#bd804b")

@lru_cache(maxsize=256)
def text(s, size=21, color=IVORY):
    return pg.font.Font(None,size).render(s,True,color)

def label(dst,s,x,y,size=21,color=IVORY,center=False):
    t=text(s,size,color)
    dst.blit(t,(int(x-t.get_width()/2) if center else x,y))

def slab(dst,r,fill,edge):
    x,y,w,h=r
    pg.draw.rect(dst,INK,(x,y+4,w,h),border_radius=5)
    pg.draw.rect(dst,edge,(x,y,w,h),border_radius=5)
    pg.draw.rect(dst,fill,(x+2,y+2,w-4,h-4),border_radius=4)

def title(dst,x,y):
    for off,col in ((10,INK),(6,"#a7522e"),(3,SUN),(0,IVORY)):
        for i,c in enumerate("TIDEFALL"):
            for j,row in enumerate(GLYPH[c]):
                for k in range(5):
                    if row & (16>>k):
                        pg.draw.rect(dst,col,(x+i*60+k*10,y+j*10+off,10,10))

@lru_cache(maxsize=12)
def icon(mat):
    dst=pg.Surface((40,40),pg.SRCALPHA)
    def shade(n):
        return tuple(min(255,int(k*n)) for k in pg.Color(COLORS[mat])[:3])
    for pts,n in [([(2,10),(20,1),(38,10),(20,19)],1.15),
                  ([(2,10),(20,19),(20,39),(2,30)],.91),
                  ([(38,10),(20,19),(20,39),(38,30)],.62)]:
        pg.draw.polygon(dst,shade(n),pts)
    for k in range(4):
        x=4+k*4
        y=13+k*2
        if mat in (4,9):
            pg.draw.line(dst,shade(.65),(x,y+4),(x+4,y+6),2)
            pg.draw.line(dst,shade(.65),(x,y+11),(x+4,y+13),2)
        elif mat==12:
            pg.draw.line(dst,shade(.64),(x,y),(x,y+14),2)
        else:
            pg.draw.rect(dst,shade(.76),(x,y+(mat+k*7)%12,3,3))
    return dst

class Menu:
    def __init__(self,frame,entries,caption):
        self.bg=pg.transform.scale(frame,(1152,648)).convert()
        wash=pg.Surface((1152,648),pg.SRCALPHA)
        for x in range(1152):
            a=int(239*max(0,1-(x/852)**2)+12)
            pg.draw.line(wash,(4,22,32,a),(x,0),(x,648))
        self.bg.blit(wash,(0,0))
        title(self.bg,64,95)
        pg.draw.rect(self.bg,SUN,(67,59,13,13))
        label(self.bg,"C O R A L    R E A C H",94,57,23,AQUA)
        label(self.bg,caption,67,202,25)
        self.items=entries
        self.selected=0
        self.buttons=[pg.Rect(66,265+i*65,370,52) for i in range(len(entries))]
        self.help=False

    def event(self,event,screen):
        if event.type==pg.QUIT:
            return "quit"
        if event.type==pg.KEYDOWN:
            key=event.key
            if self.help:
                if key in (pg.K_ESCAPE,pg.K_RETURN,pg.K_TAB,pg.K_SPACE):
                    self.help=False
                return
            if key==pg.K_ESCAPE:
                return "resume" if self.items[0][0]=="resume" else None
            if key in (pg.K_UP,pg.K_w,pg.K_DOWN,pg.K_s):
                self.selected=(self.selected+(-1 if key in (pg.K_UP,pg.K_w) else 1))%len(self.items)
            if key in (pg.K_RETURN,pg.K_SPACE,pg.K_KP_ENTER):
                return self.items[self.selected][0]
        if event.type in (pg.MOUSEMOTION,pg.MOUSEBUTTONDOWN):
            click=event.type==pg.MOUSEBUTTONDOWN and event.button==1
            if self.help:
                if click:self.help=False
                return
            w,h=screen.get_size()
            for i,r in enumerate(self.buttons):
                if r.collidepoint(event.pos[0]*1152/w,event.pos[1]*648/h):
                    self.selected=i
                    if click:return self.items[i][0]

    def draw(self,screen):
        out=self.bg.copy()
        for i,(action,name) in enumerate(self.items):
            r=self.buttons[i]
            on=i==self.selected
            slab(out,r,SUN if on else "#12303c","#ffe09b" if on else "#335565")
            label(out,name,r.x+21,r.y+14,29,INK if on else IVORY)
            if on:
                x,y=r.right-28,r.centery
                pg.draw.polygon(out,INK,[(x-5,y-8),(x+5,y),(x-5,y+8)])
        label(out,"W / S    Navigate       Enter    Select",68,593,21,DIM)
        if self.help:
            slab(out,(42,36,670,564),INK,"#42737a")
            label(out,"FIELD GUIDE",78,70,36,SUN)
            for i,(action,keys) in enumerate([
                ("Move / sprint","WASD / Shift     ·     Left stick / L3"),
                ("Look","Mouse / arrows     ·     Right stick"),
                ("Jump","Space     ·     A"),
                ("Gather / dig","Left click / E     ·     RT"),
                ("Build","Right click / F     ·     LT"),
                ("Choose block","1–6 / wheel / Q     ·     LB / RB"),
                ("Craft tool","C     ·     X     ·     2 stone + 1 wood"),
                ("Save expedition","K / F5     ·     Pause menu"),
                ("Pause / resume","Esc / Tab / P     ·     Start"),
                ("Performance","F3")]):
                label(out,action,80,133+i*39,23,AQUA)
                label(out,keys,285,133+i*39,23)
            label(out,"Enter or click to return",79,548,22,SUN)
        pg.transform.scale(out,screen.get_size(),screen)

def hud(screen,game,materials,slot,hit,notice,debug):
    sw,sh=screen.get_size()
    x,y=sw//2,sh//2
    if not game.creative and not debug:objective(screen,game)
    if debug:
        slab(screen,(16,14,380,35),INK,"#335565")
        label(screen,debug,26,24,19,AQUA)
    for size,col in ((4,INK),(2,IVORY)):
        for d in (-1,1):
            pg.draw.line(screen,col,(x+d*4,y),(x+d*10,y),size)
            pg.draw.line(screen,col,(x,y+d*4),(x,y+d*10),size)
    if hit and hit[3]<=6:
        name=PALETTE.get(game.player.world.inspect(hit[0])[0],"Quartz")
        label(screen,name,x+1,y+22,20,INK,True)
        label(screen,name,x,y+21,20,IVORY,True)
    if game.required:
        pg.draw.rect(screen,INK,(x-52,y+43,104,8))
        pg.draw.rect(screen,SUN,(x-50,y+45,100*game.elapsed//game.required,4))
    if notice:
        width=text(notice,22).get_width()+28
        slab(screen,(x-width//2,24,width,34),INK,"#345967")
        label(screen,notice,x,33,22,IVORY,True)
    first=slot//6*6
    shown=materials[first:first+6]
    bar=pg.Surface((len(shown)*68+6,108),pg.SRCALPHA)
    center=bar.get_width()//2
    name=PALETTE[materials[slot]]
    label(bar,name,center+1,3,23,INK,True)
    label(bar,name,center,2,23,IVORY,True)
    for i,m in enumerate(shown):
        left=4+i*68
        active=i+first==slot
        top=27 if active else 34
        slab(bar,(left,top,62,62),"#61422c" if active else "#112b36",SUN if active else "#45616a")
        bar.blit(icon(m),(left+11,top+10))
        label(bar,str(i+1),left+5,top+5,16,IVORY if active else DIM)
        if not game.creative:
            qty=str(game.slots[m])
            label(bar,qty,left+49,top+43,21,INK,True)
            label(bar,qty,left+48,top+42,21,IVORY if game.slots[m] else DIM,True)
    if sw<bar.get_width():
        bar=pg.transform.scale_by(bar,sw/bar.get_width())
    screen.blit(bar,(x-bar.get_width()//2,sh-bar.get_height()-6))


def objective(screen,game):
    import math
    from coast import RELICS
    p=game.player
    n=game.slots[13]
    x,y,z=p.body[:3]
    origin=(x+p.key[0]*24,y+p.key[1]*18)
    if n==3:
        dest="Reef complete"
        angle=None
    else:
        points=[]
        if p.key==(0,0):
            data=bytes(p.grid)
            i=data.find(b'\x19')
            while i>=0:
                key=(i%48,(i//48)%36,i//(48*36))
                points.append((key[0]*.5+.25,key[1]*.5+.25,RELICS.get(key,"Quartz")))
                i=data.find(b'\x19',i+1)
        if not points:
            points=[(12.,9.,"Coral Reach")]
        a,b,name=min(points,key=lambda t:math.hypot(t[0]-origin[0],t[1]-origin[1]))
        dx,dy=a-origin[0],b-origin[1]
        angle=game.view.yaw-math.atan2(dy,dx)
        dest=f"{name}    {math.hypot(dx,dy):.0f} m"
    slab(screen,(18,18,194,66),INK,"#345967")
    for i in range(3):
        cx=38+i*19
        pg.draw.polygon(screen,"#e3acf9" if i<n else "#4d455f",
                        [(cx,28),(cx+6,36),(cx,44),(cx-6,36)])
    label(screen,f"QUARTZ  {n}/3",92,30,17,IVORY)
    if angle is not None:
        points=[(41+math.sin(angle+a)*r,63-math.cos(angle+a)*r)
                for a,r in ((0,11),(2.45,10),(math.pi,4),(-2.45,10))]
        pg.draw.polygon(screen,AQUA,points)
    label(screen,dest,60,55,21,AQUA)

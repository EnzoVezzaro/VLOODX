"""Tidefall • Coral Reach. Original dense lattice, metres and native IDs."""
import ctypes as c
import math
from native import H

EXTENT = (48, 36, 18)
EDGE = .5
PALETTE = {1:"Stone", 2:"Sand", 3:"Water", 4:"Brick", 9:"Tile", 12:"Wood",
           5:"Stucco", 6:"Glass", 7:"Road", 8:"Soil", 10:"Concrete", 11:"Leaves"}


RELICS = {(16,15,6): "Market", (25,4,7): "Pier", (38,34,11): "Headland"}


def blueprint(sector):
    # Terrain authoring only. Discard the blueprint once sent to Blood.
    from random import Random
    rng = Random(str(sector))
    home = sector==(0,0)
    phase = 0 if home else rng.random()*math.tau
    blocks = {}
    def fill(x,y,z,w,d,h,m):
        for i in range(x,x+w):
            for j in range(y,y+d):
                for k in range(z,z+h):
                    blocks[i,j,k] = m
    for x in range(48):
        for y in range(36):
            bank = 8 + round(2*math.sin(x*.28+phase))
            height = 2 if y < bank else 4
            if y >= 29:
                height += max(0,round((y-29)*(.95+.45*math.cos(x*.4+phase))))
            fill(x,y,0,1,1,height,1)
            if y < bank:
                fill(x,y,2,1,1,2,3)
            elif y <= bank+1:
                blocks[x,y,3] = 2
    lots = [(9,20,7),(21,19,9),(34,21,8),(36,11,6)]
    if not home:
        # Vary the footprints while leaving room for a path and an overhang.
        lots = [(x+rng.randint(-1,1),y,rng.randint(5,n))
                for x,y,n in lots if rng.random()>.22]
    for x,y,length in lots:
        for i in range(length):
            for j in range(6):
                if i in (0,length-1) or j in (0,5):
                    for k in range(6):
                        if j == 0 and i == length//2 and k<4:
                            continue
                        blocks[x+i,y+j,4+k] = (12 if i in (0,length-1) or k==5
                            else 6 if k in (2,3) and i in (1,length-2) else 5)
        for j in range(-1,7):
            rise = min(j+1,6-j)
            fill(x-1,y+j,10+max(0,rise-1),length+2,1,1+(rise>0),9)
        for i in (0,length-1):
            fill(x+i,y-2,4,1,1,5,12)
        fill(x,y-2,9,length,2,1,12)
    for x,y,h in [(5,11,7),(17,10,8),(30,12,6),(33,26,7),(44,16,8),(4,25,9)]:
        if not home:
            h = rng.randint(5,10)
        # Root palms in the mineral layer, through any loose sand or water.
        fill(x,y,2,1,1,h+2,12)
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)]:
            for i in range(1,4):
                if dx and dy:
                    blocks[x+i*dx,y+(i-1)*dy,4+h] = 11
                blocks[x+i*dx,y+i*dy,4+h] = 11
                if i==3:
                    blocks[x+i*dx,y+i*dy,3+h] = 11
        blocks[x,y,4+h] = 12
    fill(23,2,4,4,12,1,12)
    for x in (23,26):
        for y in (2,5,8):
            fill(x,y,2,1,1,4,12)
    # An exposed sand sample for the first excavation.
    fill(11,15,4,2,2,2,4)
    fill(11,15,6,2,2,1,2)
    # The coast has a raised crossing to the south and a north pass.
    # Keep streets clear at foot and head height in every district.
    for x in range(48):
        for y in range(36):
            if 26<=y<=28 or 30<=x<=32:
                for k in range(18):
                    if k<4:
                        blocks[x,y,k] = 7 if k==3 else 1
                    elif k<10 or y>=29:
                        blocks.pop((x,y,k),None)
    if home:
        # Open harbour market with a stepped, striped canopy.
        for x in (13,19):
            for y in (11,15):
                fill(x,y,4,1,1,5,12)
        for i in range(9):
            for j in range(6):
                fill(12+i,10+j,9+min(j,5-j)//2,1,1,1,9 if i%3 else 10)
        fill(14,15,4,5,1,2,12)
        # Wharf signal tower. Keep its west side open to the jetty.
        for level,radius,mat in [(0,2,1),(1,2,1),(2,1,10),(3,1,10),
                                 (4,1,9),(5,1,9),(6,1,10),(7,1,10),
                                 (8,2,12),(9,1,6),(10,1,6),(11,2,9),
                                 (12,1,9),(13,0,12)]:
            fill(35-radius,3-radius,2+level,1+2*radius,1+2*radius,1,mat)
        # A path to the headland, clear of the north/south transit lane.
        for i in range(6):
            for j in range(3):
                x,y=37+j,29+i
                for k in range(4,18):
                    if k<=4+i:
                        blocks[x,y,k]=1 if k<4+i else 8
                    else:
                        blocks.pop((x,y,k),None)
        fill(25,4,5,1,1,2,10)
        fill(38,34,10,1,1,1,12)
        for point in RELICS:
            blocks[point]=25
    if not home:
        for point,m in list(blocks.items()):
            if m==5:
                blocks[point]=[5,4,10][(sector[0]+sector[1])%3]

    return sorted(blocks.items(),key=lambda item:item[0][2])


def author(world, sector=(0,0)):
    world.call(world.configure, 5000, 9810)
    blocks = blueprint(sector)
    for point,m in blocks:
        world.put(point,m)
    return len(blocks)


class View:
    def __init__(self, world, width, height):
        self.world = world
        self.w,self.h = width,height
        self.words = (H*(width*height*5))()
        self.info = (H*5)()
        self.pos = (3.25,6.2,3.65)
        self.yaw,self.pitch = .55,-.22

    def camera(self):
        a,b = self.yaw,self.pitch
        return (c.c_double*12)(*self.pos,math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),
                               math.sin(b),0,0,1,67,.01,40)

    def frame(self):
        w = self.world
        if w.render(w.handle,self.w,self.h,self.camera(),12,3,self.words,len(self.words),
                    self.info,5) != len(self.words) or self.info[2]!=w.time(w.handle):
            raise RuntimeError("Native frame rejected or stale")
        return self.words

    def target(self):
        w = self.world
        hit,loc = (H*2)(),(c.c_double*8)()
        result = w.pick(w.handle,self.w,self.h,self.camera(),12,3,self.w//2,self.h//2,
                        hit,2,loc,8)
        if result==1:
            return None
        if result!=2:
            raise RuntimeError("Camera rejected")
        cell = tuple(math.floor((p-n*1e-6)/EDGE) for p,n in zip(loc[2:5],loc[5:]))
        # A Q8 vertical hit can be in the adjacent bin. Only the SDK's
        # original stable identity may receive this edit.
        x,y,z = cell
        cell = next((p for p in ((x,y,z),(x,y,z+1),(x,y,z-1))
                     if inside(p) and w.inspect(p)==(hit[1],hit[0])), None)
        if cell is None:
            return None
        face = tuple(i+int(n) for i,n in zip(cell,loc[5:]))
        return cell,face,hit[0],loc[1]

    def edit(self, expected, material=0):
        current = self.target()
        if not current or current!=expected or current[3]>6:
            return False
        cell,face,_,_ = current
        if material:
            if (material not in PALETTE or not inside(face) or self.world.inspect(face)[0]
                    or face==tuple(math.floor(p/EDGE) for p in self.pos)):
                return False
            self.world.put(face,material)
        elif cell[2]:
            self.world.erase(cell)
        else:
            return False
        return True

    def fly(self,forward,right,up,dt):
        # Optical navigation only. Bound each sample to less than one voxel.
        a = self.yaw
        delta = (math.cos(a)*forward+math.sin(a)*right,
                 math.sin(a)*forward-math.cos(a)*right,up)
        for i,d in enumerate(delta):
            if not d:
                continue
            pos = list(self.pos)
            pos[i] += d*min(.1,dt)*3
            cell = tuple(math.floor(p/EDGE) for p in pos)
            if inside(cell) and not self.world.inspect(cell)[0]:
                self.pos = tuple(pos)


def inside(cell):
    return all(0<=i<n for i,n in zip(cell,EXTENT))

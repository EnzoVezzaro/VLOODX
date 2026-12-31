"""One active Blood world. Cold sectors are native checkpoints, never Python voxels."""
import ctypes as c
import math
from pathlib import Path
import sys
import shutil
import zlib
from coast import EXTENT, author, blueprint
from native import H

U = c.c_uint32
D = c.c_double
B = c.c_uint8
Plane = B * math.prod(EXTENT)


class Controller:
    def __init__(self):
        self.lib = c.CDLL(str(Path(__file__).with_name(
            "libtide.dylib" if sys.platform=="darwin" else "libtide.so")))
        def bind(name,*args):
            f = getattr(self.lib,name)
            f.argtypes,f.restype = args,U
            return f
        self.bag = bind("tide_bag",c.POINTER(U),c.c_size_t,U,U)
        self.work = bind("tide_work",U,U)
        self.travel = bind("tide_travel",c.POINTER(B),c.c_size_t,c.POINTER(D),c.c_size_t,D,D,U,U)
        self.step = bind("tide_step",c.POINTER(B),c.c_size_t,c.POINTER(D),c.c_size_t,D,D,U)
        self.clear = bind("tide_clear",c.POINTER(B),c.c_size_t,D,D,D)
        self.pack = bind("tide_rgb",c.POINTER(H),c.c_size_t,c.POINTER(B),c.c_size_t)
        self.opaque = bind("tide_opaque",c.POINTER(H),c.c_size_t,c.POINTER(U),c.c_size_t)
        self.rgb = bytearray()
        self.desktop = (U*0)()
        self.lib.blood_thread_leave.restype = None

    def __enter__(self):
        if self.lib.blood_thread_enter()!=0:
            raise RuntimeError("Controller registration failed")
        return self

    def __exit__(self,*exc):
        self.lib.blood_thread_leave()

    def bgra(self,words):
        n = len(words)//5
        if len(self.desktop)!=n:
            self.desktop = (U*n)()
        if not self.opaque(words,len(words),self.desktop,n):
            raise RuntimeError("Desktop size mismatch")
        return self.desktop

    def pixels(self,words):
        n = len(words)//5*3
        if len(self.rgb)!=n:
            self.rgb = bytearray(n)
        if not self.pack(words,len(words),(B*n).from_buffer(self.rgb),n):
            raise RuntimeError("RGB size mismatch")
        return self.rgb


class Journey:
    def __init__(self,world,controller,directory):
        self.world,self.native,self.root = world,controller,Path(directory)
        self.key = (0,0)
        self.body = (D*7)(4.25,7.25,2.0,0,0,0,0)
        self.grid = Plane()
        self.loads = 0
        self.pending = None
        self.refresh()

    def refresh(self):
        if self.world.plane(self.world.handle,self.grid,len(self.grid))!=len(self.grid):
            raise RuntimeError("Missing material plane")

    def path(self,key):
        return self.root/f"{key[0]}_{key[1]}.vxz"

    def prefetch(self):
        # Stage only the nearest approaching, unvisited district. All SDK calls
        # stay on the registered thread. Partial geometry is never selectable.
        w = self.world
        for axis in (0,1):
            pos,vel = self.body[axis],self.body[axis+3]
            if abs(vel)<.1 or (pos if vel<0 else EXTENT[axis]*.5-pos)>3:
                continue
            key = list(self.key)
            key[axis] += 1 if vel>0 else -1
            key = tuple(key)
            if key in w.resident or self.path(key).exists():
                continue
            if w.staging and self.pending[0]!=key:
                if w.destroy(w.staging)!=1:
                    raise RuntimeError("Abandoned staging")
                w.staging = 0
            if not w.staging:
                blocks = blueprint(key)
                w.staging = w.create(*EXTENT)
                if not w.staging or w.configure(w.staging,5000,9810)!=1:
                    raise RuntimeError("Staging allocation")
                self.pending = (key,iter(blocks))
            if self.pending[0]==key:
                self.upload(512)
            return

    def upload(self,budget):
        w = self.world
        for _ in range(budget):
            pair = next(self.pending[1],None)
            if pair is None:
                return
            point,mat = pair
            if w.place(w.staging,*point,mat)!=1:
                raise RuntimeError("Staging upload")

    def prepare(self,key):
        """Stage a neighbour without stepping it. One spare native slot."""
        w = self.world
        if key==self.key or key in w.resident:
            return
        old = w.handle
        candidate = 0
        try:
            dest = self.path(key)
            if w.staging and self.pending[0]!=key:
                if w.destroy(w.staging)!=1:
                    raise RuntimeError("Unrelated staging")
                w.staging = 0
            staged = bool(w.staging)
            if staged:
                self.upload(len(self.grid))
                candidate,w.staging = w.staging,0
                self.pending = None
            elif dest.exists():
                packet = zlib.decompress(dest.read_bytes())
                candidate = w.load(packet,len(packet))
            else:
                candidate = w.create(*EXTENT)
            if not candidate:
                raise RuntimeError("Rejected district")
            if not staged and not dest.exists():
                w.handle = candidate
                author(w,key)
            if w.resident:
                cold,handle = next(iter(w.resident.items()))
                w.handle = handle
                data = zlib.compress(w.checkpoint(),1)
                if shutil.disk_usage(self.root).free < len(data)+128*1024*1024:
                    raise RuntimeError("Insufficient space for safe eviction")
                temp = self.path(cold).with_suffix(".tmp")
                temp.write_bytes(data)
                temp.replace(self.path(cold))
                w.call(w.destroy)
                del w.resident[cold]
            w.resident[key] = candidate
            candidate = 0
        finally:
            w.handle = old
            if candidate:
                w.destroy(candidate)

    def crossing(self,axis,sign):
        w = self.world
        key = list(self.key)
        key[axis] += sign
        key = tuple(key)
        self.prepare(key)
        candidate = w.resident[key]
        plane = Plane()
        if w.plane(candidate,plane,len(plane))!=len(plane):
            raise RuntimeError("Invalid district")
        pos = list(self.body[:3])
        pos[axis] = .30 if sign>0 else EXTENT[axis]*.5-.30
        if not self.native.clear(plane,len(plane),*pos):
            return False
        w.resident[self.key] = w.handle
        w.handle = w.resident.pop(key)
        self.grid,self.key = plane,key
        self.body[axis] = pos[axis]
        self.loads += 1
        return True

    def move(self,dx,dy,jump,sprint=False):
        if not self.native.travel(self.grid,len(self.grid),self.body,7,dx,dy,int(jump),int(sprint)):
            # A moving solid can occupy the previous box. Stop instead of
            # allowing a character to phase through the obstacle.
            return False
        for axis,d in enumerate((dx,dy)):
            if ((d>0 and self.body[axis]>=EXTENT[axis]*.5-.280001) or
                    (d<0 and self.body[axis]<=.280001)):
                return self.crossing(axis,1 if d>0 else -1)
        return True

    def overlaps(self,point):
        x,y,z = self.body[:3]
        return all(a<(i+1)*.5 and b>i*.5 for a,b,i in
                   zip((x-.28,y-.28,z),(x+.28,y+.28,z+1.8),point))

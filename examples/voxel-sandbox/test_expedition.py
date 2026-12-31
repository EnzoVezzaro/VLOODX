import tempfile
import unittest
from pathlib import Path

from coast import EXTENT, View
from journey import Controller, Journey
from native import World
from expedition import Expedition, save, restore


class Field(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.world = self.enterContext(World(EXTENT))
        w = self.world
        w.call(w.configure, 5000, 9810)
        for x in range(2, 12):
            for y in range(12, 16):
                for z in range(4):
                    w.put((x, y, z), 1)
        for x, m in ((9, 1), (10, 12), (11, 1)):
            w.put((x, 14, 4), m)
        self.v = View(w, 193, 109)
        self.v.pos, self.v.yaw, self.v.pitch = (3.1, 7.25, 2.25), 0, 0
        self.p = Journey(w, self.enterContext(Controller()), self.root)
        self.p.body[0] = 3.1
        self.game = Expedition(self.p, self.v)

    def test_gather_place_and_cancel(self):
        game, hit = self.game, self.v.target()
        self.assertEqual(game.use(hit, 1), "Empty slot")
        self.assertEqual(game.use(hit, ticks=83), "Gathering")
        game.cancel()
        self.assertEqual(game.use(hit, ticks=1), "Gathering")
        self.assertEqual(game.use(hit, ticks=83), "Collected")
        self.assertEqual(game.use(hit, ticks=84), "Blocked")
        self.assertEqual(game.slots[1], 1)
        self.assertEqual(game.use(self.v.target(), 1), "Placed")
        self.assertEqual(game.slots[1], 0)
        self.assertNotEqual(self.v.target()[2], hit[2])

    def test_tool_and_archive(self):
        game = self.game
        for _ in range(3):
            self.assertEqual(game.use(self.v.target(), ticks=84), "Collected")
        self.assertEqual(game.craft(), "Quarry tool made")
        self.assertEqual(list(game.slots), [1]+[0]*13)
        self.p.prepare((1,0))
        before = self.world.checkpoint()
        path = self.root/"walk.tide"
        save(path, game, 3, 19, 2)
        with World(EXTENT) as fresh, tempfile.TemporaryDirectory() as cache:
            p = Journey(fresh, self.p.native, cache)
            restored = Expedition(p, View(fresh, 193, 109))
            self.assertEqual(restore(path, restored), (3,19,2))
            self.assertEqual(fresh.checkpoint(), before)
            self.assertEqual(list(restored.slots), list(game.slots))
            self.assertTrue(p.path((1,0)).exists())
            p.prepare((1,0))
            self.assertTrue(fresh.resident[(1,0)])

    def test_creative_and_full_stack(self):
        game = self.game
        game.slots[1] = 99
        hit = self.v.target()
        self.assertEqual(game.use(hit, ticks=84), "Stack full")
        self.assertEqual(self.v.target(), hit)
        game.creative = True
        self.assertEqual(game.use(hit), "Removed")
        self.assertEqual(game.use(self.v.target(), 4), "Placed")
        self.assertEqual(game.slots[4], 0)


class Quest(unittest.TestCase):
    def test_reachable_native_quartz_and_tool(self):
        import math
        from coast import author, RELICS
        with World(EXTENT) as w, Controller() as c, tempfile.TemporaryDirectory() as cache:
            author(w)
            for _ in range(120):
                w.tick()
            p = Journey(w, c, cache)
            v = View(w, 193, 109)
            game = Expedition(p, v)
            feet = [(8.25,8.5,2.), (12.75,3.25,3.), (19.25,16.25,4.5)]
            for point, pos in zip(RELICS, feet):
                x,y,z = pos
                self.assertTrue(c.clear(p.grid, len(p.grid), x,y,z))
                self.assertFalse(c.clear(p.grid, len(p.grid), x,y,z-.001))
                p.body[:3] = pos
                v.pos = (x,y,z+1.6)
                dx,dy,dz = [i*.5+.25-a for i,a in zip(point,v.pos)]
                v.yaw, v.pitch = math.atan2(dy,dx), math.atan2(dz,math.hypot(dx,dy))
                hit = v.target()
                self.assertEqual(hit[0], point)
                self.assertEqual(v.frame()[(54*193+96)*5+1], hit[2])
                game.use(hit, ticks=30)
                self.assertEqual(w.inspect(point), (0,0))
            self.assertEqual((game.slots[13],game.slots[0]), (3,1))

    def test_idle_spawn_then_run_and_jump(self):
        from coast import author
        with World(EXTENT) as w, Controller() as c, tempfile.TemporaryDirectory() as cache:
            author(w)
            p = Journey(w,c,cache)
            leaf = w.inspect((8,14,10))
            self.assertEqual(leaf[0],11)
            for _ in range(120):
                w.tick()
                p.refresh()
                self.assertTrue(c.clear(p.grid,len(p.grid),*p.body[:3]))
            self.assertEqual(w.inspect((8,14,10)),leaf)
            self.assertTrue(p.move(-1,0,True,True))
            self.assertGreater(p.body[2],2.)
            for _ in range(32):
                self.assertTrue(p.move(-1,0,False,True))
            self.assertLess(p.body[0],4.)
            self.assertEqual(p.body[3],-6.)

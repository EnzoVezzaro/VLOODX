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
        self.assertEqual(list(game.slots), [1]+[0]*12)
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

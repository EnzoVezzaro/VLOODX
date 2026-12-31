import unittest
from coast import View, EXTENT
from native import LOCAL, World


class AirPick(unittest.TestCase):
    @unittest.skipUnless(LOCAL, "requires local SDK with metric grain integration")
    def test_stable_owner_across_bin(self):
        with World(EXTENT) as world:
            world.call(world.configure, 5000, 9810)
            owner = (2, 3, 11)
            world.put(owner, 2)
            grain = world.inspect(owner)
            for _ in range(5):
                world.tick()
            view = View(world, 193, 109)
            view.pos, view.yaw, view.pitch = (.1, 1.75, 5.46), 0, 0
            sample = view.frame()[(54*193+96)*5+1]
            self.assertEqual(sample, grain[1])
            target = view.target()
            self.assertEqual(target[0], owner)
            self.assertEqual(target[2], grain[1])
            self.assertTrue(view.edit(target))
            self.assertEqual(world.inspect(owner), (0, 0))
            self.assertFalse(view.edit(target))

    @unittest.skipUnless(LOCAL, "requires local SDK with metric grain integration")
    def test_metric_drop_across_scales_and_midair_restore(self):
        for edge in (2500, 5000, 10000):
            for gravity in (1620, 9810, 16000):
                with self.subTest(edge=edge, gravity=gravity):
                    self.check_drop(edge, gravity)

    def check_drop(self, edge, gravity):
        height = 50000 // edge
        with World((10, 6, height + 4)) as w:
            w.call(w.configure, edge, gravity)
            hz = w.hz(w.handle)
            for x in range(10):
                for y in range(6):
                    w.put((x, y, 0), 1)
            for _ in range(7):
                w.tick()
            columns = (2, 5, 8)
            for x, material in zip(columns, (1, 2, 4)):
                w.put((x, 3, height + 1), material)
            owners = [w.inspect((x, 3, height + 1)) for x in columns]
            for _ in range(6):
                w.tick()
            snapshot = w.checkpoint()
            w.staging = w.load(snapshot, len(snapshot))
            self.assertTrue(w.staging)
            for tick in range(7, 4*hz):
                w.tick()
                self.assertEqual(w.advance(w.staging, 1), 1)
                floor = [w.inspect((x, 3, 1)) for x in columns]
                if any(material for material, _ in floor):
                    self.assertEqual(floor, owners)
                    self.assertLess(abs(tick / hz - (10000 / gravity)**.5), 1 / hz)
                    expected = w.checkpoint()
                    w.handle, w.staging = w.staging, w.handle
                    self.assertEqual(w.checkpoint(), expected)
                    return
            self.fail("No ground contact within four model seconds")

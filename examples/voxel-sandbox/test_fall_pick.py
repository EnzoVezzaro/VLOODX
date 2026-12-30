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

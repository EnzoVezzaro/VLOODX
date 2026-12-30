from itertools import product
from time import monotonic_ns, sleep
import unittest

from game import Clock, Sandbox, SIZE, SAND, STONE, OCHRE, WATER, region
from native import World
from stdio_world import AgentWorld


def observations(world):
    return {p: world.inspect(p) for p in product(*map(range, SIZE))}


def water(cells):
    return {identity: p for p, (mat, identity) in cells.items() if mat == WATER}


class TestGame(unittest.TestCase):
    def test_contact(self):
        with World() as world:
            for x,y in product(range(3), repeat=2):
                world.put((x,y,0), STONE)
            world.put((1,1,5), SAND)
            grain = world.inspect((1,1,5))
            for _ in range(5):
                world.tick()
            self.assertEqual(world.inspect((1,1,1)), grain)
            world.erase((1,1,1))
            world.put((1,1,1), SAND)
            self.assertNotEqual(world.inspect((1,1,1)), grain)

    def test_no_input(self):
        with World() as world:
            world.put((1,1,5), SAND)
            clock = Clock(world)
            deadline = monotonic_ns() + 2_000_000_000
            while clock.ticks < 5 and monotonic_ns() < deadline:
                clock.pump()
                sleep(.002)
            self.assertEqual(world.inspect((1,1,0))[0], SAND)

    def test_bounded_backlog(self):
        with World() as world:
            now = 0
            clock = Clock(world, lambda: now)
            now += 20 * clock.interval
            clock.pump()
            clock.pump()
            self.assertEqual((clock.ticks, clock.dropped), (5, 15))

    def exercise(self, port):
        with port() as world:
            game = Sandbox(world)
            before = water(observations(world))
            self.assertEqual(len(before), 24)
            self.assertFalse(game.craft())
            self.assertFalse(game.collect((1,3,1), 0))
            with self.assertRaises(ValueError):
                game.place((-1,0,0), SAND)
            self.assertEqual(len({region((x,0,0)) for x in range(18)}), 3)
            for x in (1,7,13):
                for i in (x,x+1):
                    p = (i,3,1)
                    ident = world.inspect(p)[1]
                    self.assertTrue(game.collect(p, ident))
                    self.assertFalse(game.collect(p, ident))
                self.assertTrue(game.craft())
                self.assertTrue(game.place((x,3,1), OCHRE))
                self.assertFalse(game.place((x,3,1), OCHRE))
                self.assertTrue(game.place((x+1,3,1), OCHRE))
            self.assertFalse(any(game.bag.values()))
            for _ in range(12):
                world.tick()
            cells = observations(world)
            self.assertEqual(before.keys(), water(cells).keys())
            self.assertNotEqual(before, water(cells))
            self.assertEqual(sum(m == OCHRE for m,_ in cells.values()), 6)
            return cells

    def test_external_mcp(self):
        self.assertEqual(self.exercise(World), self.exercise(AgentWorld))


if __name__ == "__main__":
    unittest.main()

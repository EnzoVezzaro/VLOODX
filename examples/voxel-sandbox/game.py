"""Original coast and inventory. World port v1 owns every physical cell."""
from itertools import product
from time import monotonic_ns

from native import SIZE

REGIONS = ("Salt Steps", "Blue Cut", "Lantern Ridge")
STONE, SAND, WATER, OCHRE = range(1, 5)
SLOTS = (STONE, SAND, WATER, OCHRE)


def terrain():
    for x, y in product(range(SIZE[0]), range(SIZE[1])):
        height = 1
        if y in (0, 7):
            height += 1 + (x * 7 + y) % 3
        elif x >= 12 and y > 4:
            height += x % 3 + 1
        elif x < 6 and y < 3:
            height += 1
        for z in range(height):
            yield (x, y, z), STONE
    for x in (1, 7, 13):
        yield (x, 3, 1), SAND
        yield (x+1, 3, 1), STONE
    for x in range(6, 12):
        for z in range(1, 5):
            yield (x, 5, z), WATER


def region(point):
    if len(point) != 3 or any(type(i) is not int or not 0 <= i < n
                              for i, n in zip(point, SIZE)):
        raise ValueError("Outside resident world")
    return REGIONS[point[0] // 6]


class Sandbox:
    def __init__(self, world):
        self.world = world
        self.bag = dict.fromkeys(SLOTS, 0)
        for point, material in terrain():
            world.put(point, material)

    def collect(self, point, expected_id):
        region(point)
        mat, ident = self.world.inspect(point)
        if not point[2] or not ident or ident != expected_id or mat not in self.bag:
            return False
        self.world.erase(point)
        self.bag[mat] += 1
        return True

    def place(self, point, material):
        region(point)
        if not self.bag.get(material) or self.world.inspect(point)[0]:
            return False
        self.world.put(point, material)
        self.bag[material] -= 1
        return True

    def craft(self):
        if not self.bag[STONE] or not self.bag[SAND]:
            return False
        self.bag[STONE] -= 1
        self.bag[SAND] -= 1
        self.bag[OCHRE] += 2
        return True


class Clock:
    """Single-thread host policy. No engine time or render-rate inference."""
    interval = 50_000_000

    def __init__(self, world, now=monotonic_ns):
        self.world = world
        self.now = now
        self.due = now() + self.interval
        self.ticks = 0
        self.dropped = 0

    def pump(self):
        count = max(0, (self.now() - self.due) // self.interval + 1)
        for _ in range(min(count, 5)):
            self.world.tick()
            self.ticks += 1
            self.due += self.interval
        skipped = max(0, count - 5)
        self.dropped += skipped
        self.due += skipped * self.interval

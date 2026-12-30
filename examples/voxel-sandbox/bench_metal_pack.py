"""Paired CPU and Metal presentation measurements, excluding native raster."""
import sys
from ctypes import sizeof, string_at
from statistics import median
from time import perf_counter_ns
from coast import author, View, EXTENT
from native import World
from journey import Controller
from metal_pack import MetalPack


def compare(path, width, height):
    with World(EXTENT) as world, Controller() as cpu, MetalPack(path, width*height) as gpu:
        author(world)
        view = View(world, width, height)
        costs = {"cpu": [], "metal": [], "command": []}
        for index in range(41):
            world.tick()
            view.yaw += .007
            words = view.frame()
            before = world.checkpoint()
            source = string_at(words, sizeof(words))
            outputs = {}
            runs = [("cpu", cpu.bgra), ("metal", gpu.bgrx)]
            for key, fn in reversed(runs) if index % 2 else runs:
                start = perf_counter_ns()
                outputs[key] = fn(words)
                costs[key].append(perf_counter_ns()-start)
            costs["command"].append(gpu.gpu_ns.value)
            assert before == world.checkpoint() and source == string_at(words, sizeof(words))
            for channel in range(3):
                expected = source[channel::40]
                for data in outputs.values():
                    assert memoryview(data).cast("B")[channel::4].tobytes() == expected
        print(width, height, "41 identical RGB frames, five-word records and checkpoints unchanged")
        for key, samples in costs.items():
            print(key, "first_ns", samples[0], "median_ns", median(samples[1:]),
                  "p95_ns", sorted(samples[1:])[37])


if __name__ == "__main__":
    compare(sys.argv[1], 480, 270)
    compare(sys.argv[1], 960, 540)

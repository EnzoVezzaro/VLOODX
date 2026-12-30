"""Supply a tiny native fixture to the optional Blood presentation target."""
from pathlib import Path
import sys
from native import World
from coast import author, EXTENT, View
from journey import Controller

if __name__=="__main__":
    path = Path(sys.argv[1])
    with World(EXTENT) as world, Controller() as controller:
        author(world)
        frame = View(world,97,99).frame()
        with path.with_suffix(".bin").open("xb") as f:
            f.write(frame)
        with path.with_suffix(".rgb").open("xb") as f:
            f.write(controller.pixels(frame))

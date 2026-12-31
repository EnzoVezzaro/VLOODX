"""Input transactions and trusted local saves. Blood owns all action rules."""
import ctypes as c
import json
import math
import os
from pathlib import Path
import tempfile
import zipfile
import zlib

from native import RELEASE

Bag = c.c_uint32 * 14


class Expedition:
    def __init__(self, player, view, creative=False):
        self.player, self.view, self.creative = player, view, creative
        self.slots = Bag()
        self.cancel()

    def cancel(self):
        self.target = None
        self.elapsed = self.required = 0

    def candidate(self, action, material):
        bag = Bag(*self.slots)
        if self.player.native.bag(bag, len(bag), action, material):
            return bag

    def craft(self):
        if self.creative or self.slots[0]:
            return "Quarry tool ready"
        bag = self.candidate(3, 0)
        if bag is None:
            return "Need 2 stone + 1 wood"
        self.cancel()
        self.slots = bag
        return "Quarry tool made"

    def use(self, hit, material=0, ticks=0):
        p, view = self.player, self.view
        if not hit or hit[3] > 6 or (not material and not hit[0][2]):
            self.cancel()
            return "Out of reach"
        mat, owner = p.world.inspect(hit[0])
        if owner != hit[2] or (material and p.overlaps(hit[1])):
            self.cancel()
            return "Blocked"
        if material:
            self.cancel()
        elif not self.creative:
            key = (p.key, owner, mat)
            if key != self.target:
                self.cancel()
                self.target = key
            self.required = p.native.work(mat, self.slots[0])
            if not self.required:
                self.cancel()
                return "Cannot gather"
            self.elapsed += ticks
            if self.elapsed < self.required:
                return "Gathering"
        self.cancel()
        if not self.creative:
            bag = self.candidate(2 if material else 1, material or mat)
            if bag is None:
                return "Empty slot" if material else "Stack full"
        if not view.edit(hit, material):
            return "Blocked"
        if not self.creative:
            self.slots = bag
        p.refresh()
        if mat==25 and not material and not self.creative:
            return "Reef complete   /   Quarry tool unlocked" if bag[13]==3 else f"Quartz found   {bag[13]} / 3"
        return "Placed" if material else "Removed" if self.creative else "Collected"


def save(path, game, slot, tick, substep):
    """Write a new archive beside the save. Keep the old file until complete."""
    p, v = game.player, game.view
    w = p.world
    state = dict(format=2, sdk=RELEASE, key=p.key, body=list(p.body),
                 camera=[v.yaw, v.pitch], bag=list(game.slots), creative=game.creative,
                 slot=slot, tick=tick, substep=substep)
    current = w.handle
    live = {**w.resident, p.key: current}
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        target = Path(tmp)/"save"
        try:
            with zipfile.ZipFile(target, "w") as out:
                out.writestr("journey.json", json.dumps(state, allow_nan=False))
                for filename in p.root.glob("*.vxz"):
                    if tuple(map(int, filename.stem.split("_"))) not in live:
                        out.write(filename, filename.name)
                for key, handle in live.items():
                    w.handle = handle
                    out.writestr(p.path(key).name, zlib.compress(w.checkpoint(), 1))
        finally:
            w.handle = current
        os.replace(target, path)


def restore(path, game):
    """Open a trusted Tidefall archive at startup, before streaming begins."""
    p, v = game.player, game.view
    w = p.world
    with zipfile.ZipFile(path) as source:
        info = source.getinfo("journey.json")
        if info.file_size > 4096:
            raise ValueError("Invalid journey")
        s = json.loads(source.read(info))
        if (s["format"] != 2 or s["sdk"] != RELEASE or s["creative"] != game.creative
                or len(s["key"]) != 2 or not all(type(n) is int for n in s["key"])
                or len(s["body"]) != 7 or len(s["camera"]) != 2
                or not all(math.isfinite(x) for x in s["body"]+s["camera"])
                or len(s["bag"]) != 14 or s["bag"][13]>3 or s["bag"][0] not in (0, 1) or s["bag"][3]
                or not all(type(i) is int and 0 <= i <= 99 for i in s["bag"])
                or s["slot"] not in range(12) or s["substep"] not in range(4)
                or type(s["tick"]) is not int or s["tick"] < 0):
            raise ValueError("Wrong SDK, mode or invalid journey")
        key = tuple(s["key"])
        for item in source.infolist():
            if item.filename == "journey.json":
                continue
            district = tuple(map(int, item.filename.removesuffix(".vxz").split("_")))
            if (len(district) != 2 or p.path(district).name != item.filename
                    or item.file_size > 17*1024*1024):
                raise ValueError("Invalid district")
            p.path(district).write_bytes(source.read(item))
    data = zlib.decompress(p.path(key).read_bytes())
    candidate = w.load(data, len(data))
    if not candidate:
        raise ValueError("Rejected native checkpoint")
    old, w.handle = w.handle, candidate
    try:
        p.refresh()
        if not p.native.clear(p.grid, len(p.grid), *s["body"][:3]):
            raise ValueError("Occupied spawn")
    except Exception:
        w.handle = old
        w.destroy(candidate)
        p.refresh()
        raise
    if w.destroy(old) != 1:
        raise RuntimeError("District teardown")
    p.key, p.body[:] = key, s["body"]
    v.yaw, v.pitch = s["camera"]
    game.slots = Bag(*s["bag"])
    return s["slot"], s["tick"], s["substep"]

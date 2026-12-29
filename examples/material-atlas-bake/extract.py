"""Extract lossless packed RGB written by native Blood, not render a scene."""
import hashlib
import json
import statistics
import sys
from pathlib import Path
from PIL import Image

path = Path(sys.argv[1])
d = json.loads(path.read_text())
assert len(d["basic"]) == len(d["quality"]) == d["width"] * d["height"]
assert [x >> 24 for x in d["basic"]] == [x >> 24 for x in d["quality"]]
for key in ("basic", "quality"):
    rgb = b"".join((x & 0xffffff).to_bytes(3, "big") for x in d[key])
    Image.frombytes("RGB", (d["width"], d["height"]), rgb).save(path.parent / (key + ".png"))
    print(key, hashlib.sha256(rgb).hexdigest(), "alternating median ms", statistics.median(d[key + "_ns"])/1e6)

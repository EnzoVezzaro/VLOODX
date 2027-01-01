#!/usr/bin/env python3
"""Validate film inputs, then optionally stage into an isolated Bloodshot checkout."""
import argparse
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import tempfile

BLOODSHOT = "a4ad8321fb685638162e38f2cd6b572f6c2b6d7e"
BLOOD = "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309"
SVG = "138513a4a3a363d695804eb985858a363c0df3c8c618788bcc805c93610136c2"
HERE = Path(__file__).resolve().parent
FILM = HERE / "living_isles"
BRAND = HERE.parents[3] / "docs/brand/vloodx.svg"


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def inputs():
    require(sha256(BRAND.read_bytes()).hexdigest() == SVG, "Unexpected Vloodx SVG")
    files = sorted(FILM.iterdir())
    expected = {"checks", "coast", "letters", "main", "overlay", "tide"}
    require({p.stem for p in files} == expected, "Unexpected source inventory")
    digest = sha256()
    for path in files:
        require(path.suffix == ".blood" and not path.is_symlink(), str(path))
        source = path.read_bytes()
        require(b"namespace bloodshot.living_isles\n" in source, str(path))
        digest.update(path.name.encode() + b"\0" + source)
    print("Film SHA-256", digest.hexdigest())
    print("Vloodx SHA-256", SVG)
    return files


def raster(out):
    subprocess.run(["rsvg-convert", "--width", "1234", "--output", str(out), str(BRAND)], check=True)
    header = out.read_bytes()[:24]
    require(header[:8] == b"\x89PNG\r\n\x1a\n" and
            int.from_bytes(header[16:20], "big") == 1234 and
            int.from_bytes(header[20:24], "big") == 318, "Wrong lockup bounds")


def stage(root, files):
    root = root.resolve(strict=True)
    git = ["git", "-C", str(root)]
    head = subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()
    require(head == BLOODSHOT, "Wrong Bloodshot checkout")
    require((root / "scripts/BLOOD_SHA").read_text().strip() == BLOOD, "Wrong Blood pin")
    subprocess.run(git + ["diff", "--quiet", "HEAD", "--"], check=True)
    folder = root / "src/examples/flagship/living_isles"
    logo = root / "target/living-isles-vloodx.png"
    require(not folder.exists() and not logo.exists(), "Use a fresh staging destination")
    logo.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=logo.parent) as tmp:
        baked = Path(tmp) / logo.name
        raster(baked)
        folder.mkdir()
        for path in files:
            shutil.copyfile(path, folder / path.name)
        with logo.open("xb") as out:
            out.write(baked.read_bytes())
    print("Staged", folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bloodshot", type=Path, help="Fresh pinned Cloud checkout")
    args = parser.parse_args()
    sources = inputs()
    if args.bloodshot:
        stage(args.bloodshot, sources)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            raster(Path(tmp) / "vloodx.png")
        print("Source inventory and approved SVG raster OK")

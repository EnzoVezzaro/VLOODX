#!/usr/bin/env python3
"""Generate the static-hosted Matter Lab from the canonical studio.

The hosted lab runs the Blood engine itself as WebAssembly (docs/lab/vloodx-lab.wasm,
built by scripts/build-web-engine.sh); no local process or pairing is needed."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1]
studio=root/"studio"; dest=root/"docs"/"lab";dest.mkdir(parents=True,exist_ok=True)
for name in ("lab.js","lab-labels.mjs","engine-worker.mjs","style.css","brand.css","depth.mjs","native-frame.mjs","gpu.html","gpu-lab.mjs"):
    shutil.copyfile(studio/name,dest/name)
# GPU world: WGSL kernels and the WebGPU binding Blood drives.
shutil.copytree(studio/"gpu",dest/"gpu",dirs_exist_ok=True)
for folder in ("thumbnails","previews"):
    shutil.copytree(studio/folder,dest/folder,dirs_exist_ok=True)
for src,target in (("vloodx.svg","brand.svg"),("favicon.svg","icon.svg"),("crimson-native.mp4","brand-motion.mp4")):
    shutil.copyfile(root/"docs"/"brand"/src,dest/target)
html=(studio/"index.html").read_text().replace("__SESSION_TOKEN__","__PAGES_PAIRING__").replace('href="/','href="').replace('src="/','src="')
html=html.replace('<span></span> Blood 0.0.26 / Native CPU','<span></span><b id="engineState">Starting engine</b>')
html=html.replace('<div class="native">','<a class="gpu-link" href="gpu.html" title="World on the GPU with WebGPU">GPU world</a><div class="native">',1)
html=html.replace('<div class="viewport">','<div class="viewport"><div id="offlinePreview" hidden><img id="offlineSceneImage" alt=""><div id="offlineSceneNote"></div></div>')
(dest/"index.html").write_text(html)
print("Synchronized hosted lab",dest)

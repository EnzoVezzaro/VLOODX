#!/usr/bin/env python3
"""Export an inspectable HTML replay of real native Vloodx raster snapshots."""
from __future__ import annotations
import json
import pathlib
import subprocess

root = pathlib.Path(__file__).resolve().parents[1]
binary = root / "build/vloodx"
frames = []
for tick in range(0, 121, 4):
    result = subprocess.check_output([binary, "simulate", "96", "64", str(tick)], timeout=10)
    frames.append(json.loads(result))
assert all(all(f[k]==frames[0][k] for k in ("sand","stone","water")) for f in frames)
out = root / "build/replay.html"
out.write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vloodx · Native world replay</title>
<style>
:root{color-scheme:dark;font:16px system-ui;background:#10141b;color:#e4e8ee}
body{max-width:900px;margin:36px auto;padding:0 18px} h1{letter-spacing:-.04em}
.kicker{color:#9aaeba;font-size:.8rem;letter-spacing:.12em;text-transform:uppercase}
canvas{display:block;width:100%;max-width:690px;height:auto;image-rendering:pixelated;border:1px solid #34434b;margin:20px 0;background:#171e29}
button{padding:10px 16px;color:#e4e8ee;background:#293746;border:1px solid #587089;border-radius:5px;cursor:pointer}
input{width:100%;accent-color:#f3c16a} .bar{display:flex;gap:12px;align-items:center}.bar output{white-space:nowrap}
p{color:#a8b5c1;line-height:1.5}.legend{display:flex;gap:18px;flex-wrap:wrap;font-size:.9rem}
i{display:inline-block;width:.8em;height:.8em;margin-right:5px}
</style>
<div class="kicker">Vloodx / scalar CPU / physical pixels</div>
<h1>Native matter replay</h1><p>Each frame is a real snapshot produced by the compiled Blood engine. This is a replay, not a browser physics implementation.</p>
<canvas width="96" height="64" aria-label="Pixel world raster"></canvas>
<div class="bar"><button id="play">Play</button><input type="range" min="0" value="0" id="seek" aria-label="Replay tick"><output id="tick"></output></div>
<p id="counts" aria-live="polite"></p>
<div class="legend"><span><i style="background:#64748b"></i>Stone</span><span><i style="background:#e4b259"></i>Sand</span><span><i style="background:#32b5d5"></i>Water</span></div>
<script id="frames" type="application/json">""" + json.dumps(frames,separators=(",",":")) + """</script>
<script>
const frames=JSON.parse(document.querySelector('#frames').textContent);
const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
const seek=document.querySelector('#seek'),tick=document.querySelector('#tick'),counts=document.querySelector('#counts'),play=document.querySelector('#play');
seek.max=frames.length-1;
const colors=[[23,30,41],[100,116,139],[228,178,89],[50,181,213]];
let n=0,timer=null;
function render(i){n=i;seek.value=i;const f=frames[i],img=ctx.createImageData(f.width,f.height);
f.pixels.forEach((m,j)=>{img.data.set([...colors[m],255],j*4)});ctx.putImageData(img,0,0);
tick.value='Tick '+f.tick;counts.textContent=f.stone+' stone · '+f.sand+' sand · '+f.water+' water · '+f.moved+' transfers in last tick';}
seek.addEventListener('input',()=>render(+seek.value));play.onclick=()=>{if(timer){clearInterval(timer);timer=null;play.textContent='Play'}else{play.textContent='Pause';timer=setInterval(()=>render((n+1)%frames.length),120)}};render(0);
</script></html>""", encoding="utf-8")
print(out)

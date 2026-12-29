#!/usr/bin/env python3
"""Export honest, idle native frame previews. Does not advance the simulation."""
import hashlib,json,pathlib,sys
from PIL import Image, ImageOps
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"studio"))
from serve import NativeLab
dest=ROOT/"studio"/"thumbnails"
dest.mkdir(exist_ok=True)
lab=NativeLab()
indices=[int(i) for i in sys.argv[1:]] or list(range(19))
assert all(0<=i<19 for i in indices)
manifest=dest/"manifest.json"
records=[r for r in json.loads(manifest.read_text()) if r["scene"] not in indices] if manifest.exists() else []
try:
 for i in indices:
  state=lab.command({"op":"reset","scenario":i,"divisions":4})["state"]
  f=lab.command({"op":"frame","fw":256,"fh":144,"zoom":1000,"detail":4,"base":0})["state"]
  assert f["tick"]==0 and not f["delta"] and f["width"]==256 and f["height"]==144
  raw=bytearray(); mask=bytearray()
  def word(s,j):return sum((ord(s[j+k])-48)<<(6*k) for k in range(4))
  for j in range(0,len(f["pixels"]),9):
   n=ord(f["pixels"][j])-47; rgb=word(f["pixels"],j+1)
   raw.extend(bytes((rgb>>16,(rgb>>8)&255,rgb&255))*n)
   mask.extend(bytes([255 if word(f["pixels"],j+5) else 0])*n)
  assert len(raw)==256*144*3
  path=dest/f"{i:02}.webp"
  render=Image.frombytes("RGB",(256,144),bytes(raw))
  bounds=Image.frombytes("L",(256,144),bytes(mask)).getbbox()
  if bounds:
   x0,y0,x1,y1=bounds; crop=render.crop((max(0,x0-4),max(0,y0-4),min(256,x1+4),min(144,y1+4)))
   thumb=ImageOps.contain(crop,(244,132),Image.Resampling.LANCZOS)
   tile=Image.new("RGB",(256,144),render.getpixel((0,0)));tile.paste(thumb,((256-thumb.width)//2,(144-thumb.height)//2))
  else:tile=render
  tile.save(path,format="WEBP",quality=90,method=4)
  records.append({"scene":i,"size":path.stat().st_size,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"raw_rgb_sha256":hashlib.sha256(raw).hexdigest(),"tick":0,"renderer":"Blood native CPU","occupied":state["occupied"]})
  print(i,path.stat().st_size)
finally:lab.close()
(dest/"manifest.json").write_text(json.dumps(sorted(records,key=lambda r:r["scene"]),indent=2)+"\n")

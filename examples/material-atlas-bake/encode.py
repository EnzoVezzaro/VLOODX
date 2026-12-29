"""Offline table generation only; no renderer or external physics."""
import json, sys
data=json.load(sys.stdin)["rgba"]
assert len(data)==4*64*64
print("""namespace vloodx.voxel

// AO-modulated luminance from official Blood 0.0.26 material recipes.
// Fixed 16x16 periodic tiles: terrazzo, lime plaster, stoneware, weathered timber.
// Palette modulation only: no geometry, ID, physical state or lighting ownership changes.""")
for k in range(4):
    vals=[]
    for y in range(16):
        for x in range(16):
            pixels=[data[k*4096+(y*4+dy)*64+x*4+dx] for dy in range(4) for dx in range(4)]
            vals.append(sum(((q>>24)*54+((q>>16)&255)*183+((q>>8)&255)*19)/256 for q in pixels)/16)
    mid=sum(vals)/256
    table=[max(188,min(324,round(256+300*(v/mid-1)))) for v in vals]
    print(f"priv const SURFACE_TILE_{k}:[u64;256]=[")
    for y in range(16):
        print("    "+",".join(map(str,table[y*16:(y+1)*16]))+",")
    print("]")

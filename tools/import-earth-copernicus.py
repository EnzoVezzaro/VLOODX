#!/usr/bin/env python3
"""Offline Copernicus GLO-30 DSM sampler; never invent a 0.5 m survey."""
import argparse, hashlib, json, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

A=6378137.; F=1/298.257223563; E2=F*(2-F)
def point_at(lat,lon,e,n):
    phi,lam=map(math.radians,(lat,lon))
    sp,cp,sl,cl=math.sin(phi),math.cos(phi),math.sin(lam),math.cos(lam)
    rad=A/math.sqrt(1-E2*sp*sp)
    x=rad*cp*cl-sl*e-sp*cl*n
    y=rad*cp*sl+cl*e-sp*sl*n
    z=rad*(1-E2)*sp+cp*n
    r=math.hypot(x,y); phi=math.atan2(z,r*(1-E2))
    for _ in range(12):
        s=math.sin(phi);rad=A/math.sqrt(1-E2*s*s)
        phi=math.atan2(z+E2*rad*s,r)
    return math.degrees(math.atan2(y,x)),math.degrees(phi)

def main():
    p=argparse.ArgumentParser();p.add_argument("input",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--latitude",type=float,default=19.117);p.add_argument("--longitude",type=float,default=-70.643)
    args=p.parse_args()
    data=args.input.read_bytes(); sha=hashlib.sha256(data).hexdigest()
    assert sha=="bbda5a4aeb4429b5896383d69e66e4fab57873af80bdab668462c9e80f422cde"
    meta=json.loads(subprocess.check_output(["gdalinfo","-json",str(args.input)]))
    assert meta["size"]==[3600,3600]
    x0,px,_,y0,_,py=meta["geoTransform"]
    raster=np.asarray(Image.open(args.input),dtype=np.float64)
    assert raster.shape==(3600,3600)
    # 256 m chart, sample every 32 m, a local tangent approximation.
    size=9; pitch=32; edge=128; heights=[]
    for y in range(size):
        for x in range(size):
            lon,lat=point_at(args.latitude,args.longitude,-edge+pitch*x,-edge+pitch*y)
            u=(lon-x0)/px-.5;v=(lat-y0)/py-.5
            i,j=math.floor(u),math.floor(v);fx,fy=u-i,v-j
            assert 0<=i<3599 and 0<=j<3599
            z=(raster[j,i]*(1-fx)+raster[j,i+1]*fx)*(1-fy)+(raster[j+1,i]*(1-fx)+raster[j+1,i+1]*fx)*fy
            assert math.isfinite(z)
            heights.append(round(z*1000))
    obj=dict(version=1,source="Copernicus GLO-30 Public 2021 DSM N19 W071",source_sha256=sha,
             vertical_datum="EGM2008 orthometric surface elevation, not a bare-earth survey",
             anchor=dict(lat_deg=args.latitude,lon_deg=args.longitude,height_m=0.0),
             origin_east_mm=-128000,origin_north_mm=-128000,pitch_mm=32000,width=size,depth=size,samples_mm=heights)
    args.output.write_text(json.dumps(obj,separators=(",",":"))+"\n")
    print("range_mm",min(heights),max(heights),"span_mm",max(heights)-min(heights),"base_mm",((min(heights)-2000)//500)*500)
    print("pack_sha256",hashlib.sha256(args.output.read_bytes()).hexdigest())
if __name__=="__main__":main()

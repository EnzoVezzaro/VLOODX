#!/usr/bin/env python3
"""Offline authoring adapter: convert a USGS bare-earth UTM raster to a metric
WGS84 local tangent chart. The game consumes values and samples in Blood."""
import argparse, hashlib, json, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

A=6378137.0
F=1/298.257223563
E2=F*(2-F)
LAT,LON=40.7141379652627,-74.0054991042555
PHI,LAM=map(math.radians,(LAT,LON))
SP,CP,SL,CL=math.sin(PHI),math.cos(PHI),math.sin(LAM),math.cos(LAM)
N=A/math.sqrt(1-E2*SP*SP)
O=(N*CP*CL,N*CP*SL,N*(1-E2)*SP)
def local_geo(e,n):
    x=O[0]-SL*e-SP*CL*n
    y=O[1]+CL*e-SP*SL*n
    z=O[2]+CP*n
    r=math.hypot(x,y)
    phi=math.atan2(z,r*(1-E2))
    for _ in range(12):
        s=math.sin(phi); rad=A/math.sqrt(1-E2*s*s)
        phi=math.atan2(z+E2*rad*s,r)
    return (math.degrees(math.atan2(y,x)),math.degrees(phi))
def main():
    a=argparse.ArgumentParser();a.add_argument('input',type=Path);a.add_argument('output',type=Path);args=a.parse_args()
    meta=json.loads(subprocess.check_output(['gdalinfo','-json',str(args.input)]))
    assert meta['size']==[250,250] and meta['geoTransform']==[583500.0,4.0,0.0,4508000.0,0.0,-4.0]
    raster=np.asarray(Image.open(args.input),dtype=np.float64)
    assert raster.shape==(250,250) and np.isfinite(raster).all()
    side=201
    points=[local_geo(-400+4*x,-400+4*y) for y in range(side) for x in range(side)]
    inp=''.join(f'{lon:.12f} {lat:.12f}\n' for lon,lat in points)
    result=subprocess.run(['gdaltransform','-s_srs','EPSG:4326','-t_srs','EPSG:32618'],input=inp,text=True,check=True,capture_output=True)
    pixels=[]
    for line in result.stdout.splitlines():
        e,n,_=map(float,line.split())
        x=(e-583502)/4;y=(4507998-n)/4
        i,j=math.floor(x),math.floor(y);fx=x-i;fy=y-j
        assert 0<=i<249 and 0<=j<249
        z=(raster[j,i]*(1-fx)+raster[j,i+1]*fx)*(1-fy)+(raster[j+1,i]*(1-fx)+raster[j+1,i+1]*fx)*fy
        pixels.append(round(z*1000))
    assert len(pixels)==side*side
    obj={'version':1,'source':'USGS 3DEP Bare Earth DEM Dynamic, 2026-12-22',
         'source_sha256':hashlib.sha256(args.input.read_bytes()).hexdigest(),
         'vertical_datum':'USGS service native orthometric elevation; datum not asserted as ellipsoid',
         'anchor':{'lat_deg':LAT,'lon_deg':LON,'height_m':0.0},
         'origin_east_mm':-400000,'origin_north_mm':-400000,'pitch_mm':4000,'width':side,'depth':side,'samples_mm':pixels}
    args.output.write_text(json.dumps(obj,separators=(',',':'))+'\n')
    print(f'samples={len(pixels)} min_mm={min(pixels)} max_mm={max(pixels)} sha256={hashlib.sha256(args.output.read_bytes()).hexdigest()}')
if __name__=='__main__':main()

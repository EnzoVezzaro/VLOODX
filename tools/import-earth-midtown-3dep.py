#!/usr/bin/env python3
"""Offline authoring adapter for a small official 3DEP 1/3 arc-second source crop.
No building geometry, infrastructure or imagery. The engine samples metric terrain in Blood.
"""
import argparse, hashlib, json, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

LAT,LON=40.758,-73.9855
A=6378137.; E2=(1/298.257223563)*(2-1/298.257223563)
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
    return math.degrees(math.atan2(y,x)),math.degrees(phi)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('input',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    meta=json.loads(subprocess.check_output(['gdalinfo','-json',str(a.input)]))
    assert '4269' in meta['coordinateSystem']['wkt']
    x0,dx,xskew,y0,yskew,dy=meta['geoTransform']
    assert xskew==yskew==0 and dx>0 and dy<0
    w,h=meta['size']
    raster=np.asarray(Image.open(a.input),dtype=np.float64)
    assert raster.shape==(h,w)
    nodata=meta['bands'][0]['noDataValue']
    side=81; pitch=10; radius=400
    points=[local_geo(-radius+pitch*x,-radius+pitch*y) for y in range(side) for x in range(side)]
    result=subprocess.run(['gdaltransform','-s_srs','EPSG:4326','-t_srs','EPSG:4269'],input=''.join(f'{lon:.12f} {lat:.12f}\n' for lon,lat in points),text=True,check=True,capture_output=True)
    samples=[]
    for line in result.stdout.splitlines():
        lon,lat,_=map(float,line.split())
        x=(lon-x0)/dx-0.5;y=(lat-y0)/dy-0.5
        i,j=math.floor(x),math.floor(y);fx=x-i;fy=y-j
        assert 0<=i<w-1 and 0<=j<h-1
        z=raster[j:j+2,i:i+2]
        assert np.isfinite(z).all() and (z!=nodata).all()
        v=(z[0,0]*(1-fx)+z[0,1]*fx)*(1-fy)+(z[1,0]*(1-fx)+z[1,1]*fx)*fy
        samples.append(round(v*1000))
    assert len(samples)==side*side
    lo=min(samples);hi=max(samples);base=((lo-1000)//500)*500
    assert lo-base>=1000 and hi-base<=30000, f'engine chart vertical envelope requires a smaller region; range={lo}..{hi}'
    obj={'version':1,'source':'USGS 3DEP 1/3 arc-second DEM, USGS_13_n41w074.tif crop',
         'source_sha256':hashlib.sha256(a.input.read_bytes()).hexdigest(),
         'vertical_datum':'Source orthometric elevation; not WGS84 ellipsoidal height',
         'anchor':{'lat_deg':LAT,'lon_deg':LON,'height_m':0.0},
         'origin_east_mm':-400000,'origin_north_mm':-400000,'pitch_mm':10000,'width':side,'depth':side,'samples_mm':samples}
    a.output.write_text(json.dumps(obj,separators=(',',':'))+'\n')
    print(json.dumps({'samples':len(samples),'min_mm':lo,'max_mm':hi,'base_height_mm':base,'source_sha256':obj['source_sha256'],'grid_sha256':hashlib.sha256(a.output.read_bytes()).hexdigest()}))
if __name__=='__main__': main()

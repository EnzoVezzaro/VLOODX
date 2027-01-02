# Midtown bare-earth source pack

Public-domain USGS [3DEP 1/3 arc-second DEM](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services): source tile [USGS_13_n41w074.tif](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n41w074/USGS_13_n41w074.tif). This is modern bare-earth elevation, not historical pre-human terrain or building geometry. No imagery, infrastructure, structural data, or Google-derived data is included.

Source crop obtained on 2027-01-02 via GDAL byte-range reads:
`gdal_translate -projwin -73.993 40.764 -73.978 40.752 -co COMPRESS=DEFLATE /vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n41w074/USGS_13_n41w074.tif source-3dep-crop.tif`.

162×130 pixels, NAD83, nominal 1/3 arc-second native resolution (approximately 8m east/west and 10m north/south here), source height 5.705–22.611m. Adapter tools/import-earth-midtown-3dep.py samples an 81×81 local WGS84 ENU chart at 10m pitch over ±400m, public Midtown anchor 40.758° N, 73.9855° W. All samples finite; height range 11.556–20.835m; engine base 10.500m. Millimetre rounding for deterministic interpolation is not a claim of measurement accuracy. Source elevations are orthometric, not ellipsoidal. This standalone chart has no verified seamless join to downtown or global data.

SHA256:
- source-3dep-crop.tif: 814a0338b27ee6dccc4f01450e00bbd947aeccf0636b92c1538d48a04952e7a0
- earth-grid.json: 3f08ab0d13996c9845f677c18b9cf987a7a204892b56c6dfa05e4a25112502b9

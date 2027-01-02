# Manhattan bare-earth source pack

The source is the public-domain [USGS 3DEP Bare Earth DEM Dynamic service](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer), service attribution “USGS National Map 3D Elevation Program (3DEP). December 22, 2026.” Downloaded 2027-01-02 UTC with exportImage parameters:

- bbox=583500,4507000,584500,4508000, bboxSR=32618, imageSR=32618
- size=250,250, format=tiff, pixelType=F32, interpolation=RSP_BilinearInterpolation, f=image

Raw GeoTIFF is a 1 km square projected extent at 4 m sampling: native source raster elevation range −6.195119 to 14.578699 m. It is modern bare earth, including human-modified ground surfaces; not an exact pre-human landscape. Do not infer actual seabed or water from elevation alone.

The offline tools/import-earth-3dep.py adapter converts the raster to 201×201 4 m samples in a local WGS84 ENU chart, preserving actual horizontal metric scale. Anchor 40.7141379652627° N, −74.0054991042555° E, ellipsoidal chart height zero; raw orthometric source height is kept separately and not converted to ellipsoid. The source service response does not identify an exact vertical datum for every source pixel. Source heights are rounded to millimetres for deterministic interpolation, not a claim of millimetre measurement accuracy. Nominal local chart bounds ±400 m, height range −2.657 to 14.548 m. Native runtime derives 0.5 m cells from the measured field; rock/soil thickness is an illustrative generated material model.

SHA256:
- source-3dep.tif: 1e8aa2adf9d17d44a13155fb8c14a55e61d69312356932b07490f984e628cd17
- earth-grid.json: 1bcfab0055ce43651cbbefe9c0272e51a19a60000a572f9dad43d26d43425ba3

Reference: [USGS 3DEP products and services (public domain)](https://www.usgs.gov/3d-elevation-program/about-3dep-products-services).

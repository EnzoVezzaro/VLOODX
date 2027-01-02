# Earth global overview (not voxel terrain)
Source: [NOAA ETOPO5 archival global relief](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO5/TOPO/ETOPO5/), public NOAA data; [source format and provenance](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO5/TOPO/ETOPO5/ETOPO5.txt). ETOPO5.DAT SHA-256: `471d3dd534144aa9a6551fe3e76320a06a45dade6fd8d45f7d6ad981d59f93c3`. NOAA recommends the newer ETOPO 2022 for current relief; this older archive is a lightweight, reproducible first global overview, not a navigation model or detailed physical-height source.

Imported by `tools/import-earth-etopo5.py` from the exact 18,662,400-byte, big-endian signed-16-bit source. Every twelfth source row/column forms a 1° node grid, 360 longitudes starting at Greenwich eastward and 181 latitudes descending from +90°; NOAA's format notes explicitly supply the absent South Pole value. No interpolation or elevation correction is applied. The modern source contains actual and estimated bathymetry and older measurements of uneven accuracy. Elevation in metres follows the source datum; it is not a WGS84 ellipsoidal height.

The Blood overview loader and lookup are for world selection and coarse context. Do not build physical voxels, hydrology or spawn based solely on these coarse nodes. Physical gameplay requires a separately verified fine regional pack (currently Manhattan only).

Derived canonical JSON SHA-256: `47311d41421ec60ab1cb46368b985fc36ab181c9a13d274fbdcf638181d8a53e`. The native public loader refuses any other payload.

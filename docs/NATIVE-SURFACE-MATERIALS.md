# Cached native dry-surface recipe study (opt-in)

Blood 0.0.26 official [materials](https://github.com/anomalyco/blood/tree/v0.0.26/pkg/materials), [noise](https://github.com/anomalyco/blood/tree/v0.0.26/pkg/noise), and [color](https://github.com/anomalyco/blood/tree/v0.0.26/pkg/color) generate four 64×64 native patches at their calibrated meter-scale tile dimensions, seed 42. The separately locked bake example uses official tag commit `5e39bf1df33b6f948a10ad29dc8060682bf0233d`. A small **offline** Python script box-filters the native packed samples into immutable 16×16 Q8 luminance modulation tables. It uses no runtime dependencies. The Vloodx renderer only reads the Blood constant tables and existing palette, evaluates fixed integer world-space coordinates in deci-mm, and preserves the existing face geometry and front-depth/owner comparison. This is material-inspired shading, not full PBR, physically validated reflectance or a GPU renderer.

| Existing Vloodx material | Visual recipe | Period (m) |
|---|---|---|
| Stone, concrete | Terrazzo | 1.2 × 1.2 |
| Masonry, gypsum plaster | Lime plaster | 1.5 × 1.5 |
| Brick, roof tile | Stoneware | 0.5 × 0.5 |
| Wood | Weathered timber | 0.8 × 1.6 |

Enable with native Blood `View.surface_materials=true`, or explicit native Lab request `"surface_materials":true`. The existing fast path stays default (`false`), and grid debugging, wet/phase cells, edited microcell geometry, independent cube, mixed, oriented and rigid paths remain unchanged. The coarse grid path only takes one centroid sample per cell. The existing detail level chooses surface tile size, not physical cube size or time. No automatic quality changes. This does not add a browser control, a C ABI field or availability across all authorities.

Cache invalidation includes the option and actual grid pitch, so toggling quality or changing physical grid pitch at reset cannot reuse stale textures. Texture input uses world face coordinates rather than screen or camera pixels.

## Reproduce

```sh
cd examples/material-atlas-bake
blood build surfacebake.main --release -o build/surfacebake
build/surfacebake | python3 encode.py > build/voxel_surface_atlas.blood
cmp build/voxel_surface_atlas.blood ../../src/voxel_surface_atlas.blood
cd ../..
blood build vloodx.surface_quality.main --release -o build/surface-quality
build/surface-quality > build/quality-result.json
python3 examples/material-atlas-bake/extract.py build/quality-result.json
```

The benchmark executes the real native grid city renderer, not an illustrative external renderer. It asserts same depth array, same count of face primitives, exact packed face owner at every pixel, exact repeat and false→true→false color equality, and exact serialized physical cell state plus tick/edge/gravity/next ID. The benchmark alternates cache modes, intentionally simulating quality switches rather than measuring stationary warm reuse. Cloud Linux timing is not an M2 benchmark, end-to-end display throughput, or a 60/120fps claim.

Observed at source c522d78 + this patch: 960×540, 96,863 actual face primitives, 138,354 RGB pixels changed; all 518,400 face owners exact. Native re-bake byte-identical; depth and physical-state checks passed. Two six-pair samples had approximately 56→63 ms and 63→70 ms alternating cold median, with noisy cloud CPU contention. Thus retain it as an opt-in visual study, not a performance improvement.

Future: use cached mip/average sampling for minified surfaces, extend material coverage to independent/mixed/rotated authorities with equivalent owner/depth and physical invariance tests, then measure with the same 1080p camera and world on actual supported hardware. No new GPU/photorealistic claim.

Independent target M2 actual 960×540 city recheck: all 138,354 changed RGB pixels, 96,863 faces, depth/ownership and physical state checks reproduced; alternating cold medians basic 24.927 ms vs material quality 26.584 ms (+6.65%). This remains explicit opt-in, not a faster renderer. [M2 raw six-pair evidence](../benchmarks/results/m2-native-surface-study-2026-12-29.json).

## Public opt-in (additive ABI 1)
The C SDK global capability bit 32 advertises the feature. Existing callers pass unchanged flags and retain default quality. In scalar and pooled `vloodx_world_render_pixels[_parallel]`, flags bit 2 opts into native material detail (e.g. 5 shadows+material, 1 standard shadows); bits 3 and above reject. `vloodx_world_surface_materials_supported(handle)` reports accepted 3D native grid authority, and returns 0 for unsupported, invalid or retired handles. Unsupported requests fail even on size queries and do not write buffers.

Local MCP `vloodx_world` accepts `surface_materials:true` on `frame` and `frame_full` only. Other operations and unsupported worlds reject before mutation. Matter Lab offers a separate explicit selector, Standard by default and disabled for unsupported authority; no automatic changes in LOD, physical size or clock. Run `python3 scripts/verify-surface-material-adapters.py` with native SDK/MCP.

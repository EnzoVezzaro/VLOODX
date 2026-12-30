# Native high-zoom coverage and vegetation correction

Base exact main c847f04, pinned Blood 0.0.26 Cloud native. Same native renderer; no JS/GPU fallback, physics or material occupancy changes, no postprocess blur. No Mac load or target performance claim.

## Correctness
- Top water-material adjacency keeps a potential actual solid/buried-water side in the topology mask; existing real water depth occludes its submerged part. Current liquid head above an exposed real bank bounds the visible side at the bank's top. Actual cavities/empty cells are never filled. Scalar and direct native wet-strip side rules share the same helper.
- Supersampled optical water top colors are evaluated at the existing native ray sample centers (same 2x2/4x4 rays, piecewise tile color), on one continuous exact actual-head parent plane instead of separately rounded coplanar mini-cubes.
- Uniform planar material at highest detail uses continuous exact parent geometry with the complete n-by-n per-face samples cached once per face. Grass and leaf materials use deterministic world-space low-contrast clustered albedo, no repeated diagonal raised fake relief outside the actual authored voxel extent. Native authored foliage/terrain geometry and linked fine edits remain real. Other explicit visual roof and glass relief unchanged. No reduction to material sample count, buffer dimensions or requested detail.

Nine targeted actual native tests PASS: continuous exact parent depth+owner at 16x detail and material texture stability; four-turn physical bank/liquid above/below head face coverage; exact continuous optical plane depth/owner; pooled highzoom scalar exact depth/color/owner; native wet direct strips exact; parallel center optics exact; full archipelago cached vs uncached exact; actual fourfold fine edit; sealed basin static pixels/head.

## Actual authored scene15 before/after
Native ambient state tick30, no timed effects; same exact occupied cell record SHA d4915fa6fdd642917a27f7f8a3d92027711f98772ed35fbde640c7aa2c352924, occupied coordinate SHA 76cd7f48221669c1b44d05370afc1153c0d87b4433cd95e45cd232cd20a38728, water height SHA 77e69fa57da96f9b0370c03613121430c6cfc0812b0c7d46c7a33824092a006b, native water ledger zero. Explicit exact before/after framebuffer depth/owner hashes differ as intended for corrected geometry (not an exact-color optimization). Native 1920×793, camera turn2, actual detail16, same world framing at each paired zoom.

Raw metric lines:
BEFORE STATE d4915fa6fdd642917a27f7f8a3d92027711f98772ed35fbde640c7aa2c352924 76cd7f48221669c1b44d05370afc1153c0d87b4433cd95e45cd232cd20a38728 77e69fa57da96f9b0370c03613121430c6cfc0812b0c7d46c7a33824092a006b tick=30 ledger=0
BEFORE METRIC zoom=6864 scale=39.60000000000001 detail=16 background=27 owner=9a610a9e32ee10493afdd8c624573d9cb691563e241cef0add093d4d1bf7be98 depth=6b8e1bf90c60c5fbd202e38003c6e74365d993cf196f3d09eac7b1c43b878f17 fine_faces=464925
BEFORE METRIC zoom=8000 scale=46.15384615384616 detail=16 background=0 owner=02a80b423548798170b8dc629fb7dd2fc27934ef43ec7670b75f1d23bfc356a4 depth=eecc1470d59bb9c3fa44ab8f64bfc2c7fac3268b636e9a12ae9ce67d51841895 fine_faces=341337
AFTER STATE d4915fa6fdd642917a27f7f8a3d92027711f98772ed35fbde640c7aa2c352924 76cd7f48221669c1b44d05370afc1153c0d87b4433cd95e45cd232cd20a38728 77e69fa57da96f9b0370c03613121430c6cfc0812b0c7d46c7a33824092a006b tick=30 ledger=0
AFTER METRIC zoom=6864 scale=39.60000000000001 detail=16 background=0 owner=77b0b3f290650282e57da4b8dc3d88eabd277d9db03b770b8513c4e4e54eec2d depth=8513cff7568ffdb89032d04b90f5db415d72dae3f95d4f1803bcb7cb4f3a3668 fine_faces=473088
AFTER METRIC zoom=8000 scale=46.15384615384616 detail=16 background=0 owner=9718f0e580f6d9e7722bd5867e96fb7cffba195dd20a58e2702b35c08d3b6f49 depth=8d985cad5b35291ce671e729bdabd5ad98de56d4b87dd9a36ca8a5aa7d44908c fine_faces=347136

39.6px/cell: uncovered owner-zero background pixels 27→0 (corrected); 593776 RGB pixels changed of 1522560.
Max8000 (46.153846px/cell): background 0→0; 544010 RGB pixels changed of 1522560. Both use full detail16; n² samples per planar face retained. Native fine-face diagnostics increase because real candidate shoreline faces are included; false vegetation extrusions removed. Crops are unscaled from actual transported native image. No sustained FPS claim.

# Optional native SI fine vegetation texture
Based on exact coverage correction daed86d71282e18c01e4e23c6bbf5089ed97b5a0 (main c847f04). Only existing surface_materials=true option adds coherent SI-anchored value-noise clumps and irregular fine flecks, with native material-footprint attenuation for sub-sample detail. No false height relief, screen blur or alternate renderer. The default clean geometry remains unchanged.
Two targeted tests pass: optional fine vegetation SI sample equivalence and exact depth/owner/detail/fine-face parity for grass/leaves through all four turns, and existing native SI atlas test.
Actual native scene15 tick30, 1920×793, detail16, same exact cell/coordinate/water SHA and zero water ledger, exact owner/depth hashes equal to coverage-corrected baseline at both camera zooms. Background0 both. RGB-only changed 540108 of 1522560 at 39.6px/cell and 495091 at max46.154. No sustained timing or FPS claim.
STATE d4915fa6fdd642917a27f7f8a3d92027711f98772ed35fbde640c7aa2c352924 76cd7f48221669c1b44d05370afc1153c0d87b4433cd95e45cd232cd20a38728 77e69fa57da96f9b0370c03613121430c6cfc0812b0c7d46c7a33824092a006b tick=30 ledger=0
METRIC zoom=6864 scale=39.60000000000001 detail=16 background=0 owner=77b0b3f290650282e57da4b8dc3d88eabd277d9db03b770b8513c4e4e54eec2d depth=8513cff7568ffdb89032d04b90f5db415d72dae3f95d4f1803bcb7cb4f3a3668 fine_faces=473088
METRIC zoom=8000 scale=46.15384615384616 detail=16 background=0 owner=9718f0e580f6d9e7722bd5867e96fb7cffba195dd20a58e2702b35c08d3b6f49 depth=8d985cad5b35291ce671e729bdabd5ad98de56d4b87dd9a36ca8a5aa7d44908c fine_faces=347136

## Combined refill and rendering qualification

Rebased on exact PR29 source c7ef46e (merged as main 549e68e), the combined coverage and optional texture changes passed 16 targeted native renderer and ordinary water refill regressions. Native simulation ownership is unchanged. Render geometry is intentionally corrected, so pre-correction image hashes need not match; the opt-in texture changes RGB only. The hosted V8 worker refill regression is also retained in web CI. Target M2 sustained frame pacing is still open.

## Cache dependency and shading toggle regression

The default vegetation appearance intentionally changes even with `surface_materials=false`: the earlier repetitive diagonal relief is replaced with clustered albedo on the true parent plane. This default geometry and anti-moiré correction is distinct from the SI fine clump/fleck factor, which is opt-in; `surface_rgb` leaves pigment unchanged when the flag is false. The existing four-turn false/true texture regression verifies exact depth, ownership, requested detail and fine-face counts, with RGB-only changes.

The new side mask also depends on the occupancy above adjacent liquid. An edit on a low-z tile boundary invalidates only the necessary horizontal neighbors of the tile below, plus the prior axial dependencies; no global invalidation or x/y corner expansion. The original scene17 test retains exact cached/direct surface parity at every one of 32 native water ticks. A four-direction seam removal/re-add regression now covers crossed horizontal/z tile edges. Full native release suite: **469/469**, zero failed/skipped/refused, including the seven refill tests and scalar/parallel parity.

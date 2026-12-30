# Native Blood first-person ordinary-voxel camera

> Historical development evidence, not a measurement or capability advertisement of the independent current main-based integration. See [independent corrected qualification](independent-qualification.md) for the actual new scope, corrected oracle comparison and limitations.

This source adds a true perspective pinhole raster for Vloodx's existing ordinary voxel authority. It is intentionally separate from the isometric `View` and native frame ABI: no change to the existing isometric renderer, model clock, or physical state. No other physical world, external renderer, screen projection or browser physics is introduced.

## Native API
Use `vloodx.voxel.PerspectiveView` with width/height up to 1920×1080; origin in metres, forward/up vectors, vertical field-of-view in degrees, axial near/far planes in metres, and optional native SI surface materials and geometry shadows. The camera normalizes and orthogonalizes its basis. The full view is rejected if any parameters are non-finite, degenerate, outside the stated limits or exceed the existing native geometry-query radial contract of 1000 m.

- `perspective_supported(world)` and `perspective_view_valid(view)` test admission.
- `perspective_render(world,view)` is the scalar native renderer; the unchanged ordinary geometry query remains the exact selection oracle.
- `perspective_render_parallel(world,view)` uses the existing native Tasks provider and one disjoint mutable sample slice per task. On a scalar task host it remains native; no fallback simulation.
- `perspective_pick(world,view,x,y)` reads the exact same native pixel-center ray and clipped physical geometry as the rendering path. This is selection, not a swept collider or character movement controller.

The returned frame carries actual model tick, resolution, visible-pixel count, native worker count, and one sample for every pixel: RGB24 (`0xRRGGBB`), full 64-bit stable owner ID, material, axial and radial depth in metres. Material zero and both depths -1 mean a miss; a linked unowned painted microcell has nonzero material even if its owner ID is zero. No camera-dependent fake IDs or truncated body IDs.

Ordinary grid occupancy, including actual linked visual fine geometry, is admitted; independent bodies, mixed, shallow and rigid modes are explicitly rejected. Material 3 uses its existing ordinary grid occupied-cell selection geometry, not a fractional water-surface or continuous fluid optics model. Near/far clipping can legitimately intersect a filled voxel; the legacy geometry query then returns zero normal at the clip entry. Native appearance samples true hit position and normal, existing material palette and SI texture atlas, plus optional ordinary geometry light rays. Background is a visual sky color. The additive experimental native SDK, CLI and MCP camera contract is documented in [Integration](../../../INTEGRATE.md#native-perspective-view-ordinary-3d-grid). This is reusable engine infrastructure for first-person voxel worlds, not a player collision/controller, a complete game, browser integration, production frame-time qualification or general graphics quality claim.

## Reproduce native images
In an isolated checkout, copy the two accompanying `.blood.txt` files to `src/voxel_tidefall_preview_temp.blood` and `src/native_tidefall_preview_temp.blood`. Use pinned Blood 0.0.26:

```sh
BLOOD_JOBS=1 blood build vloodx.tidefall_preview.main --release -o build/tidefall-preview
BLOOD_THREADS=8 build/tidefall-preview > perspective-native.raw
```

The native fixture renders the existing coastal plaza scene 12, at a real 1.6 m eye height above the authored road. Three 640×360 orientations have native world-space material sampling and real ray-shadow visibility. Each raw frame is an ordinary P3 image bracketed by FRAME/END lines, with owner/depth/color digests and the unchanged physical tick. Converting those RGB values to PNG is lossless formatting only. Remove the temporary .blood files after the run. This is visual evidence, not a performance benchmark.

Actual native frame results at tick 0 (same 230,400 pixels each):

| Direction | Visible | Packed color hash | Owner hash | Depth hash |
|---|---:|---:|---:|---:|
| Along -Y | 198140 | 3341782812921271129 | 14934766277609789124 | 7967254602957105907 |
| Along +X | 198974 | 16959037126330663507 | 2707383743016658684 | 5578322924288429361 |
| Along +Y | 195482 | 3235842495301455756 | 17376307717226724708 | 9994833096054817533 |

Raw native output SHA-256: `9d301946402156b2f59e13e43d4b3bf1800eaef0f29cfc2da9308f405e76a3cc`. Three rendered orientations were visually inspected. Native focused tests cover nearest owner including IDs >2³², axial clip, exact same camera selection, five orientations with scalar/task sample-bit equality, center-ray resolution invariance, material RGB-only detail, physical scale and clock/camera separation, linked carved occupancy, unsupported/invalid view and read-only checkpoint identity.

Native validation on exact main `917e35f2eed23521b8c5bc6ca4861720c125cddc`: `blood check` passed, all 512/512 native release tests passed (zero failed/refused/skipped), five focused perspective cases passed, configured lint exited zero. The native proof deliberately offers no throughput or frame-rate claim.

The subsequent [indexed native DDA qualification](indexed-dda-qualification.md) preserves exact render output while reducing repeated occupancy and axis-boundary work in ordinary unlinked grids. The original read-only geometry query remains the oracle.

The [corrected public direct caller-output qualification](reusable-output-qualification.md) measures the current numeric oracle through the actual C ABI on both active wet and static coastal scenes, with exact all-channel matched results and explicit tail limitations.

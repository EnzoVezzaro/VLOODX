# Native rendering performance contract

Vloodx's authoritative world and raster are Blood code. Matter Lab only transfers native commands and pixel buffers. No JavaScript, Three.js, WebGL, or other scene-renderer fallback. The engine has a fixed scene-specific simulation clock (for example, 30 Hz in a physical voxel world); visual frame rate is a separate measure and must not advance the world faster than simulated time.

## Measured on Apple Silicon

Matched original release v0.7.0 and v0.7.2, River Highlands, 1704×704, same seven camera zoom requests, full selected LOD 16. Both binaries returned identical pixel packet SHA hashes at every camera state. Repeated median full native RPC results: old 107.45/108.16 ms, newer 111.57/103.58 ms. The CPU renderer did not regress materially; sustained movement at high detail exposed its existing cost.

Actual Chrome dynamic Highlands natural-rain test at the same large viewport and zoom: v0.7.2 drew 9.9 frames/s (median interval 120.7 ms); the adaptive native live preview reached 27.7 frames/s (median 32.9 ms; p95 40.2 ms), with 58/59 native ticks advanced respectively. Full paused native buffer and LOD both restored exactly (1741×689, 8×). This trades uniform visual sampling detail during movement for responsiveness, not physical accuracy. It is not a full-HD 60 FPS result.

True 1920×1080 native CPU step + frame RPC with simulated rain, same Highlands scene, zoom 1.25: median 26.87 ms at LOD1, 39.21 ms at LOD2, 60.87 ms at LOD4, 130.21 ms at LOD8. These are transaction measurements, not actual display FPS; even the best does not meet 16.7 ms/frame reliably.

## Fixed-quality candidate

The adaptive preview is disabled: Chrome holds 1920-wide native sampling and identical detail in idle, active and paused Highlands, with zero framing error. A native exact planar-detail raster optimization preserves raw RGB and owner IDs across 64 matched scene/rotation/LOD cases. In direct native 1920×1080 CPU raster calls, median times were 22.12, 30.28, 54.61 and 104.15 ms at LOD1/2/4/8 respectively; this still fails the sustained 60 FPS gate. No visual quality reductions are hidden behind playback.

## Target acceptance gates

1. Preserve deterministic native world and stable identities; compare matched state digests before and after any renderer change.
2. Measure 1920×1080 actual unique displayed frames at 60 FPS, p95 frame pacing ≤16.67 ms during representative continuous movement, camera motion and natural water/weather on the target hardware. Do not count repeated frames, upscale a smaller render, or change simulation speed to claim 60.
3. Keep a CPU reference renderer; evaluate official Blood GPU/UI primitives for a native host and a zero-copy native presentation path. Use the same world, camera, geometry and material contract. No alternate physics engine or browser renderer.
4. Only after passing the full-HD gate, benchmark a true 3840×2160 frame at the same quality and pace; report memory and frame-time results. Do not enable unbounded allocation or imply 4K60 before it passes.

Reproduce CPU full-HD: build native `vloodx.lab.main` and run `python3 scripts/benchmark-native-fhd.py`.

## Physical cube size is not zoom

Camera zoom changes projection only. The current native world stores one occupied voxel per address and derives physical spacing and extent from a single edge_dmm; independently resizing a block around a fixed world-space center is not the same operation as changing that pitch or subdividing its volume. A real size command must preserve stable identities, exact centers and material state on the resize tick, update collider dimensions independently of camera and lattice spacing, invalidate support/contact broadphase, and let native gravity and collision settle the bodies. A smaller cube must be able to fall within the former cell envelope, and multiple smaller cubes must be representable there simultaneously. An enlarging cube must resolve overlaps without teleporting or silently erasing matter. This needs the authoritative sparse/continuous cube-body storage integration; the bounded solid-only native workshop now supports this command; full landscapes do not yet. No visual scale or reset is passed off as physical resizing.

## Camera invariance

Historical adaptive preview evidence (now superseded by fixed-quality rendering): an adaptive raster must never modify the apparent camera framing. The native View includes the reference viewport fit width and height; Blood calculates fit from that reference and scales only the sampling resolution. On the real browser, the highland view switched from 1920 to 768 render pixels during live native rain and returned to 1920 after pause, preserving the same requested zoom. The native half-resolution invariant test checks scale and translation exactly at matching aspect ratios. No physical size parameter changes on camera movement.

## Engine physics versus external output (current candidate)

Simulation operates in metric world coordinates with its own fixed model clock. Framebuffer size, camera, external display and external capture do not determine physics pitch, gravity, time, stable IDs or contact dimensions. `verify-engine-acceptance.py` verifies matching physical state at 320×180 and 1920×1080, including selected stable body IDs, exact poses, edge, gravity, native rate, and matched 20-tick continuation.

Native dirty-screen-tile caching preserves complete RGB and owner packets across 300 matched natural-scene frames and 36 true FHD comparisons. In a matched native Highlands rain measurement, median LOD8 raster time fell from 92.60 ms to 9.00 ms, and direct step plus raster reached 15.12 ms median / 15.92 ms p95 in that run. Full two-request RPC remained 22.00 ms median. The atomic `step_frame` and exact material delta protocol halved actual Chrome requests (358→182), with 30.09 presented ticks/s on the native 30 Hz Highlands clock and p95 pacing 33.4 ms. No display-quality change is used to obtain those measurements.

The diagnostic multi-landscape FHD native benchmark exposes remaining bottlenecks rather than claiming 60 unique native pictures per second. The initial run passed fountain and spillway; coast, Highlands, archipelago and the dry 215,448-body scenario exceeded 16.67 ms p95. Dry large-body rendering was about 35 ms median at that view versus roughly 5.8 ms median native solver time. The strict gate reports the failing scenes; run:

```sh
blood build vloodx.native_world_stress.main --release -o build/vloodx-world-stress
python3 scripts/verify-performance-gate.py
```

### External capture is a separate acceptance gate

`examples/sdk/external_capture.c` samples the latest already-rendered native RGB via the public SDK at a separate 60 Hz presentation clock. The encoder is not part of Vloodx physics or rendering. Actual hardware capture uses macOS VideoToolbox H.264; it does not implement a scene, modify simulation state or interpolate frames. The initial browser VP8 capture failed (52 decoded frames, 4.979 s according to timestamps). The hardware gate with **native 1920×1080 pixels** passed: 420 decoded frames, 7.000 seconds, 60/1 FPS, 60-frame warmup and 360 measured samples, 0 missed deadlines, worst recorded lateness 3.722 ms. Highlands simulation advanced at the native 30 Hz: 180 new physical states and 180 held-state samples in the measured six-second interval. There is no claim of 60 unique simulation states or independently redrawn frames in that scene.

```sh
./scripts/build-sdk.sh
./scripts/verify-external-capture.sh 1920 1080 /tmp/vloodx-external-fullhd.mp4
```

The strict harness requires a native 1920×1080 source (no scaling), 420 decoded frames and exact 60 Hz PTS spacing; it checks source RGB transitions and model ticks separately from compressed frame hashes. Captured frames may legitimately repeat a physical state. The strengthened test passed on the M2: 420 decoded frames / 7.000 s, exact native FHD, 181 consecutive distinct source RGB states and 179 held samples during six measured seconds, zero missed deadlines, worst lateness 7.001 ms. Decoded compressed hashes differed in 417 frames; this is not evidence of 417 unique native states. The recorded output is independent of the simulation clock. The strict native-render budget and the separate browser playback/recording gates remain visible, even when external hardware playback succeeds.

### Final local sprint stress matrix (60 measured ticks per scene)

Native source 1920×1080, actual LOD8 in each scene, camera fixed, ordinary natural weather (dry body scene uses physical resizing). The solver-only p95 meets 16.67 ms in all six; the stricter combined solver + CPU raster budget passes four, and fails two. The clock remains physical, not display-driven.

| Scene | Occupied bodies/cells | Solver p95 (ms) | Raster p95 (ms) | Combined p95 (ms) |
|---|---:|---:|---:|---:|
| Fountain | 5,324 | 0.24 | 5.95 | 6.18 |
| Coast | 146,354 | 5.50 | 8.54 | 13.70 |
| Highlands | 216,709 | 7.34 | 7.79 | 14.62 |
| Archipelago | 182,390 | 6.55 | 10.36 | 16.676 (fail) |
| Spillway | 17,574 | 0.79 | 7.97 | 8.64 |
| Dry Highlands | 215,448 | 5.35 | 32.04 | 37.22 (fail) |

These are actual CPU native transactions, not displayed FPS. The dry body raster remains the main render bottleneck. External hardware output at 60 FPS is already verified independently. The final native suite passed 201/201, and the bounded scientific off-grid-stack gate passed; full mixed landscape and large arbitrary-direction contacts remain outstanding.

The final exact independent-body raster specialization additionally passed 24 full depth/RGB/owner/face/cell comparisons across workshop and dry Highlands, three physical edges and four view turns. The dry FHD native median raster improved from 30.93 to 18.92 ms and the combined p95 from 37.22 to 25.42 ms, with identical occupied pixel aggregate and minimum coverage. The repeated final matrix passed five of six combined gates (fountain 6.26, coast 13.87, Highlands 13.48, archipelago 15.21, spillway 8.59 ms p95); only dry Highlands failed at 25.42 ms. Every standalone physical solver remained below 7 ms p95. Native tests now pass 202/202. No physical state or visual detail was sacrificed.

## Compact native strip descriptors and product RGB/owner output

Native per-body strip descriptors shrink from 56 to 40 bytes, retaining every actual strip depth comparison. Only the unused final global depth copy is omitted when the consumer requests RGB and ownership without depth. The retained depth-enabled path and product RGB/owner output agree exactly. 120 paired Cloud frames at fixed native FHD and 20 complete depth/RGB/owner parity frames matched; target M2 measurements below use an isolated three-pair sequence.

| 215,448-body edge | Before combined p95 | After combined p95 |
|---:|---:|---:|
| 250 mm | 13.059 ms | 11.709 ms |
| 125 mm | 9.857 ms | 9.027 ms |
| 50 mm | 7.237 ms | 6.626 ms |
| 2.5 mm | 5.781 ms | 5.128 ms |
| 1 mm | 6.055 ms | 5.040 ms |

All 900 candidate transactions in the five-edge matrix passed 16.67 ms. All 1080 candidate transactions across six landscape scenes passed 16.67 ms; baseline archipelago missed in one run. Native rendered RGB aggregate checksums were identical in all six scenes; strict individual pixel/depth/owner comparison is separately tested. The 250 mm raster p95 fell 9.943→8.575 ms, and native combined p95 still misses the 8.33 ms stretch target. Lower visible coverage at small sizes is not proof of equivalent 120 FPS. [Raw per-run measurements](../benchmarks/results/m2-native-raster-compact-2026-12-29.json).

## Direct disjoint native framebuffer output

The native independent-body raster writes final RGB and owner pixels directly into disjoint frame slices, keeping authoritative local depth and complete depth reference. Twenty exact full native depth/RGB/owner parity cases and 120 Cloud paired outputs matched. Three paired M2 repeats yielded 250 mm combined p95 12.089 → 11.520 ms, 125 mm 9.170 → 9.233 ms (essentially unchanged), 50 mm 6.624 → 6.162 ms, 2.5 mm 5.098 → 4.713 ms, 1 mm 5.089 → 4.610 ms. All 900 resize candidate transactions meet 16.67 ms. Natural landscape candidate p95s all meet 16.67 ms, but three individual outliers across three scenes missed (1,077/1,080); those scenes do not use the optimized independent-cube path. The actual dense 125 mm landscape p95 improved 9.615→8.902 ms, still above 8.33. Exact rendered RGB sums unchanged for six scenes. Do not infer guaranteed 60/120 display FPS or constant workload from these short traces. [All M2 repetitions](../benchmarks/results/m2-native-raster-direct-2026-12-29.json).

### Exact diagonal shadow stride
Native per-cell sunlight traversal uses a precomputed diagonal stride within measured bounds; every original sample is preserved. Whole FHD color/depth/owner and exhaustive shadow samples match exact. Three actual M2 repeats: archipelago combined median p95 15.23→14.76 ms (raster 8.27→7.93), scene12 13.29→13.05, scene13 13.86→13.37, scene8 6.19→6.32 (small variation). [All M2 raw pairs](../benchmarks/results/m2-native-shadow-stride-2026-12-29.json). Not a 120 guarantee.

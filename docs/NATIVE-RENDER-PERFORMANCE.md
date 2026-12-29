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

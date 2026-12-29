# Native rendering performance contract

Vloodx's authoritative world and raster are Blood code. Matter Lab only transfers native commands and pixel buffers. No JavaScript, Three.js, WebGL, or other scene-renderer fallback. The engine has a fixed scene-specific simulation clock (for example, 30 Hz in a physical voxel world); visual frame rate is a separate measure and must not advance the world faster than simulated time.

## Measured on Apple Silicon

Matched original release v0.7.0 and v0.7.2, River Highlands, 1704×704, same seven camera zoom requests, full selected LOD 16. Both binaries returned identical pixel packet SHA hashes at every camera state. Repeated median full native RPC results: old 107.45/108.16 ms, newer 111.57/103.58 ms. The CPU renderer did not regress materially; sustained movement at high detail exposed its existing cost.

Actual Chrome dynamic Highlands natural-rain test at the same large viewport and zoom: v0.7.2 drew 9.9 frames/s (median interval 120.7 ms); the adaptive native live preview reached 27.7 frames/s (median 32.9 ms; p95 40.2 ms), with 58/59 native ticks advanced respectively. Full paused native buffer and LOD both restored exactly (1741×689, 8×). This trades uniform visual sampling detail during movement for responsiveness, not physical accuracy. It is not a full-HD 60 FPS result.

True 1920×1080 native CPU step + frame RPC with simulated rain, same Highlands scene, zoom 1.25: median 26.87 ms at LOD1, 39.21 ms at LOD2, 60.87 ms at LOD4, 130.21 ms at LOD8. These are transaction measurements, not actual display FPS; even the best does not meet 16.7 ms/frame reliably.

## Target acceptance gates

1. Preserve deterministic native world and stable identities; compare matched state digests before and after any renderer change.
2. Measure 1920×1080 actual unique displayed frames at 60 FPS, p95 frame pacing ≤16.67 ms during representative continuous movement, camera motion and natural water/weather on the target hardware. Do not count repeated frames, upscale a smaller render, or change simulation speed to claim 60.
3. Keep a CPU reference renderer; evaluate official Blood GPU/UI primitives for a native host and a zero-copy native presentation path. Use the same world, camera, geometry and material contract. No alternate physics engine or browser renderer.
4. Only after passing the full-HD gate, benchmark a true 3840×2160 frame at the same quality and pace; report memory and frame-time results. Do not enable unbounded allocation or imply 4K60 before it passes.

Reproduce CPU full-HD: build native `vloodx.lab.main` and run `python3 scripts/benchmark-native-fhd.py`.

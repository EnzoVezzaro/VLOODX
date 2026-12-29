# Native 120 FPS performance plan (Blood 0.0.26)

**Goal:** beat 120 FPS in an uncapped, matched original voxel-game workload and exceed a real paired Minecraft baseline at comparable render distance, scene traversal, visual quality and device conditions. Keep physical model time independent of output time and maintain the established correctness/depth/owner contract. See [final voxel sandbox benchmark](FINAL-VOXEL-SANDBOX-BENCHMARK.md) and [current performance evidence](NATIVE-RENDER-PERFORMANCE.md).

Source reviewed: Vloodx `b9d6244`; installed Blood reports version 0.0.26, official immutable release source `5e39bf1df33b6f948a10ad29dc8060682bf0233d`. The local Mac was identified as Mac14,7, M2, 16 GB. Read-only CoreGraphics `CGDisplayModeGetRefreshRate` returned **60.0 Hz on the main display**. A 120+ unique native render-throughput target is measurable offscreen on this machine; a visible 120+ Hz physical-display claim needs compatible hardware/mode measured directly. No new GPU backend, shader, texture adapter or performance build was installed or tested in this review.

## 1. What the pinned Blood version really supports

| Path | Evidence at 0.0.26 | Implication for Vloodx |
|---|---|---|
| Blood native CPU, SIMD and task pool | Installed `share/guide/perf.md` and exact [performance guide source](https://github.com/anomalyco/blood/blob/v0.0.26/docs/guide/perf.md) document profiling, SIMD slice loads, SoA, task parallel maps and preallocated vectors. | Available now; existing native dirty tiles and eight-stripe raster prove exact reference parity. Profile and improve that path first. |
| `pkg/gpu` | [README at exact tag](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/gpu/README.md) describes pure-Blood layout, lease/fence, ring/cache/handle contracts. [Gpu service source](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/gpu/service.blood) defines compute/render passes, shader and buffer operations, **implemented by in-memory `Gpu.Sim` only**. Simulation validates/records operations and does not render them. Actual native Metal, D3D12, Vulkan/wgpu and WebGPU adapters require a bridge outside the core package. | Not a usable hardware compute service today. Useful ownership/fence model for future native GPU adapter. Running `Gpu.Sim` is not an accelerated renderer or proof of GPU execution. |
| `pkg/ui` native platform GPU | Exact [UI README](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/ui/README.md) and [Metal host source](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/ui/mac/metal_mac.m) show real GPU UI rendering, Objective-C/Metal implementation, native Metal shader files and explicit `allow_ffi` manifest requirement. Linux requires Clang 19, Vulkan and wgpu-native v29 plus dev packages. | A real presentation host exists but is not a general Blood-native 3D world raster or arbitrary hardware compute adapter. Do not treat UI drawing, GPU package availability or a version change as proof that Vloodx simulation/render migrated to GPU. No heavy package build is necessary for the next CPU optimization. |
| Shared texture presentation | [UI image ABI](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/ui/abi.blood) and exact [Window shell source](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/ui/window/shell.blood) expose `Window.bind_external` via `MacUnsafeHost`, accepting a native MTLTexture, CVPixelBuffer or IOSurface. [Metal implementation](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/ui/mac/metal_mac.m) creates textures over eligible IOSurfaces and retains submitted image resources; ordinary upload uses `replaceRegion`. Apple's [shared resource contract](https://developer.apple.com/documentation/metal/choosing-a-resource-storage-mode-for-apple-gpus) explicitly requires CPU/GPU synchronization even on unified memory. | Candidate **presentation-only** path for an optional external SDK host/benchmark, not a new desktop product or alternate renderer. Prove whether shared memory actually removes intermediate copies. Native OS bridge may present a finished image; all voxel computation, visibility, depth, color and owner identity remain Blood-owned. |
| General GPU scene raster | The exact tag has shader format and compute pipeline contracts but no production hardware provider for `Gpu`. UI's native post-pass hooks and custom Metal fragment paths do not provide a proved Blood world renderer. | A GPU path is a separately scoped future implementation; it requires verified actual hardware adapter and an approved implementation-language contract. A Metal shader or C code performing voxel geometry/lighting would not automatically satisfy the requirement that engine calculation be written in Blood. Do not silently add it or substitute an external graphics engine. |

Official source is the [immutable 0.0.26 release](https://github.com/anomalyco/blood/releases/tag/v0.0.26), not the mutable `dev` branch. The release remains pre-alpha and records compatibility changes, so pin both compiler and packages and retain the CPU reference.

## 2. Frame budget and what to count

120 Hz gives **8.333 ms/frame**. The target is a frame-time distribution, not a UI FPS counter. Distinguish:

1. **Physical model steps:** actual world tick counter and model Hz, native SI units, step p50/p95/p99 and backlog. Minecraft default game ticks and Vloodx precise physical solver steps are not the same workload.
2. **Native render production:** independently rendered, full-resolution images and associated depth/owner state, with the actual selected LOD and unchanged visual settings. Use a deterministic moving camera or changing ordinary scene so repeated/held frames cannot count as new renders.
3. **Presentation:** timestamps of recovered/presented native frames and frame pacing on an identified display mode. If a 60 Hz panel accepts 120 upstream frames, it still cannot display 120 distinct frames per second.
4. **External recording/encoding:** decoded PTS and unique-image counts separate from submitted samples and model ticks. A 30 Hz model can legitimately be recorded at 120 Hz with held or explicitly interpolated derived presentation states, but those are not 120 physical states or 120 independently rasterized states. No fake motion interpolation counted as physics.

A proposed first full-HD steady-state budget, **not measured**, is 5.0 ms maximum p95 native render, 1.0 ms publication/handoff, 1.0 ms presentation submission, and 1.33 ms scheduling/input slack. Model stepping has its own per-tick budget and can run independently if published immutable versions and CPU/GPU resource coordination preserve state. Also measure the combined synchronous 8.33 ms transaction gate; throughput of an overlapped pipeline is not automatically acceptable interaction latency. Run fixed 120 Hz offscreen tests even on the current 60 Hz monitor, and separately verify 120 Hz presentation on compatible hardware.

## 3. Implementation order: quickest useful path

| Phase | Native Blood action | Required verification |
|---|---|---|
| A — baseline per path | Benchmark direct CPU serial and pooled native renderer, C ABI host (currently calls serial `raster_buffer`), bounded product MCP and optional Lab (parallel frame path). Time solver, visible-set/cube preparation, strip assignment, raster, full-frame assembly/copies, pixel format conversion, serialization/transport, display submission and optional encoding separately. | Interleaved same-version runs, 60-second moving-camera and ordinary active-world workloads, real 1920×1080 pixels, requested/actual LOD, visible owners, deterministic output hashes, p50/p95/p99/max and total unique images, allocations/RSS. Compare only like-for-like. |
| B — fastest concrete implementation | Route already-proven exact native strip renderer through a public SDK context with persistent pool ownership; keep serial API/fallback and explicit capability flags. Reuse strip buffers instead of reconstructing/copying all arrays each view/tick. Preserve stable ordering and native depth/owner when parallel work is merged. Benchmark worker counts on M2 (1/2/4/8; do not assume eight is best on asymmetric cores). | C consumer serial/parallel exact full RGB/owner, depth oracle, fixed camera transforms, independent world hashes and teardown. Public host—not just optional Lab—must show measured performance. |
| C — data and visibility | For independent physical bodies, cache unchanged screen regions and transform/visibility metadata keyed by actual world versions and view. Only mark exact old/new projected regions dirty as bodies move; camera/view change invalidates appropriately. Extend integer-exact native raster hot loops with measured SoA/SIMD and reusable bounded buffers. | Pixel/depth/owner parity against original full renderer across viewport/edge/turn/LOD, screen boundary and equal-depth ties, picking stable IDs, dirty-world and camera movement. Measure changed/unchanged active fractions and actual memory; never cull physically active world state because it is offscreen. |
| D — shared frame publication | Design a caller-owned/ring-buffer native frame handoff with generations, complete-frame fences and immutable snapshots. Avoid base64/JSON, repeated full material/grid copies and giant browser allocations in the direct native output path. For an optional Mac SDK benchmark, test shared IOSurface texture binding using the pinned host; native Blood converts finished packed RGB/owner into a color buffer while retaining owner/depth separately. | Confirm no partial frames, size/format/color-space errors, stale ownership, write-before-fence or lifetime leaks. Compare finished RGBA and owner against CPU reference; measure actual copy count, throughput/pacing, and memory (zero-copy is a result to establish, not an assumption). Vloodx does not need a desktop app; web Lab remains developer showcase. |
| E — qualified GPU research | If pinned host, API contract and permitted native Blood compilation can provide an actual hardware compute path, prototype only immutable render snapshots; no external solver, third-party renderer, hidden alternative authoritative state or external scene implementation. Explicit unsupported-device fallback is the same tested CPU renderer at same quality. | Native hardware submission/fence timing, image/depth/owner parity including ties, deterministic body-state parity and no GPU mutation of physics state. CPU/GPU parity at all representative resolutions, device loss and buffer lifetime. If only `Gpu.Sim` or unapproved shader-language delegation is available, retain approved Blood CPU path and report limitation, not fictitious acceleration. |

**Start with B plus A instrumentation.** It builds on already executed native code, avoids introducing unverified compiler/backend dependencies, and addresses an observed product path discrepancy. The strip implementation currently bins cube descriptors into per-stripe vectors and concatenates full depth and packed-pixel outputs; those allocation/copy stages deserve independent timing before rewriting geometry. Current SDK returns 64-bit packed RGB+owner words, approximately 15.82 MiB per FHD frame or 1.99 GB/s of raw output traffic at 120 images/s before any extra copies. That is arithmetic, not measured throughput. A direct byte-oriented host handoff should avoid unnecessary repeated copying while retaining complete owner/depth semantics.

Use only compiler capabilities verified in the installed 0.0.26 guide:

- `blood profile ENTRY --lines`, `blood profile ENTRY --alloc`, `blood profile ENTRY --heap-live`, pairwise `--against CMD` (interleaved runs); `std.perf.now_ns()`, `heap_allocs()`, `heap_bytes()`, `buffer_copies()`.
- `BLOOD_THREADS` tunes `PoolTasks`; profile before and after. `BLOOD_CPU=native`, `--opt 3` and `--lto thin` are candidates for local release builds, not guaranteed wins and not a substitute for portable package validation. Use reproducible command/source digests and exact parity.
- `blood bench` requires no effect-service needs; use the actual standalone native task-enabled stress entry to benchmark pooled raster end-to-end instead of falsely assuming a unit microbenchmark represents it.

## 4. Final Minecraft performance gate

Use the same authorized machine, original comparable worlds, object count, render **and simulation** distance, resolution, stable visual settings, travel/build/load sequence, software/edition and temperature/power conditions. A measured vanilla/modded comparison is separate; the current published M2 estimate is not our own result. Benchmark cold and warmed-up cases, multiple repeated runs, uncapped headless/native throughput and actual high-refresh display where possible, unique frame IDs and timestamps, average/low FPS, p95≤8.33 ms (p99 and max disclosed), state correctness, active physical workload and peak RAM.

Report competitiveness only with equal comparable visual/world load. Physically richer Vloodx-only mixed-material simulations are additional separate tests, not a justification for comparing unlike FPS numbers. Existing 1080p60 capture with 30 Hz simulated state, CPU benchmark passing at 16.67 ms, or a GPU/UI API's existence **cannot prove 120 FPS**, nor does lowering native LOD/quality or shrinking physical world scale.

## Actual same-machine physical resize experiment (M2)

Five fresh runs use the same 215,448 dry independent cubes, 60 Hz model clock, fixed camera, 1920×1080 and actual LOD8; only the physical edge and consequently physical settling/visible coverage differ. After one warmup, 60 native steps and renders were measured per size, sequentially on the same Mac14,7 Apple M2 16GB.

| Edge | Solver p95 | Raster p95 | Combined p95 |
|---:|---:|---:|---:|
| 250 mm | 5.04 ms | 16.88 ms | 21.44 ms |
| 125 mm | 4.63 ms | 8.79 ms | 12.98 ms |
| 50 mm | 4.54 ms | 5.50 ms | 9.74 ms |
| 2.5 mm | 4.41 ms | 3.37 ms | 7.63 ms |
| 1 mm | 4.54 ms | 3.30 ms | 7.62 ms |

The physical solver p95 spread is 14.46%, within the provisional 25% variance gate. Native raster time is not yet constant (5.11× ratio): actual projected coverage and contacts/occlusion differ markedly as cubes shrink. The 250 mm dense aligned case is the key remaining performance target; do not claim 120 FPS from the lowest-coverage cases or infer a matched comparison with Minecraft. All six ordinary landscape benchmark scenes passed the combined 60 Hz native budget in the latest fixed-size matrix; the separate 120 Hz target remains qualified only for the stated sparse-coverage cases, not for equivalent game workloads or the native display. See [raw resize results](../benchmarks/results/m2-native-resize-2026-12-29.json) and [parallel landscape results](../benchmarks/results/m2-native-parallel-landscapes-2026-12-29.json).

### Final dense-cube follow-up on the same M2

Exact 16-strip dynamic scheduling and conservative depth-occlusion pruning preserve full framebuffer color, depth, owner tags, camera, actual geometry and detail. Twenty matched native FHD comparisons passed. The repeated same-machine 215,448-body matrix produced:

| Edge | Solver p95 | Raster p95 | Combined p95 |
|---:|---:|---:|---:|
| 250 mm | 4.97 ms | 11.51 ms | 16.30 ms |
| 125 mm | 4.66 ms | 7.41 ms | 11.74 ms |
| 50 mm | 4.54 ms | 4.90 ms | 9.10 ms |
| 2.5 mm | 4.59 ms | 3.36 ms | 7.78 ms |
| 1 mm | 4.81 ms | 3.41 ms | 7.97 ms |

The measured solver spread narrowed to **9.57%** (ratio 1.096), with identical cube counts and unchanged camera. All five sizes satisfy the p95 combined 60 Hz budget in this final run (250 mm 59/60 individual frames; other sizes 60/60). The dense 250 mm raster p95 improved from 16.88 to 11.51 ms and combined p95 from 21.44 to 16.30 ms. Raster time still differs with actual coverage; the 120 Hz budget does not pass at every size. All six natural landscape combined core gates also passed, with the dry 125 mm scene at 11.59 ms p95. See [raw resize results](../benchmarks/results/m2-native-resize-dense-optimized-2026-12-29.json) and [raw landscape results](../benchmarks/results/m2-native-parallel-landscapes-dense-optimized-2026-12-29.json). This is native model step + CPU raster, not unique displayed 120 FPS.

## Exact aligned-column reuse, matched M2 follow-up

A separately measured 215,448-body dry native terrain trial localized its two exact fixed substeps to independent vertical columns and cached the stable column layout. No camera, geometry, resolution or body-state arithmetic changes. Cache invalidated by real resize, movement and configuration; native checkpoint restores reconstruct it from authoritative poses. Native parity tests compare every identity, position and velocity to the reference.

| Cube edge | Baseline solver p95 | Cached local solver p95 | Baseline combined p95 | Cached local combined p95 | ≤8.33 ms samples |
|---:|---:|---:|---:|---:|---:|
| 250mm | 7.262 | 3.518 | 17.410 | 12.824 | 0/60 |
| 125mm | 6.155 | 3.139 | 13.554 | 11.225 | 0/60 |
| 50mm | 5.241 | 2.830 | 10.209 | 7.998 | 59/60 |
| 2.5mm | 5.965 | 2.877 | 9.397 | 6.229 | 60/60 |
| 1mm | 5.403 | 2.811 | 8.672 | 6.165 | 60/60 |

All 300 candidate transactions meet the 16.67 ms budget. Times in ms. Physical solver p95 max/min ratio ≈1.252, narrowly outside the provisional 25% consistency tolerance on this run despite every case getting faster; additional isolated repetitions are needed. Smaller cubes really cover fewer source pixels under the same fixed camera; do not equate them to a matched 120 FPS Minecraft workload. Raw [matched results](../benchmarks/results/m2-native-column-cache-matched-2026-12-29.json).

### Integrated three-run repeat

The final same-M2 run retained every observation. At 250mm, combined p95 was 17.785 / 13.301 / 13.398 ms, with 175 of 180 samples within 16.67 ms; the outlier run fails the stricter p95 gate. The five-size median-of-three solver p95 values ranged from 2.824 to 3.645 ms (about 29.1% max/min spread); the smallest visible coverage still cannot serve as a matched Minecraft workload. The six normal-scene matrix yielded five passing combined budgets, including the 215,448-body dry terrain at 10.554ms, and an archipelago miss at 16.949ms p95 (52/60 within budget). These measurements supersede any unconditional claim that all runs pass 60 Hz, and keep performance stability open. See [all three runs and the six-scene repeat](../benchmarks/results/m2-native-integrated-repeat-2026-12-29.json).

### Wet archipelago hotspot

A native dirty-mask group skip avoids scanning empty eight-cell mask groups while retaining exact raster depth/owners/RGB, same geometry and same natural rain. Actual matched 182,390-cell scene raster p95 improved from 10.317→9.916ms and 13.342→11.741ms; combined p95 16.183→15.927 and 20.143→19.297ms. Both retained exact visible count and checksum. The second run still fails the strict 60 Hz gate. A wider parallel optics experiment had inconsistent performance and was rejected. [All measured variants](../benchmarks/results/m2-archipelago-native-groups-2026-12-29.json). Instrumented actual profiling highlighted water raster about 4.31ms average, solid mask scan 2.29ms and depth/RGB clone 1.01ms, rather than a display resolution issue.

### Compact native water optics and public SDK renderer

The narrower exact center-optics task path reduces ordinary wet-scene native raster p95 from 10.021/11.849 to 8.685/10.126 ms in paired runs; combined 15.879/18.841 → 14.608/16.924 ms. Same source pixels, depth, ownership, clipping and quality; earlier wide-parallel variant rejected. High-zoom optical supersampling retains its original calculation. The second combined run is still slightly outside 60 Hz; 115/120 sample transactions met that budget. [Matched center results](../benchmarks/results/m2-archipelago-native-center-optics-2026-12-29.json).

The public native C SDK now offers explicit pooled `vloodx_world_render_pixels_parallel` with scoped native Blood task provider on a registered foreign thread. The actual fixed-state FHD 215,448-body C readback (including caller buffer copy) was measured at scalar p95 18.642 vs eight-worker p95 7.779ms (128.5 equivalent readbacks/s), pixel-exact. This is native raster throughput, **not** 120 FPS gameplay or simultaneous physical step + raster; see [SDK evidence](NATIVE-SDK-PARALLEL.md).

### Final performance-integrated head d35106f, same M2

Rebuilt native stress binaries from the actual integrated source. All six ordinary scenarios passed the combined p95 16.67ms gate in this run (359/360 individual samples), including the archipelago at 16.213ms p95 with eight actual water-optics workers and the 215,448-body dry landscape at 10.440ms. The fixed-camera five-size dry matrix passed 300/300 60Hz sample transactions, with combined p95 12.727/10.422/8.172/6.243/6.169ms at 250/125/50/2.5/1mm. Solver p95 3.571–2.803ms, max/min ratio ≈1.274 (27.4% spread), still slightly above provisional 25% consistency target. 250/125mm do not meet 8.33ms; earlier noisy repeats remain documented. Not a blanket 60 or 120 FPS game claim. [Raw integrated results](../benchmarks/results/m2-native-performance-head-d351-2026-12-29.json).

### Integrated 0086d8e, target M2

The exact native ordinary six-landscape matrix at fixed LOD8 passed all 360/360 measured 16.667 ms combined core budgets; p95 ranged 6.108–15.525 ms. The five physical resize runs (same 215,448 actual bodies, fixed camera) passed 300/300 of the 60 Hz combined core budget. The 250 and 125 mm tests did not meet the 120 FPS combined budget; smaller cubes cover fewer visible pixels and are not a matched game throughput comparison. Solver p95 across size was 2.694–3.387 ms, not a claim of constant identical costs. External capture remains separately validated, and the dense mixed 5,120 body case still p95 above 16.67 ms. [Actual target matrix](../benchmarks/results/m2-native-integrated-0086d8e-2026-12-29.json).

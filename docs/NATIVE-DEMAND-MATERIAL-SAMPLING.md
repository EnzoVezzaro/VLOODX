# Native highzoom demand-filled material table: exact 4aa51f8 candidate

Base exact main 4aa51f8ff0155fe2a5baab0f008e1df58caf24ca, renderer files byte-identical to corrected PR30 e933d78. Pinned Blood 0.0.26 release, Cloud x86 Xeon Platinum 8573C, actual width8. No Mac work, alternative renderer, physics edits, or camera/resolution/detail reduction.

## Diagnosis (separate 7-frame instrumented runs; NOT qualified timing)
At real scene15 ambient ticks32–37, same native 1920×793 camera motion, exact detail16, surface_materials=true:
- Pooled solid phase ~11–12.3ms (60%), append+retain ~3.5–4.8ms, lattice tags ~2–2.3ms, serial highzoom optical water ~1.2–1.37ms (768–896 actual rays); overlay negligible.
- 1115–1383 unique candidate solid parents submitted to 3831–4404 intersecting strips; 1722–2040 drawn after culling. Total parallel worker material-table work ~37.2–48.9ms, pixel loop work ~30.1–36.4ms per frame (summed worker work, not wall time). Largest measured stage is solid continuous shading, not water. Raw stage traces/temporary instrumentation retained separately; not part of product patch.

## Narrow candidate
`src/voxel_detail.blood` only: extract exact original color formula per world-space sample (same tint, material, face, normal, orientation, SI texture and light). Existing bounded 768-u64 stack table initialized to an impossible 24-bit RGB sentinel; fill only actual requested samples inside strip. Skip material evaluation only when exact affine candidate depth is strictly below current depth and non-recording; preserve equal-depth packed RGB/owner max and all hidden recording fragments for later retained tile replay. No new heap allocations, persistent per-parent state, hidden quality setting, or approximate sample/geometry. Same n-by-n sample lattice and physical face coordinates, same actual visible RGB, owner and f64 depth, including near-plane/top/side tie logic. Diagnostics preserve original fine face counts. 

11/11 targeted actual native release tests passed: hidden recording fragments and equal-depth tie for 5 materials×4 turns; existing exact continuous parent, pooled vs scalar, low/hi material toggle, cached vs uncached visible groups, wet strips, water refill depth, moving-water mask parity, variable head shoreline and continuous optical plane.

## Quiet authorized actual ABBA
Sequential exact corrected baseline/candidate fresh authored scene15 30 ambient ticks + tick31 warmup, 60 measured steps/renders ticks32..91. Same 1920×793 fit1920×1080, turn2, actual detail16, shadows true, SI surface_materials true, zoom6882→8000, pan1232,-734→1550,-912. All 60 unique actual full framebuffer packed RGB+owner, owner-only and f64 depth-bit digests in every run; all per-frame digests, camera inputs, physical tick, live/moved cells, water ledger, face counters and actual worker count EXACT MATCH across all four runs. Full final framebuffer packed RGB+owner and f64 depth SHA256 and initial/final physical cell and water head SHA256 exact across all four runs. No per-frame quality or state change. Zero water ledger, same physical state. Host ps only self/normal OS process in sandbox; other agents held all builds. Shared host scheduling/noisy tail still visible (baseline p50 variation and max intrusions); no M2 or FPS extrapolation.

| metric ms | A1 baseline | B1 candidate | B2 candidate | A2 baseline |
|---|---:|---:|---:|---:|
|solver p50|0.196|0.190|0.182|0.206|
|solver p95|0.252|0.280|0.286|2.265|
|raster p50|19.361|15.249|15.790|25.088|
|raster p95|24.804|18.566|20.599|27.822|
|combined p50|19.551|15.515|15.974|25.478|
|combined p95|25.041|18.753|20.779|28.240|
|combined max|83.941|77.469|41.614|70.542|
|<=16.667ms|0/60|51/60|40/60|0/60|
|<=8.333ms|0/60|0/60|0/60|0/60|

Both candidate repetitions beat each baseline p95 on this specific actual moving-camera workload. Appropriate to review and test exact candidate on M2; do not claim target 60/120 displayed FPS or sustained >120 native throughput, or general all-scene speedup. Native test fixture remains highzoom scene15, not a broad low-LOD performance matrix. M2 repeat and low-LOD non-regression review required before release.

## Actual M2 follow-up

# M2 exact demand-filled material table qualification

Actual Mac14,7 Apple M2 16GiB, pinned Blood 0.0.26 #26b18274 store #33f2e756; release --symbols. Baseline exact main4aa51f8ff0155fe2a5baab0f008e1df58caf24ca vs identical source + source patch SHA256 6be63ff4fb7f672a79636575995bb60e55be1c8aab401d7c7efcf78d36129323 only src/voxel_detail.blood. No change live Matter Lab, no other product file or physics changes. Native task scheduler width8, exact 1920×793 fit1920×1080 actual detail16, shadow true, SI surface materials true, camera turn2; 30 initial ambient native ticks, warmup tick31, 60 measured steps/renders on ticks32–91; camera smoothly changes zoom6882→8000 and pan1232,-734→1550,-912. Actual full packed RGB+owner, owner-only, depth f64 bit digests each frame, final SHA256, all physical state and ledger/work metadata exact across four traces. 60 distinct actual frames each. All full logical camera inputs and authoritative native model work matched. Native solver/raster/combined wall times exclude checksum and transport. ABBA sequence sequential, HID idle >6h; disk safe >3.10GiB throughout; no native competing build/benchmark, no thermal/performance warnings; usual background apps not killed. Before A1 Orca renderer51.3% and Orca19.1%, before A2 ego renderer24.2%; baseline variance and outlier disclosed. Candidate timings also improve against earlier exact independently measured same baseline with p95 raster11.16–11.62ms. No claim of zero background CPU.

| metric ms | A1 baseline | B1 candidate | B2 candidate | A2 baseline |
|---|---:|---:|---:|---:|
|solver p50|0.133|0.134|0.134|0.154|
|solver p95|0.154|0.153|0.152|0.168|
|raster p50|10.067|7.952|8.236|12.753|
|raster p95|12.253|8.659|9.022|14.905|
|combined p50|10.202|8.087|8.369|12.908|
|combined p95|12.390|8.792|9.156|15.065|
|combined max|21.914|8.893|9.623|16.731|
|<=16.667ms|58/60|60/60|60/60|59/60|
|<=8.333ms|0/60|38/60|29/60|0/60|

67/120 candidate native combined transactions <=8.333ms: **120Hz p95 gate still fails**. Exact moving native frame qualification only; not displayed FPS, transport latency, dynamic storm-scene or general all-scene performance claim. High zoom primary sample table optimization confirmed on M2 directionally even with baseline variation. All actual physics hashes same as previous exact PR30 M2 trace, 179926 live,6422 water tags, zero water ledger. Final native packed SHA1f9da5429719f6ebf47cfb48595bffbf4b7689021ba139a97988571871d6fc31, depth SHA97cbe4e6616f56ed01c0fb7863b449156abc8d1fa74f85155b5f4af2d5b62315 all four exact.

## Small lower-LOD guard (not full broad performance matrix)
Same 1920×793 camera/physical world and endpoints, requested/actual detail4, 12 measured moving renders per repeat (tick32–43), zoom6958→8000. Exact all 12 distinct packed/owner/depth frame digests and model state across all 4 traces. Actual raster workers1 (existing low-detail branch), native task provider width8. Baseline raster p50 18.055/18.202 vs candidate18.308/18.216ms (~0–1.4% variation), p95 19.857/18.878 vs18.847/18.868ms (small sample nearest rank p95=max). Combined median18.199/18.351 vs18.445/18.345ms. Essentially neutral within short-run variance, no meaningful regression demonstrated. All 48 lower-detail transactions >16.667ms because existing serial highzoom path; lower-detail parallelism is separate profiling/admission work, no implicit quality change. Do not infer LOD4 always faster or general lower-LOD qualification.

Raw logs contain all preflight CPU snapshots, idle/disk guards and exact per-frame timing/state/hash rows. Isolated temporary source/cache, no native service spawned, no source push. Candidate awaits independent review and PR integration. Stop Mac after this qualification. Future Cloud work: measure solid assembly/retain vs actual optimized sample-table worker phase, and wet-path per-strip base f64 depth copy/alloc vs actual primitive generation/composition before any further optimization.

## Reproducible raw traces

The exact moving-camera fixture is unchanged from [the M2 camera benchmark](M2-HIGH-ZOOM-CAMERA-BENCHMARK.md). Run it in isolated trees using main 4aa51f8 as baseline and the same source plus the exact material-sampling change as candidate. The lower-detail variant `voxel_lower_trace.blood.txt` and parser are in `benchmarks/fixtures/highzoom-camera`; use the same reproduction commands but copy the lower template instead of the moving template. the four full-detail and four lower-detail traces are in benchmarks/results/m2-demand-*.jsonl.

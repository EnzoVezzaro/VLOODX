# Actual M2 camera-invalidated highzoom native scene15

Same exact PR29 c7ef46e4940eeea8cb1fbc3fcd543959a2d48e32 and PR30 e933d78b210df9187ea40cd7503fdd1a2ca642f7; same native Blood 0.0.26 #26b18274 actual Mac14,7 M2 16GiB, native width8, actual 1920×793 fit1920×1080, turn2, shadow on, grid off, detail16, surface_materials=true. Same initial30 ambient ticks, warmup tick31 at zoom6864, 60 measured actual native state steps + full render calls (ticks32–91). Every render changes camera pan and zoom. Neutral pan reset before computing anchor ensures smooth path, no alternating feedback. Actual measured zoom6882→8000 (UI cap), pan(1232,-734)→(1550,-912). Exact same camera and state metadata across builds. Four ABBA repeats sequentially; no heavy test/build competition, preflight background CPU reported, no thermal warnings. Native per-frame FNV-style full framebuffer packed RGB/owner, owner-only, and f64 depth bit digest outside timed windows; final full SHA-256 also outside measurement. Not browser, display or transport throughput.

| Metric ms | PR29 A1/A2 | PR30 B1/B2 |
|---|---:|---:|
|solver p50|0.134/0.133|0.136/0.134|
|solver p95|0.150/0.147|0.153/0.153|
|raster p50|13.756/14.003|10.062/10.076|
|raster p95|14.640/14.716|11.624/11.158|
|combined p50|13.889/14.133|10.206/10.208|
|combined p95|14.772/14.846|11.769/11.293|
|combined max|17.802/15.260|13.041/12.383|
|<=16.667ms|59/60;60/60|60/60;60/60|
|<=8.333ms|0/60;0/60|0/60;0/60|

All 60 actual packed, owner-only and depth digests distinct in each of four runs; exact repeat equality for all 60 within each build. Across old and corrected render, camera pose, tick, live cells, moved cells and ledger each match; final all-cell state and initial/final water-head SHA256 exactly as fixed-camera evidence, 179926 live cells,6422 water tags, zero water ledger. Old/new output intentionally differs because geometry and material coverage correction; no speed-only exact visual parity assertion. Full source, raw JSON and build/safety logs archived. Native cumulative camera motion throughput/latency improved measurably, but 120Hz transaction budget fails all 240; no generalized 60/120 display FPS or full active hydraulic claim. Raster >98% synchronous time, so profile actual cold/highzoom solid reconstruction and serial optical water phase next. Warm cache result separately documented; do not conflate.

No production changes or live Matter Lab modification. Free disk always >=3.10GiB during both builds and final run, idle >5.8h, isolated directories only. No remaining native process.

## Reproduce in isolated source trees

The archived Blood fixture templates use `.blood.txt` so the normal compiler does not discover duplicate diagnostics. They can be copied into an isolated archive of each exact source revision, not the live checkout. Use the same pinned native Blood 0.0.26 compiler, isolated build/cache, and eight native workers. Run the four binaries A/B/B/A sequentially on an idle M2; archive JSON lines and compare native state and full frame hashes. Use `summarize.py` on the four raw traces. The measured traces are retained as `benchmarks/results/m2-highzoom-camera-M*.jsonl`.

```sh
# With REPO containing both exact commits and HARNESS pointing to the fixtures.
mkdir -p "$WORK"
for rev in c7ef46e e933d78; do
  mkdir -p "$WORK/$rev"
  git -C "$REPO" archive "$rev" | tar -x -C "$WORK/$rev"
  cp "$HARNESS/voxel_moving_trace.blood.txt" "$WORK/$rev/src/voxel_pr30_highzoom_trace_temp.blood"
  cp "$HARNESS/native_trace.blood.txt" "$WORK/$rev/src/native_pr30_highzoom_trace.blood"
  (cd "$WORK/$rev"; BLOOD_JOBS=1 BLOOD_CACHE_DIR="$WORK/cache-$rev" blood build vloodx.native_pr30_highzoom_trace.main --release --symbols -o "$WORK/$rev/native-highzoom-trace")
done
BLOOD_THREADS=8 "$WORK/c7ef46e/native-highzoom-trace" > MA1.jsonl
BLOOD_THREADS=8 "$WORK/e933d78/native-highzoom-trace" > MB1.jsonl
BLOOD_THREADS=8 "$WORK/e933d78/native-highzoom-trace" > MB2.jsonl
BLOOD_THREADS=8 "$WORK/c7ef46e/native-highzoom-trace" > MA2.jsonl
python3 "$HARNESS/summarize.py" MA1.jsonl MB1.jsonl MB2.jsonl MA2.jsonl
```

## Warm fixed-camera result

# Actual M2 native PR29/PR30 warm fixed-camera high-zoom trace

Hardware Mac14,7 Apple M2 16GiB; Blood 0.0.26 #26b18274 store #33f2e756, release --symbols, native PoolTasks actual width8. Exact PR29 c7ef46e4940eeea8cb1fbc3fcd543959a2d48e32 and PR30 e933d78b210df9187ea40cd7503fdd1a2ca642f7. Both isolated minimal actual source archives, source unchanged except two diagnostic modules. Normal background macOS and Orca/WindowServer CPU visible in preflight, no competing heavy compiler/test/benchmark, no simultaneous worker. No thermal/performance warning recorded. No preparation or I/O/serialization included in measured step or raster windows. Each run separately initial30 ambient ticks, warmup tick31, 60 actual render calls on ticks32–91; 2 zooms/run and 8 worker tasks. No synthetic frame/pixel hash. See raw A1/B1/B2/A2 JSON lines and preflight ABBA.log.

| Zoom | baseline solver p95 ms A1/A2 | candidate solver p95 B1/B2 | baseline raster p95 | candidate raster p95 | baseline combined p95 | candidate combined p95 |
|---|---:|---:|---:|---:|---:|---:|
|6864,39.6px/cell|.137/.134|.135/.132|1.370/1.273|1.166/1.158|1.488/1.412|1.292/1.277|
|8000,46.15px/cell|.133/.134|.135/.139|1.261/1.265|1.168/1.165|1.393/1.383|1.289/1.292|

All 480 measured transactions (240 per build) meet <=8.333ms. Camera fixed and same exact 1920×793 geometry/depth/quality semantics, requested/actual detail16, SI material option true, no visual quality reduction. All four repeated runs preserve initial/final exact same all-cell state SHA 788e108fb4feac91d7a10652106046ff79ab201840129cddbbb2738ef7fd7a4e, initial water height SHA 77e69fa57da96f9b0370c03613121430c6cfc0812b0c7d46c7a33824092a006b, final 7eeddd2d1aa8a3027cfcfc0436436d1b7d97adbf1e60051d22222108507a66c2, native tick91 with zero water ledger, 179926 live cells, 6422 water tags. Final packed RGB+owner/depth hashes repeat exactly within each build and differ across old/new as intended for prior qualified visual fixes. Native visible pixels 1522533→1522560 at39.6 and both1522560 at max. Final depth hashes match earlier tick30 static view capture. **This is a warmed-up fixed-camera, largely static visible region with retained solid layer; global water-head changes do not prove every frame is visually different. This is not a 120 distinct FPS, moving-camera, cold-cache, dynamic-rain or general engine throughput claim.** Future bottleneck measurement must include deterministic moving camera and actual visibly changing liquid with matched physical work; profiling highzoom cold solid binning/material tables and serial 4x4 water optics remains relevant there.

Free before/after A build 3536736256/3455660032 bytes; B 3455655936/3374252032; after final run3373871104, always >2.5GiB. HID idle remained >5.8h. No modification to live server or user projects. Isolated cache67/68MiB. No persistent process left.

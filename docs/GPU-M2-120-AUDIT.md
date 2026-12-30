# M2 audit and 120 Hz acceptance plan

Source revision 61dd75f51a918403b386d4f181ab173dbcfcd92c.
Read-only analysis of [previously captured traces](../benchmarks/gpu/m2-787729e).
No new timing run. No Minecraft measurement.

## Recalculation

For each mode concatenate samples 61 through 300 of both warm processes.
Use nearest rank for quantiles and count elapsed values at or below
1,000,000,000 / 120 ns. Add stage times within each sample before ranking.
Keep the two experiments separate.

| Trace and mode | Model + raster p50 / p95 / p99 ms | Within 8.333… ms | Raster alone within budget |
|---|---|---:|---:|
| abba6 CPU | 11.711 / 18.374 / 19.914 | 52/480 | 122/480 |
| abba6 verified display | 12.358 / 18.995 / 22.575 | 28/480 | 88/480 |
| pair4 direct display | 13.810 / 21.775 / 39.952 | 19/480 | 83/480 |
| pair4 verified display | 14.684 / 31.323 / 73.157 | 5/480 | 49/480 |

Direct display averaged 19.43 confirmed intervals/s (480 divided by
the sum of their durations). 441/480 intervals rounded to 50 ms and
zero met the 120 Hz period. Mean tick-to-confirmation was 44.04 ms versus
51.46 ms between presentations. The 7.42 ms difference includes work outside
the timer and callback timing variation. SHA-256 of 16,588,800 bytes,
JSON and stdout flush occur after timing in sequence.m. Measure them separately.

For each direct sample subtract pack_ns and transfer_wall_ns from sink_wall_ns.
The remainder is 27.717 ms median and 33.489 ms p95. It includes acquisition,
encoding, synchronization, presentation, callback and host work. No breakdown
can attribute the entire remainder to the compositor. GPU blit p95 was
0.244 ms. The two transfer metrics overlap. Do not sum them.

In abba6 CPU the same 94 of 240 ticks in both runs spent over 4 ms in the model.
Use ticks 61–70 as a matched trace (slow 62,64,65,66,67,69). Log support,
unsupported count, scanned cells, water refresh, weather and actual dirty tiles
before attributing the cause. Preserve traversal and accumulation order.

## Next changes in order

1. Keep Metal strict. Record first-frame view attachment, screen mode, visibility,
   drawable acquisition, command scheduled/completed, actual presentation time
   and callback wall time. Record transitions across spaces. Require zero failures
   in 20 cold processes per mode before promotion. pair4 failed 3/40.
2. Separate deterministic stepping from display demand. Scene 13 is 30 Hz
   (src/voxel_model_clock.blood). Benchmark fresh 120 Hz camera input over
   30 Hz state separately from a true 120 Hz mixed workload. Never advance
   scene 13 four times faster or count identical frames as new simulation.
3. Compare direct synchronous display with one blit-and-present command
   buffer and two bounded frame slots. Retain each immutable packed owner
   buffer until its actual presentation and picking lifetime ends. Track
   completion and presentation separately. Stop on errors, no CPU substitution.
   Keep simulation on its registered thread, AppKit on main. Record queue age,
   input-to-presentation latency and tick debt. Instrument without readback,
   then run the identical trace with full verification. Bound memory explicitly.
4. Compare scalar SDK render with existing render_pixels_parallel, logging
   actual workers, faces and internal raster time from metadata. Profile
   rebuild, water, layer clone, overlays and SDK output copying separately.
   The 1920×1080 packed copy is 15.82 MiB per frame. If copying dominates,
   test writing into a leased destination and retaining owner/depth by revision.
   For static cameras, invalidate tiles from old and new footprints, shadows,
   water normals, rain and edits. Invalidate fully on camera or LOD change
   until reprojection parity is proved. Preserve exact RGB, depth and owner.
5. Re-run cold and warm ABBA with a verified 120 Hz or faster display. Report
   distinct camera frames, confirmed intervals, missed vblanks, p95/p99 and
   maximum stalls, physical ticks and backlog. A 120 Hz display needs one
   unique frame per refresh, judged against its measured refresh period.
   Budget candidate for concurrent stages is <=7 ms per producer frame and
   <=1 ms CPU submission. Validate full latency separately. Include rain,
   high zoom, active mixed, edit invalidation and streaming. Keep full
   depth and large-world checkpoint gaps explicit.

## Minecraft comparison

Pre-register exact edition/build, vanilla and optionally optimized profiles
separately, same host/display, frame cap, resolution, visible distance in
meters, camera route and equivalent visible geometry. Record differences in
shading, water, active entities, world generation and physical rates.
Separate steady traversal, cold chunk generation and repeated edits.
Compare application-level frame intervals, input latency, stalls, memory and
streaming time on both clients with the same capture method. Publish only
workload-specific findings. Keep additional physical simulation capabilities
and native SDK microbenchmarks separate from the gameplay comparison.

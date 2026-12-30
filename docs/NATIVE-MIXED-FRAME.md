# Full-HD native mixed frame cost

Mixed parcels, vapor markers and solids draw three full-height camera-facing faces on a full film. They can use the existing independent cube path with identical roof and side tint arithmetic. Its conservative column bound skips depth evaluation for hidden samples. Owner order, ties, grid, camera, physical state and face counts are unchanged. A test compares the original generic cube's depth and pixel arrays after each overlapping cube, including small sizes, clipped views and owner ties.

## Matched measurement

[Raw samples](../benchmarks/results/m2-mixed-frame-600.json) compare main `d3e59b7d0858574fff506496bdf8994369eca2f5` (A) with the recorded voxel raster blob (B). Apple M2 arm64, 16 GiB, macOS 26.6.2, native Blood 0.0.26 (#26b18274), single raster worker. In isolated copies of each revision apply the same [diagnostic patch](../benchmarks/results/m2-mixed-frame-probe.patch) with `git apply`, build `blood build vloodx.mixed_dense_profile.main --release -o build/frame` and run `/usr/bin/time -l ./build/frame` in A B B A A B order. Each process advances 600 physical ticks at 120 Hz from the same 1,024 solids and 4,096 water parcels with one cooled parcel. The first 120 ticks are reported separately. Tick 120 seeds frame history with a full frame. Ticks 121–600 each render and pack a delta against the preceding frame using `next_frame` with 1920×1080, turn 0, zoom 1000, zero pan, shadows enabled, grid off and requested detail 8. Mixed mode retains its native one-shape-per-body representation.

Values are medians of three run percentiles, nearest rank, in ms. Combined timings measure the actual elapsed interval, including the tick and frame call. Hashing and logging occur after timing. This excludes host decoding, presentation and display synchronization.

| Measurement | A p50 | B p50 | A p95 | B p95 | A / B hits ≤8,333,333 ns |
|---|---:|---:|---:|---:|---:|
| Simulation 1–120 | 10.466 | 10.416 | 12.845 | 12.799 | 72 / 71 of 360 |
| Simulation 1–600 | 13.018 | 13.015 | 14.179 | 14.154 | 72 / 71 of 1,800 |
| Simulation 121–600 | 13.202 | 13.204 | 14.301 | 14.259 | 0 / 0 of 1,440 |
| Raster 121–600 | 19.424 | 14.356 | 21.082 | 16.063 | 0 / 0 of 1,440 |
| Packing 121–600 | 1.863 | 1.851 | 2.207 | 2.196 | 1,440 / 1,440 of 1,440 |
| Frame call 121–600 | 21.272 | 16.259 | 22.927 | 18.010 | 0 / 0 of 1,440 |
| Tick plus frame 121–600 | 34.802 | 29.689 | 37.181 | 32.201 | 0 / 0 of 1,440 |

All three combined p50 and p95 comparisons improved. The median still exceeds the 120 Hz budget by 21.356 ms before presentation. Native raster remains the largest component. Simulation alone also exceeds budget.

All runs allocated 19,627,847,330 cumulative bytes in 71,000 allocations with zero measured buffer copies, including the frame probe and hashes. Median peak footprint fell from 63,504,816 to 63,209,880 bytes. Worst footprint rose from 63,685,040 to 65,307,032 bytes and worst RSS from 64,978,944 to 66,617,344 bytes. There is no claim of lower worst-case memory.

Every run matched all 481 packet hashes, owner dictionary hashes, visible counts and packet sizes. Each probe line before the JSON report contains tick, simulation ns, raster ns, pack ns, frame ns, combined ns, visible count, packet length, packet SHA-256 and owner JSON SHA-256. SHA-256 of fields 1 and 7–10 joined with single spaces and a newline per frame was `e38251b62b46844058057a2ece75c85b6ec4b369d1df107df160e5b124e28f21` for all runs.

The final 1,025 solids and 4,095 liquid parcels produced 10,726,705 water contacts and 6,177,421 thermal contacts, mass residual 0 kg and energy residual 0.00007331371307373047 J. State SHA-256 was `9555a382748bdc733ec321d6f264c92d360e038eebc2e213f59a1daad1882e06` and checkpoint SHA-256 was `a88e57d7107b4f02b75c5d491d4c8e0949a4de26e2cbb5e138c4dbb1ad3a4a0c`.

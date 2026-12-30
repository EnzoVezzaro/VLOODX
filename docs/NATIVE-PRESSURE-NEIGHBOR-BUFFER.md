# Exact buffered native liquid pressure neighbors

For 512+ ordinary liquid parcels, the pressure tick builds a sorted reference-position candidate graph at radius h+skin (skin=0.09375h), where h is the original pressure support radius. Between Jacobi passes it validates that every current position moved no farther than 0.499 skin from its reference pose. Pair-relative motion is consequently bounded below one full skin, with a conservative 0.002 skin margin for floating-point boundaries. Before each original projection, and again before final velocity smoothing, it re-filters the expanded candidates from **current** positions using exactly the original squared-support predicate r²<h². Any displacement outside the guard rebuilds the expanded candidates first. No approximate/stale actual neighbor, neighbor-count cap, kernel substitution or altered sum order is used; ordered rows remain ascending. For lower counts the existing exact per-pass neighborhood build remains. Scratch can survive across ticks. It is excluded from serialized and authoritative state. Thermal exchange filters a valid cached graph or builds exact rows directly after a guard crossing. The next prediction validates the cache again.

## Dense mixed workload, 600 ticks

The previous shell extended 0.25h beyond support. A smaller shell trades fewer rejected candidates per projection for more frequent rebuilds. Single exploratory runs at 0.1875h, 0.125h, 0.09375h and 0.0625h preserved both hashes and all ledgers. At 0.0625h constraint p50 was lowest (2.176 ms), but neighbor preparation p95 rose to 3.587 ms compared with 2.863 ms at 0.09375h. The selected 0.09375h variant also skips building an expanded graph solely for an expired thermal query.

[Matched measurements and tick and constraint samples](../benchmarks/results/m2-pressure-shell-600.json) compare `b12e7f98ec99a123578a6857194ba641601f3631` (A) and the indicated particle fluid source blob (B). Apple M2, 16 GiB, macOS 26.6.2 arm64, Blood 0.0.26 release, CPU only. Build each with `blood build vloodx.mixed_dense_profile.main --release -o build/profile` and run the binaries in A B B A A B order, fresh process each time. No warmup or discarded ticks. The unchanged dense fixture starts with 1,024 solids and 4,096 water parcels, cools one parcel and advances all 5,120 elements for 600 ticks at 120 Hz. Values are medians of three nearest-rank run percentiles in milliseconds. Constraint time is nested inside the liquid step and total tick.

| Stage | A p50 | B p50 | A p95 | B p95 |
|---|---:|---:|---:|---:|
| Constraint accumulation | 3.512 | 2.382 | 3.866 | 2.538 |
| Neighbor preparation | 2.627 | 2.057 | 2.762 | 2.815 |
| Liquid step | 7.507 | 5.890 | 7.999 | 6.692 |
| Thermal and phase | 2.120 | 2.935 | 4.174 | 3.071 |
| Complete instrumented tick | 16.726 | 15.957 | 19.864 | 17.311 |

The tradeoff is higher thermal median and slightly higher neighbor p95. Per 600 ticks, cumulative measured allocations rose from 23,217 to 33,337 and allocated bytes from 969,249,348 to 1,234,229,808. Those counters measure allocation traffic, not peak memory. Buffer copies remained zero. Only 23, 24 and 24 candidate ticks met 8.333 ms. These CPU measurements exclude raster and display.

All six runs ended with 1,025 solids, 4,095 liquid parcels, 10,726,705 water contacts, 6,177,421 thermal contacts, 0 kg mass residual and 0.00007331371307373047 J energy residual. Each matched state SHA-256 `9555a382748bdc733ec321d6f264c92d360e038eebc2e213f59a1daad1882e06` and checkpoint SHA-256 `a88e57d7107b4f02b75c5d491d4c8e0949a4de26e2cbb5e138c4dbb1ad3a4a0c` exactly.

## Historical 0.25h shell, 60 ticks

Base `0d0e769e3046b5c43feb99ae53803986918c0c70` (ca7647d plus exact cube bucket revalidation). Blood 0.0.26 native Linux x86_64, CPU affinity 3, six alternating matched runs of the unchanged 5,120-element ordinary dense coupled 60-tick fixture:

| Variant | p50 ns | p95 ns |
|---|---:|---:|
| base | 22190669 | 33079686 |
| buffered | 17234414 | 22656871 |
| buffered | 17859509 | 26808288 |
| base | 18356629 | 32459596 |
| base | 19001484 | 27150722 |
| buffered | 15449772 | 22543497 |

Median per-run p50 19.001 → 17.234 ms (9.3% lower); median p95 32.460 → 22.657 ms (30.2% lower). Every candidate p50 and p95 is below every base reading, despite visible shared cloud jitter. Mac target qualification remains separate; no 120 Hz wall-clock or render FPS claim.

All six runs preserved byte-identical snapshot SHA256 `203b29010962cf1c7f67850b5734cc12a85a6fc8a525481b584b614717479890` and complete checkpoint SHA256 `9f97129b3b592bed234425ef78736eef77acdb77fded316d925b668d0be13eda`, zero mass residual, energy residual 5.233287811279297e-5 J, 215440 thermal contacts and 449308 fluid contacts. Eleven native targeted tests passed, including an initially buffered but noninteracting parcel entering support without invalidating the reference, a formerly absent parcel crossing the guard and forcing rebuild, exact dense ordered rows after each consecutive projection, existing all-pairs reference, 4096 capacity, dispersed sparse, water/solid, porous-soil and water/ice/vapor continuation. Final exact benchmark re-run passed after avoiding unused buffer allocation in the below-threshold path.

M2 three matched pairs: median p50 10.060→8.828 ms and median p95 14.532→13.329 ms, all exact checksum/contact/energy/mass ledgers. The 120Hz model budget remains open. [Raw measurements](../benchmarks/results/m2-native-pressure-neighbor-buffer-2026-12-29.json).

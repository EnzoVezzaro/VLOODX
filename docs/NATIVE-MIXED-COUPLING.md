# Dense mixed coupling on Apple M2

## Attribution

A temporary Blood probe measured broadphase refresh around each indexed sweep, then timed candidate span lookup and the live pair loop separately for every parcel. It also counted span lengths and calls passing the three-axis rejection test. The unchanged 600-tick run matched both pinned hashes and ledgers. Per-row clocks and counters add overhead, so only the stock profile below is used for the speed comparison.

| Diagnostic phase | p50 ms | p95 ms |
|---|---:|---:|
| Refresh | 0.097 | 0.112 |
| Candidate lookup | 1.151 | 1.480 |
| Pair loop | 3.791 | 4.352 |

Of 73,375,942 candidates in 19,680,578 rows, 14,913,521 passed the axis tests and 10,726,705 produced contacts. Most work was in the loop over live pairs. The first inlining experiment on the pair helper alone measured coupling p50 4.836 ms. Including sphere–cube contact measured 4.628 ms in a separate screening run. The final selection keeps the same candidate order, live body reads after each impulse, contact rejection, friction arithmetic, support and solver passes. No public layout, timestep, renderer or solver change.

## Measurement

[Per-run counters, phase percentiles, raw coupling and tick samples](../benchmarks/results/m2-coupling-600.json) identify the changed Blood blobs against main `50944117f2f87ee641a4958cd175a7f33b815058`. Apple M2 arm64, 16 GiB, macOS 26.6.2, Blood 0.0.26 (#26b18274) CPU release. Build each with `blood build vloodx.mixed_dense_profile.main --release -o build/profile` and run `/usr/bin/time -l ./build/profile` in A B B A A B order. Fresh processes, 600 consecutive 120 Hz ticks each, 1,024 initial solids and 4,096 liquid parcels with one cooled parcel. The whole run includes startup ticks. The steady window uses ticks 121–600, excluding the first simulated second. Report medians of three nearest-rank percentiles per version. Tick timing excludes rendering, display, checkpoint encoding and report generation. Peak memory includes the entire process.

The selected build inlines `couple_pair`, `sphere_cube` and `candidate_span`. It leaves the shared impulse resolver unchanged. The native profile executable grew from 1,115,873 to 1,132,418 bytes.

| Time (ms) | A p50 | B p50 | A p95 | B p95 |
|---|---:|---:|---:|---:|
| Coupling | 5.147 | 4.528 | 5.853 | 5.167 |
| Steady coupling | 5.376 | 4.718 | 5.867 | 5.211 |
| Complete tick | 13.753 | 13.100 | 14.884 | 14.210 |
| Steady complete tick | 14.077 | 13.313 | 14.970 | 14.281 |
| Liquid step | 4.780 | 4.747 | 5.356 | 5.383 |

All three whole-tick medians improved. Whole-tick p95 improved in two pairs and rose from 14.834 to 15.064 ms in the first pair. Under 8,333,333 ns (inclusive), A reached 72/1,800 ticks and B reached 71/1,800. Neither reached the budget on any of the 1,440 steady ticks. At 16,666,667 ns the respective counts were 1,793 and 1,800. The liquid step is now the largest median phase. These figures do not establish sustained 120 Hz or delivered FPS.

Every run allocated 673,500,124 bytes in 11,837 allocations with zero buffer copies. Median peak footprint was 12,829,008 bytes for A and 12,747,112 for B. Maximum peak footprint rose from 12,829,008 to 13,828,456 bytes. Median maximum RSS was 14,106,624 vs 14,024,704 bytes and worst RSS was 14,106,624 vs 15,106,048 bytes. The baseline executable had already been used for the RSS investigation. The candidate was freshly built.

All six runs matched 1,025 final solids, 4,095 liquid parcels, 10,726,705 water contacts, 6,177,421 thermal contacts, mass residual 0 kg and energy residual 0.00007331371307373047 J. State SHA-256 was `9555a382748bdc733ec321d6f264c92d360e038eebc2e213f59a1daad1882e06` and checkpoint SHA-256 was `a88e57d7107b4f02b75c5d491d4c8e0949a4de26e2cbb5e138c4dbb1ad3a4a0c`.

## Investigating the earlier RSS maximum

The prior #62 measurement had one 16,482,304-byte maximum RSS versus an earlier baseline maximum of 14,942,208. A separate repeat used the retained #62 baseline release executable (110deb73) and freshly built 50944117 in the same A B B A A B order. The old RSS peaks were 14,729,216 / 15,122,432 / 14,123,008 bytes. Current main reached 16,613,376 / 14,401,536 / 14,106,624 bytes. The high first observation recurred despite unchanged per-run allocation counters within each version.

A diagnostic 50944117 build exiting after the final snapshot checks and before saving the checkpoint reached 11,501,568 / 10,141,696 / 10,158,080 bytes. This diagnostic omits checkpoint, hashes and JSON output and is excluded from correctness and timing comparisons. It indicates that end-of-run processing contributes to the observed peak. It does not separate encoder, allocator or launch effects, or establish a worst-case bound. The retained workspace has bounded capacity and the full-run RSS variation remains relevant.

For a separate launch control, each process used its own fresh, byte-compared copy of the corresponding executable in B A A B B A order. Both variants showed higher peaks. Worst RSS was 16,924,672 bytes for A and 16,105,472 for B. Worst peak footprint was 15,663,464 vs 14,844,288 bytes. This reverses the direction of the worst RSS difference in the primary comparison, so a persistent RSS regression cannot be inferred from that pair alone. All three fresh-copy pairs improved whole-tick p50 and p95, with median p50/p95 13.784/15.006 ms for A and 13.121/14.211 ms for B. All physical invariants and allocation counts matched.

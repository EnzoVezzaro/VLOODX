# Native compact dense fluid index

The native 120 Hz pressure, density and thermal consumers keep the exact original CSR adjacency and sorted per-particle summation order. A new derived index is used only when the padded occupied support-cell bounding volume is at most eight times the number of parcels and no more than 32,768 cells. It uses direct integer cell addresses and linked parcel lists retaining original indices, rather than removing/inserting a vector in a hash map for every parcel and repeatedly hashing the same occupied cell. Empty padding covers every adjacent support cell. Candidate indices remain sorted and the original exact squared-distance support predicate is retained. No particle or physical state is reordered, no approximation or stale index is used, and sparse dispersed worlds still use the original map implementation. Both paths retain all four Jacobi projections.

Base 366f0240802909efff9f2bb7f08140ab16432fb9. Pinned Blood 0.0.26 native Linux x86_64; single CPU affinity 3, same exact original contiguous mixed world benchmark (1,024 solids + 4,096 water parcels, 60 native ticks, one water parcel freezes). Six alternating runs, base/candidate/candidate/base/base/candidate, raw ns:

| Variant | p50 ns | p95 ns |
|---|---:|---:|
| base | 40294308 | 53312794 |
| candidate | 36387070 | 42588712 |
| candidate | 32891905 | 43859988 |
| base | 36401271 | 50098614 |
| base | 40052259 | 84193583 |
| candidate | 39744301 | 59415648 |

Median of per-run p50 40.052 → 36.387 ms (9.15% lower), median p95 53.313 → 43.860 ms (17.73% lower). Shared cloud workload has visible tail variation (the worst candidate is slower than the best baseline); this is evidence for a scoped candidate, not a target M2 speed claim, not a demonstrated 8.33ms real-time physics step. No rendered FPS claim.

Every one of the six produced byte-identical state SHA256 `203b29010962cf1c7f67850b5734cc12a85a6fc8a525481b584b614717479890`, complete checkpoint SHA256 `9f97129b3b592bed234425ef78736eef77acdb77fded316d925b668d0be13eda`, zero mass residual, energy residual 5.233287811279297e-5 J, 215440 thermal contacts and 449308 fluid contacts. Six independent native targeted tests passed, including direct vs fresh O(N²) reference across dynamic positions, sparse fallback against the same all-pairs reference, 4096-parcel capacity, fused projection, native mixed tank. No weapon fixture used.

Reproduce with `blood build vloodx.mixed_dense_benchmark.main --release -o /tmp/mixed-dense`; `/tmp/mixed-dense`. Compare on the same hardware and complete checkpoint/state hashes.

Target M2 matched run, three alternating baseline/candidate pairs: median p50 23.380 → 21.458 ms, median p95 25.189 → 22.963 ms (8.84% lower). All six snapshot/checkpoint hashes and physical ledgers exactly match the prior 5,120-element fixture. This is native solver-only timing; the dense world still misses both 60 and 120 Hz budgets. [Raw results](../benchmarks/results/m2-native-direct-fluid-index-2026-12-29.json).

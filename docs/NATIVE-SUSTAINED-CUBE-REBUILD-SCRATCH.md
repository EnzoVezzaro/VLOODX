# Sustained native cube broadphase rebuild capacity

The original 60-tick dense benchmark is not representative of longer-running ordinary interactions. On exact physical base 2c5edfe7bccaf83e6bfa1bf204065fc78a8504b1, the same original 5,120-body fixture (native dense grid, migrate 800, cool first water identity to force one phase change, 600 native ticks) had 523072 allocations and 6,635,969,074 heap bytes within the physics steps. Actual Cloud p50 progressed from 16.87ms in the first 60 to approximately 33–38ms in later 60-tick windows, preserving all physical elements and actual contact/thermal ledgers.

Official pinned Blood `profile --alloc --heap-live` on the exact 600-tick workload identified 545.9K whole-program allocations /6354.4MiB allocated /6 buffer copies /zero live at exit (peak5.5MiB), including 1720MiB at cube build_at indices, 8146 changed-bucket rebuilds, and multiple Map reindex allocations totaling over 2GiB. Prior native exact bucket revalidation reduced early rebuilds but late ordinary solids continue changing buckets. A change in any bucket still requires rebuilding every derived row; it does **not** require discarding vector/map storage capacity.

Now each such rebuild clears all previous keys, linked lists/bits, bins, candidate cache and contiguous spans, and reserves bounded native scratch capacity before regenerating current exact contents. Dense index construction remains the same. Sparse bins reserve current body count; sparse cache reserves four entries per current cube initially, and may grow as necessary; candidate span capacity is 27 entries per body initially. Actual search pitch, bounds, sorted original IDs, validation of each current bucket, every original physical sweep and narrow phase are unchanged. No old candidate span survives changed buckets. Native test warms a sparse world, actually moves a cube across a bucket boundary, refreshes every row with zero new heap allocation/bytes/copies, and compares all resulting candidates to a freshly built exact index. Scratch belongs only to the existing native Index lifetime; no extra persistent world memory or checkpoint metadata is introduced.

Native Blood0.0.26 Linux x86_64, CPU affinity3, adjacent 600-tick candidate/base/candidate:

| Variant | p50 ns | p95 ns | physics allocs | physics bytes | copies |
|---|---:|---:|---:|---:|---:|
| candidate | 34664658 | 48192128 | 64249 | 2548672066 | 0 |
| base | 34508758 | 47693336 | 523072 | 6635969074 | 0 |
| candidate | 34281984 | 46515933 | 64249 | 2548672066 | 0 |

87.7% fewer physical interval allocations and 61.6% fewer allocated bytes, but Cloud timings essentially unchanged. Target M2 matched sustained qualification is required; no 60/120 Hz wall-clock or rendered FPS claim. Prior 60-tick results are not substituted for sustained measurements.

All runs preserved exact 600-tick snapshot SHA256 `9555a382748bdc733ec321d6f264c92d360e038eebc2e213f59a1daad1882e06` and complete checkpoint SHA256 `a88e57d7107b4f02b75c5d491d4c8e0949a4de26e2cbb5e138c4dbb1ad3a4a0c`, zero mass residual, energy residual 7.331371307373047e-5 J, 6177421 thermal contacts, 10726705 fluid contacts. Nine targeted native ordinary regression tests passed, including warm zero-allocation changed-bucket rebuild with fresh parity, span/direct/sparse reference parity, live crossing and current bounds, native coupled water/cube, porous soil and water/ice/vapor continuation.

M2 actual matched 600-model-step runs including prior graph scratch: native aggregate allocations498,556→39,733 (92.0% lower), accumulated bytes5.614→1.527 GB (72.8% lower), exact same full checkpoint, snapshot and conservation/contact ledgers; median p95 23.529→23.290 ms essentially flat, no sustained 120 claim. This is a major memory-traffic reduction, not process peak RSS. [Raw target traces](../benchmarks/results/m2-sustained-cube-rebuild-2026-12-29.json).

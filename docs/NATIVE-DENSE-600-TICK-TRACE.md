# Sustained native dense physical workload

This extends the same 5,120-element native ordinary mixed water/solid fixture from 60 to 600 actual 120Hz physical ticks (five model seconds); no display/resolution involved. The full unfiltered per-tick nanosecond trace, p50/p95/p99/max, and budget counts are preserved alongside physical ledgers and exact final SHA. Every run uses a new native world and the same initial mass/geometry/one freeze input.

Run `blood build vloodx.mixed_dense_trace.main --release -o build/mixed-dense-trace`, then `./build/mixed-dense-trace`. All three M2 runs retained identical final snapshot and complete checkpoint, 5,120 solids/liquids, 10,726,705 fluid and 6,177,421 thermal contacts, zero mass residual, energy residual 7.331e-5 J. Native sample counts exclude fixture/checkpoint time and do not include rendering.

| Run | p50 | p95 | p99 | max | ≤16.67 ms | ≤8.33 ms |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 21.691 | 23.095 | 24.298 | 40.723 | 77/600 | 21/600 |
| 2 | 21.383 | 30.654 | 38.147 | 45.725 | 40/600 | 12/600 |
| 3 | 21.083 | 23.498 | 24.446 | 67.423 | 84/600 | 28/600 |

Units ms. Contact activity increases substantially after the initial short test, so the prior 60-tick p95 is not representative. Median p95 across repeats ≈23.498 ms, and the second run has extra host variability. The sustained 120/60 Hz physics gates are explicitly failed; the render/capture budget is separate. [All 1,800 raw physical step samples](../benchmarks/results/m2-native-dense-600-tick-2026-12-29.json).

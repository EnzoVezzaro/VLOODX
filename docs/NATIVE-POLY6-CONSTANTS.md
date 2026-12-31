# Reuse Poly6 constants in fluid diagnostics

The native density and final velocity sweeps use the same support radius and
kernel coefficient for every ordered neighbor. Calculate those constants
once per sweep instead of passing the full fluid to each kernel evaluation.
The scalar division, multiplication order, support cutoff, summation order,
viscosity, wall constraints and all pressure iterations remain unchanged.
No extra allocations or approximation are introduced.

## Matched engine benchmark

Blood 0.0.26, Linux x86-64 Cloud release builds. The parent is the native
zero-friction contact change on main; the README-only follow-up does not
change the engine. Four matched ABBA rounds, each uninstrumented and
phase-instrumented, use the existing 5,120-entity mixed scene for 600 ticks.
All eight runs produce identical full state and checkpoint hashes, contact
counts, solid/liquid counts and mass/energy receipts.

| Uninstrumented metric | Baseline | Candidate |
|---|---:|---:|
| p50 physical tick | 28.115 / 26.100 ms | 24.726 / 25.403 ms |
| p95 physical tick | 45.543 / 39.841 ms | 37.775 / 34.205 ms |
| p99 physical tick | 60.779 / 49.618 ms | 45.471 / 41.646 ms |
| Complete run | 18.120 / 16.613 s | 15.459 / 15.364 s |
| Peak RSS | 12,048 / 12,184 KiB | 12,184 / 12,180 KiB |

The conservative fastest-baseline/worst-candidate comparison is 1.027×
for p50, 1.055× for p95 and 1.075× for elapsed time. Instrumented diagnostic
phase medians fell from 0.284 / 0.284 ms to 0.241 / 0.254 ms. Whole instrumented
runs and final-velocity phase results were mixed; do not attribute every
wall-time difference to this change. Heap receipts match exactly: 11,837
allocations and 673,500,124 allocated bytes, no buffer copies. RSS ranges
overlap, so this is not a memory-reduction claim. These are physical ticks,
not rendered frames or measured M2 performance.

[Matched receipts](../benchmarks/results/cloud-native-poly6-constants-2026-12-31.json)

```sh
blood test --release -k 'hoisted Poly6 constants' --show-output
blood build vloodx.mixed_dense_trace.main --release -o /tmp/mixed-dense-trace
/tmp/mixed-dense-trace
blood build vloodx.mixed_dense_profile.main --release -o /tmp/mixed-dense-profile
/tmp/mixed-dense-profile
```

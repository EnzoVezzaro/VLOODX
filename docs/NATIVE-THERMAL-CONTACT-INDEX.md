# Reuse the thermal contact index

The mixed solver used to build a fresh solid spatial index during every
conduction pass. Retain that disposable index in the owning world instead.
It is separate from the mechanical contact index because thermal queries
have a different reach and tolerance. Each conduction sweep refreshes it
against the current live cubes; changed membership or pitch invokes the
existing exact rebuild/invalidation path. Ordered candidates, actual narrow
contact checks, conduction, phase changes and the physical clock are unchanged.
The cache is not serialized or authoritative and is rebuilt after restore.

The compact dense index has a fixed grid (at most 32,768 cells); each solid
appears in at most 27 candidate rows. Sparse retention is checked after
**every** conduction sweep, including unchanged solids with moving water:
retain at most 32 sparse query rows and 54 candidate entries per solid;
otherwise discard the entire index. The temporary query growth within a
single sweep is bounded by the existing 4,096 liquid and 1,536 solid limits.
A focused physical test compares cached and freshly rebuilt indexes through
movement, freezing and restore. Another tests 2,304 distinct empty queries
around stationary sparse solids, verifies over-cap discard, and then resumes.

## Actual mixed-world benchmark

Blood 0.0.26, Linux x86-64 Cloud native release, same 5,120-entity mixed
scene and 600 physical ticks, using PR #98 as baseline. Matched ABBA, each
configuration measured with and without phase profiling. All eight state and
checkpoint hashes, contact counts, mass and energy receipts match exactly.

| Uninstrumented metric | Baseline | Candidate |
|---|---:|---:|
| p50 tick | 25.826 / 26.617 ms | 24.133 / 23.388 ms |
| p95 tick | 50.701 / 41.582 ms | 33.564 / 32.872 ms |
| p99 tick | 94.655 / 56.225 ms | 45.529 / 41.424 ms |
| Complete run | 17.453 / 16.696 s | 14.856 / 14.451 s |
| Peak RSS | 12,220 / 12,208 KiB | 11,572 / 11,540 KiB |

The conservative fastest-baseline/worst-candidate ratios are 1.07× p50,
1.24× p95 and 1.12× elapsed time. Instrumented conduction medians were
3.636 / 3.381 ms versus 3.048 / 3.288 ms (at least 1.03× faster). The whole
instrumented results overlap; do not attribute all elapsed differences to
one phase. Allocation counts fell from 11,837 to 3,036 (74.4% fewer);
cumulative allocated bytes fell from 673,500,124 to 375,151,844 (44.3% fewer).
These are allocation traffic counters, not memory footprint. Profiling peak
RSS increased from 10,952 / 10,952 to 13,000 / 13,076 KiB; retained scratch
has a cost, and profiling and uninstrumented RSS results differ. No claim of
lower global memory use, M2 performance or rendering FPS.

[Matched receipts](../benchmarks/results/cloud-native-thermal-index-2026-12-31.json)

```sh
blood test --release -k 'thermal broadphase reuse' --show-output
blood test --release -k 'thermal sparse broadphase' --show-output
blood test --release -k 'thermal sparse scratch retention' --show-output
blood build vloodx.mixed_dense_trace.main --release -o /tmp/mixed-dense-trace
/tmp/mixed-dense-trace
blood build vloodx.mixed_dense_profile.main --release -o /tmp/mixed-dense-profile
/tmp/mixed-dense-profile
```

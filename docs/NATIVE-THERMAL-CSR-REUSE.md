# Reuse the native liquid CSR for thermal exchange

The mechanical liquid solver already owns bounded, disposable CSR scratch.
The thermal pass used to allocate another graph every tick. The owning
mixed scheduler now lends that scratch to thermal conduction: recompute
all ordered rows from current geometry, run the original thermal and
post-contact readers, then return the storage. The public fresh-graph
helper remains unchanged. No physical state or second retained graph is
introduced.

Phase changes may alter the parcel count while the graph is borrowed. It
is reclaimed only after the last reader, and only if the existing high-water
limit (`max(4096, parcel_count * 128)` entries) allows it. The next use always
rebuilds rows from live geometry; the old values cannot be used as a spatial
cache. A focused test compares fresh and recycled rows, verifies zero new
allocations once warm, swap-removal, and oversized scratch discard/rebuild.

## Actual mixed-world benchmark

Blood 0.0.26, Linux x86-64 Cloud native release, same 5,120-entity mixed
scene and 600 physical ticks, baseline PR #99. Two sets in opposite ABBA
and BAAB order, including four uninstrumented and four instrumented runs
per implementation. All 16 physical states, checkpoints, contact counts,
mass and energy receipts match exactly.

**Allocation traffic per 600-tick run:**

| Counter | Baseline | Candidate |
|---|---:|---:|
| Native thread allocations | 3,036 | 666 |
| Cumulative allocated bytes | 375,151,844 | 46,816,684 |
| Buffer copies | 0 | 0 |

That is 78.1% fewer allocations and 87.5% less cumulative allocated traffic;
it is not a reduction in total resident memory by those percentages. The
uninstrumented peak RSS ranges were 11,528–11,692 versus 11,276–11,444 KiB;
profiled RSS ranges overlapped (12,976–13,128 versus 12,840–13,064 KiB).

The machine showed substantial timing variation. Medians of the four
per-run measurements (milliseconds, except elapsed) are reported rather
than selecting the favorable runs:

| Metric | Uninstrumented baseline / candidate | Profiled baseline / candidate |
|---|---:|---:|
| p50 tick | 28.484 / 28.112 | 29.031 / 28.651 |
| p95 tick | 61.846 / 52.846 | 50.721 / 54.220 |
| p99 tick | 86.448 / 90.849 | 72.131 / 80.152 |
| Complete elapsed (s) | 20.080 / 18.994 | 19.782 / 19.152 |

Profiled conduction medians were 3.563 / 3.552 ms. Some tail measurements
regressed (notably profiled p99), others improved; no reliable overall
latency or FPS improvement is claimed. The repeatable gain is allocation
traffic at identical physical state, with no second retained CSR.

[Matched receipts](../benchmarks/results/cloud-native-thermal-csr-2026-12-31.json)

```sh
blood test --release -k 'thermal borrows and returns existing CSR capacity' --show-output
blood build vloodx.mixed_dense_trace.main --release -o /tmp/mixed-dense-trace
/tmp/mixed-dense-trace
blood build vloodx.mixed_dense_profile.main --release -o /tmp/mixed-dense-profile
/tmp/mixed-dense-profile
```

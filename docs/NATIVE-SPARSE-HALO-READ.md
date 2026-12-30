# Native sparse halo single-sample read

The separate sparse 16³ owning world already exposed a read-only halo: an 18³
neighborhood of 5,832 cells. Previously, the single-sample SDK and MCP adapters
allocated and queried that entire halo, then selected one element. The
native `sample_at` now performs one bounded logical-coordinate lookup. The
full `halo` operation is unchanged and is the independent parity oracle.
No physics, rendering, checkpoint format, C ABI, MCP schema, or wire result
changes. Native cell ID, material, moved tick, heat and moisture stay exact.
Outside the logical world is distinct from available-empty and unavailable
paged/window-closed storage. Reads never allocate sparse chunks.

The actual 2025-11-25 MCP structured result still includes its compatibility
text representation; this improvement does not omit either. See the
[tool result contract](https://modelcontextprotocol.io/specification/2025-11-25/server/tools).
An unrelated remaining limit: sparse checkpoint and region text responses can
exceed a practical stdio line budget. A bounded 256 KiB transfer like the
owning-world transport should be separately qualified; this change does not
increase supported checkpoint or region sizes.

## Corrected representative qualification

The original harness used stride 7 over 21 query positions (gcd=7): its timed
reads visited only occupied resident IDs 1, 8 and 15. Those historical raw
timings remain available and are labeled resident-only below. They were not
a mixed-class throughput measurement. Native exhaustive correctness tests
and the untimed full-halo oracle did independently exercise other states.

The corrected harness uses stride 5, gcd(5,21)=1, with an explicit
coverage assertion for every position and result-class assertions on actual
native outputs. On each timed read the flags, identity, material and moved
tick must match the expected native fixture, with MCP also checking
heat=8000mJ and moisture=100mg on thermal ID4. The C ABI exposes only the
existing four-word projection; the exact native checkpoint preserves all
thermal state. No ABI, schema, physics, or state mutation is introduced.

Matched release native MCP and SDK on Linux Cloud, pinned Blood 0.0.26
(#9278c48e), clean baseline PR42 a1941873539a87cd7021f963102be2ecbb1f8636
and the exact original PR47 native three-file delta. Corrected PR42 null
field guard remains unchanged. Two focused exhaustive native tests PASS,
check and lint exit 0. No production code change since original halo review.

Fixture: logical 100000×100000×128 sparse domain, 16 actual allocated
chunks, one paged out before reads, cross-host checkpoint unchanged, page
restore exact. The first one-read trial is intentionally resident only.
64/512 use all six classes and all 21 query positions. Each independent
process performs the same exact native read work; order alternates, one
warm round is excluded identically, no measured exclusion. The 12-pair
matrix has 156 processes including warmup; MCP64 repeat has 98 processes.
All 254 parity checks passed (checkpoint, full native MCP payload, C
projection and page restoration). Independently compare every query to
the unchanged complete native halo in warmup outside timing.

| Class | Reads per 64 | Reads per 512 |
|---|---:|---:|
| edge_resident | 6 | 50 |
| known_empty | 3 | 25 |
| outside_world | 9 | 72 |
| paged_unavailable | 6 | 48 |
| resident | 37 | 293 |
| thermal_resident | 3 | 24 |

| Reads | Host | Baseline p50 / p95 / p99 (ms) | Direct p50 / p95 / p99 (ms) | Median speedup |
|---:|---|---:|---:|---:|
| 1 | SDK | 0.052 / 0.059 / 0.059 | 0.009 / 0.009 / 0.009 | 6.04× |
| 1 | MCP | 0.131 / 0.312 / 0.312 | 0.060 / 0.088 / 0.088 | 2.20× |
| 64 | SDK | 3.825 / 4.309 / 4.309 | 0.163 / 0.530 / 0.530 | 23.49× |
| 64 | MCP | 8.064 / 9.824 / 9.824 | 3.031 / 4.141 / 4.141 | 2.66× |
| 512 | SDK | 29.845 / 31.057 / 31.057 | 1.189 / 1.392 / 1.392 | 25.11× |
| 512 | MCP | 65.534 / 69.015 / 69.015 | 24.552 / 26.592 / 26.592 | 2.67× |
| 64 repeat (48 pairs) | MCP | 7.935 / 13.136 / 16.767 | 3.153 / 5.111 / 6.109 | 2.52× |

At 512 mixed reads, median effective SDK host throughput is 17,155→430,722 reads/s
and MCP is 7,813→20,854 reads/s. Request/reply bytes are exactly
82,139/171,389 for both modes. Native host waiting median is
56.940→16.695 ms for all 512 reads. Process-wide MCP RSS median
5.79→5.56 MB is not a native allocation counter.
The direct path structurally eliminates the whole-halo temporary vector.
C read timings include equivalent ctypes output projection and per-call
timestamp instrumentation. MCP per-class timing includes native RPC
roundtrip and decode, from the existing per-call wire log. Aggregate
p95/p99 use nearest-rank; p99 equals maximum at 12/48 trials.

### Per-class individual latency, 512-read workload

| Class | SDK baseline p50/p95/p99 (µs) | SDK direct (µs) | MCP baseline (µs) | MCP direct (µs) |
|---|---:|---:|---:|---:|
| edge_resident | 48.29/81.74/154.74 | 1.92/2.45/8.37 | 103.20/182.85/243.87 | 38.52/75.39/188.42 |
| known_empty | 81.50/134.28/300.77 | 1.93/2.66/5.36 | 135.85/218.02/338.59 | 38.59/63.23/125.64 |
| outside_world | 47.12/78.49/146.35 | 1.91/2.16/3.72 | 98.83/180.75/260.82 | 38.72/72.43/143.80 |
| paged_unavailable | 66.39/125.75/197.56 | 1.90/2.14/2.46 | 101.30/183.11/319.92 | 38.55/78.21/141.70 |
| resident | 51.12/90.32/169.94 | 1.88/2.17/3.71 | 107.97/206.31/380.61 | 38.47/77.14/142.66 |
| thermal_resident | 46.71/71.38/120.36 | 1.88/2.35/3.60 | 102.58/192.46/563.22 | 38.97/79.90/147.00 |

All six class distributions improved at 512 reads on this host. These
are observed sparse-query throughput measurements, not a global engine
speedup, FPS guarantee, or hardware comparison. Raw trace files retain
every measured sample and exact projected/full/native checkpoint hashes.

Corrected raw traces (losslessly compacted JSON, exact objects unchanged):
- [12 paired mixed-class matrix](../benchmarks/results/cloud-native-direct-sparse-halo-mixed-2026-12-30.json)
- [48 paired mixed-class MCP64 repeat](../benchmarks/results/cloud-native-direct-sparse-halo-mixed-mcp64-repeat-2026-12-30.json)

Historical resident-only raw traces (unchanged original bytes):
- [Original 12-pair resident-only timings](../benchmarks/results/cloud-native-direct-sparse-halo-2026-12-30.json)
- [Original 48-pair resident-only MCP64 repeat](../benchmarks/results/cloud-native-direct-sparse-halo-mcp64-repeat-2026-12-30.json)

The original resident-only 512 median was 27.49× SDK and 2.43× MCP;
the initial resident-only 64 MCP tail regression (.013692→.014788s)
was not reproduced by its larger resident-only repeat. None of those
historical figures is used as the corrected mixed-class claim.

### Reproduction on the same machine with matched release binaries

```sh
python3 scripts/benchmark-sparse-halo.py \
  --baseline-mcp /path/to/baseline/vloodx-mcp \
  --candidate-mcp /path/to/candidate/vloodx-mcp \
  --baseline-sdk /path/to/baseline/libvloodx.so \
  --candidate-sdk /path/to/candidate/libvloodx.so \
  --rounds 12 --sizes 1 64 512 --output mixed.json
python3 scripts/benchmark-sparse-halo.py \
  --baseline-mcp /path/to/baseline/vloodx-mcp \
  --candidate-mcp /path/to/candidate/vloodx-mcp \
  --mcp-repeat --rounds 48 --sizes 64 --output repeat.json
```

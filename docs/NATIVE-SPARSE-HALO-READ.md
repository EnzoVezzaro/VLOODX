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

## Exact qualification

Linux Cloud, pinned Blood 0.0.26 (#9278c48e), native release libraries and
executables, candidate production files applied to exact PR42 3774e228
(main-based predecessor). The current docs-only stack base 356a8ad has the
same affected source bytes. A new CI run, not this historical run, qualifies
the integrated branch.

Native check PASS, focused exhaustive tests 2/2, lint exit 0. Existing
full-halo oracle compared all 5,832 positions for ordinary seams, partial
edges, sleeping, paged and region-closed storage. The external harness uses
16 actual allocated sparse chunks in a 100000×100000×128 logical domain (no
dense logical allocation), explicitly evicts one, reads only ordinary
materials, compares cross-host checkpoint and all C/MCP sample results,
checks invalid sentinels, and restores the page. The 12 paired trials per
API/size retain exact full MCP result and projected C output; 156 processes
including warmup. The repeated 64-MCP-read run has 48 matched pairs plus a
warm pair, all 98 exact. No timing exclusions, nearest-rank tails; p99 equals
max with these sample counts.

| Ordinary reads | Host | Baseline p50 / p95 / p99 (ms) | Direct p50 / p95 / p99 (ms) |
|---:|---|---:|---:|
| 1 | SDK | .0544 / .2121 / .2121 | .00686 / .0269 / .0269 |
| 64 | SDK | 3.503 / 3.909 / 3.909 | .126 / .190 / .190 |
| 512 | SDK | 27.079 / 34.186 / 34.186 | .985 / 3.279 / 3.279 |
| 1 | MCP | .118 / .231 / .231 | .0585 / .0928 / .0928 |
| 64 | MCP | 8.591 / 13.692 / 13.692 | 3.589 / 14.788 / 14.788 |
| 512 | MCP | 63.137 / 148.518 / 148.518 | 25.956 / 67.091 / 67.091 |
| 64 repeat | MCP | 8.125 / 20.289 / 41.896 | 3.157 / 4.721 / 8.946 |

512-read p50 improves 27.49× SDK and 2.43× MCP. The first small 64-read
MCP tail regression remains reported; it was not reproduced in the
predeclared larger repeat. 512-read request/reply bytes remain exactly
81,841 / 170,761; median host waiting decreases 54.678→18.113 ms.
MCP process-wide RSS median 5.71→5.47 MB; this is not a native allocation
counter. Native dense-halo vector allocation is structurally eliminated
for one sample; SDK latency includes the equivalent Python buffer
projection. These are sparse read timings, not a whole-engine speedup,
FPS, or hardware comparison.

Raw traces:
- [12-pair host/SDK measurements](../benchmarks/results/cloud-native-direct-sparse-halo-2026-12-30.json)
- [48-pair targeted MCP64 repeat](../benchmarks/results/cloud-native-direct-sparse-halo-mcp64-repeat-2026-12-30.json)

Reproduce using matched release SDK and MCP binaries on the same host:
```sh
python3 scripts/benchmark-sparse-halo.py \
  --baseline-mcp /path/to/baseline/vloodx-mcp \
  --candidate-mcp /path/to/candidate/vloodx-mcp \
  --baseline-sdk /path/to/baseline/libvloodx.so \
  --candidate-sdk /path/to/candidate/libvloodx.so \
  --rounds 12 --sizes 1 64 512 --output results.json
```

Reproduce the targeted tail check by invoking the same harness's
`mcp_once(binary,64,qualify=False)` for 49 alternating-order pairs (pair zero
warmup, 48 measured), comparing checkpoint, full, projected and restored
fields on every process, with nearest-rank .95 and .99 quantiles and no
sample exclusions. The independent full-halo oracle is exercised in the
initial main benchmark warmup. Exact binary hashes and per-process data
are in both JSON files.

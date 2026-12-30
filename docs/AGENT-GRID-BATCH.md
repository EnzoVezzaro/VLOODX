# Agent-first ordinary-grid authoring batch

This opt-in native Blood path removes repetitive snapshots from dense ordinary
scene **construction**, not simulation or rendering work. The MCP stdio
control plane stays compatible. The native engine remains the sole authority.

## Operation

1. `vloodx_world(grid_put_batch_status)` returns current dimensions, exact
   decimal tick/next ID, pitch and an explicit 512-cell limit.
2. `grid_put_batch` accepts `grid_cells:[{x,y,z,material},...]`, exact
   canonical decimal strings expected_grid_tick and expected_grid_next_id,
   and the exact expected_grid_profile object {width,depth,height,edge_dmm}
   from admission. The native preflight verifies the actual owning,
   unlinked ordinary grid, all bounds, supported material, duplicate empty
   targets, identity exhaustion, current dimensions/pitch and model tick/next ID.
3. In the same native call it prepares the compact receipt, rechecks the plan,
   and commits in request order through the **same accepted native put mutator**
   as single `put`. Receipt `tick,first_id,next_id,committed` supplies exact
   identity range; each input cell receives first_id + its zero-based order.
   No full grid, raster, checkpoint or delta is rebuilt to answer each edit.
4. Obtain an existing `snapshot`, `frame`, `inspect` or `checkpoint`
   when needed. The old operations and their responses do not change.

Only distinct, empty new cells qualify; no arbitrary erasures, moves, steps,
linked fine edits, or body/mixed/shallow authority conversions. Rejected
preflight changes no matter, IDs, clock or cache. No partial replay/rollback
clone. Valid accepted native insertion has no additional fallible linked
microcell step; external environment failure/allocation exhaustion is not a
recoverable transaction guarantee. The server returns its normal error if
response encoding fails *before* commit. The transient native plan is private,
not a host-supplied unchecked pointer.

One MCP process owns its one scratch world. Requests are applied in native
receipt order, and conflicting empty-cell batches or stale tick/ID
preconditions reject. The counter is not a global distributed epoch: reset
or an unrelated mutation can create the same counter value. Target state is
revalidated against the **current** world; clients must reacquire admission
after changing/restoring worlds. This is not a general cross-process atomic
transaction or reusable mutable memory lease.

## Qualification and interpretation

Run the native tests matching `native grid put batch`, then
`python3 scripts/benchmark-agent-grid-batch.py --binary build/vloodx-mcp
--rounds 12 --output evidence.json`.

The external client measures 1/64/512 exact ordinary inserts through existing
full and compact per-edit RPCs, and through batch admission + commit; all
include the same full final snapshot. Process setup and independent
checkpoint/frame/continuation qualification are excluded identically.
Both old modes remain useful so the comparison does not manufacture a slow
baseline by ignoring existing compact responses. An optional `--baseline`
can point to an actual unpatched binary. Exact checkpoint (also after one
native continuation tick), material runs, native packed RGB/owner pixels and
stable IDs must match before any timing is reported. Report p50/p95/p99
with sample counts, JSON request/reply bytes, RPC count, client encode/parse,
wall-time including native request/response, Linux process high-water RSS and
separate Python traced-peak allocation measurement. RSS is not allocation
count; no native allocator count or M2 performance is inferred.

For a correctness-only CI run: add `--validate-only --sizes 1 64`.

A workload-specific reduction is not a whole-engine speedup or simulation
FPS guarantee. Overall 100× is an ambitious research target only; no result
should be asserted before measured evidence on the same workload and
hardware.

## Why not replace JSON-RPC or expose writable world memory?

- [MCP 2025-11-25 tool results](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
  supports structured data and compatibility text, plus binary content.
  Keep the existing control plane and avoid unnecessary output.
- [Apache Arrow IPC](https://arrow.apache.org/docs/format/Columnar.html) shows
  why aligned fixed-width, separately described buffers can avoid decoding
  per-field objects. Vloodx should keep exact caller-owned C words for heavy
  data and separate bounded diagnostic agent control.
- [Cap'n Proto encoding](https://capnproto.org/encoding) demonstrates
  position-independent, explicitly bounded offsets, not magic zero-copy.
  An immutable native frame lease would need exact generation, dimensions,
  identity/depth/owner samples, bounded copy and retirement guards.
- [Linux memfd seals](https://man7.org/linux/man-pages/man2/memfd_create.2.html)
  permit a future explicit same-owner shared read-only frame descriptor,
  only after native lifecycle, process access and platform capability
  qualification. It is not part of this patch. MCP stdio remains JSON-RPC,
  not a silently changed binary protocol.


## Qualified Linux Cloud result

Pinned Blood 0.0.26, native CPU MCP stdio. The ordinary 24×24×4 world
receives the same material edit order. The same candidate executable runs
the existing full and compact per-cell API as baseline, avoiding unrelated
binary or engine changes. Twelve measured samples per path and size;
one warmup and one separate allocation-profile trial. Native setup and
independent parity checks are outside each measured operation. All paths
request the identical final full snapshot.

| Inserts | full p50 → batch | compact p50 → batch | full/compact p95 → batch | RPC full/compact → batch |
|---|---:|---:|---:|---:|
| 1 | 0.484 → 0.511 ms | 0.501 → 0.511 ms | 1.054 / 1.120 → 3.172 ms | 2 → 3 |
| 64 | 15.105 → 0.737 ms (20.5×) | 10.145 → 0.737 ms (13.8×) | 29.230 / 91.796 → 2.846 ms | 65 → 3 |
| 512 | 116.659 → 1.280 ms (91.1×) | 81.506 → 1.280 ms (63.7×) | 331.250 / 225.119 → 2.217 ms | 513 → 3 |

At 512 inserts, total median request+reply data fell from 4,874,813 B
(full) and 3,406,474 B (compact) to 32,856 B (148.4× and 103.7×).
Response bytes alone fell from 4,795,286 and 3,327,459 B to 14,801 B,
and Python traced peak for the separately instrumented profile was
285,820 / 285,812 → 85,952 B. Median server VmHWM about 8.02 / 8.00 →
8.14 MB, no server-memory reduction claim. The p95 and p99 values are the
same twelve-sample maximum; tail ratios are descriptive of these trials
only. Single insert is not a batch win. Keep the existing operation for
single-cell use.

All 126 measured/warmup/allocation-profile process trials matched their
size's exact initial/final checkpoint, full and compact snapshot,
native packed RGB/owner packet, first/last stable ID, and the native
checkpoint after a further tick. This is a real workload-specific
agent-authoring improvement, not 100× simulation, FPS, or M2 performance.

[Raw individual traces and invariant hashes](evidence/benchmarks/2026-12-30-agent-grid-batch/results.json).

### Independent comparison after reconciliation with main

The actual exact PR #42 native release binary was independently built against clean `main` with the same pinned compiler and workload. All 126 process trials passed exact parity. This confirms the original result, with more conservative observed tails:

| Inserts | full p50 → batch | compact p50 → batch | Full/compact p95 (= sample max) → batch |
|---|---:|---:|---:|
| 64 | 8.521 → 0.581 ms (14.7×) | 7.119 → 0.581 ms (12.3×) | See raw evidence |
| 512 | 115.606 → 1.279 ms (90.4×) | 73.709 → 1.279 ms (57.6×) | 163.800 / 102.574 → 4.123 ms |

At 512 inserts, 513 RPCs become three and total wire traffic drops by 148.4× versus full responses and 103.7× versus compact responses. Single edits remain better on the existing route. No whole-engine or native simulation FPS improvement is implied. [Exact-head independent trace](evidence/benchmarks/2026-12-30-agent-grid-batch/results-exact-main.json).

### Unified owning hydrostatic route

The existing world tool keeps its batch admission and single accepted
insertion mutator. When the explicit supported hydrostatic authority is
available, one raw structured key-presence check precedes every dispatch:
the four batch fields are exclusive to grid_put_batch, hydrostatic_case_id
to shallow_create_hydrostatic_pool, and obstacle to shallow_create_pool.
Irrelevant values AND explicit null reject before mutations, checkpoint
transfer/residency serials or clock changes. The matched correctness-only
1/64/512 validation retains the native checkpoint, full/compact snapshot,
RGB/owner frame and continuation hashes. Historical performance numbers
are not new measurements of the unified source.

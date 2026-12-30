# Native regionized mixed authority: local MCP and managed C

This experimental capability owns up to 64 actual native mixed XY tiles from
an eligible cold, unbonded ordinary lattice. Every parcel or solid exists in
exactly one local solver; stable IDs and a single exact 120 Hz clock are
global. There is no inactive shadow world or browser solver. Each region
admits at most 64 ordinary solids and 512 independent cold water parcels.
Read the [native admission and seam limitations](NATIVE-REGIONIZED-MIXED.md);
this is not arbitrary interacting streamed water, weather, thermal halos or
rendering of a complete large authored landscape.

## Local MCP
Discover `vloodx_regionized` in tools/list or `vloodx_capabilities`.
1. For a larger ordinary lattice, use `source_create` with width, depth and
   height (max 192×128×96, depth≥2, ≤1,048,576 total slots). This requires an
   empty zero-tick owning destination and no active checkpoint transfer.
   The normal `vloodx_world` grid editing tool then configures metric
   pitch/gravity, puts ordinary materials and sets the exact host clock.
   Existing world creation limits are unchanged.
2. `prepare` with `span_cells` (4–64) returns the native admission plan and
   source/clock-bound token. `open` with same span and token consumes the
   owning World; no direct owning grid edits, linked micro edits, journal
   publication, sparse consume or other residency opening while active.
3. `snapshot`, `pose` (stable `id`) and `status` are read-only. `advance`
   takes elapsed_ns (0–10 seconds) and optional auto_merge. Blocked ticks
   retain time credit; no camera or display dependency.
4. `merge_prepare` with first/second region IDs returns a token. `merge_commit`
   with the same IDs/token transfers an admitted full-edge rectangular pair.
   Automatic merge is opt-in and conservatively guarded. Dense liquid
   interactions within one tile use the native solver, provided the full
   swept interaction halo stays clear of every internal face. Merging
   legacy v1/v2 regions with nonzero diagnostics remains unavailable.
   Legacy v1 additionally excludes potentially interacting neighbors;
   v2 has rank for union only when both historical and current geometric compression are zero. New v3 owners carry actual
   per-row before/after compression histories and can merge positive
   local compression only before cross-region support could occur and only if every final native row remains exactly equal after translation. An unequal translated row rejects atomically, even for a legitimate source history.
   Malformed rank/history and geometrically impossible same-mean assignments reject, including nonrepresentable terms, distance bounds and zero-before components. A dense initialized current-compressed genesis cannot merge. Unsafe frontier retains exact credit.
5. `checkpoint_prepare`, `checkpoint_export_chunk` (transfer_id and offset)
   export a bounded native document. Caller verifies SHA-256, durably stores
   it and aborts the completed export transfer. Payload cap 32 MiB.
6. `checkpoint_import_begin` (bytes, sha256), ordered
   `checkpoint_import_append` (transfer_id, offset, text) and `retire_commit`
   require exact current checkpoint readback. Stale readback does not retire
   the live authority. On a fresh/empty session, `load_commit` restores after
   the same import procedure. `checkpoint_transfer_abort` clears an active
   transfer. Exclusive durable storage, readback and single-host lease are
   caller obligations. A restored checkpoint is not automatically durable.

## C ABI
A registered same-thread host uses managed context and ordinary grid APIs
first; global capability bit 36 signals the additive regional tool surface.
The SDK reserves 1,048,576 aggregate units per regional owner, including
restart; these are admission units, not bytes. A missing reservation or
wrong/stale handle rejects without advancing physics.

- `vloodx_regionized_prepare(source, span_cells, clock_state, clock_len, out, len)`
  returns plan JSON. The caller supplies an exact clock state JSON object.
- `vloodx_session_regionized_open(context, source, span_cells, clock_state,
  clock_len, token, token_len)` stages native ownership, retires the original
  source handle, and returns the one new typed child. No second live handle.
- `vloodx_regionized_snapshot`, `vloodx_regionized_pose` (stable ID),
  `vloodx_regionized_merge_prepare` and `vloodx_regionized_checkpoint` use
  the standard read-only size-query/copy pattern.
- `vloodx_regionized_advance(handle, elapsed_ns, auto_merge, out, len)`
  requires a ≥512-byte result buffer before mutation (auto_merge 0 or 1).
- `vloodx_regionized_merge_commit(handle, first, second, token, token_len)`
  returns 1 on success; stale token or rejected pair returns 0.
- `vloodx_session_regionized_retire(context, handle, checkpoint, len)`
  retires only against exact live native readback; `vloodx_session_regionized_load`
  validates and restores into an admitted context. Managed release/destroy
  can also intentionally discard a live owner under the usual host policy.

The external regression `scripts/verify-regionized-world.py` exercises
actual native C ABI and local MCP, including source dimensions beyond the
old MCP 64-axis creation limit, token/quotas, wrong-thread and retired
handles, exact bytes and clock, neighboring ownership merge, stale readback,
and fresh-process continuation. It is not a performance benchmark.

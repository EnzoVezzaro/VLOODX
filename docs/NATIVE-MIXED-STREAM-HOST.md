# Native mixed spatial stream: managed C SDK and local MCP

This is a scoped **native Blood engine** product interface to the metric
availability frontier and isolated sleeping-stone page transactions. The web
showcase is not involved. It is not active fluid paging, general sleeping
islands, a fully streamed game engine or a realtime performance guarantee.
Review [NATIVE-MIXED-EMPTY-FRONTIER.md](NATIVE-MIXED-EMPTY-FRONTIER.md) and
[NATIVE-MIXED-SLEEPING-PAGE.md](NATIVE-MIXED-SLEEPING-PAGE.md) for strict
physical admission and the conservative guarded tick. All state, IDs, actual
geometry, conservation and native clock come from the same owning mixed World.

The host is responsible for exact UTF-8 bytes, durable write/readback, fsync,
atomic manifest publication, detached page retention, and one-owner lease
across processes. Checksums are corruption detection, not authentication or
cross-process uniqueness. The engine does not implicitly own or write files.
The outer stream checkpoint is bounded by 64 MiB and an occupied page packet
by 64 KiB, at most eight detached pages / 512 KiB aggregate caller-owned
packets, with at most 64 logical solids. Retiring/loading a checkpoint does not remove or recreate the
separate caller-owned occupied page packets.

## Managed C SDK (ABI 1 capability bit 31)

Use the generated `vloodx-sdk.h` and a registered native host thread. All
constructors are managed-session operations: opening retires the original
World handle and replaces it with a typed stream handle under the same
reservation. Existing ordinary World APIs cannot operate on it. The stream
handle consumes the original conservative World reservation plus 4,096
weighted region/metadata units. The original World reservation continues to
cover all logical IDs (resident or paged); no extra active-world admission is
created by eviction. Restored detached manifests reserve one handle
and 1,052,672 weighted units (1,048,576 maximum underlying world, 4,096
availability). Exit releases the 4,096 metadata units, preserving the
underlying conservative reservation. Every release/destroy retires the
appropriate actual typed handle. Units are admission accounting, not RSS.
Transient serialization is bounded but not charged as persistent handles.

Text inputs/outputs are length-delimited UTF-8 (no NUL). Read-only output
functions return the required byte count without copying to a short buffer;
query with null/zero, then allocate and retry. Zero indicates rejection.
Mutations that return reports require the stated sufficient output buffers
before executing.

1. `vloodx_session_world_stream_open(context, source, span_cells, clock_ptr,
   clock_len)` consumes a managed native owning mixed World. The exact clock
   JSON is mandatory: `hz=120`, `max_steps`, `credit_units`, and
   `committed_ticks`, ≤256 bytes. Use an explicit zero-credit exact clock if
   the application was previously direct-tick only. Physical tick and exact
   clock remain independent from rendering. Returns a **new stream handle**.
2. `vloodx_stream_manifest` returns actual logical and resident counts,
   metric region IDs and availability, exact pending clock, stable owner IDs,
   native geometry/halo counts and global conservation. Paged IDs remain
   logical owners; resident geometry counters exclude them. `pages` lists all
   receipts in metric region order; `paged` is the compatibility first-page
   alias. Each page packet must be stored separately.
3. Empty availability: `vloodx_stream_region_prepare(handle, region_id,
   available, output, len)` returns token-bound plan, then
   `vloodx_stream_region_switch(handle, region_id, available, token_ptr,
   token_len)`; availability is 0/1. Occupied reservations cannot be opened
   via generic empty toggles.
4. `vloodx_stream_occupied_prepare(handle, region_id, output, len)` returns
   exact packet, token and receipt. Store the decoded packet string durably,
   then independently read it back and pass its exact bytes and token to
   `vloodx_stream_occupied_evict(handle, region_id, token_ptr, token_len,
   packet_ptr, packet_len)`. The admitted isolated sleeping-stone records
   are removed from the actual native body array. Up to eight disjoint pages may be detached. To restore any page in any order, pass the exact
   packet to `vloodx_stream_occupied_restore(handle, packet_ptr, packet_len)`.
   Failures leave original authority/receipt intact; no active fluid eviction.
5. `vloodx_stream_advance(handle, elapsed_ns, output, output_len)` requires
   at least 512 output bytes. Returns native committed ticks, requested ticks,
   blocked status and exact clock. No advance on a short buffer. Guarded ticks
   can stop before physical crossing; all backlog remains exact. Zero elapsed
   can drain pending credit after page recovery.
6. `vloodx_stream_checkpoint` returns the complete stream manifest with
   native resident checkpoint and occupied metadata but no detached packets.
   Store both independently, then pass exact readback to
   `vloodx_session_stream_retire(context, handle, checkpoint_ptr,
   checkpoint_len)`. Only matching live bytes retire the handle and free its
   reservation. `vloodx_session_stream_load(context, checkpoint_ptr,
   checkpoint_len)` validates the manifest and creates one new managed stream
   (subject to quota). It does not materialize detached records until their
   exact packet is supplied. Generic session release intentionally discards
   the in-memory handle; it cannot prove durability and never deletes files.
7. `vloodx_session_stream_exit(context, handle, clock_output, output_len,
   written, written_len)` requires 256 output bytes for exact clock JSON and
   one `uint64_t` written count. It rejects while any region remains unavailable.
   Success gives a new ordinary owning World handle and retires the stream.

All APIs operate on actual native engine state. A correctly registered foreign
thread must not use a typed handle from another thread or context. Source
retirement and destination allocation are staged under native session ownership;
no live duplicate is published. Host-authored independent checkpoint copies
remain the host's responsibility.

## Local MCP `vloodx_stream`

Use the tool directly through the product MCP stdio server. `open` consumes the
active owning mixed `vloodx_world` and exact model clock, with `span_cells`.
`status` reports whether the stream owns the active slot. While a stream is
active (or a recovery import in flight), ordinary owning-world operations,
whole mixed-world suspension, journal publish, linked microcells and sparse
consume into the same owning world **reject**. Separate scratch tools remain
independent. `exit` consumes the stream back into the same owning slot and
preserves exact clock only after every unavailable page is restored.

- `manifest` reads actual metric availability and logical/resident/paged IDs.
- `advance` uses `elapsed_ns`, returns actual native step and exact clock.
- `region_prepare`, `region_switch` use `region_id`, Boolean `available` and
  the returned `token`.
- `occupied_prepare` uses `region_id`. Persist its exact returned `packet`
  and receipt for each selected page; `occupied_evict` uses `region_id`, `token`, packet bytes in
  `text`. `occupied_restore` uses the exact packet string in `text`.
- `checkpoint_prepare` opens bounded export and returns a transfer manifest.
  Read `checkpoint_export_chunk` at `offset` using `transfer_id` (262,144 ASCII
  bytes per full fragment); close export with `checkpoint_transfer_abort`.
- Persist the decoded native checkpoint plus all detached page packets. To
  retire or recover, `checkpoint_import_begin` with exact `bytes` and `sha256`,
  then ordered `checkpoint_import_append` fragments (`text`, `offset`,
  `transfer_id`). During import no stream state mutation is admitted.
- `retire_commit` with that import `transfer_id` verifies the complete host
  readback is the exact current live stream; only success retires it. Wrong
  readback leaves active ownership intact. `load_commit` with an imported
  packet validates complete manifest and recovers a stream only into an
  empty unstepped ordinary owning destination with no pending clock/suspension.
  Fresh-process recovery still requires each original detached page packet to
  restore its actual records. Import failure leaves owning state unchanged.

No file paths are accepted. Limits and capabilities are discoverable in
`tools/list` and `vloodx_capabilities`. Run the native release SDK/MCP builds
and `python3 scripts/verify-world-stream.py` to exercise external C↔MCP parity,
quota refusal, retired handles, cross-thread rejection, actual occupied page
readback, empty region switches, guarded operation, exact checkpoint retirement,
fresh-process recovery, and actual native continuation.

## Strict inactive cold-liquid page extension (same bit 31)

See [NATIVE-MIXED-COLD-LIQUID-PAGE.md](NATIVE-MIXED-COLD-LIQUID-PAGE.md).
One truly inactive isolated floor-liquid page may alternatively be detached
(≤32 selected / ≤128 logical liquid IDs, ≤64 KiB packet). It cannot coexist
with detached stone pages; resident isolated solids are allowed. Native
pressure and swept geometry/halo guard reject possible neighbor/solid contact,
active thermal/phase state, or unsupported poses. This is not general liquid
paging, nor active-fluid streaming. It does not change ABI1, typed stream
handles, persistent reservation or bit31; tool schemas advertise the exact
new operations and their narrow scope.

Use `vloodx_stream_liquid_prepare`, `vloodx_stream_liquid_evict`, and
`vloodx_stream_liquid_restore` with the same caller-buffer and exact token /
packet readback conventions as the stone counterparts. Local `vloodx_stream`
operations are `liquid_prepare`, `liquid_evict` and `liquid_restore` with the
same `region_id`, `token`, and packet `text` fields. The liquid packet must
not be passed to stone restore. The manifest reports `liquid_page` metadata
and logical/resident/paged totals; native stream checkpoint schema4 stores
receipt and actual resident physics, with previous schemas 1–3 accepted.
Store the separate exact packet before retiring a stream; the host owns
exclusive lease and durable storage. Actual native physics, exact committed
clock, and proven stationary wall-contact diagnostics are restored from the
native packet, without a second live solver.

`python3 scripts/verify-world-cold-liquid-page.py` exercises the generated
native C ABI, actual local MCP tool discovery, exact caller readback,
retired handles, fresh recovery, packet-type rejection, exact clock and
byte-equal final native checkpoint against an unwrapped control.

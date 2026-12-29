# Native owning mixed World residency: host adapters

The public SDK and local MCP can retire the complete bounded owning mixed
World after the caller has saved and verified its checkpoint. This is **not**
spatial paging or a filesystem service. The receipt is compact metadata (<4
KiB), not a duplicate solver. No web showcase dependency is involved.

The application owns durable storage, atomic manifest replacement and fsync,
and a single-owner lease across processes. Checkpoint and receipt bytes are
not secrets or authentication tokens. Copying checkpoint/receipt and reopening
elsewhere is possible; the engine cannot enforce exclusive cross-process use.
No wall time advances automatically while dormant. The exact rational clock
and fractional/backlog credit are preserved, not reconstructed from display
interpolation or frame rate. Direct tick hosts may omit the clock.

## Managed C SDK (ABI 1, capability bit 29)

All four operations take an owning registered-thread session. Use the generated
`vloodx-sdk.h`; text buffers are length-delimited UTF-8, not NUL-terminated.

1. `vloodx_session_world_suspend_prepare(session, world, clock_state,
   clock_state_len, output, len)` returns required output bytes, or zero on
   rejection. Query with null and zero, then allocate and call again. Output is
   JSON containing `info`, `checkpoint`, `token`, `receipt`. Clock input is
   either empty (direct ticks) or an exact native `ExactClockState` JSON object
   (`hz`, `max_steps`, `credit_units`, `committed_ticks`), ≤256 bytes.
2. Store the decoded checkpoint and receipt strings as exact UTF-8 bytes, sync
   and independently read them back. `vloodx_session_world_suspend_commit`
   accepts the same clock, 64-byte token, checkpoint bytes and receipt bytes
   read back by the host. Zero means unchanged live world; success returns a
   **new dormant handle**, with the old live handle retired. Do not use the old
   handle. Session child count and conservative resource reservation remain
   unchanged. Dormant handles are accepted only by resume/session release.
3. To reopen metadata after process exit, `vloodx_session_world_suspension_load`
   validates a caller-owned receipt and reserves one handle and 1,048,576
   weighted units. It cannot recreate live physics by itself.
4. `vloodx_session_world_resume(session,dormant,checkpoint,len,clock_output,
   output_len,written,written_len)` accepts the exact stored checkpoint, a
   256-byte caller clock output buffer and one `uint64_t` written count. Zero
   leaves dormant handle/reservation intact; success returns a new live handle
   and retires dormant handle, writing exact clock JSON or `null`. The host
   owns and advances its optional clock; no elapsed wall time is injected.

No result bytes are written on a failed resume. Explicit release or session
destroy retires the dormant handle without deleting caller data. The session
keeps its original reservation instead of silently admitting more active
worlds while dormant. The normal unmanaged checkpoint API is independent and
remains caller-owned (not an exclusive lease).

## Local MCP `vloodx_world`

1. `suspend_prepare` returns `transfer_id`, `bytes`, `sha256`, `chunk_bytes`,
   exact `receipt`, `token`, and native `info`. Use `checkpoint_export_chunk`
   with the ID and offsets to obtain the checkpoint, then
   `checkpoint_transfer_abort` to close export.
2. Persist checkpoint and receipt, and independently read them back. Begin
   `checkpoint_import_begin` with exact byte count and hash, and send ordered
   `checkpoint_import_append` fragments using the existing transfer protocol
   (≤262,144 ASCII bytes each). Call `suspend_commit` with **that import**
   `transfer_id`, token, and receipt string in `text`. It retires live state
   only after validating exact readback against current physical state and
   actual native clock. Failed commit retains the live world; redo import to
   retry. `suspension_status` reports dormant status and metadata.
3. While dormant, ordinary owning-world operations, normal checkpoint
   publication, journal publish, world-linked microcells and sparse-to-owning
   transfer reject. Independent scratch worlds remain independent. A fresh
   session can call `suspension_load` with `text` equal to the receipt only
   when its owning destination is empty, unstepped and has no pending clock.
4. Begin a new checkpoint import with the durable checkpoint. Submit all
   fragments and `resume_commit` with that transfer ID. Wrong or corrupted
   readback preserves the dormant receipt; start a fresh import and retry.
   Success returns `suspended:false`; the original exact model clock resumes.

Host test: after building the native SDK and MCP entry point, run
`python3 scripts/verify-world-residency.py`. It compares actual independent
native C and MCP checkpoints, tests readback failure, retired handles,
reservations, guarded publication and linked operations, fractional pending
clock, and exact continuation including fresh session/process recovery.

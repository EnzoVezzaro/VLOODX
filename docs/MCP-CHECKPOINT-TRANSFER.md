# Bounded native MCP checkpoints

The direct checkpoint payload can be 16 MiB, exceeding the pinned MCP stdio request limit. Use the following operations on `vloodx_world` for a bounded round trip. These operations only move the authoritative Blood checkpoint text; there is no second simulator or host-managed state.

Export:
1. `checkpoint_prepare` returns `transfer_id`, `bytes`, `sha256`, `chunk_bytes` (262144) and `offset`.
2. Request `checkpoint_export_chunk` with this transfer ID and each byte-aligned offset from 0 to bytes-exclusive. The response includes the ASCII JSON text and `next_offset`. Concatenate in order and verify the total byte count and SHA256. Export reads a frozen checkpoint snapshot.
3. `checkpoint_transfer_abort` releases export storage.

Import in a fresh or existing session:
1. `checkpoint_import_begin` takes `bytes` and the lowercase 64-digit SHA256 of the entire checkpoint text. Use the returned transfer ID, which is local to that MCP process.
2. `checkpoint_import_append` takes `transfer_id`, `offset`, `text` exactly matching the next 262144-byte ASCII chunk, or the remaining final bytes. The returned offset is the next required position. Short, repeated, skipped, malformed and stale chunks fail without advancing the transfer.
3. `checkpoint_import_commit` takes the transfer ID. A partial transfer is rejected. A complete transfer is checked against SHA256 and the native checkpoint validator; only then is the active world and clock replaced. Incorrect SHA256 or invalid checkpoint text discards the transfer without mutating the world.
4. `checkpoint_transfer_abort` releases incomplete storage and leaves the world unchanged.

One transfer at a time per MCP process, bounded to 16 MiB of checkpoint text; export and import are session-local. Active import blocks live world mutations and journal publication until commit or abort. Small legacy `checkpoint` and `restore_checkpoint` operations remain available; large direct packets may exceed the pinned transport's limit, so use the chunked protocol.

Run `python3 scripts/verify-cube-checkpoint.py --large` after building native MCP and SDK. It compares C ABI checkpoint bytes with native MCP chunks, validates malformed ordering and checksum handling against a separate active world, and verifies continuation in a fresh process against an independently restored native C handle.

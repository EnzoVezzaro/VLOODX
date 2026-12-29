# Host-owned durable region transaction

Blood owns authoritative sparse state and validates region transfers. The host owns durable storage, not a second simulation. The POSIX reference fixture `python3 scripts/verify-region-durability.py` exercises actual fresh local native MCP processes and uses a temporary directory.

## Ordering

1. Quiesce edits for the transaction; checkpoint the authoritative state. Persist the checkpoint and associated page references in a manifest.
2. Call `prepare_region`, retaining its version, tick, token, and ordered incoming/outgoing coordinates and exact outgoing packet strings.
3. Read incoming content-addressed packets and check their SHA-256. Write outgoing packets into immutable content-addressed files before making any native change. Each write uses a same-directory temporary file, flush, file fsync, atomic replacement and parent-directory fsync. Persist a prepared intent manifest (the current root remains unchanged).
4. Call `switch_region` with the exact ordered incoming packet strings. Native validation is independently required even after host verification.
5. Persist the resulting checkpoint and then atomically replace and fsync the current-root manifest. Only this final publication commits the durable host view.
6. Recover from `CURRENT.json` in a fresh process, validate its content and all referenced page hashes, and restore the actual native checkpoint. Ignore any uncommitted prepared intent.

Dropping the native process either before its commit or after its commit but before durable publication must restore the prior root. Missing or corrupt packets reject a prospective region switch before mutation. The fixture also deliberately sends a corrupt packet directly to native validation, checks unchanged checkpoints, then restores the valid page and verifies identity, heat, moisture and exact checkpoint recovery.

This is a single-writer, local POSIX filesystem example, not a fault-tolerant database. No concurrent writers, garbage collection, filesystem power-cut fault injection, network/distributed durability or cross-platform fsync guarantee is claimed. The test exercises explicit process exit at the indicated boundaries; it does not simulate sudden power failure. A production host must serialize commits and retain blobs referenced by durable roots, including any recovery snapshots.

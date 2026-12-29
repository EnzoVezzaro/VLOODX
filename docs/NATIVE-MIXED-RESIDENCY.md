# Native whole-world mixed residency suspension

A bounded **whole-authority** residency transaction for an owning native
mixed `vloodx.voxel.World`. A resident world may be suspended into
caller-owned durable storage, releasing the native continuous solver, and
resumed exactly later. The suspended handle contains only compact metadata,
not a second solver, body arrays, or a copy of its physical checkpoint.

This is deliberately not spatial mixed-domain paging: no subset of fluid
or soil is detached while neighboring live parcels continue to interact.
The existing closed mixed-region change still retains all matter in its
one active domain. Sparse pages remain a different authority. No fake
open-boundary conservation or simultaneous sparse/fluid streaming claim.

## Native API

```text
prepare_mixed_suspend(world, Optional<ExactClock>) -> Option<MixedSuspendPlan>
consume_mixed_suspend(move world, Optional<ExactClock>, token,
                      stored_checkpoint, stored_receipt)
    -> Result<SuspendedMixedWorld, World>
save_mixed_suspension(receipt) -> Option<str>
load_mixed_suspension(receipt_text) -> Option<SuspendedMixedWorld>
mixed_suspension_info(receipt) -> MixedSuspensionInfo
resume_mixed_suspend(move receipt, stored_checkpoint)
    -> Result<ResumedMixedWorld, SuspendedMixedWorld>
```

1. Prepare reads the current native owning World without changing it, and
   returns its verified native checkpoint, compact receipt JSON and a
   deterministic token. The physical payload is the exact existing native
   checkpoint (up to 16 MiB), not a second state format. Prepare validates
   that it can be loaded and reproduced byte-for-byte.
2. The host writes the checkpoint and receipt into durable staging storage,
   synchronizes file data and directory/manifest according to its filesystem,
   and reads both actual stored byte strings back. For recovery, the host
   records which native authority owns this pending transaction.
3. Commit consumes the live World **only if** the current native checkpoint,
   optional host clock, token, and both read-back strings agree exactly.
   Stale same-tick thermal edit, clock change, corrupt storage or incompatible
   model returns the original World unchanged. The returned receipt contains
   only metadata and token; the physical payload remains caller-owned.
4. The host atomically publishes its suspended-residency manifest and
   records that the old live authority is retired. Later it loads the
   receipt (bounded schema 1, at most 4 KiB) and supplies the stored checkpoint.
   Resume verifies length, SHA-256, metadata, native checkpoint load and
   exact round-trip before returning one live owning World and any saved
   native host clock. On rejection the metadata receipt is returned intact.
   No wall time while suspended advances the physical simulation.

The receipt records checkpoint SHA-256 and byte length, logical bounds,
metric cell pitch, current and origin ticks/rates, next stable-ID cursor,
material counts including liquid/vapor/retained water, actual physical mass,
enthalpy and ledger residuals. Effective solid mass includes retained liquid
within wet soil, so it is **not** counted twice. Stable IDs and full
positions/velocities, material state, contact/history and drainage credits
remain in the native checkpoint itself, not in the tiny receipt. The receipt
token binds all metadata, including the stored checkpoint hash.

For an exact rational native host clock, specify the actual
`vloodx.scheduler.ExactClock` that drives the World. Its native rate must be
120 Hz and its committed count must not exceed the World's global tick.
The receipt preserves all rational credit units (including integer backlog
and sub-tick fraction), exact committed count and max steps without converting
to rounded interpolation percentages. The caller is responsible for providing
the associated clock, and resumes the returned clock with the returned World.
A direct fixed-tick host may pass `.None`; no other clock is inferred.

## Durability and ownership boundary

This native API does **not** write, fsync, lock or verify physical storage.
Read-back equality is the native transition admission; actual durability and
crash-safe publication are host obligations. For a disk-backed host, use a
durable pending generation, atomically published ownership manifest, and
keep the previous generation until appropriate recovery is proven.
A native move consumes the live source/receipt on successful transitions.
Serialized receipt/payload bytes are inherently copyable; SHA-256 detects
corruption and stale mismatches, not signatures, authorization or global
lease uniqueness. The host must prevent duplicate active owners by a
single-owner durable lease and not load the same committed suspension twice.

The public managed C and local MCP adapters now expose the consuming residency protocol; see [host adapters](NATIVE-MIXED-RESIDENCY-HOST.md).
It preserves the existing native checkpoint schema; the receipt is a
separate optional metadata envelope, not a stable external wire guarantee.

## Tests

```sh
blood test -k 'native mixed residency' --release
```

The native tests exercise retained wet soil and ordinary liquid/ice/vapor,
host-clock backlog plus sub-tick credit, correct compact receipt round-trip,
consuming retirement/recovery, independently restored exact checkpoint
continuation, mass/energy ledgers, wrong read-back and stale same-tick/clock
tokens, forged metadata with recomputed digest, and out-of-scope grid
rejection. They do not claim disk-fsync behavior or partial-domain paging.

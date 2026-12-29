# Direct native voxel-world checkpoints (schema 1)

Unlike the [command journal](WORLD-REPLAY.md), the direct checkpoint reads
the current authoritative ordinary lattice world and reconstructs that state
without re-running prior operations. It does not depend on Matter Lab,
browser state, screenshots or a second physics engine.

## Library API

```blood
let .Some(json)=vloodx.voxel.save_world(world) else {return}
// The host stores json, if desired.
let .Some(restored)=vloodx.voxel.load_world(json) else {return}
// Run the same native engine on restored.
vloodx.voxel.step(mut restored,true)
```

The returned JSON envelope has a SHA-256 digest of its payload and a versioned
payload. The saved physical state includes the entire lattice's material,
stable ID, ownership, motion residuals, temperature, moisture and bond
metadata; world identity sequence and tick; support and active-cell worklists;
water surface height, conservative wave flux, wet indices and pending
ordinary water entries; native global rain/wind and soil runoff ledger;
thermal zones; and regional flow state. Rendering caches are rebuilt
from the restored world. Wall-clock benchmark timings are not persisted.

`load_world` constructs a **new** world only when all validation succeeds;
there is no partial mutation of a currently running session. A checksum
detects accidental corruption, not intentional attacks by parties able to
recompute it. Keep save provenance authenticated at the host boundary.
The native loader validates dimensions, vector shapes, unique stable IDs,
reciprocal in-bounds bonds, dynamic membership, water indices and numeric
bounds, and environmental counters and ledgers.

## Scope

- Maximum 65,536 lattice cells and 16 MiB encoded input.
- Ordinary solid/granular/water grid worlds, global rain/wind, bounded
  regional flow and thermal-zone edits are supported.
- Continuous independent cubes, rigid bodies, grouped assemblies, linked fine
  edits, local atmospheric front models and legacy special-effect state are
  not part of this schema. The save rejects such modes rather than
  serializing a stale lattice or losing physical state.
- `can_checkpoint_world` is a capability hint; `save_world` may also reject
  state outside validation/resource bounds.
- This is a bounded same-engine checkpoint, not a stable cross-version or
  cross-platform file contract. It is not yet an arbitrary landscape save,
  terrain paging format, or network rollback protocol.

## Certification fixture

Run the pinned Blood 0.0.26 test selector:

```sh
blood test -k "direct world checkpoint" --show-output
```

Two tests pass locally on Apple Silicon. A mixed 12³ native world with
soil, water, ordinary support/loose material, thermal input, regional
flow and global rainstorm is saved after eight real native ticks. Its
restored state returns the identical JSON and identical native RGB/ownership
raster words. Twenty more native steps retain byte-identical direct
checkpoints on each tick, with matching cell payload, water fields and
precipitation accounting. Inserting a further voxel produces the same next
stable ID. Invalid JSON, hash-valid duplicate identities and unsupported
linked fine-grid mode are rejected. No web or independent simulation was
used in these tests.

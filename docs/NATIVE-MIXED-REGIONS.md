# Native continuous closed-region transitions

The mixed native world can now change its **active closed-domain extent** at a fixed origin. This is a real change to solver wall coordinates, not a camera operation, body resize, or second physics world. It is a bounded building block for region hosting; it is not arbitrary paged continuum simulation.

## Native API

- `vloodx.mixed_world.prepare_region(world, target_bounds)` returns schema 1, current and target bounds in metres, tick, entity count and exact checkpoint-backed token.
- `vloodx.mixed_world.switch_region(mut world, target_bounds, schema_version, token)` recomputes the plan, rejects stale state, and atomically commits the new solver extent.
- `vloodx.voxel.prepare_mixed_region(world, width, depth, height)` and `switch_mixed_region(mut world, width, depth, height, schema_version, token)` do the same on a migrated authoritative owning `World`. Dimension units are existing grid pitch units; physical extent uses unchanged pitch. The wrapper token includes the complete owning checkpoint, not just the inner simulation.

All incoming bounds must be finite, respect existing physical and owning dimensional caps, and contain every full solid collision envelope, actual water contact sphere and vapor contact sphere. No pose is clamped, translated or removed. In-flight newly frozen ice can be rejected until its real cubic envelope lies inside the proposed walls. This is intentional, not a loss of energy or mass. The exact current checkpoint is verified through the existing persistence validator before the plan is returned. Token validity is state-based (not a nonce, audit log, authentication secret or monotonic generation); any intervening physical state edit changes it, including same-tick heat changes. Identical state produces identical tokens.

On successful commit, only wall coordinates and derived seed/cache metadata are replaced. Solid, water and vapor records, clock, IDs, velocities, angular motion, masses and thermal ledgers are unchanged. No second simulation or active grid is retained. Existing checkpoint schemas already serialize bounds, so legacy bytes remain unchanged when the operation is unused. Recover using the ordinary native checkpoint API.

The solver's existing contact and fluid interactions on the new walls begin at its next ordinary fixed step. Eviction of arbitrary matter, asynchronous IO, cross-region dynamic pressure/contact, region origin shifting, and simultaneous active windows are **not** implemented by this operation. The separate sparse region paging API remains unchanged.

## Native acceptance

Ordinary quartz, steel and water fixtures verify exact state after an immediate enlargement/reversal, native phase identities for liquid/ice/vapor, same-tick stale token and clipped-matter rejection, fresh checkpoint restoration, deterministic continuation and native rendered pixels on the owning world. A separate actual flowing-water fixture verifies that a parcel crosses the original 1 m wall after enlargement while the unmodified world retains its wall contact, and shrink back is then refused. No claims about hardware frame rate or a validated CFD solver follow from these tests.

External C/MCP adapters are implemented, including direct non-increasing dimension commits and ownership-aware managed-context growth; no aggregate reservation escape. Restore of a native wet-soil-containing world followed by closed-domain expansion retains the complete moisture ledger and host state. These transitions change walls only; arbitrary cross-chunk streaming remains unqualified.

# Native occupied sleeping-stone page transaction

The native mixed spatial wrapper now supports up to eight independent **actual occupied** page
reservations, in addition to empty unavailable pages. This is not active-fluid
paging, arbitrary sleeping-body streaming, or an out-of-core CFD solver. It
qualifies a narrow exact-invariant physical subset and refuses all other
unloads rather than retaining a second live representation or freezing matter
that would otherwise interact.

## Admission

`prepare_mixed_occupied_page(stream, region_id)` requires the target region resident, at most seven existing occupied reservations,
at least one remaining resident matter identity,
and a cold mixed world with no phase history, retained moisture or fixed
baffle. The existing guarded frontier proof must admit the current native
motion (≤64 isolated solids and ≤512 liquid parcels, no possible solid or
solid-liquid contact this tick).

Every matter identity whose center belongs to the selected page is selected.
Every selected body must be an ordinary stone cube (material 1), resting exactly
on the physical floor, with exactly zero translation and angular velocity.
The actual native ground integrator must demonstrate that one step leaves its
pose and velocities unchanged; no new sleep flag, animation, or artificial
constraint is introduced. Every selected body's geometry plus native interaction
halo must fit strictly inside the page on internal faces, clipped only by outer
physical world walls. No other matter's geometry or halo may overlap the page.
Liquid, moving bodies, floating bodies, phase state, overlapping contacts,
seam-spanning shapes and unsupported matter reject atomically.

## Prepare, persist, retire, restore

Prepare returns `{receipt, token, packet}`. The packet (≤64 KiB) stores the
exact native solid checkpoint records: stable IDs, material, density, position,
linear/angular velocity, actual edge, inverse mass/inertia and enthalpy. The
receipt contains only the page ID, packet byte count and SHA-256, eviction tick,
prior logical scanned count, stable IDs and canonical global original solver order, and conservation
metadata (not body positions or a second solver). Token binds the exact native
world, clock, availability manifest and proposed receipt.

1. The host writes the exact packet durably, syncs and independently reads
   its bytes back. It owns filesystem atomicity and exclusive-owner lease.
2. `evict_mixed_occupied_page(stream, region_id, token, readback)` recomputes
   the plan against the current live state. A stale token or any byte mismatch
   refuses without mutation. On success, the actual native solid records are
   removed from the resident solver's body arrays and identity map. Resident
   body order is preserved, resident `live` count decreases, and native
   `next_id` is not changed. No detached solver remains in memory. The region
   becomes unavailable with receipt metadata only.
3. The active native initial-mass and placed-energy ledgers are reduced by
   the exact aggregate departed mass and enthalpy. All receipts share one
   canonical original solid order and initial ledger, and detached totals
   are accumulated in original first-ID order independent of host request order. The stream manifest includes detached
   totals and computes global residual against original ledger values, and
   reports logical vs resident and paged matter counts. Region `owner_ids`
   include logical paged IDs, but `geometry` and `halo` counters describe
   only resident native geometry. Paged matter must not be rendered or queried
   as if resident. `mixed_stream_world_checkpoint` is resident-only while a
   packet is detached; complete restart needs stream manifest plus packet.
4. Ordinary pressure/gravity time can advance only under the previous swept
   guard. An active envelope approaching unavailable space stops physical
   time before any possible interaction, retaining all native clock credit.
   There is no fake wall, invisible parked collider or detached solver tick.
   The particular departed stones are physically invariant under those
   isolated conditions. Generic empty-page toggles cannot open the occupied
   reservation and consuming exit is blocked until restore.
5. `restore_mixed_occupied_page(stream, readback)` validates the exact packet
   length and digest, internal digest, schema, identity order, finite/invariant
   body geometry, mass/inertia and enthalpy, current active ledger and all
   current page geometry/halo. Only then is a single native candidate committed
   with the actual body records reinserted in their exact original solver order.
   Restore uses original floating ledger values, not a subtraction/readdition
   roundtrip. The native logical count and prior/continued scanned count are
   restored; the matching receipt is consumed and its region available again. Any other
   occupied reservations remain unavailable and their ledger remains exact. A mismatched
   or repeated restore refuses without mutation.

`save_mixed_stream` schema 3 stores the validated receipt and exact resident
native checkpoint; packet bytes remain caller-owned externally. Existing schema
1 empty-frontier and schema 2 single-page checkpoints remain accepted; output
is schema 3 with sorted `pages` and legacy first-page `paged` mirror. Restore of
a manifest validates that the reserved page is unavailable, detached IDs are
absent from the actual resident identity index and below the native allocator,
resident ordering and adjusted ledger match the receipt, and active geometry
respects unavailable halos. A lost packet cannot be reconstructed from metadata;
this is explicit fail-closed persistence, not a hidden copy. Hashes detect
corruption, not maliciously forged provenance; host still owns durable storage
and single-owner lease across copied manifests or processes.

The native lower-level `consume_sleep_removal` / `consume_sleep_restore`
transaction helpers consume their source and return it unchanged on failure;
they do not install spatial guards on their own. Safe progression is through
`StreamedMixedWorld`, not use of the reduced solver outside that wrapper.

## Verification and remaining work

`blood test -k 'native occupied sleeping page' --release` checks actual absence
of the departed ID/body in the native mixed solver while ordinary water/stone
continue, exact global logical conservation, packet and manifest rehydration,
blocked frontier/pending clock, stale plan and corrupted readback rejection,
restore at original stable order and byte-identical physical continuation
against an unwrapped native control. It also refuses active liquid, floating
stone and internal halo crossings. Previous native empty-frontier selectors
remain regression gates.

Up to eight outstanding pages, ≤64 original solid IDs, ≤512 active liquid
parcels, ≤64 KiB per packet and ≤512 KiB aggregate caller-owned packets.
Duplicate region IDs, duplicate physical IDs and duplicate packet digests reject;
all packet bytes remain external. The guarded path is expensive native checkpoint
transaction validation, not a production performance claim. Future gates:
larger disjoint page sets and actual sleeping contact islands, local conservative thermal coupling, phase
and active-fluid cross-region ownership and halo updates, native region cache
and caller APIs. Existing managed C/MCP interfaces support the enlarged bounded set without
new operations; occupied dynamic streaming and CLI adapters remain absent.

For bounded managed C and local MCP usage see [NATIVE-MIXED-STREAM-HOST.md](NATIVE-MIXED-STREAM-HOST.md).

`blood test -k 'native multiple occupied sleeping' --release` additionally
verifies reverse-order eviction produces byte-identical manifests and packets,
out-of-order restore yields exact unwrapped native continuation, fresh restart,
correctly rehashed duplicate receipt rejection, guard-blocked water crossing
with another occupied page, and eight-page quota refusal with exact restore.

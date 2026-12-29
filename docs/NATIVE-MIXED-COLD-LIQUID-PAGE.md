# Native cold inactive liquid spatial page

This is a second narrow actual occupied-page qualification, for independently
invariant floor-resting **liquid parcels**. It is not arbitrary still-water
paging, pressure-island streaming, compressible fluid or general CFD. No
active liquid is frozen to save memory. The only simulation is the existing
native mixed World and its native particle-pressure solver. Actual detached
parcel records are removed from that solver, not kept in a shadow simulation.

## Physical admission and scope

`prepare_mixed_cold_liquid_page(stream, region_id)` requires a native owning
mixed stream, one available metric region, no existing liquid or sleeping-stone
reservation, and at least one remaining resident matter identity. Empty
unavailable page reservations may coexist. Scope is cold (no thermal active
state, phase history, retained moisture, vapor, or fixed baffle), at most 64
resident solids, 128 logical liquid IDs, 32 liquid parcels in the selected page,
64 KiB body packet. All selected matter must be liquid; every parcel must be
resting exactly at its native physical floor radius, with exactly zero linear
velocity. Geometry plus native interaction halo must fit inside its page on
internal faces, clipped only at actual outer world boundaries. Other matter
must not overlap the target halo.

For **each** selected parcel the actual pinned native PBF tick, on an
isolated one-parcel validation candidate, must prove exact unchanged native
position/velocity, zero pressure compression, zero velocity clamps and one
physical boundary clamp. This is a native solver admission check, not an
alternate solver. The original committed physical pose never receives an
artificial pin or sleep velocity. Native tick semantics remain unchanged.

Every resident liquid pair is subject to a conservative sufficient proof:
at least one coordinate axis must initially be separated by more than
`4.4 * spacing + 1 µm`. Actual native support radius is `2 * spacing`, and
per-tick displacement is bounded by `0.4 * spacing` prediction plus four
`0.2 * spacing` pressure corrections per parcel; thus no pair can enter
support at any substage. Existing swept mixed admission also excludes all
possible solid contacts or unavailable region halos. The bound intentionally
rejects ordinary clustered/pressured water, even if a more precise future
proof could admit it. The selected parcels are truly independent of each
other and all active matter under this strict qualification.

While the page is detached **every** native committed tick must pass the
existing actual swept region guard and the additional resident-liquid
pair separation guard, before actual native advancement. Any potential
interaction is rejected and its exact clock credit retained. The unavailable
page does not become a physical wall; no invisible collider, force, pressure
boundary or geometry is fabricated. All-resident state resumes unmodified
native mixed behavior. No thermally active or interacting fluid page is
admitted. Sleeping stone and cold-liquid detached ledgers are mutually
exclusive in this initial implementation; ordinary isolated solids can remain
resident while the cold-liquid page is absent.

## Native packet and exact ownership

Prepare returns `{receipt, token, packet}` with exact original native water
IDs and array order, position/velocity and enthalpy records, plus original
mass/energy ledger values, native eviction tick and actual no-op wall event
count. Receipt metadata has no parcel pose or solver state. Token binds the
complete current native stream state, exact clock and target receipt.

1. Caller durably writes the exact packet and independently reads its bytes
   back. The native engine accepts no filesystem path, owns no disk, and does
   not guarantee single-owner leases across copied external receipts. Host
   owns fsync, atomic manifest publication, packet storage and exclusive lease.
2. `evict_mixed_cold_liquid_page(stream, region_id, token, readback)` validates
   fresh token, exact host bytes and physical admission before committing the
   native reduced solver. Actual fluid position/velocity arrays, water IDs and
   enthalpy arrays lose the selected records; native identity index is rebuilt.
   The stable owning World allocator is unchanged. The active original mass
   and placed-energy ledger subtract actual departed water. The stream retains
   only receipt metadata and unavailable-region reservation.
3. The stream manifest reports resident/paged/logical counts and stable logical
   region IDs, `liquid_page` receipt metadata and global mass/energy residuals
   against original ledger. Native resident geometry/halo excludes departed
   parcels. Native stored diagnostics while detached are resident-only.
4. `restore_mixed_cold_liquid_page(stream, readback)` validates packet length,
   exact hash, schema, stable identities/order, current ledger, actual no-op
   native validation, region geometry and current unavailable halos. Native
   water records are reinserted in exact original array order. Original
   floating ledger values are restored exactly, not by subtract/add roundtrip.
   A completed native checkpoint includes exact known missing wall-clamp
   events: `detached_count * committed_native_ticks_since_eviction`, proved
   one event per stationary parcel per native tick. No velocity clamp or
   compression event is invented: both are demonstrably zero under the
   isolated guard. If no new tick occurred, original diagnostic bytes are
   retained. Pressure diagnostics for all executed ticks are exact zero
   because no resident pair can enter support. No detached physics is stepped.
5. Packet mismatch, stale plan, unsupported phase/shape, repeated restore,
   missing bytes, unsafe frontier or malformed receipt reject atomically.
   Generic empty-region availability switches cannot reopen the occupied
   page and consuming exit refuses while its receipt remains outstanding.

Stream checkpoint schema 4 adds `liquid_page`. Older schemas 1–3 remain
accepted (no liquid receipt). The native checkpoint contains resident solver
state and receipt metadata only, never the departed packet. Independent packet
is essential for complete restart. Exact wall diagnostic restoration uses the
native mixed tick origin, not host elapsed wall time. Native checksum detects
corruption, not forged provenance. Logical mass/energy is maintained across
all committed ticks, and no unavailable page silently loses physical content.

`blood test -k 'native inactive cold liquid page' --release` verifies real
absence of two nonadjacent native water IDs, exact conservation and native
checkpoint equality against the unwrapped control through physical time,
conservative blocked incoming water, exact boundary counter reconstruction,
corrupt/stale/duplicate rejection and restart. A second test rejects pressure
neighbors, non-floor fluid and thermal-active state.

This gate is deliberately expensive correctness-only checkpoint staging; not
a high-throughput simulation or performance claim. No arbitrary active liquid
streaming, pressure halo exchange, thermal/phase paging, multiple liquid pages,
combined detached stone/liquid sets, or general resident solver partition is
claimed. Public managed C/MCP adapters may expose only these exact bounds.

For the verified managed C and local MCP contract see [NATIVE-MIXED-STREAM-HOST.md](NATIVE-MIXED-STREAM-HOST.md).

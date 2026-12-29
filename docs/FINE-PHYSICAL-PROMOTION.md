# Bounded consuming linked-fine → ordinary independent body authority

A linked coarse body's full collision envelope cannot be made identical to
a partially carved fine material surface by changing a query. Vloodx now
offers a native, consuming transaction for an explicitly admitted dry
ordinary scene:

- `promote_linked_fine_dry(mut w)` converts all surviving fine occupancy
  into real, same-size native independent dry cube bodies.
- `erase_linked_fine_to_native(mut w,x,y,z)` combines one occupied-cell
  ordinary edit with that promotion. There is no separate opt-in flag.
  It either removes that cell and atomically switches the world authority,
  or rejects without changing the source.
- The returned `FinePhysicalPromotion` is the explicit source-parent/
  fine-address → stable native body ID receipt. New body IDs are monotonic,
  saved by the existing native checkpoint. A host can retain the receipt
  separately. Anonymous fine-painted cells have source-parent ID zero.
- Density, exact physical fine pitch, world-space centers and domain
  extent are preserved. Actual retained material volume and mass are
  accounted from the source occupancy, not the retired coarse envelope.
  Potential-energy and mass totals are verified against constructed
  bodies. Removed mass and potential from the single edit are separate
  ledger entries. Initially stationary matter has zero kinetic energy.
- Reference enthalpy is reported at the source ambient reference only.
  The independent dry solver has no dynamic enthalpy field. No nonambient
  thermal state, moisture, bonded topology, moving grain, wet/weather
  state or already elapsed scene clock is admitted.

Current admission bounds: fresh metric linked dry scene; 2–16 exact
divisions per coarse axis; integral physical pitch in tenths of a
millimetre; at most 4,096 retained fine cells and 32,768 allocated-envelope
addresses; native domain dimension/capacity limits. All new storage and
body construction validate before publication. The old lattice and linked
fine store are retired exactly once. There is no second physics model
running alongside the real independent cube world.

The initial implementation is a bounded native library API, not an
automatic conversion of every existing arbitrary historical or large
linked scene. Unsupported inputs fail closed; never report a visual
hole as independently collidable fine geometry in that unsupported case.
The receipt is not serialized into the native checkpoint; new body
identities and state are. Existing linked read-only occupancy inspection
remains distinct from linked coarse support physics.

Native Blood 0.0.26 ordinary tests verify:
1. A 15-body scene with a carved parent and smaller released cube,
   preserved mass/potential and identity mapping, no old authority,
   actual gravity and contact at the surviving floor, and byte-exact
   120-tick checkpoint replay.
2. A rejected bonded source preserves its coarse state, fine occupancy,
   revision and IDs; a requested edit is also rejected atomically.
3. One ordinary edit in an admitted fresh scene automatically promotes
   the seven remaining material cells, records the removed mass and
   potential, and the geometry inspection sees the surviving surface.

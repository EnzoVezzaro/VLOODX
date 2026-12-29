# Native mixed-world enthalpy and phase migration

The same `vloodx.mixed_world` owns liquid centers/velocities in its native particle field, solid centers/velocities in independent cube bodies, and exact caller identities with per-parcel total enthalpy in joules. No shadow position or render proxy exists. Thermal state belongs to the physical identity and follows swap-removal or migration.

## Behavior

- `apply_heat(world, id, delta_j)` supplies or removes an explicit amount of heat; ID, mass and center are unchanged. External heat is ledgered. Inputs outside the bounded -40 to +100 °C sensible heat/phase interval are rejected without change.
- The mixed scheduler conducts heat on actual water–water proximity, water–solid contact and touching solid bodies, once per native 120 Hz tick. Sensible solid heat capacity and conductivity use the shared material catalogue. The bounded approximate conductance uses harmonic material conductivity and characteristic contact area/length; each transfer subtracts exactly once and adds once. It limits temperature crossing, including the water latent interval.
- Water uses 2,100 J/(kg K) for ice, 334,000 J/kg latent fusion, 4,184 J/(kg K) for liquid. Energy within the latent interval preserves phase fraction. Once fully frozen, a water particle migrates into a real native solid cube and is removed from the liquid authority. Water identity (material ID 3) and its actual position/linear velocity/enthalpy are retained. The ice cube has approximately 917 kg/m³ density, with extent derived to preserve mass. Once fully melted, that body migrates back into the liquid field with the current actual pose and velocity. The shared scheduler projects the new physical contacts without integrating another tick.
- A bounded quota or invalid liquid re-entry configuration can defer a phase migration without duplicating or discarding material; snapshot `pending_freeze` / `pending_thaw` makes that explicit. The mechanical `phase` field shows the live representation, while `ice_fraction` reports latent partition. Partial phases use the coarse mechanical representation until complete freezing/melting.
- `resize_all` preserves stable centers and specific enthalpy, applies explicit density-derived mass changes and records both mass and energy resize deltas. Frozen water grows to the ice-density physical extent corresponding to the edited nominal water spacing; a resize that would displace existing centers is rejected.

## Snapshot ledger

Each solid and liquid reports ID, physical size, mass, `enthalpy_j`, `temperature_c`, `phase`, `ice_fraction`. World snapshot distinguishes liquid `water_mass_kg`, frozen `ice_mass_kg`, total water mass, whole-world solid mass, external supply and resize deltas. Stored energy minus placed energy, external heat, and resize energy delta is the reported energy residual. Mass accounting includes both phases.

## Verified native behavior

- Real water→ice→water migration under the same native contact/gravity and thermal clock, stable ID, mass, enthalpy and exact transition counts.
- Real liquid contact warms colder ordinary solid via equal/opposite energy transfer and zero residual within floating-point tolerance.
- Resize a frozen parcel from 200→100 mm nominal spacing without changing its center, ID, tick or specific enthalpy; melt back into the resized liquid field preserving the new mass and energy ledger.
- Middle-parcel phase migration leaves all other IDs, positions and enthalpy associated correctly despite the actual fluid arrays' swap-removal.
- Existing mixed replay, support and transaction tests remain passing.

This is not calibrated thermodynamics or complete landscape migration. Water contact remains the bounded scalar reference, ice is axis aligned, and vapor transport/pressure, latent vaporization, atmospheric advection, reactions, soil seepage in this continuous module and general rigid rotation are not implemented. The separate grid-native weather/runoff authority remains available for existing voxel landscapes; this change does not pretend to migrate them to the continuous model.

# Native mixed continuous world

`vloodx.mixed_world` is a bounded, reusable Blood engine module that owns one live solid-and-liquid world. It runs without a renderer, browser, studio server or separate scene simulation. It uses the existing native ordinary-cube contact/gravity kernel and position-based liquid reference solver.

## API

- `new(bounds, spacing)` builds an enclosed metric tank; bounds ≤80 metres per axis (material quotas unchanged), at least three nominal liquid spacings on each axis, spacing 20–400 mm.
- `add_solid(world, id, material, position, velocity, edge, density)` inserts an ordinary axis-aligned solid with a caller-supplied nonzero identity, density-derived mass, and actual independent extent. Material 3 is reserved for water; at most 1,536 solids.
- `add_water(world, id, position, velocity)` inserts a native liquid parcel with a stable globally unique nonzero ID; at most 4,096 parcels. The liquid solver owns centers, velocities, count and nominal liquid volume; the world keeps IDs and enthalpy in matching particle order, including actual phase migration. A derived stable-ID index accelerates identity and thermal lookup without duplicating body state.
- `step(world, steps)` advances 1–120 fixed 120 Hz steps. The solid and water integrators each advance exactly once per world tick. Native solid contacts and shared water-to-solid impulse projection are interleaved without additional time advancement.
- `resize_all(world, edge)` performs a physical external resize transaction, validating all solid extents and liquid contact envelopes before any authoritative mutation. Centers, velocities, IDs and ticks remain unchanged. Cube collider size and nominal liquid parcel spacing (which defines volume and kernel support) both change; density is preserved. Subsequent motion follows contact and gravity. A resize that would require immediate center displacement is rejected rather than silently moving matter.
- `snapshot(world)` returns actual SI positions, velocity, IDs, per-type physical extents, per-parcel mass, counts, ticks, cumulative contact counts, and mass ledger. It does not derive state from a visual proxy.

The nominal water mass is density × spacing³. The contact envelope has radius 0.35 × spacing, following the existing scalar particle reference; it is not a rigid water cube. Resizing is an explicit external material edit, tracked as `resize_mass_delta_kg`; between edits the module preserves liquid and solid identity counts, mass and nominal liquid volume. The reported floating-point ledger residual is computed from current total mass − placed mass − resize delta.

- `apply_heat(world, id, delta_j)` adds or removes explicit thermal energy on the physical identity; see [the coupled heat and phase contract](NATIVE-MIXED-THERMAL.md).

## Acceptance evidence

- A two-cube loose stack and two falling liquid parcels share exactly 120 ticks of the same native clock. Both kinds retain IDs/mass; real coupled contacts occur and floor/support constraints remain within a 2 mm stack tolerance.
- A mixed world physically resizes 200→100 mm at tick 0, keeping both centers/identities unchanged and retaining one eighth of each original mass (tracked as external edit). Both solids and liquid settle at their new physical contact heights.
- Equal total step counts replay identically whether batched as 120 or four ×30 steps; per-ID liquid position/velocity are exact matches.
- A resize that violates the existing liquid center's wall clearance leaves both solid and liquid state/ledger untouched.

The native liquid component remains a bounded scalar reference using density projection and dissipative velocity smoothing, not calibrated incompressible multiphase CFD. Contact projection uses axis-aligned cube and spherical liquid envelopes, does not model rotation or angular pose, and has no general continuous collision detection. The module has native solid/liquid sensible heat and freezing/melting with the shared physical contact clock; see [mixed thermal contract](NATIVE-MIXED-THERMAL.md). It has no vapor transport, soil seepage, atmosphere, chunk streaming, or production landscape migration. Large mixed grid scenes remain separate acceptance gates: the native continuous world now exists and is executable, but is not silently substituted for authored voxel worlds.

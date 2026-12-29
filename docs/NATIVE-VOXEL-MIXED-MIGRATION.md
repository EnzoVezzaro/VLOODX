# Transactional mixed-world delegation

Native `vloodx.voxel.World` now has an explicit continuous mixed authority. `migrate_mixed(world, edge_dmm)` is an engine API rather than a visual conversion. It builds a complete replacement in the existing `mixed_world` module before committing, then deallocates the old voxel material array, active slots, support bits and mesh state. Old grid dimensions/pitch survive only as domain metadata.

## Admission boundary

- Ordinary three-dimensional domain of at least three base spacings on every axis, at most 80 m per axis (occupied material quotas unchanged), original and requested nominal physical spacing 20–400 mm.
- At most 1,536 solid cubes and 4,096 liquid parcels. At least one ordinary liquid parcel.
- Standard 9.81 m/s² gravity. No linked micro geometry, assembly, active environment/flow/retained rain, nonzero surface-wave momentum, authored open sea/basin/viscosity modes, grid ice/vapor state, or unsupported owner/soil moisture metadata.
- Import stable IDs, physical centers including Q8 fractional carry, linear velocities using the source model's tick rate, and specific enthalpy. Ordinary grid cells become independent native contact bodies; the conversion deliberately leaves authored grid bond constraints behind and does not claim general assembly migration.
- Candidate body/parcel extent changes preserve positions, and ledger explicit mass and thermal energy differences. A candidate that cannot preserve centers, valid states or bounds fails before any source mutation.

## Authority contract

Once migrated, `World.step` delegates exactly one 120 Hz step to the existing mixed component. The global voxel tick is not reset. `mixed_origin_tick` and `mixed_origin_hz` identify the previous clock boundary; `mixed.ticks` counts actual continuous steps after migration. For a fixed pre-migration source rate, elapsed time is origin tick / origin rate + mixed ticks / 120. World diagnostics expose actual mixed authority state in `Snapshot.mixed`; grid material/surface runs are empty. Grid address reads and writes, fine edits, legacy hydrology/weather controls and grid checkpoint operations reject the mixed authority. `resize_blocks` delegates live physical resizing to the same mixed world. `mixed_heat(world,id,delta_j)` uses the same stable-identity native thermal state.

The renderer initially rejects mixed authority until a distinct actual-pose native raster path is available. It must never fall back to a stale or empty legacy grid. Independent dry cube and grid-native worlds remain unchanged.

## Native evidence

- A real ordinary grid fixture migrates two solids and two liquid parcels in one transaction. Old grid/active arrays are absent, IDs and metric centers remain unchanged, actual physical extent changes. The live world advances 120 steps at 120 Hz with floor/water motion and conserved mixed mass/energy ledgers. Grid edits/weather/checkpoint are rejected.
- A bad enlargement that cannot preserve a boundary cube's center leaves grid state, surfaces, IDs, enthalpy and tick unchanged.
- Nonzero source clock origin, Q8 fractional position and SI velocity survive migration. A second physical size edit in the live mixed authority preserves its body/parcel centers and velocities, and the next delegated step advances both global and mixed tick counts exactly once.

This is an explicit bounded backend integration, not landscape-wide liquid migration, validated continuum CFD or GPU/render performance evidence. Typed persistence, full thermal/gas/advection and supported dynamic rigid assemblies remain further milestones.

### Larger bounded native fixture

Apple Silicon / Blood release build: a 20³ grid (4 m domain, 200 mm base cells) with 2,048 ordinary liquid parcels and 16 ordinary wooden solids migrates and resizes to nominal 100 mm, then receives an external cooling input on one water parcel. Its actual stable-ID liquid becomes an independent ice body. Sixty 120 Hz outer `World.step` calls perform both component motion and thermal/contact coupling. Migration 7.625 ms; median solver step 5.672 ms; p95 6.767 ms, below 8.333 ms in this particular bounded fixture. 3,027 thermal contacts and 5,427 fluid contacts; mass residual 3.64e-12 kg, energy residual 9.54e-7 J. The final world contains 2,047 liquid parcels and 17 solid bodies with no duplicate backing grid.

Reproduce: `blood build vloodx.mixed_migration_benchmark.main --release -o build/mixed-migration-benchmark`, then run that executable. This is engine-only timing; no raster, transport, display FPS or larger authored landscape claim. It does not imply all 2,048-particle configurations meet the 120 Hz budget (compact water-only particle benchmark has a higher p95).

The larger sparse 32 m × 32 m × 4 m authored-terrain fixture and indexed import contract are documented in [native wide mixed terrain](NATIVE-WIDE-MIXED-TERRAIN.md). This wider spatial admission limit is not a higher matter quota or dense landscape claim.

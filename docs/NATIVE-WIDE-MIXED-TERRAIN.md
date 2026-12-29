# Wide sparse mixed terrain, stable-ID import and phase authority

The native mixed engine formerly restricted spatial extent to an arbitrary 5 m per axis despite using sparse liquid and solid neighborhood indices. The bounded metric domain now permits up to 80 m per axis (encompassing the existing ordinary voxel engine's admitted dimensions/physical pitches). Material capacities remain exactly **512 solids and 2,048 liquid parcels**. No bodies or particles are allocated for empty extent.

Two actual import/identity bottlenecks are addressed:

- Liquid neighborhood and insertion bucket coordinates use a collision-free 16-bit field per axis at the admitted minimum 20 mm nominal spacing and maximum 80 m domain. A separate incremental sparse seed index checks the original 0.16-spacing minimum separation exactly, including neighboring buckets, instead of rescanning every already-authored parcel for every insertion. It is derived from the authoritative positions, updated on insertion, discarded when positions move, a parcel migrates, or spacing changes, and rebuilt before the next insertion. The physical density/contact solver is unchanged.
- A derived stable-ID-to-live-slot map replaces linear scans for duplicate-ID checks, migration enthalpy seeding and external thermal edits. Phase migration updates only the migrated ID and the one displaced swap-removed ID. Solid/particle arrays remain the sole physical authorities; this lookup contains no body positions, velocity, mass or energy.

## Actual sparse terrain fixture and measurements

`vloodx.voxel.mixed_terraces_grid()` builds four separated ordinary stepped stream-bed terraces in a 128×128×16 authored voxel domain at 250 mm (32 m × 32 m × 4 m). It contains 320 solid terrain cubes and 1,280 liquid parcels distributed across the four regions. `mixed_terraces()` genuinely migrates the whole occupied sparse fixture into the existing shared mixed native world at a physical nominal extent of 20 mm, deallocating its old grid/active lists. The wide empty space remains empty, not a second simulated lattice. A real cooling input migrates one stable liquid ID into an independent ice body; heat and ordinary fluid/solid contact run on the same 120 Hz clock.

On the Apple Silicon release build, three alternating matched 60-tick runs. The baseline was the previous implementation with only the spatial extent and collision-free key-width edits, so it could execute the identical wide fixture. All times exclude source construction, rendering, transport and snapshot encoding.

| Solver | Median migration time across 3 runs | Median step p50 across 3 runs | Median step p95 across 3 runs |
| --- | ---: | ---: | ---: |
| Prior linear import/identity checks | 3.987 ms | 2.563 ms | 3.394 ms |
| Indexed native import/identity | 2.714 ms | 2.632 ms | 3.569 ms |

Migration improved approximately 32%; ongoing solver timing is comparable, both below the 8.33 ms step budget for these actual bounded runs. Every full native serialized final mixed snapshot matched byte-for-byte: SHA-256 `8f8dd12744e06ebb7895f26cbbd5269b9a27e9e012a618ef9d19211278c0928e`. All runs retained 1,600 unique stable IDs (321 solids, 1,279 liquid after freezing), zero mass residual, energy residual −9.54e-7 J, 4,177 thermal contacts and 17,190 fluid contacts.

Tests cover formerly aliasing bucket coordinates, exact neighborhood membership in widely separated regions, correct seed-index invalidation after motion/phase/resize, stable ID lookup after either phase swap-removal, and bit-exact split/batched replay of the actual authored sparse terrain. Eleven relevant native tests passed.

Reproduce: `blood build vloodx.mixed_terraces_benchmark.main --release -o build/mixed-terraces`, then `build/mixed-terraces`.

This is a genuine larger **sparse** mixed terrain domain, not a claim of all existing dense landscapes migrating, arbitrary billion-body worlds, full CFD, or display frame rate. The source grid's ordinary admission conditions, material count quotas, and 120 Hz model clock still apply.

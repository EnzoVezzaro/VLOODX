# Authoritative dry cube distance constraints

A bounded native World path now couples ordinary elastic distance constraints and fixed support pins directly to the existing independent cube bodies. This is not the isolated particle XPBD demonstration copied into another state store: World.cube_bodies remain authoritative for positions, velocities, material identities, densities, collider sizes and native rendering. Links store topology and last-substep Lagrange multipliers only. Both particle XPBD and cube World call the same native distance-projection kernel.

## Native API and model

- Supports dry independent-body World only, at most 128 cube bodies and 512 links, with stable body IDs and stable link IDs. The existing native World step clock remains 60 Hz; two 120 Hz substeps, each 32 interleaved elastic and geometric contact passes.
- `pin_cube(world, body_id, pinned)` holds the actual body center; inverse mass and inverse inertia are zero only during the solve and restored to the unchanged material physical properties afterward. Pinned hand moves reject, conflicting immovable overlaps reject.
- `add_cube_distance(world, link_id, first_id, second_id, rest_m, compliance_m_per_n)` uses SI rest center distance and compliance. Hard distance when compliance = 0. Native `remove_cube_distance`, `cube_constraint`, `cube_constraint_report`, `cube_pinned`, and `constrained_cube_authority` expose the actual constraint state. Reports distinguish physical strain and XPBD stationarity residual, and give signed force (negative tension, positive compression), elastic energy, singularities and native contact residual.
- The native AABB contact resolver supplies the positional non-overlap corrections in the interleaved passes. Reconstructed velocities then receive the existing native bounded AABB impulse contact and friction solver. Position projection is a dissipative discrete-time method, not exact continuous-time contact forces.
- Compatible physical edge edits keep body IDs, fixed centers and metric spring rest lengths unchanged. Edits that would create incompatible pinned overlaps or make a link's rest length smaller than collider edge reject transactionally. Hand move, pin and resizing reset cached multipliers because those are external state edits. Unsupported wet/mixed, large, rigid-oriented body, arbitrary bending in this World pathway and checkpoint states remain separate work; a native guard allows checkpoint logic to reject active constraints explicitly.

## Tested native evidence

1. Two ordinary dry cubes, 125 mm edge. Material 4 has density 1900 kg/m³, actual moving cube mass 3.7109375 kg. At 60 Hz World stepping and 120 Hz link substeps, the top pinned cube and hanging bottom cube remained at the analytical equilibrium extension from the actual mass and SI spring compliance for 240 World ticks. Force matched mg within 1e-8 N, stationarity below 1e-8 m, IDs, positions, materials and mass preserved. Compatible shrink succeeded and incompatible enlargement and pinned movement rejected.
2. Three actual dry cubes: two fixed supports and an ordinary compliant tethered cube pressed against the lower support under gravity. Native World ticks settled the moving center from z=0.625 m to z=0.249999999941 m, exactly to the fixed support's contact extent within numerical tolerance. After 181 World ticks:

| Measurement | Native result |
|---|---:|
| Pair overlap | 5.935e-11 m |
| Pair closing velocity | 0 m/s |
| Final moving-body velocity | 0 m/s |
| Elastic compression | 0.125 m |
| Link constitutive residual | 1.388e-17 m |
| Compression force | 25 N |
| Native solver median / p95 (3-body fixture only) | 3.709 / 3.917 µs |

The independent repeated 180-tick replay matched exact native link multiplier, body position and velocity; the native raster differed before/after from the actual World state. The native snapshot retained 3 occupied cubes, 3 body identities, and the correct World clock. No second renderer or duplicate simulation state is involved.

The selected scientific cube, hand-release and XPBD regressions passed (16 tests). These measurements do not qualify arbitrary coupled stacks, deformable structures or all-world FPS.

Reproduce:

```sh
blood test -k 'authoritative constrained' -k 'authoritative tethered' -k 'XPBD' -k 'SI science' -k 'independent hand preserves' --release --show-output
blood build vloodx.native_constrained_cube_benchmark.main --release -o build/vloodx-constrained
./build/vloodx-constrained
```

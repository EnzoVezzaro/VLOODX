# Flat-interface geometric dual mass

The existing cut-cell model estimates each staggered velocity mass from open face area × grid spacing × mean adjacent density. That approximation need not equal the actual mass occupying its face-centered control volume near solid and water/air interfaces. A separate native Blood model now integrates the initial flat-phase geometry directly.

For each retained open MAC face, the dual box extends half a grid cell on each side along its normal, with a full cell width in both tangential directions. Intersect it with the axis-aligned rigid cube to obtain excluded volume. Intersect it with the half-space below the flat water surface and subtract the independently clipped solid overlap. Air is the remaining available volume. The exact rectangular volumes give mass `1000*water + 1.2*air`. The existing small-cell, finite and positive-mass checks reject invalid geometry. The new model uses the same pressure cells, open face areas and rigid incidence, with the actual new face masses in the pressure diagonal and reciprocal pressure operator.

This follows the geometric mass-weight alternative described in [Batty et al., variational solid-fluid coupling, 2007](https://www.cs.ubc.ca/~rbridson/docs/batty-siggraph2007-variationalcoupling.pdf). The existing approximate face mass path remains the default. A geometric dual mass is not by itself a validated velocity approximation for partially blocked faces.

## Native checks

Four independently calculated face volumes in a 0.1 m grid (fully wet uncut, mixed uncut, wet solid-cut and mixed solid-cut) give respectively 1, 0.5006, 0.746539 and 0.36189794 kg. The test checks the actual model face masses and each volume partition, not just the auxiliary calculation.

For centered submerged 0.091 m cube, density 600 kg/m³ and prescribed initial upward velocity 0.1 m/s in initially still fluid, one reciprocal pressure step gives the following effective added masses from independent body impulse and actual fluid kinetic energy:

| Horizontal width | Approximate volume mass (kg) | Geometric volume mass (kg) |
|---:|---:|---:|
| 4 | 0.09787236 | 0.09890021 |
| 8 | 0.27324014 | 0.21261462 |
| 12 | 0.32207236 | 0.32972699 |
| 24 | 0.41612518 | 0.38676528 |
| 48 | 0.44386687 | 0.44525827 |

The two discretizations approach similar values at the finest tested grid; the geometric weighting does not uniformly improve coarse-grid estimates. The two independent discrete added-mass measurements agree within 3.42e-14 relative error for the geometric model. Lateral and angular responses remain at roundoff for this symmetric case. This is not an analytical infinite-fluid added-mass measurement.

Using the separate [flat hydrostatic reference](NATIVE-VOF-FLAT-HYDROSTATIC-REFERENCE.md) with the geometric dual masses, all five resolutions produce the same exact background pressure load (3.83308092 N) for the partially submerged test cube. Light cubes accelerate upward, heavy cubes downward, and neutral velocity is below 2.1e-16 m/s. Across all fifteen gravity cases, maximum actual divergence is 1.20e-9 /s, dynamic energy projection error 9.85e-17 J, and body impulse error 5.21e-18 kg·m/s.

Raw measurements: [cloud-vof-flat-dual-mass-2026-12-31.json](../benchmarks/results/cloud-vof-flat-dual-mass-2026-12-31.json).

```sh
blood test --release -k 'flat dual mass' --show-output
blood build vloodx.vof_flat_dual_benchmark.main --release -o build/vof-flat-dual
./build/vof-flat-dual
```

## Remaining work

This model constructs a fixed initial flat water phase around one axis-aligned cube. It does not assign transported phase to arbitrary dual boxes, advance their changing geometry, preserve moving dual momentum through phase flux, or change real-time PBF world physics. Those distinct gates remain open. No speedup or general dynamic accuracy claim is made.

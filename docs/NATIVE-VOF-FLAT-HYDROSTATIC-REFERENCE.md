# Flat-interface hydrostatic reference

The existing coupled cut-cell pressure projection can give an initially balanced cube a nonzero vertical velocity. This reference separates the hydrostatic background from the dynamic pressure correction to isolate that error.

It uses the same Blood cut-cell geometry and reciprocal pressure operator as [the coupled projection](NATIVE-VOF-COUPLED-PROJECTION.md). It is a separate initial-state solver, not a replacement for moving-fluid simulation.

## Method

The closed tank is 0.4 × 0.4 × 0.6 m. Water and air have densities 1000 and 1.2 kg/m³; gravity is 9.81 m/s². For a flat water surface at height H, the background gauge pressure at height z is

`p_h(z) = g [rho_air (0.6 - z) + (rho_water - rho_air) max(H - z, 0)]`.

The fluid starts stationary: gravity cancels the background pressure gradient. Integrate the background pressure over the actual rectangular cube surface patches, not the cell-center pressure. Horizontal patches have constant pressure; vertical patches have a piecewise linear pressure and a first moment about the patch center, integrated separately below and above the interface. The net force is checked against displaced water and air weight, and the net torque against zero for this axis-aligned geometry.

Apply gravity and the integrated pressure to the body predictor. The existing coupled pressure solve then projects fluid face velocity and generalized body velocity together, using the same reciprocal operator and masses. The dynamic pressure correction introduces fluid motion and added-mass response; it is not a second prescribed buoyancy force. The result exposes the background and sampled total pressures, background and total cube reactions, and the dynamic projection. The projection's energy identity refers to the dynamic step after the predictor.

Related methods: [consistent mass and momentum fluxes at a free surface](https://onlinelibrary.wiley.com/doi/10.1002/fld.5017) and [well-balanced gravity/pressure methods](https://www.pik-potsdam.de/en/output/publications/pikreports/.files/pr84.pdf).

## Measured results

Blood 0.0.26, Cloud Linux, one step of 1/120 s. Cube edge 0.1 m, center (0.197, 0.183, 0.311) m; H=0.3 m. Neutral density is 390.732 kg/m³, including displaced air. These are actual solver velocities, in m/s:

| Horizontal cells | Neutral before | Neutral reference | Light 100 kg/m³ | Heavy 1800 kg/m³ |
|---:|---:|---:|---:|---:|
| 4 | +0.018915 | -1.04e-16 | +0.129886 | -0.061135 |
| 8 | -0.019108 | -1.04e-16 | +0.085656 | -0.056995 |
| 12 | +0.014143 | -1.33e-16 | +0.069131 | -0.056345 |
| 24 | +0.003194 | -4.44e-17 | +0.060924 | -0.055085 |

All four grids reproduce 3.83308092 N of hydrostatic force for this fixed geometry. Light cubes rise and heavy cubes sink more slowly than their unconstrained predictors. Neutral fluid remains at rest to numerical precision. The maximum dynamic divergence across the twelve cases was 4.23e-10 /s, with body impulse error below 1.4e-17 kg·m/s and angular impulse error below 2.9e-20 kg·m²/s. Tests also cover two cube positions/sizes, three water heights and three cell resolutions, including fully submerged neutral cubes.

Raw results: [cloud-vof-flat-hydrostatic-reference-2026-12-31.json](../benchmarks/results/cloud-vof-flat-hydrostatic-reference-2026-12-31.json).

```sh
blood test --release -k 'flat hydrostatic' --show-output
blood build vloodx.vof_well_balanced_reference_benchmark.main --release -o build/vof-well-balanced
./build/vof-well-balanced
```

## Limits

This is a single initial flat-interface projection with an interior axis-aligned cube. No time advancement of geometry, transported phase, free-surface waves, viscous traction, contact, or general floating equilibrium trajectory is implemented here. The background pressure samples are diagnostic gauge values; dynamic reaction still uses the original approximate dual face masses. Tank-wall support is not included in a global impulse ledger. This changes no default world physics, SDK or MCP behavior. The moving-interface and convergence gates remain open.

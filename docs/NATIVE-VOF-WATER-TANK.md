# Native nonlinear 3D VOF water-tank candidate

Separate research authority, not the production mixed PBF solver. Unlike the isolated linear pressure benchmarks, the water fraction is transported through a fixed 3D finite-volume domain by actual nonlinear advective velocity and gravity, with actual density-weighted pressure on a full 3D MAC grid. This candidate qualifies the three **resting water-only** conditions of the original tank problem, but does not qualify dynamic settling or any solid case. The original mixed-world 0/9 result remains valid.

## Native physical model

A closed rectangular 0.4 × 0.4 × 0.6m tank, 0.048m³ water, 48kg. Cell-average water fraction alpha and incompressible ambient air fraction 1−alpha are the only phase occupancy state. Air density 1.2kg/m³ is an ordinary constant-density atmosphere approximation, water 1000kg/m³. No compressibility, thermodynamics, shocks, phase transition, surface tension, or moving solids. Resolution 4–24 even cells across the width, height 3/2 as many cells. Face velocities are upwind advected with interpolated transverse cell velocity, gravity in z. This is velocity-form first-order transport, **not** consistent conservative variable-density momentum transport, and no physical viscosity is implemented. No kinetic energy or momentum accuracy qualification.

Variable-density pressure Poisson equation assembled with shared face coefficient 2/(rho_l+rho_r); compatible MAC divergence and gradient, closed wall normal faces exactly zero, Neumann nullspace gauge fixed by mean pressure of the top layer. Jacobi-preconditioned CG uses an absolute residual control equivalent to 1e-9/s RMS divergence. Pressure is a measured Pa DOF; last pressure used prior step's fraction, whose time is explicit in snapshots. The same pressure correction is used to compute all actual face fluxes. No separate hydrostatic/Archimedes force is applied. Static water/air hydrostatic pressure profile is evaluated with both actual material densities and chosen gauge; static profile difference during a moving wave is **not** its pressure error against a dynamic analytic reference.

VOF transport computes one donor-cell volume flux per face, opposite signs to its neighboring cells. Geometric candidate estimates a planar interface normal from local fraction gradient, solves plane position to match each cell fraction by bisection of exact box-cut volume, calculates swept donor slab water flux, then limits antidiffusive correction against immutable low-order cell volume budgets. This is a PLIC-inspired face-slab approximation with multidimensional conservative FCT limiting, not fully unsplit exact geometric advection/corner tracking. References: [Scardovelli & Zaleski, JCP 164 (2000)](https://doi.org/10.1006/jcph.2000.6567), [Zalesak, JCP 31 (1979)](https://doi.org/10.1016/0021-9991(79)90051-2). Original native code, no upstream implementation copied. Limiter preserves [0,1]; floating-point clipping only within explicit tolerance, cumulative signed clipped volume reported separately. Nonconvergence, outflow Courant number >0.5, divergence >1e−6/s, or fraction out of range reject before committing candidate. Column depth is the **integral of actual water fraction**, not a render-derived estimate or assertion of a perfectly sharp connected free surface. Interface spread is a fractional-cell diffusion diagnostic, not a physical thickness measurement.

## Native qualification

Blood 0.0.26, Cloud, fixed dt=1/120s. Rest initially .3m depth (grid-aligned), 20 steps. At every spacing: water mass 48kg within 1e−8kg, zero wall normals, actual hydrostatic gauge pressure RMS error ≤6.82e−10Pa, column RMS error ≤3.72e−13m and max speed <6.9e−10m/s. This is a real pressure projection, not a scripted constant surface.

Tilted initial planar column, amplitude ±.015m about .3m mean. 480 steps/4s, both donor transport and same solver with geometric limited flux:

| Spacing | Mixed cells donor→geometric | Weighted fraction spread donor→geometric | Static-profile RMS difference donor→geometric | Geometric final water max speed | Geometric final column RMS |
|---|---:|---:|---:|---:|---:|
| .1m | 96→20 | .05224→.00985m | 107.66→29.69 Pa | .05946m/s | .01221m |
| .05m | 768→64 | .04386→.00510m | 90.48→17.62 Pa | .11941m/s | .00672m |
| .03333m | 2364→156 | .03801→.00504m | 74.64→22.40 Pa | .09099m/s | .00756m |

Maximum geometric volume drift 5.72e−13m³ (recorded roundoff accounts for it to ~1e−15m³), divergence <1e−9/s, walls exactly zero. All dynamic actual water fields move and mass remains 48kg, but **none meet the existing <=.05m/s final speed settling threshold**. Note absence of calibrated viscosity means unqualified dynamics are not evidence of a physically demonstrated damping rate. Donor results superficially flatten the surface but smear the entire tank, hence cannot qualify settling either. No monotonic dynamic convergence claim. Actual pressure, fractions and all three velocity arrays exactly replay; geometric transport has a regression against donor-only. Four native tests pass, check/lint pass.

Evidence: `benchmarks/results/cloud-vof-water-tank-2026-12-29.json`.

```
blood test -k 'VOF ' --show-output
blood build vloodx.vof_water_tank.main --release -o build/vof-water-tank
./build/vof-water-tank
```

## Next gates

Use consistent phase mass flux and velocity momentum flux (currently velocity-form advection at a density jump), add physically dimensioned viscous interface/wall treatment and qualify dynamic evolution against a known ordinary sloshing benchmark rather than tune arbitrary damping. Then actual reciprocal pressure reactions from moving solid boundaries in the **same** pressure solve; solid float/sink and domain resolution gates, stable water and solid identities and thermal enthalpy; exact checkpoint and authoritative World integration. No 60fps, production mixed solver, or general CFD claim. Until these gates are passed, keep this source isolated from the current native mixed authority.

Independent actual M2 re-run: native VOF tests 4/4 pass. All three static spacings reproduce 48kg, zero wall normal velocity, actual pressure RMS against hydrostatic head <=6.819e-10 Pa; geometric tilted cases retain volume within 5.717e-13 m³, actual pressure discrepancy 29.686/17.617/22.404 Pa, and final water speeds .05946/.11941/.09099 m/s. Dynamic gate remains unqualified; no mixed authority replacement. [Raw M2 result](../benchmarks/results/m2-native-vof-water-tank-2026-12-29.json).

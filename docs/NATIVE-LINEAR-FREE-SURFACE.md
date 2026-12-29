# Native linear free-surface pressure qualification

This is a separate, bounded, water-only numerical authority in Blood (`vloodx.free_surface_pressure`). It is neither a visual effect nor a patch to the production mixed PBF solver. It does not clear the mixed-world hydrostatic release blocker.

## Equations and scope

Use a two-dimensional vertical tank of fixed rectangular reference depth H and unit transverse breadth. Constant incompressible water density 1000 kg/m³, gravity 9.81 m/s², small displacement η, inviscid linearized motion, flat bottom and closed vertical sides. The actual volume is the sum of column heights H+η times width and breadth, not an inferred surface from particles. Pressure DOFs are Pa at reference cell centers. Total gauge pressure is exactly hydrostatic base + the solved perturbation; base balances gravity without cancellation noise. A newly initialized nonzero deformation has no valid perturbation solve until the first step; snapshots mark this explicitly. Pressure time is the step midpoint, not end time.

Staggered horizontal and vertical normal face velocities with compatible divergence and gradient. Solve momentum `u_new = u_old - dt/rho grad(p')` with `div(u_new)=0`, no-normal sides and floor. Free surface conditions are `p'_boundary = rho*g*eta_mid`, `eta_new = eta_old + dt*(w_old+w_new)/2`. Elimination gives symmetric positive definite pressure matrix with top coefficient `2/(1+dt²*g/(2*dx))`, no arbitrary pressure or divergence correction. Residual-bounded conjugate gradient (16(nx+nz) iteration ceiling) explicitly rejects nonconvergence before modifying velocity state. Top faces use half-cell pressure gradients. Volume and linearized wave energy follow the compatible discrete fluxes. This is an original implementation and no third-party code was used.

The analytical reference is the small-amplitude finite-depth wave dispersion relation `omega² = g*k*tanh(kH)` and pressure perturbation `rho*g*eta(x,t)*cosh(kz)/cosh(kH)` (z from bottom). See MIT [Hydrodynamics free-surface lecture, finite-depth solution](https://ocw.mit.edu/courses/2-016-hydrodynamics-13-012-fall-2005/3133000c14ec08086951d724ff277b13_free_surf_wave.pdf) and [surface gravity waves, hydrostatic background and perturbation](https://ocw.mit.edu/courses/12-802-wave-motion-in-the-ocean-and-the-atmosphere-spring-2008/fca533a5edb5f5d3e975ec4c2e63019f_MIT12_802S08_lec03.pdf). The numerical pressure projection uses the compatible MAC scheme as in the existing periodic CFD module, with distinct free-surface and wall boundary conditions.

## Evidence (Cloud native Blood 0.0.26)

1 m width, H=.5 m, unit breadth, 500 kg, amplitude .005 m (1% of depth), 80 steps of .005s, analytical amplitude at .4s: -0.0026382215407 m. All native measurement values in `benchmarks/results/cloud-linear-free-surface-2026-12-29.json`.

| Cells | Surface amplitude error | Pa RMS perturbation error | Max volume drift m³ | Max divergence s^-1 | Max relative wave energy drift |
|---|---:|---:|---:|---:|---:|
| 8×4 | 129.993 µm | 0.658840 | 1.11e-16 | 9.32e-14 | 1.78e-15 |
| 16×8 | 33.343 µm | 0.173135 | 1.11e-16 | 2.44e-13 | 1.11e-15 |
| 32×16 | 8.763 µm | 0.046080 | 1.67e-16 | 8.10e-13 | 3.33e-15 |

Wall normal velocity exactly zero in every case. Maximum recomputed pressure residual 1.62e-7 Pa/m². Hydrostatic resting tank remains exactly motionless for 20 steps, pressure slope matches rho*g and exact 500 kg. Replay matches native double arrays and reported residual byte-for-byte by values. Tests 3/3 passed. Pressure/amplitude errors reduce about fourfold per spatial refinement until fixed timestep error dominates.

```
blood test -k 'free surface pressure' --show-output
blood build vloodx.free_surface_pressure.main --release -o build/free-surface-pressure
./build/free-surface-pressure
```

## Limitations and next physical stage

No viscosity or dissipative settling rate, nonlinear advection, moving contact line, surface tension, 3D, overturning, dry fronts, droplets, particle identity or thermal/solid coupling. This inviscid standing wave is *supposed* to oscillate rather than settle. No M2 performance claim. An actual nonlinear free-surface solver needs conservative moving volume fractions/particle transfer, dynamic pressure boundary treatment and physically equal/opposite fluid-solid reactions; do not simply add this pressure or an independent hydrostatic buoyancy force to existing PBF. A full native World integration needs transactional state/checkpoints and water identity preservation, then independently pass the previously failing mixed-world float/sink, pressure and volume gates. This module gives an executable pressure/free-surface reference stage only.

Independent target M2 re-run after integration reproduces the same three absolute pressure RMS errors (0.65884, 0.17313, 0.04608 Pa), surface displacement convergence, volume/energy residuals and exact no-normal wall. [Raw native M2 output](../benchmarks/results/m2-native-linear-free-surface-2026-12-29.json). The physical mixed PBF nine-case failure remains open and is not overwritten by this isolated linearized stage.

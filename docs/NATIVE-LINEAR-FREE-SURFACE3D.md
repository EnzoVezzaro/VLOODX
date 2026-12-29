# Native three-dimensional finite-depth free-surface pressure

This is the next bounded pressure authority, in native Blood, following the verified 2D reference in [NATIVE-LINEAR-FREE-SURFACE.md](NATIVE-LINEAR-FREE-SURFACE.md). It advances real three-axis momentum and a two-dimensional water surface; it is not a render or duplicated correction to the mixed PBF solver. Native `Tank3` owns exactly one set of face velocities, center pressure and surface columns. Mixed-world hydrostatic qualification remains open.

## Physical discretization

Uniform cubical MAC cells, x, y, z staggered faces, fixed rectangular tank and flat floor. Water density 1000 kg/m³, gravity 9.81 m/s². Linearized inviscid dynamics at small amplitude: actual volume `sum((H+eta)*dx²)`, physical Pa DOFs at cell centers. Closed side/floor normal velocities exactly zero. The compatible 3D pressure/divergence/gradient operators and midpoint free-surface conditions eliminate the surface pressure into the SPD Poisson system exactly as the native 2D stage; four horizontal and two vertical directions, no periodic shortcuts. Residual-bounded CG rejects before modifying state if convergence fails. Static gravitational background balances hydrostatic head exactly; dynamic pressure is solved, not estimated from surface rendering. The floor pressure load integrates the actual pressure field extrapolated to the fixed wall with zero normal perturbation gradient and exact hydrostatic base. This is a boundary traction measurement, not a force applied to a moving rigid body.

For closed horizontal dimensions Lx,Ly, standing mode (m,n) has kx=mπ/Lx, ky=nπ/Ly and k=sqrt(kx²+ky²), `omega²=g*k*tanh(k*H)`, `eta=a*cos(kx*x)*cos(ky*y)*cos(omega*t)` and dynamic pressure `rho*g*eta*cosh(k*z)/cosh(k*H)` (z measured from floor, pressure at solver midpoint). See MIT [finite-depth linear waves lecture](https://ocw.mit.edu/courses/2-016-hydrodynamics-13-012-fall-2005/3133000c14ec08086951d724ff277b13_free_surf_wave.pdf), [surface gravity waves](https://ocw.mit.edu/courses/12-802-wave-motion-in-the-ocean-and-the-atmosphere-spring-2008/fca533a5edb5f5d3e975ec4c2e63019f_MIT12_802S08_lec03.pdf). This is the separable 3D standing-wave specialization, not a pre-computed wave animation; the analytic expression is used only in initialization and benchmark comparison.

## Native qualification evidence

1m × 1m plan, H=.5m, 0.5m³ / 500kg, amplitude .005m, diagonal mode (1,1), 60 steps of .005s, target amplitude at .3s = -0.0018852290763m.

| Cells | Surface amplitude error | Pressure RMS error | Max volume drift m³ | Max divergence s⁻¹ | Max relative energy drift | Floor load error N |
|---|---:|---:|---:|---:|---:|---:|
| 8×8×4 | 204.807µm | .57522 Pa | 2.22e-16 | 7.18e-14 | 3.11e-15 | 1.82e-12 |
| 16×16×8 | 53.461µm | .15664 Pa | 1.11e-16 | 1.73e-13 | 9.33e-15 | 2.73e-12 |
| 24×24×12 | 24.350µm | .07199 Pa | 1.22e-15 | 3.78e-13 | 2.45e-14 | 8.19e-12 |

All wall normal velocities exactly zero. Peak 3D fluid velocity components at finest grid: |u|=.021487, |v|=.021487, |w|=.032398 m/s. Pressure residual 7.56e-8 Pa/m² or smaller. Static rectangular 1m×1.5m tank, H=.5m and mass 750kg: exact volume, zero motion, pressure slope rho*g and floor load equal weight. Axial 3D mode reproduces the explicitly implemented 2D reference surface and energy within 1e-12m/1e-10J; exact 3D replay matches every pressure, surface and velocity value. Native tests 3/3; measured evidence in `benchmarks/results/cloud-linear-free-surface3d-2026-12-29.json`.

```
blood test -k '3D free surface' --show-output
blood build vloodx.free_surface_pressure3d.main --release -o build/free-surface-pressure3d
./build/free-surface-pressure3d
```

## Scope / next authority

This is actual 3D velocity and pressure but only a linearized, single-phase, inviscid fixed-topology tank, max 65536 cells and axis bounds 64. No nonlinear advection, wetting/drying, overturning, droplets, viscosity/settling, arbitrary terrain, solid bodies, thermal/mass transfer or particle IDs. The closed floor load is measured, not moving-body coupling. No M2 timing claim. A moving boundary should enter the *same* flux/pressure operator as body normal velocity and receive reciprocal pressure traction, preserving actual ledgers. A nonlinear free-surface stage then needs volume-fraction/particle transport plus conservation, interface geometry and actual same-world identity/checkpoint semantics. Do not blindly append buoyancy to existing PBF or claim mixed scene qualification from this independent tank. The existing failed mixed hydrostatic gate must still pass before release.

Independent native M2 re-run after integration produced the measured 3D pressure, wave, volume, floor traction and residual output in [raw target evidence](../benchmarks/results/m2-native-linear-free-surface3d-2026-12-29.json). Three new tests pass in the integrated 363/363 native suite.

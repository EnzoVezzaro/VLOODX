# Conservative single-phase momentum on moving MAC dual volumes

The [dual volume lift](NATIVE-VOF-DUAL-VOLUME-FLUX.md) provides the actual finite volume fluxes on each moving staggered lattice. For a fluid of constant density, these yield dual mass fluxes directly. The native `transport_single_phase_dual_momentum` accepts the original primal flux and explicit old component velocity and trimmed-boundary donor velocity for every dual cell. It builds the matching dual geometry and lift, then transports one component of momentum. It does not apply pressure, viscosity, or wall traction, or create a new body trajectory.

Let M₀ and M₁ be the old/new geometric dual masses. With signed mass fluxes, use an implicit upwind step:

`(M₁ + Σ_out m) u₁ = M₀ u₀ + Σ_in m u_donor,1 + Σ_boundary,in m u_boundary`.

The same mass flux enters each donor and receiver with opposite sign. Newly appearing cells acquire mass and momentum only through this balance. Empty cells with incompatible input are rejected. A finite residual-bounded Gauss-Seidel solve is used; no velocity clipping is applied. The returned transport velocity includes donor values required on disappearing cells; a zero-new-mass cell is not live matter. Momentum flux arrays and trimmed-boundary fluxes are explicit.

The implementation separately recomputes local and global momentum balance. For the implicit upwind update, the kinetic-energy identity is

`K₁ − K₀ − E_boundary + D_time + D_internal + D_boundary = 0`,

where the nonnegative terms are respectively half the old cell mass times the squared velocity change, half the internal mass transfer times the squared donor/receiver velocity difference, and half the incoming boundary mass times the squared donor/cell velocity difference. This accounts for numerical advection dissipation; it is not a statement that the full fluid/solid system conserves kinetic energy.

## Native evidence

Thirty-six cases: accepted single-water pressure-driven topology sweeps (horizontal width 8, 12 and 24, both vertical directions) lifted to each MAC axis. Each uses two supplied fields: constant 0.25 m/s with matching boundary donors and a bounded nonuniform component field with explicit boundary donor values. These are manufactured transport fields, not a complete previous coupled fluid trajectory. Across the 18 underlying sweeps, 120 dual cells appear. All 36 transport solves passed, requiring at most six sweeps of the iteration.

| Check | Maximum observed |
|---|---:|
| Uniform component preservation | 2.21e-12 m/s |
| Velocity-bound violation | 2.21e-12 m/s |
| Local mass residual | 3.51e-14 kg |
| Local momentum residual | 2.83e-12 kg·m/s |
| Global momentum residual after boundary accounting | 9.40e-12 kg·m/s |
| Kinetic-energy identity residual | 6.24e-13 J |
| Numerical dissipation (largest nonuniform case) | 6.59e-4 J |

The focused test exercises actual moving topology, uniform preservation, nonuniform dissipation, and rejection of invalid input. The old/new dual mass is geometric; each internal face and boundary term is the same lifted flux used by the volume balance.

Raw: [cloud-vof-dual-single-phase-momentum-2026-12-31.json](../benchmarks/results/cloud-vof-dual-single-phase-momentum-2026-12-31.json).

```sh
blood test --release -k 'moving dual single phase momentum' --show-output
blood build vloodx.vof_dual_momentum_benchmark.main --release -o build/vof-dual-momentum
./build/vof-dual-momentum
```

This is a conservative moving-dual component transport reference, not a general moving two-phase solver. In the next step a single transported phase authority must provide matching geometric dual phase masses and mass fluxes to all components. Boundary velocities and solid pressure/traction must then be integrated in the same evolving world state. No production PBF or default solver path is changed.

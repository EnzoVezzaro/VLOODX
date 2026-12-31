# Continuous two-phase transport around a fixed cut-cell cube

This Blood reference keeps a single phase and component velocity state
across successive 120 Hz steps in a closed geometric tank. The cube is
fixed at (0.197, 0.183, 0.351) m with edge 0.1 m; water begins at 0.35 m.
A small initial circulation is projected before stepping. The
water/air density ratio is 1000/1.2. No state is reset to the flat plane
after initialization.

## Algorithm and interfaces

- `stationary_octant_begin(n)` constructs an opaque, bounded reference
  world, for even n=8…24.
- `stationary_octant_advance(world)` reads that state, transports its
  actual fine-grid phase using the previous projected face flux, builds
  the exact same three dual mass fluxes, advects component momentum and
  projects the result with the updated dual masses. A successful step
  returns a replacement world and receipt. The caller's old state is
  unchanged; rejected steps publish no replacement.
- The fixed-obstacle pressure branch uses zero body-velocity incidence,
  preserving the reciprocal fluid operator. It measures the actual
  pressure reaction from the cube's cut-cell patches at zero wall
  velocity. Pressure force/torque is a constrained reaction and does
  not create body motion.
- A dual cell with mass but no active normal pressure face retains its
  advected component velocity; it is included in the component kinetic
  ledger and its mass is reported. For numerical aperture with exactly
  zero dual mass, the flux is zero; a physical aperture without mass
  rejects.

The pressure projection and advection both contribute measurable
numerical dissipation. The combined cumulative kinetic-energy ledger
includes both and the numerical exchange across the trimmed dual
control-volume boundary. It also compares the advected starting energy
with the previous accepted state's energy. The latter boundary donor
uses local previous component velocity; it is an approximation and
does not establish a closed global momentum ledger for the full
physical wall domain. This is not a model of freely moving submerged
objects, turbulence, viscosity, surface tension or the production
world solver. The default pressure path and runtime are unchanged.

For background, compare the consistency requirements in
[A mass-momentum consistent volume-of-fluid method for incompressible flow on staggered grids](https://doi.org/10.1016/j.compfluid.2020.104785)
and the moving-geometry conservation discussion in
[An accurate moving boundary formulation in cut-cell methods](https://www.sciencedirect.com/science/article/pii/S0021999112005839).

## Validation

Blood 0.0.26, Cloud Linux x86-64, release build. At n=8, 12 and 16,
all 120 steps completed (360 steps total). The phase changed materially:
at tick 120 the summed absolute redistributed water volumes were
0.000734, 0.000975 and 0.000925 m³. This is an L1 redistribution
metric, not newly created water.

Across every tick, the maximum water-volume drift was 2.62e-14 m³,
air drift 9.64e-15 m³, local dual mass residual 3.06e-15 kg,
component advection momentum residual 1.40e-11 kg·m/s, projection
divergence 1.95e-9 /s, pressure projection energy residual 3.64e-16 J,
and cumulative combined kinetic-energy residual 5.43e-11 J.
The public-state test verifies the old state is unchanged, two
successive real steps advance, and an independently repeated second step
has identical water and velocity arrays.

```sh
blood build vloodx.vof_octant_stationary_trajectory_benchmark.main --release -o /tmp/octant-trajectory
/tmp/octant-trajectory > /tmp/octant-trajectory.json
blood test --release -k 'stationary octant trajectory retains' --show-output
```

The complete 360-row JSON was reproduced byte-for-byte in a second process
(SHA-256 `8b316134f564226b7694c8e5a042dfc21165c61325dc658a23460367a35104b4`;
14.785 seconds for the second run). The 120 Hz timestep is simulated
time, not a promise of 120 steps/s on this machine. The repository
[receipt](../benchmarks/results/cloud-vof-stationary-trajectory-2026-12-31.json)
includes the maxima over all ticks and five actual snapshots per case;
the native benchmark emits all 360 rows.

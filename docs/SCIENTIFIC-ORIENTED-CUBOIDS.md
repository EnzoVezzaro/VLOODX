# Native oriented rigid cuboid reference

The existing grid and independent resize world remains axis aligned. This new native Blood module is a separate, tested rigid-body kernel, **not yet world authority or the Matter Lab renderer**. It establishes real orientation, inverse inertia and angular contact primitives for the next integration stage.

## Native implementation

- A normalized quaternion describes orientation; world angular momentum is carried explicitly. Rectangular cuboid inertia uses (I_x=m(h_y^2+h_z^2)/3) and cyclic axes for half extents. World inertia is rotated from body space instead of using one isotropic approximation.
- Angular momentum changes only under a declared torque or an actual point impulse. A quaternion midpoint update integrates orientation while re-evaluating angular velocity from the anisotropic inertia tensor. Mechanical energy is observed, not renormalized or clamped.
- Rotated box/plane contact uses actual vertices. The deepest penetration is translated out of the plane as a separate geometric correction. Accumulated normal impulses are nonnegative, tangential impulse is constrained by the Coulomb cone, and an explicitly capped 32-sweep solver measures actual normal residual. Restitution targets are derived once from pre-impulse contact velocities.
- Box/box overlap uses all 15 SAT candidate axes, including nine edge cross-product axes. A supplied genuine shared point can be resolved with equal/opposite angular impulses and validated collider overlap. A full automatically generated dynamic box/box contact manifold is not yet implemented.
- These are bounded discrete-time rigid primitives. Full CCD, arbitrary stack and joint constraints, structural stress/fracture, orientation-aware world storage, thermal/fluid coupling and final rendering remain separate work.

## Verified native measurements (Blood 0.0.26, Apple Silicon, release)

| Ordinary reference | Verified result |
|---|---|
| Principal-axis analytical rotation at 2 rad/s over one second | orientation vector error <1e-8; angular momentum and energy preserved within 1e-9 |
| Torque-free anisotropic cuboid, 10 s at 240 Hz | maximum relative energy drift 3.37973e-6 (0.000338%); angular momentum error 0; quaternion norm error 2.22e-16 |
| Off-center ordinary point impulse | linear and angular momentum jumps match J and r × J |
| Shared-point elastic two-cuboid contact | total linear momentum, total angular momentum about origin and kinetic energy errors each <1e-9 |
| Tilted cube, 6 s tabletop gravity/contact | maximum pre-projection penetration 7.9316 mm; actual post-projection penetration 0; max angular speed 8.2202 rad/s; final height 125.0048 mm; final speed 3.779e-7 m/s; final angular speed 2.291e-6 rad/s; closing velocity 2.238e-7 m/s |
| Coulomb impulse limit | maximum measured violation 2.78e-17 N·s |
| SAT cross-product regression | all six face axes overlap >79 mm while an edge cross-product separates by 37.6957 mm; rejected correctly |

The tilted cube benchmark executed 1,440 real native physics steps, with median 6.625 µs and p95 10.458 µs per single-body plane step in the measured run. This is **not** a full landscape, rigid body population, or display FPS claim. Positional correction is distinct from velocity impulses and does not prove exact continuous-time impact handling.

Reproduce:

```sh
blood test -k 'oriented cuboid' --release --show-output
blood build vloodx.native_cuboid_benchmark.main --release -o build/vloodx-cuboid
./build/vloodx-cuboid
```

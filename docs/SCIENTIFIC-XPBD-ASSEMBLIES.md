# Native XPBD elastic assemblies

Vloodx now contains a standalone native Blood XPBD particle-assembly constraint component. It shares the engine's SI vector math, but is **not yet integrated into voxel-world or oriented rigid-cuboid authority**, rendering, collisions, fluid/material coupling or the external SDK. No cloth or structural failure claim is made for existing Matter Lab landscapes.

## Constraint contract

- Up to 4,096 nodes and 16,384 constraints. Positive SI particle masses, pinned external supports, stable caller-provided node and constraint IDs, unique IDs, deterministic insertion-order traversal. Lookups preserve IDs instead of exposing unstable array indices.
- A distance constraint is `C = norm(x_a - x_b) - rest_length`, with compliance in m/N (inverse stiffness). The true three-point bend angle uses angle gradients at all three nodes and compliance in rad/(N·m). It is not disguised outer-point distance. Straight satisfied bends do not invent a correction; inconsistent singular collinear geometry is explicitly reported.
- The XPBD increment is `delta_lambda = (-C - alpha_t * lambda) / (sum(w_i * norm(grad_i C)^2) + alpha_t)`, where `w_i = 1/m_i` for free particles and 0 for pins, `alpha_t = compliance / dt^2`. Lagrange multipliers accumulate within each actual substep. State positions and velocities are authoritative; a step uses the same particles for all constraints and is transactional for invalid/out-of-bounds numeric state.
- Distance `lambda / dt^2` is force in N; angular `lambda / dt^2` is torque in N·m. Zero compliance gives hard geometric constraints. Nonzero compliance is bounded to 1e-12 through 1e6 in the relevant SI unit. Nominal timestep range 10 µs–1/30 s, iterations 1–64.
- The report distinguishes geometric extension/angle from constitutive residual `C + alpha_t * lambda`. Elastic deformation under load is not a solver error. Kinetic, gravitational and spring energies are measured; implicit projection can dissipate energy. Undefined singular-angle energy is excluded and singular constraints reported.

## Native evidence (Apple Silicon, Blood 0.0.26, release)

| Ordinary test | Actual result |
|---|---|
| Hanging 1 kg, 0.5 m rest spring, compliance 0.01 m/N | both 60 Hz and 120 Hz remain at 98.1 mm analytic extension; force 9.81 N, stationarity 0 m, elastic energy 0.4811805 J, velocity 0 |
| Unequal free masses, elastic connector, 600 ticks | center of mass and total linear momentum preserved within 1e-8; no excess mechanical energy over initial energy |
| Hard 90° angular bend with pinned endpoints and adjacent distance | bend and length errors <1e-8 |
| Compliant angular hinge under analytic gravitational torque, 4 s | at 60 Hz max endpoint displacement error 0.33947 mm, torque error 0.016973 N·m; at 120 Hz 0.08840 mm and 0.004420 N·m; both within 0.1% length / 1% torque engineering bounds, angular stationarity 0 |
| ID / invalid-step / singularity handling | invalid edits fail without mutation, inconsistent collinear bend counted as singular |
| Hard 12-node row residual after an actual 1/120 s step | 2 iterations: 20.000 mm; 8: 20.000 mm; 32: 14.653 mm; 64: 7.640 mm |
| Ordinary hanging elastic sheet, 81 nodes and 398 stretch/shear/bend constraints, 601 ticks at 120 Hz | held nodes unchanged; lowest point from 1.2 m to 0.265828 m; max final stretch 0.625451 mm, bend 0.085842 rad; stationarity residuals 0.288974 mm and 0.001118 rad; zero singular constraints |
| Sheet deterministic repeat | SHA-256 `85f9fd621125028c6ad42202756421568d622e2849bc74a3841ebde154f2943b` matched across independent complete native runs |

The hanging sheet uses 0.12 m spacing, 0.05 kg per node, one pinned edge, structural compliance 0.0001 m/N, diagonal shear compliance 0.0002 m/N, and bend compliance 10 rad/(N·m). It is a compliant particle assembly with real sag, not a validated fabric material. The sheet was still in motion at the benchmark endpoint (4.805 J kinetic, 0.0747 J elastic); this is not a claim of static equilibrium. In the 601-tick run, native solver median was about 0.187 ms, p95 0.207–0.227 ms across low-contention paired runs (a later concurrent build run p95 0.406 ms). No full-world or displayed frame rate is claimed.

The hard-row experiment demonstrates that the bounded Gauss-Seidel XPBD solver may remain substantially unconverged in a larger rigid sequence even after 64 iterations. It is evidence for further solver acceleration, not justification to claim every arbitrary constraint is solved.

Reproduce:

```sh
blood test -k 'XPBD' --release --show-output
blood build vloodx.native_xpbd_benchmark.main --release -o build/vloodx-xpbd
./build/vloodx-xpbd
```

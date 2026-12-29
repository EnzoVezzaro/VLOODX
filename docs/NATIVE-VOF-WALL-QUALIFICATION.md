# Native no-slip wall stress and nonlinear tank modal qualification

This remains a research candidate, extending the native VOF consistent transport solver. Prior free-slip path remains available and unchanged. Native stationary no-slip is an explicit alternative in `step_consistent_walls`, not an extra damping force or parallel fluid solver. Production mixed-world hydrostatic failure remains open.

## Wall physics and calibration

The existing symmetric Newtonian stress tensor adds actual boundary shear stress at every stationary tangential wall face. Normal velocity is already exactly zero; its tangential derivative at stationary planar wall is zero. Tangential derivative is `±2u_nearest/dx`, since nearest fluid face is half a cell from the zero velocity wall. Use the same dimensioned dynamic viscosity and shared stress divergence as internal cells. Corners with both components normal are not tangential interior DOFs. No velocity reset or damping factor. Water viscosity near 20°C 0.001002Pa·s; ordinary atmospheric air approximate 0.0000181Pa·s. Closed normal faces remain zero; same pressure projection and phase mass flux as previous candidate.

Two independent calibration cases: (1) stationary parallel walls gap .01m, initial tangential water shear `u=.1*sin(πz/H)`; transient exact `exp(-ν(π/H)^2*t)`, 5000×.001s, same half-cell wall traction and finite-volume shear flux, discrete eigenvalue `−4ν sin²(π/(2n))/dx²`. (2) manufactured 3D divergence-free smooth field from streamfunction `sin²(kx)sin²(ky)sin(kz*z)`, zero velocity on all six walls, compare actual whole MAC symmetric viscous operator to analytical `ν∇²u` and energy decrease.

| Shear cells | Continuum velocity error m/s | Discrete error m/s | Final wall shear Pa |
|---|---:|---:|---:|
| 8 | 3.85325e−4 | 6.85e−15 | .0191962 |
| 16 | 9.53567e−5 | 1.67e−14 | .0191979 |
| 32 | 2.27297e−5 | 3.70e−15 | .0191982 |

At 32 cells energy per area drops from .025 to .009306 J/m², measured .0610123m/s vs analytical .0609896. Full 3D manufactured acceleration error 5.6914e−7 → 1.4106e−7 → 6.2402e−8m/s² for 8/16/24 cells, versus reference RMS ~1.17e−5m/s²; energy decreases at all spacings. These measure actual physical viscous operator and wall geometry, not a parameter fit.

## Nonlinear sloshing, not an arbitrary rest target

Same closed .4×.4×.6m tank and real .048m³ water, initial plane ±.015m tilt, 4s at 120Hz. Project actual integral of volume fractions along each vertical column onto first horizontal cosine eigenmode; no geometric surface proxy or visual effect. Same-direction zero crossings linearly interpolated between saved native steps determine mean period. Linear two-layer finite-depth reference with rigid upper/lower planes, Hwater=Hair=.3m, k=π/.4, `omega²=(rho_w−rho_a)g*k/(rho_w*coth(kHw)+rho_a*coth(kHa))`. This is the small-amplitude comparison, not simulation dynamics. See [UT Austin two-fluid finite-depth dispersion](https://farside.ph.utexas.edu/teaching/336L/Fluidhtml/node158.html) with zero surface tension and background velocities. Reference period .723141s.

| spacing | Free-slip mean period | No-slip mean period | No-slip relative error | First no-slip trough (normalized) |
|---|---:|---:|---:|---:|
| .1m | .798618s | .798618s | 10.44% (fail 10%) | −1.0330 |
| .05m | .743082s | .743080s | 2.76% | −1.0021 |
| .03333m | .734139s | .734137s | 1.52% | −.9980 |

Actual observed first zero .2059/.1917/.1886s, expected first quarter period .1808s. Actual first trough .4083/.3750/.3750s, expected .36157s. Maximum volume drift 6.50e−13m³, divergence <1e−9/s, closed normal velocity exactly 0. Mode period error converges; medium/fine satisfy the explicitly reported 10% period gate, coarse does not. No-slip effect on period is small. Final coarse mode ratio 1.295 indicates nonphysical long-time amplification; no damping or long-time energy qualification. Medium/fine also have nonqualified damping/settling. Full actual moving nonlinear water state and pressure were computed throughout; no requirement for an inviscid/weakly viscous surface to flatten artificially at 4s.

**Boundary layer not resolved:** actual viscous diffusion length after 4s is about 2.002mm; Stokes oscillatory thickness `sqrt(2ν/ω)` about .4803mm (see MIT [oscillatory Stokes boundary layer](https://ocw.mit.edu/courses/1-63-advanced-fluid-dynamics-of-the-environment-fall-2002/181f377b2911ce3b42ca808d2effbc2b_54OSeqn.pdf)). Current 100/50/33.3mm cells give .0048/.0096/.0144 cells across the oscillatory layer, far below even 3 cells. No claim that bulk wall stress reproduces actual tank boundary-layer damping. Need local anisotropic/cut-wall refinement or qualified wall model, surface traction and wall contact-line physics. Do not tune artificial damping to force a pass.

Native eleven VOF tests pass; lint exit 0 (nonblocking copy advice). Original free-slip cases in this benchmark reproduce prior consistent viscous values exactly, including final water speed and volume. No-slip static rest and exact deterministic replay additionally tested. Evidence `benchmarks/results/cloud-vof-wall-qualification-2026-12-29.json`.

```
blood test -k 'VOF ' --show-output
blood build vloodx.vof_wall_benchmark.main --release -o build/vof-walls
./build/vof-walls
```

## Moving ordinary cube pressure reaction (next design gate, not implemented here)

Use cut-cell fluid volume and open face area computed from actual rigid occupancy; maintain water fraction relative to **available fluid volume**, shared swept volume and phase mass flux during occupancy changes. For each cell/rigid boundary patch integrate normal area vector and its moment about the actual cube center. The same discrete incidence `J` converts solid generalized velocity to signed moving boundary volume flux, and its transpose converts pressure to reciprocal generalized force/torque (same patch areas and centroids). Solve the coupled pressure equation using the fluid inverse mass and solid inverse generalized mass contributions to one symmetric pressure operator, rather than append an independent Archimedes force or explicit post-projection collision kick. See [Batty, Bertails & Bridson, 2007 variational solid-fluid coupling](https://uwspace.uwaterloo.ca/items/f5cb877f-1b56-4ff5-81d9-f7473a5e7f1a). Track fluid and solid impulse/energy plus tank support reaction, solid no-penetration, geometric conservation of volume and shared water mass flux; enforce cut-cell stability and pressure nullspace. The first actual implementation should use an axis-aligned freely moving ordinary cube and check pressure work adjoint identity, stationary displaced volume, then neutral/light/heavy density and dynamic motion across resolutions. Only after those pass can actual mixed World authority migrate stable water/solid IDs, material/thermal state and checkpoints transactionally. Current mixed solver and release blocker untouched.

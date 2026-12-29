# Native simultaneous cut-cell fluid / rigid cube pressure projection

A new isolated actual operator solve using the validated [cube cut-cell geometry](NATIVE-VOF-CUBE-CUTCELL.md), not the production mixed PBF solver. This is the first fixed-geometry **moving-velocity** coupled pressure stage. Actual free body linear/angular velocity and fluid face velocities change through the **same one** pressure projection. No independent hydrostatic buoyancy or pressure impulse added afterwards. Body position, fluid fraction, thermal state and IDs are not advanced here; this is not a fully moving floating trajectory or complete World integration.

## Physical/discrete formulation

Closed rectangular .4×.4×.6m, one fully interior axis-aligned ordinary cube. Geometry provides excluded/available volume and open areas. Available water volume per cell exactly intersects initial horizontal water plane excluding actual cube volume; fluid density is a cell-average mixture of 1000kg/m³ water and 1.2kg/m³ ambient air. Pressure unknowns are Pa in available cells, not synthetic body pressure. Closed faces have no DOFs. Internal open faces oriented low→high; their dual mass is `open_area*dx*mean(neighbor densities)` (bounded first-order dual-volume approximation, not exact cut-cell dual shape). Fully covered cells classified by actual geometric containment to avoid spurious floating-point slivers. True available volume <1e−8 of cell is rejected instead of hiding a small-cell conditioning problem. Cube mass `density*edge³` finite positive, rotational inertia about each principal axis `mass*edge²/6`, no arbitrary body damping. Grid cap 48 horizontal × 48 × 72, 165888 cell slots, ≤262144 geometry quota.

Let D be outward open-face volume-flux incidence. For each cell, J is signed available fluid volume rate for rigid generalized velocity q, from actual boundary patch area/centroid, same as validated geometry transpose. For combined generalized velocity z=(u,q), constraint `C z = D u+J q=0`, since outward flux plus available volume increase must vanish. Mass matrix M diagonal over face mass and generalized body masses. Solve symmetric semidefinite pressure equation

`(D M_f^-1 Dᵀ + J M_body^-1 Jᵀ) p = −C z*/dt`

by residual-bounded Jacobi-preconditioned CG, constant pressure gauge removed on available cells. Correct once `z = z* + dt M^-1 Cᵀ p`; this applies actual same-pressure fluid momentum and body impulse. No duplicate force. Pressure reaction independently cross-checked against the native geometry Jᵀ operation. Fluid and body work balance through common incidence; fixed tank wall support reaction not separately integrated or logged, so no total isolated-system momentum claim. Recomputed physical flux/divergence and energy projection identity `K_before−K_after = dt² pᵀ(C M^-1 Cᵀ)p/2`, and post-projection `pᵀCz≈0`. This is mass-weighted orthogonal projection, not a statement that the subsequent real viscous or gravitational evolution conserves kinetic energy. Background: [Batty et al., variational solid-fluid coupling, ACM 2007](https://uwspace.uwaterloo.ca/items/f5cb877f-1b56-4ff5-81d9-f7473a5e7f1a).

The pressure DOF is piecewise constant at cell center; no advanced interface/face pressure reconstruction. This coarse discretization is explicitly checked against neutral equilibrium refinement below, not patched using the continuum buoyancy formula.

## Actual native evidence

Blood 0.0.26 Cloud, dt=1/120s. Cube edge .1m, center (.197,.183,.311)m; reference H=.3m. Water occupancy .04761m³ (0.048 tank without cube minus .00039m³ displaced water). Cube density 100, 390.732 (analytically neutral given both water/air displacement), 1800kg/m³. Gravity-only predictor starts both phases and rigid at rest, applies physical gravity to each generalized momentum, pressure corrects all simultaneously. Actual resulting vertical body velocity, not a scripted trajectory:

| dx | light (100) m/s | neutral (390.732) m/s | heavy (1800) m/s | fully submerged free body qz .1→ m/s |
|---|---:|---:|---:|---:|
| .1 | +.178969 | +.018915 | −.056369 | .078929 |
| .05 | +.044459 | −.019108 | −.062651 | .062148 |
| .03333 | +.095255 | +.014143 | −.051953 | .055157 |
| .01667 | +.066506 | +.003194 | −.054044 | .051771 |
| .00833 | +.053679 | −.001722 | −.054902 | .050819 |

Correct light/heavy direction across five spacings. Neutral velocity magnitude reduces at finest grids but is nonzero and not monotonic at coarse grids; not exact hydrostatic equilibrium. At finest neutral, actual pressure force 3.752332N vs neutral weight 3.833081N, residual −.080749N. Light/heavy velocity convergence remains incomplete, and first-order cut-face mass/pressure geometry matters. No claimed full flotation height, terminal velocity, elapsed settling, or moving free surface; each row is **one instantaneous projection**. Pure free-body test begins with stationary fluid, actual cube linear/angular velocity, no external force; pressure redistributes body momentum/energy into real fluid face velocity. Finest free-body z slows .1→.050819m/s and actual fluid peak .111465m/s, no force added outside the solve.

Across all 20 rows: recomputed max divergence ≤6.11e−10 /s; mass-weighted projection energy residual ≤2.72e−13J; post-projection combined pressure work magnitude ≤3.83e−12W; pressure/body adjoint work residual ≤1.95e−16W; body impulse residual ≤1.39e−17kg·m/s, angular impulse residual ≤3.04e−20kg·m²/s, global net volume flux ≤2.94e−19m³/s. Actual initial water volume agrees with analytically displaced volume to ~7.33e−14m³. Exact repeat pressure and face velocity arrays tested. Evidence `benchmarks/results/cloud-vof-coupled-projection-2026-12-29.json`.

### Independent discrete added-mass test

Symmetric fully submerged .091m cube, density 600kg/m³, center (.2,.2,.2), initial body velocity +.1m/s vertically with stationary fluid and no gravity/external force. Actual pressure solve only. Effective added fluid mass inferred separately from body momentum `m_b*(v0/v1−1)` and actual summed fluid kinetic energy `2K_f/v1²`. These are independent measured quantities sharing the physical discrete orthogonal projection identity, not an imposed analytical coefficient.

| n | actual body z m/s | added fluid mass kg, impulse | added mass kg, energy |
|---|---:|---:|---:|
| 4 | .082206 | .09787236 | .09787236 |
| 8 | .062332 | .27324014 | .27324014 |
| 12 | .058400 | .32207236 | .32207236 |
| 24 | .052074 | .41612518 | .41612518 |
| 48 | .050462 | .44386687 | .44386687 |

Method agreement relative ≤4.37e−14, lateral and angular residual at floating-point precision; inferred added mass increases with resolution and successive finest changes decrease. It is not an experimentally qualified infinite-domain cube added mass coefficient; finite boundaries and approximate dual mass affect value. Evidence `benchmarks/results/cloud-vof-added-mass-2026-12-29.json`.

Native 3/3 new tests pass, build/lint pass. Reproduce:

```
blood test -k 'coupled cube projection' --show-output
blood build vloodx.vof_coupled_projection.main --release -o build/vof-coupled-projection
./build/vof-coupled-projection
blood build vloodx.vof_added_mass_benchmark.main --release -o build/vof-added-mass
./build/vof-added-mass
```

## Remaining gate before actual moving World authority

Conservative swept volume remap and phase mass flux through changing open apertures, true dual cut volume, shared pressure reconstruction/pressure transfer (same adjoint), stable small cell treatment, full finite rotated cube geometry, rigid contacts, actual viscous traction, support reaction, and transactional evolution of water/solid poses, identities and thermal state in one native scheduler with exact checkpoint. Re-evaluate initial angle and subcell neutral pressure errors and full moving float/sink trajectories, hydrostatic equilibrium and dynamic wave/solid coupling. This module does not alter current PBF or VOF transport. The original mixed 0/9 gate stays open. No performance/M2 claim.

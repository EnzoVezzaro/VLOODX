# Native cube cut-cell geometry and reciprocal pressure incidence

This is the bounded geometry and adjoint operator needed by the proposed monolithic moving-solid pressure solve. It does not replace the existing mixed PBF solver, does not execute a coupled fluid/rigid step, and does not add an independent buoyancy force. It returns geometry and a pressure reaction from **caller-supplied pressure DOFs** (actual Pa values) only. No body pose is modified.

## Exact axis-aligned geometry

Uniform Cartesian cells, dimensions at most 128 each and at most 262144 total, one strictly interior positive-size axis-aligned cube. `build` computes exact box overlap lengths along three axes, their product as excluded volume, available fluid volume, closed/open area on six cell faces, and actual boundary patches with outward solid normal, area and centroid. Geometry is sparse (cells having any excluded volume/aperture/patch). Shared grid face coordinates are generated identically from integer indices. At exact seam, negative-normal patch belongs to the lower (fluid-side) cell, positive-normal to upper fluid-side cell; tangential edge/point-only intersections have zero area and create no duplicated surfaces. Exact dyadic seam case tested: 8 filled cells, 24 area patches in adjacent fluid cells, no patches in filled cells. The exact finite translated occupancy difference is separately tested across this seam; do **not** apply the one-sided instantaneous incidence as the derivative for movement through a topology change. Need conservative swept-volume remap for that transition. Tiny floating bounds are clamped to physical cell/face total, no fake extra volume or surface.

For current cube center c, rigid generalized velocity q=(v,ω), cell boundary patches with normals n outward from solid, centroid r and area A, define signed instantaneous *fluid* available-volume rate `Jq = -sum[A*n·(v+ω×(r−c))]`. The exact same coefficient pair `J_translation=−sum(A n)` and `J_rotation=−sum(A (r−c)×n)` returns pressure reaction `Jᵀp`. Per-patch pressure is constant cell pressure DOF and not estimated from rendering. `reaction` returns force/torque, dense rate array, global rate and both evaluated work forms `pᵀ Jq` and `qᵀ Jᵀp`. It does not apply this force separately to PBF or to a body. Rotational incidence describes instantaneous motion at current axis-aligned orientation: finite rotated-cube clipping is not implemented. Geometry needs future admission of overlapping bodies, walls/contacts and extended precision for extreme cut slivers.

`displaced_below` returns analytic intersection of the cube with horizontal plane for geometry qualification, not a buoyancy force. Nonuniform hydrostatic field is supplied only to benchmark the cell pressure discretization; the same pressure operator is used for arbitrary nonuniform field with nonzero actual force/torque, and constant pressure cancels both to roundoff. The upper air/lower water piecewise hydrostatic data is a reference input, **not pressure solved around the occupied cube**. The eventual actual moving-body pressure solve must use these coefficients and available geometry in the **same** pressure operator; do not use reference pressure to impose an extra Archimedes term.

## Native evidence

Ordinary .4×.4×.6m domain, cube edge 0.1m, center (.197,.183,.311)m, reference water depth .3m. Actual analytic displaced volume .00039m³, cube total .001m³. Across 4/8/12/24/48 horizontal cells: max excluded volume error 1.41e−17m³, max area error 1.11e−15m²; shared identical face aperture mismatch exactly 0; comparison of translation incidence to central difference in actual per-cell occupancy ≤8.54e−14m³/s away from seams, global fluid rate ≤3.53e−19m³/s, adjoint work residual ≤2.33e−16W under nonuniform pressure and nonzero rigid translation/rotation. Constant-pressure residual force ≤2.24e−15N, torque ≤1.98e−17Nm. Exact seam positive/negative swept volumes agree within 1e−15m³.

Cell-center supplied hydrostatic pressure traction compared with exact continuous pressure surface integral (including air): expected vertical force 3.83308092 N. This validates conservative geometry/pressure discretization bounds, not a floating trajectory or mixed pressure accuracy.

| dx | Calculated pressure reaction z | Absolute traction error | First-order bound rho*g*area*dx |
|---|---:|---:|---:|
| .10000m | 4.910886N | 1.077805N | 9.810N |
| .05000m | 2.461329N | 1.371752N | 4.905N |
| .03333m | 4.910886N | 1.077805N | 3.270N |
| .01667m | 4.094367N | .261286N | 1.635N |
| .00833m | 3.686107N | .146973N | .8175N |

Coarse errors nonmonotonic because planar piecewise-constant pressure samples move relative to cube faces. Better pressure reconstruction and actual cut-cell pressure solve, not a result-specific correction, must address this. Geometry, aperture, swept volume and paired-work tests 3/3 pass; native check/build/lint pass. Results `benchmarks/results/cloud-cube-cutcell-2026-12-29.json`.

```
blood test -k 'cube cut-cell' --show-output
blood build vloodx.vof_cube_cutcell.main --release -o build/vof-cube-cutcell
./build/vof-cube-cutcell
```

## Same-pressure integration contract (not implemented)

Use fluid volume and open aperture as pressure/mass operator coefficients, account for actual moving occupied volume by conservative geometric transport, assemble solid term `J M_body^-1 J^T` in the same pressure equation alongside fluid inverse mass, and apply reciprocal `J^T p` to solid generalized momentum exactly once. Keep SI force/impulse/work and all water/solid IDs, pressure, thermal enthalpy and checkpoint ledgers. No leakage through closed faces; need cut-cell conditioning/small-volume stabilization, face pressure reconstruction, fluid dynamic pressure around solid, support/contact reaction, exact swept volume remap at changes of topology and finite rotation of geometry. See [Batty et al., 2007 variational solid-fluid coupling](https://uwspace.uwaterloo.ca/items/f5cb877f-1b56-4ff5-81d9-f7473a5e7f1a). Then run actual native neutral/light/heavy moving body flotation and water-volume/pressure qualification across resolutions. Until then the previously failed mixed hydrostatic nine-case gate remains open.

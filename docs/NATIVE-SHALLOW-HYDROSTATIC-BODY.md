# Native isolated-column hydrostatic vertical prism

Research module on exact owning shallow-water private base
2b38ada1c68bc195943937bc693acaae423dea6d. Not production capability or
general floating-body CFD. Same existing vloodx.shallow_fractional.World
and Dynamics remain sole actual water mass/lineage and horizontal momentum
owners. Additive HydroBody contains rigid-body state and vertical
hydrostatic ledger only. ID reserved from native World allocator, disjoint
from all existing water root/fragment and static solids. One supported
prism centered in one actual native fluid cell, footprint B < .9 A,
vertical translation only. The selected column is physically isolated by
existing static solids/domain walls; no horizontal fluid exchange or
incident horizontal velocity in that cell. Existing transient step
advances W/D once at 120 Hz and validates actual local water root/fragment
identity and q unchanged. No second water volume or independent clock.

## Physical model

Actual water volume V = q dx³/256. Surface solves V=A h−B l with
submerged overlap l=clamp(h−z,0,L). Reject h>dx before writing
any body or owner state. Corrected local water potential is exact
rho g ∫ z' dV over available volume, not the old unoccupied
column height or an externally imposed floating force. Actual bottom and
top hydrostatic gauge pressure yield upward rho g B l on a free prism.
The equal opposite pressure impulse contributes to the hydrostatic
fluid balance; the fluid weight and independent bed pressure integral
close that vertical impulse ledger. Depth-averaged fluid has **no
vertical momentum degree of freedom** or vertical kinetic energy:
this is a quasi-static hydrostatic column, not a free-surface 3D
Navier-Stokes solution. Body plus water gravitational potential and body
kinetic energy are integrated using a discrete-gradient update: exact
piecewise affine submerged overlap is integrated over actual vertical
displacement. No continuous damping or forced pose.

Dense body reaches actual bed event within the timestep. An explicitly
perfectly inelastic normal impact accounts for lost kinetic energy.
Sealed, stationary floor contact removes bottom-face fluid pressure,
retains actual exposed top pressure, and measures supportive reaction
and independent fluid bed pressure. A light body released away from
equilibrium oscillates: no claim it naturally settles. A separate
analytic equilibrium rest fixture and fully submerged neutral fixture
test true balance without hidden stabilizers. No spontaneous
separation from a sealed bed is claimed.

Transactional body step validates clone W/D/body and complete
energy/impulse/volume ledgers before commit. Body checkpoint is separate
from owning hydraulic checkpoint, binds exact hashes of W.checkpoint
and Dynamics.checkpoint, preserves body ID, state and cumulative
impulses/start clock; checks physically admissible restore. No
second mass in body checkpoint.

## Native validation

Pinned Blood 0.0.26 Linux:
```sh
blood check
blood test -k 'owning fractional prismatic hydrostatic' --show-output
blood build vloodx.native_shallow_hydrostatic_body_audit.main --release -o build/shallow-hydrostatic-body-audit
./build/shallow-hydrostatic-body-audit
blood lint
```

Native 3/3 tests pass. Four fixtures × 240 actual owner ticks at
120 Hz (2 s). dx=.1 m, A=.01 m², prism B=.0025 m², L=.04 m.
Actual q128 cell (V=.0005 m³, water mass .5 kg) belongs to original
native water root shared with another isolated real reservoir;
owner total q256 and root mass q256 throughout, body ID9.
- Light density500: release at z=.025 m rises to .044999954 m,
  oscillates around analytic z=.035 m.
- Light analytic rest: z=.035 m ±3e-17 m, surface .055 m, actual
  displaced volume .00005 m³, pressure .4905 N equals weight.
- Fully submerged neutral density1000: z=.01 m ±2e-18 m,
  zero vertical speed, surface .06 m, displaced .0001 m³.
- Dense density1500: falls from .035 m to actual floor z=0,
  v=0, one floor impact loss .02084625 J; sealed top pressure
  -.4905 N, positive support 1.962 N, pressure on fluid opposite.

Maximum over actual complete steps: total water+body potential and body
kinetic energy residual 8.327e-17 J, rigid body cumulative momentum
residual 1.910e-14 kg·m/s, quasi-static vertical fluid
bed/gravity/pressure ledger residual 4.264e-14 kg·m/s, equal/opposite
pressure impulse residual exactly zero, displaced volume balance
1.085e-19 m³. Raw matrix includes all actual cumulative pressure, gravity
and bed/support impulses and owner-bound checkpoint fingerprints.
All four exact checkpoint roundtrip plus identical subsequent step.
Invalid overcapacity admission and actual descending overcapacity
advance reject atomically (owner water/dynamics/body checkpoint
unchanged); wrong owner-clock checkpoint rejected. Lint passes; only
nonblocking style advice for by-value audit structs and search syntax.

Raw: benchmarks/results/cloud-shallow-hydrostatic-body-2026-12-29.json.

## Owning native integration seam (not yet public)

The existing owner can hold one HydroBody beside its existing W/D
(single authoritative hydraulic mass/state). Reserve native owning
allocator ID before exposing it; synchronize the owner global next ID
with the shallow allocator. Call hydrostatic_advance exactly once
instead of existing standalone advance_transient when this body
present; do not advance two clocks. Use hydrostatic_view body
bottom/top/footprint and stable ID in native raster and exact picking,
and use corrected surface/volume below displaced prism in that cell.
A full top-surface rectangle would incorrectly render fluid through
the solid; actual geometry/occlusion required. Public checkpoint must
bind owner W/D and additive body checkpoint together. Reject opening
the isolated cell, moving its static walls, editing its water, multiple
bodies, horizontal body motion, or unsupported world state until
true volume/pressure/horizontal momentum coupling implemented.

The isolated cell assumption makes uncorrected symmetric horizontal
wall-force net zero. A connected water domain requires corrected
free-surface/face capacity and flux, pressure/volume exchange,
momentum, actual moving rigid geometry and native rendering. No
claim of general buoyancy, wave-body dynamics, rotation, 3D flow,
scientific full CFD or 3D engine readiness.

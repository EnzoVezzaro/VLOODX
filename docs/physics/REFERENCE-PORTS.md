# Native reference physics ports

These modules are original Blood implementations of numerical methods used in
the Three.js ecosystem and published scientific/graphics work. They are **not**
an automatic transpilation of TypeScript, GLSL, or WGSL, do not pull Three.js
into the native engine, and do not copy upstream code or assets. The upstream
projects are references, not runtime dependencies.

## Research and implementation map

| Reference | What it actually does | Native Blood counterpart |
| --- | --- | --- |
| [Three.js Water](https://github.com/mrdoob/three.js/blob/dev/docs/pages/Water.html.md), [WebGPU compute water](https://github.com/mrdoob/three.js/blob/dev/examples/webgpu_compute_water.html), [FFT ocean](https://github.com/jbouny/fft-ocean) | Surface shading, interactive height waves, or spectral ocean rendering; not general free-surface CFD. | Renderer consumes authoritative native heights/momenta. Future spectral far-field LOD must never overwrite physical state. |
| [threejs-particle-fluids](https://github.com/dgreenheck/threejs-particle-fluids) (MIT), [Macklin & Müller 2013](https://mmacklin.com/pbf_sig_preprint.pdf) | Iterative positional density constraints with particle interactions; game-friendly approximation. | `src/particle_fluid.blood`: original scalar PBF-style compression projection, gravity, boundary response, approximate viscosity and mass/nominal-volume ledger. |
| [threejs-water-sim](https://github.com/RasputinKaiser/threejs-water-sim), [Bender & Koschier DFSPH](https://animation.rwth-aachen.de/publication/0581_0579_0567_0565_0564_0563_0560_0559_0558_051_0555_0554_0549_054/) | Divergence-free particle fluid reference and solid coupling; upstream reports are not our benchmarks. | Candidate next local 3D fluid refinement: separate pressure and divergence corrections, spatial grid, measured two-way fluid-solid coupling. Not implemented here. |
| [Clawpack shallow-water equations](https://www.clawpack.org/riemann_book/html/Shallow_water.html), [2D release example](https://www.clawpack.org/gallery/pyclaw/gallery/radial_dam_break.html), [Audusse et al. hydrostatic reconstruction](https://doi.org/10.1137/S1064827503431090) | Conservative depth-integrated momentum and continuity over bathymetry; validated finite-volume benchmark patterns. | `src/hydrodynamics.blood`: two-dimensional finite volume with hydrostatic reconstruction, Rusanov flux, adaptive CFL and wet/dry walls, conservative disturbances. |
| [three-fluid-fx](https://github.com/artcodev/three-fluid-fx), [GPU Gems Fast Fluid Dynamics](https://developer.nvidia.com/gpugems/gpugems/part-vi-beyond-triangles/chapter-38-fast-fluid-dynamics-simulation-gpu) | Grid velocity and density field dynamics / pressure projection; often visual incompressible flow. | `src/cfd_incompressible.blood`: periodic staggered MAC velocities, conservative flux, centred viscous term, projected SSPRK3 and mean-zero conjugate-gradient pressure. Validated Taylor–Green analytical decay and a divergence-free vortex input. |
| [Eanpa-Sky](https://github.com/SkyeShark/Eanpa-Sky) (MIT), [three-geospatial](https://github.com/takram-design-engineering/three-geospatial) | Convincing weather and atmospheric rendering, not meteorology or water conservation. | `src/atmosphere.blood`: native warm-rain moisture transport and reservoirs (vapor/cloud/rain/ground), with conservation, temperature and prescribed wind. Based on [NOAA water cycle](https://www.noaa.gov/education/resource-collections/freshwater/water-cycle), [ECMWF thermodynamics](https://confluence.ecmwf.int/spaces/METV/pages/131372490/Thermodynamic+Functions). |
| [Cannon-es](https://github.com/pmndrs/cannon-es) (MIT), [Rapier](https://github.com/dimforge/rapier), [Three.js physics manual](https://github.com/mrdoob/three.js/blob/dev/manual/pages/physics.html) | Bodies/colliders, impulses, constraint solving and separation of physics from rendering. | `src/contact3d.blood`: physically dimensioned sphere and plane contacts with equal/opposite impulses, mass weighting, Coulomb friction, angular spin and elementary analytical fixtures. Not general convex rigid-body collision. |
| [Cundall & Strack, discrete granular method](https://doi.org/10.1680/geot.1979.29.1.47) | Grain interactions and force/contact-based soil behavior. | `src/granular_earth.blood`: bounded sequential contact impulses, gravity, dry sand and soil, friction, normal dissipation and conservation. Coarse grain reference; no calibrated geotechnical DEM. |
| [NIST Chemistry WebBook](https://webbook.nist.gov/chemistry/), [USGS water science](https://www.usgs.gov/special-topics/water-science-school) | Physical reference for water thermodynamics and latent heat. | `src/thermal_elements.blood`: enthalpy-based ice/liquid/vapor phases and conservative heat exchange with inert dirt. Explicit fictional heater input is not real combustion, ignition or fire propagation. |

## Open-source engine port references\n\nSee [PORTING-PLAN.md](PORTING-PLAN.md) for the source/license audit and ordered Blood port backlog. The primary permissive references are [hakolao/sandbox](https://github.com/hakolao/sandbox) (Apache-2.0; material definitions, reactions and deformable pixel objects), [MaxBittker/sandspiel](https://github.com/MaxBittker/sandspiel) (MIT; cellular material behavior), and [tpt-solutions/tpt-physics](https://github.com/tpt-solutions/tpt-physics) (MIT/Apache-2.0; DEM, CFD and thermal coupling). [Sandy](https://github.com/playforge-coding/sandy-2) is AGPL-3.0-only, [The Powder Toy](https://github.com/The-Powder-Toy/The-Powder-Toy) is GPL-3.0, and [Sandboxels](https://github.com/R74nCom/sandboxels) uses a restrictive R74n Content License; those are behavioral references only or excluded, not source/data port targets.\n\n## Reproducibility

Use the pinned Blood 0.0.26 compiler. This independent lab does not modify
the existing Matter Lab or its voxel state. `./scripts/validate-physics-ports.sh`
checks the workspace, executes native tests, lints, builds the native
`vloodx.ports_lab.main` executable, exercises its MCP tool with real requests,
and runs standalone native benchmark binaries.

```sh
export PATH="$PWD/.vloodx/toolchain/blood-0.0.26:$PATH"
./scripts/validate-physics-ports.sh
python3 studio/serve-physics.py --port 4202
```

The browser is a loopback control and display surface only. It reads current
native Blood state, draws scalar field heights/velocities or particle
positions, and sends constrained user actions. No physics is advanced by
JavaScript, Python, WebGPU, Three.js or pre-rendered media.

## Coupling in Matter Lab

The live world exchanges shallow-water flux on an 8 × 8 patch and can
project velocities on a fully wet level patch. Rain deposits into storage,
soil and runoff. Heat brushes act on local matter. These bounded exchanges
do not turn the landscape into a full-resolution 3D fluid or heat solver.

## Unifying the material world

The reference solvers are intentionally independent so each numerical method
can be checked before coupling. They **do not yet share a unified physical
world or a spatial resolution**. In particular, depth-averaged control
volumes, PBF particles, dry granular contact grains, atmospheric control
volumes and thermal cells are different numerical representations.

Use the existing 2.5 mm sparse native voxel address space as the shared
spatial/material identity, but avoid the false assumption that every spatial
voxel must be an unconstrained rigid cube. Fluids and gases use conservative
control-volume or particle state; render cubes from that state. Interior
inactive uniform material can be represented compactly. Activate only the
regions required by gameplay, with explicit conservative exchange through
coarse/fine interfaces.

For any coupled region, preserve mass by species and tracked material,
momentum where the subsystem permits (walls/external forces are explicit),
energy and thermal phase enthalpy, independently of render scale. Document
units, actual fixed steps/stability bounds, tolerances, rest-state behavior
and numerical diffusion. Validate particle/control-volume transitions before
making claims about a city-scale microcell world. Implement pressure and
viscosity, fluid-solid momentum coupling, conservative wet soil, phase
transport, and boundary flux accounting in separately tested stages.

The goal is professional numerical verification. These are physically
motivated CPU references, not engineering-grade, turbulence-resolved,
compressible or fully coupled 3D CFD; atmospheric forcing and rendering are
distinct. Do not present emitted or visual counts as calibrated scientific
results or benchmark this engine with real-world violent effects.

## Measured acceptance, Apple M2 / Blood 0.0.26

Native release benchmark data:
[raw JSON](../../benchmarks/results/m2-physics-reference-ports-2026-12-29.json).

- Finite-volume water on 128×128: 180 steps, 2.522 s simulated,
  volume drift 4.434e-11 m³ over 234.6875 m³; physical wave speed
  3.1527 m/s versus 3.1321 m/s analytical (0.66% error).
- PBF-style tank, 512 particles, 120 Hz: 60 steps, exact nominal
  512 kg / 0.512 m³, final pressure mean over-compression reduced
  from 0.002198 to 0.000245. Free-surface density undersampling
  remains and is exposed, so this is not an incompressibility proof.
- Warm rain, 96×24: 480 five-second steps, exact 47,965,428 water
  quanta across vapor, cloud, rain, ground; 597,807 precipitation
  quanta reached ground. Prescribed wind and illustrative closures.
- Dry granular, 512 grains: exact stated mass and solid volume; higher
  friction soil piles narrower/steeper than sand under the same geometry.
  Low-speed grain count is a proxy, not a support/repose certification.
- Thermal 64×48: 240 one-second steps, exact mass, water/ice/vapor
  partition changed, explicit fictional source ledger, zero energy residual.
- Scientific 2D periodic single-phase CFD: Taylor–Green at t=1 s.
  Velocity L2 error 8.1854e-4, 2.0533e-4, and 5.1375e-5 m/s at
  16², 32², and 64² respectively (~4× reduction per doubling; observed
  second-order spatial convergence at this timestep). 64² residual
  divergence 9.998e-10 s⁻¹; kinetic energy 8081.846 J vs analytical
  8080.549 J (0.0161% error). This verifies the stated periodic problem,
  not arbitrary boundaries, 3D flow, turbulence or multiphase coupling.

All timings are native solver durations, not FPS or cross-machine comparisons.
The test suite (base b1e8f8f + these modules) passed 93/93 tests with zero
lint findings and the live native MCP test verified all six modes.

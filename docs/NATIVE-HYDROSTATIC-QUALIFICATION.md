# Native ordinary hydrostatic qualification: explicit production blocker

The current native mixed PBF/contact solver conserves water parcel identity, nominal mass and enthalpy, but that alone does **not** establish hydrostatic pressure, liquid volume preservation or buoyancy. This quantitative gate compares actual native positions and velocities with a benign ordinary static tank reference. No visual surface substitution, additional Archimedes force or pressure inference from dimensionless kernel compression is used.

## Reference and measurement

The tank is 0.4 × 0.4 × 0.6 m, with 0.048 m³ nominal water volume (48 kg at 1,000 kg/m³). The body is an ordinary axis-aligned 0.1 m cube, released above the initial surface. The ideal water-only fill height is 0.3 m. Under [Archimedes’ principle, OpenStax University Physics §14.4](https://openstax.org/books/university-physics-volume-1/pages/14-4-archimedes-principle-and-buoyancy), a floating 600 kg/m³ cube displaces 0.6 kg of water, is 60% submerged, and has ideal water height 0.30375 m and center height 0.29375 m. A 1,800 kg/m³ cube sinks and rests with its center at 0.05 m if the floor supports it. The static gauge head reference is rho × g × depth; these ideal pressures are reference values only, not native pressure measurements.

Three initial discretizations preserve identical physical tank size and nominal fill: 0.1 m / 48 parcels, 0.05 m / 384 parcels, and 0.033333... m / 1,296 parcels. Each case runs 480 actual 120 Hz model ticks with samples at each elapsed second. The water-only control also samples the initial state. The measured surface proxy is the median of the highest actual liquid center plus half nominal spacing in each occupied horizontal spacing column; its coverage is reported. This is an explicit geometric proxy, not a reconstructed hydraulic surface. Body center and speed are averaged over the preceding second. Net non-gravity vertical momentum change plus body weight is measured, but is not necessarily a fluid pressure force when any tank boundary was touched. The native kernel density and compression remain separately reported and never labeled as pascals.

Run: blood build vloodx.mixed_hydrostatic_benchmark.main --release -o build/hydrostatic; then python3 scripts/verify-hydrostatic-qualification.py --binary build/hydrostatic.

The binary emits nine actual native JSONL case records with snapshot and complete checkpoint SHA256. Successful execution means valid measurements and conservation; the separate qualification program returns nonzero if the actual physical criteria fail. For water-only, final surface proxy error must be no greater than max(20 mm, half spacing), with mean water speed <=0.05 m/s. For the floating body, the final window must be free of tank contact, center error within the same resolution-aware tolerance, estimated submerged fraction error <=0.20 and mean body speed <=0.05 m/s. For the sinking body, final mean center must be within 2 mm of floor equilibrium and mean speed <=0.02 m/s. These are disclosed engineering qualification tolerances for this bounded scenario, not a universal scientific standard.

## Current measured physical failure

Cloud native results on exact f203300, final 1-second window at t=4s:

| Parcel spacing | Water-only surface proxy | Light cube center vs 0.29375m | Light cube mean speed | Heavy cube center vs 0.05m | Heavy cube mean speed |
|---|---:|---:|---:|---:|---:|
| 0.1m | 0.0850m | 0.1200m | 1.854m/s | 0.0500m | 0.369m/s |
| 0.05m | 0.18159m | 0.15768m | 0.360m/s | 0.08457m | 0.156m/s |
| 0.03333m | 0.20185m | 0.16822m | 0.121m/s | 0.07320m | 0.0397m/s |

All six body cases fail the stated equilibrium criteria. All three water-only controls fail the static fill criterion, independently of fluid-solid coupling. These are actual solver states, with mass ledger residual at floating-point noise (below 1e-8 kg). The water-only mean kernel density at coarse/medium/fine spacing is approximately 959/995/993 kg/m³ even though the surface proxy is far below the nominal ideal fill. Mean kernel density therefore cannot substitute for volume or hydrostatic validation. The full measured records retain all four elapsed-second samples and digests.

## Rejected static-wall density experiment

A separate experimental solver was evaluated, not merged into the actual engine. Exterior lattice sample centers located outside grid-aligned static tank boundaries contributed to normalized Poly6 density and its gradient in the existing positional constraint, once per virtual sample including corners. Their coordinates were fixed: the boundary gradient affected the fluid constraint's own derivative and correction but the fixed exterior samples had no density constraint multiplier. There was no additional gravity or buoyancy force. This is a simplified static boundary support experiment, not the full consistent pressure coupling of a moving solid.

| Parcel spacing | Original water-only surface | Static-wall experiment surface | Original mean particle speed | Static-wall experiment speed |
|---|---:|---:|---:|---:|
| 0.1m | 0.0850m | 0.24762m | 0.00085m/s | 0.00849m/s |
| 0.05m | 0.18159m | 0.24758m | 0.01570m/s | 0.04333m/s |
| 0.03333m | 0.20185m | 0.25649m | 0.04877m/s | 0.19725m/s |

The static contribution partly reduces the measured volume proxy bias but still fails the disclosed surface error criterion at every resolution; finer-grid motion becomes less settled. Exact nominal mass is maintained. The rejected experiment records are included separately as evidence, not a verified capability or performance improvement. The production solver source remains unchanged.

## Concrete next native solver design

This evidence isolates a fluid-side deficiency before rigid-body effects: the present unilateral PBF compression constraint, finite iterations and no consistent static/dynamic boundary kernel support can stabilize a numerically compact liquid with misleadingly small density-compression residuals. It does not justify adding standalone buoyancy to the existing post-contact force response.

Primary research:
- [Macklin and Müller, Position Based Fluids (2013)](https://mmacklin.com/pbf_sig_preprint.pdf): the full method treats constant-density constraints and neighborhood deficiency; its anti-clustering pressure term is explicitly an approximation, not proof of physical hydrostatics. Our simplified compression-only implementation omits that treatment.
- [Akinci et al., Versatile Rigid-Fluid Coupling for Incompressible SPH (2012)](https://cgl.ethz.ch/publications/papers/paperSol12.php): ordinary two-way pressure coupling using solid boundary samples with volume weighting and momentum reaction.
- [Bender and Koschier, Divergence-Free SPH for Incompressible and Viscous Fluids (2017)](https://discovery.ucl.ac.uk/id/eprint/10056699/): enforce density and velocity divergence as distinct residuals.
- [Volume Maps: An Implicit Boundary Representation for SPH (2019)](https://animation.rwth-aachen.de/media/papers/65/2019-MIG-VolumeMaps.pdf): integrate actual boundary volume contribution rather than count arbitrary unweighted exterior samples.
- [Consistent SPH Rigid-Fluid Coupling (2022)](https://diglib.eg.org/items/f4addf88-280a-440c-a026-5c42bda1ffc7): consistent pressure boundary conditions and rigid coupling within a pressure solver.

Recommended native sequence: replace the current pressure stage in a separately qualified ordinary liquid regime rather than run two pressure solvers. First implement actual boundary-volume quadrature for the simple planar tank and an incompressible pressure solve with separate density and velocity-divergence residuals, explicit free-surface boundary condition (no ghost liquid mass in air), and constrained wall-normal velocity. Benchmark water-only fill, settling and measured pressure-head gradient from actual pressure DOFs before admitting moving solids. Second integrate actual cube surface quadrature/volumes transformed to their native pose, include rigid response in the same pressure solve, and apply equal-and-opposite linear/angular pressure reaction to the existing authoritative body. Keep geometric collision as nonpenetration correction, not a second pressure reaction; never overlay an analytical Archimedes impulse. Third qualify float, sink and neutral-density cases across resolution, pressure gradient, fluid+body momentum accounting, exact continuation with any required warm-start state, and existing phase/material ledger tests. Preserve stable IDs and deterministic traversal; any new pressure warm-start state must be serialized. Do not advertise full buoyancy, hydrostatic pressure or validated incompressible CFD until these gates pass.

The root independently built and reran the nine-case gate on the actual M2 after the native pressure-buffer and allocation changes. The same 0/9 cases qualified, with the exact same displayed physical residuals as Cloud. [M2 recheck](../benchmarks/results/m2-native-hydrostatic-gate-2026-12-29.txt). The gate intentionally returns 1; do not run it as a passing routine validation target until the actual physical regime is corrected.

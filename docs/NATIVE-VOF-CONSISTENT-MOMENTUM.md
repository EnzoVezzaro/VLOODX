# Native VOF consistent phase mass / momentum and physical viscous stress candidate

This extends the isolated [nonlinear VOF tank](NATIVE-VOF-WATER-TANK.md), not production mixed PBF. The original velocity-form VOF entry is retained as an exact baseline. One explicit `step_consistent` alternative uses the same authoritative cell fractions and shared pressure solver; a caller selects one step, never both.

## Coupled numerical formulation

Water/air mass flux through each primal face is `rho_air*volume_flux+(rho_water−rho_air)*actual_water_volume_flux`, using the same accepted PLIC/FCT flux corrections that updated water occupancy. Staggered MAC dual mass is average of the two cell densities adjoining each face. Each of its six dual face mass fluxes is the average of the corresponding adjacent primal fluxes; dual momentum transports these *same* fluxes times upwind transported component velocity. Internal fluxes cancel in pairs, walls have prescribed normal velocity. Compare actual newly transported dual mass with prior mass plus all six fluxes, record max residual. After conservative advection, compute symmetric Newtonian stress on candidate field, optional viscosity, gravity and exactly one variable-density pressure projection with the **new** phase density. Both phase and pressure fraction timestamp now share step-end time. The prior pressure routine is shared without changing its numerical operations. No independent buoyancy or second active water field.

This is a bounded simplified consistent-transport discretization, not reproducing any full upstream research method. Scientific basis for shared mass/momentum flux at density jumps: [Rudman, 1998, staggered incompressible multifluid volume tracking](https://doi.org/10.1002/(SICI)1097-0363(19980815)28:2%3C357::AID-FLD750%3E3.0.CO;2-D) and [A mass-momentum consistent VOF method on staggered grids, Computers & Fluids 215, 104785 (2021)](https://doi.org/10.1016/j.compfluid.2020.104785). This local simplified dual reconstruction and upwind flux do not claim the higher-order method or its validation cases.

Physical dynamic viscosity in SI Pa·s: water 0.001002 (near 20°C), ambient air approximately 0.0000181. NIST [reference water viscosity at 20°C](https://srd.nist.gov/JPCRD/jpcrd121.pdf) and [NIST reference fluid properties](https://srd.nist.gov/jpcrdreprint/1.5036625.pdf). Fixed tank water density remains 1000 kg/m³ as prior benchmark. Volume-weighted cell viscosity; four-cell arithmetic edge average for diffuse material transition. All six symmetric Newtonian stress components represented, normal cell stresses and staggered edge shear stresses; opposing internal traction differences. Free-slip closed walls (zero tangential stress and normal velocity), explicit diffusion stability guard. **Not** no-slip boundary-layer model, turbulent closure, surface tension, or arbitrary damping. Real water viscosity is low: four seconds is not guaranteed to settle, which is measured rather than tuned away.

## Evidence

Cloud native Blood 0.0.26. Native homogeneous-water symmetric viscosity operator tested using free-slip square Taylor-Green spatial mode, initially 0.1m/s amplitude before sample location factor, z-invariant, 100 × .02s. Analytical continuum decay `exp(−2ν(π/L)²t)`; compatible discrete eigenvalue `−8ν sin²(π/(2n))/dx²` with explicit Euler. Absolute errors at actual face sample:

| n | Continuum velocity error m/s | Discrete same operator error m/s |
|---|---:|---:|
| 4 | 1.14996e−6 | 4.16e−17 |
| 8 | 3.09913e−7 | 1.11e−16 |
| 12 | 1.39617e−7 | 4.58e−16 |

Viscous operator convergence is calibrated independently of nonlinear advective error. It demonstrates actual diffusion with physical coefficients; not a complete viscosity/free-surface stress validation. Exact native replay test checks all arrays, single actual transport/pressure authority.

Same 0.4×0.4×0.6m, .048m³ water and ±.015m initial height tilt, 480×1/120s. Static at all three grids remains effectively motionless with actual pressure RMS error ≤6.83e−10Pa. Dynamic max volume drift ≤5.46e−13m³, max staggered dual density balance residual ≤3.70e−9 kg/m³ (includes static), all wall normals zero, RMS divergence <1e−9/s. Dynamic comparison:

| Spacing | Inviscid final water max m/s | Physical viscous final water max m/s | Viscous final column RMS m | Viscous rest-profile difference Pa |
|---|---:|---:|---:|---:|
| .1 | .047461 | .047439 | .010929 | 27.656 |
| .05 | .116025 | .116026 | .005400 | 15.846 |
| .03333 | .112930 | .112832 | .007792 | 23.734 |

Only coarse case is below prior .05m/s settling speed threshold; no physical dynamic convergence or all-spacing qualification. Medium/fine still fail. Viscosity has small expected effect at these scales. Rest-profile difference during waves is not an analytic dynamic pressure error. Compared with velocity-form PLIC candidate, actual peak water speed is now .120/.132/.159m/s and bounded consistent mass transport is explicit; no claim of fully validated momentum accuracy or laminar sloshing damping equivalence. Need genuine no-slip walls and an independent transient free-surface benchmark, then moving solid boundary pressure reaction. Keep production mixed-world hydrostatic gate unchanged.

All seven native VOF tests pass; lint exit0. Original nonlinear VOF nine-case JSON remains exactly identical SHA256 `8f8aa2edf31ca644c89137113f049483393a25592e4638985efb485752b35cf7` after shared solver extraction. New results in `benchmarks/results/cloud-vof-consistent-2026-12-29.json` and `cloud-vof-viscosity-2026-12-29.json`.

```
blood test -k 'VOF ' --show-output
blood build vloodx.vof_consistent_benchmark.main --release -o build/vof-consistent
./build/vof-consistent
blood build vloodx.vof_viscosity_benchmark.main --release -o build/vof-viscosity
./build/vof-viscosity
```

No production claim, large scene timing, moving solids, temperature or identity support. Benchmark execution is native CPU functional evidence only.

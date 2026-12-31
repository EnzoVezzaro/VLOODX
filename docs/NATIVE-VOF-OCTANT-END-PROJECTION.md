# Pressure projection from transported phase and component momentum

This reference joins the [common octant phase mass authority](NATIVE-VOF-OCTANT-PHASE-AUTHORITY.md) and [variable-density component transport](NATIVE-VOF-OCTANT-VARIABLE-MOMENTUM.md) to the native reciprocal fluid/body pressure operator at the actual end geometry of the displacement.

The explicit Blood API `octant_transport_project_reference` consumes a precise phase state and supplied old component velocities and boundary donors. Each component is conservatively advected using the same actual phase mass flux. The current cube geometry is rebuilt at the end of that displacement. The actual refined available volume and water volume are summed into primal cells and checked against the independently rebuilt geometric volume. No flat phase is reseeded. Each retained open MAC velocity face uses the actual aggregate end mass and transported component velocity from its associated dual control volume. The native reciprocal pressure operator is rebuilt with those masses and the actual rigid boundary incidence, then projected once.

Mass and momentum belonging to dual control volumes whose normal face is closed at the current geometry remain outside this pressure operator. The result explicitly reports the associated component mass and transport kinetic energy; these are not discarded from the phase authority and cannot be counted as a complete whole-world energy ledger. Pressure does not advance the body pose or alter the transported phase state.

## Native results

Twelve cases: actual prior accepted single-water pressure-driven displacements at widths 8, 12 and 24, both directions; one uniform and one bounded nonuniform supplied component field each. The new fixed-geometry pressure stage uses the evolved water/air mass from the common phase authority and the actual transported component momentum, with the prior accepted body's vertical velocity as its predictor. The guide locks lateral/rotational body motion. All twelve cases passed; the largest uses 59,454 pressure-active velocity faces.

| Check | Maximum absolute error or observed value |
|---|---:|
| Primal available-volume aggregation | 1.29e-19 m³ |
| Water sum versus transported phase (summation order) | 1.29e-13 m³ |
| Dual mass balance | 3.00e-14 kg |
| Advection momentum balance | 2.96e-12 kg·m/s |
| Pre-projection divergence (RMS) | 9.80 /s |
| Post-projection divergence (maximum) | 2.06e-9 /s |
| Pressure energy projection residual | 8.71e-14 J |
| Body pressure impulse residual | 4.34e-18 kg·m/s |
| Component mass outside current open faces | 0.135 kg |
| Corresponding transport kinetic energy | 1.70e-4 J |

The focused test exercises both displacement directions with actual uniform/nonuniform transported inputs, checks the independently rebuilt geometry and phase sum, and verifies the pressure residual and reported unmapped quantities.

Raw: [cloud-vof-octant-end-projection-2026-12-31.json](../benchmarks/results/cloud-vof-octant-end-projection-2026-12-31.json).

```sh
blood test --release -k 'end geometry pressure' --show-output
blood build vloodx.vof_octant_end_benchmark.main --release -o build/vof-octant-end
./build/vof-octant-end
```

This is one actual pressure update using transported two-phase mass and component momentum, following a known single-water displacement field. It is not a jointly evolved two-phase moving-solid trajectory. A subsequent coupled displacement must solve time-dependent pressure/phase/momentum consistency and account for the closed-face momentum transfer and wall/solid reactions. No production PBF or default world behavior changes here.

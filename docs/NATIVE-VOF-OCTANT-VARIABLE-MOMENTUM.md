# Locally converged phase transport and variable-density dual momentum

The [common octant phase state](NATIVE-VOF-OCTANT-PHASE-AUTHORITY.md) produces the dual masses and face/boundary mass fluxes used here. The existing conservative implicit component momentum update now accepts those actual masses from the one transported water/air authority, rather than computing them from one constant density. Its single-phase wrapper retains its original arithmetic and output.

The initial variable-density trial accepted 32 of 36 transport cases. Four uniform downward-sweep cases failed the velocity bound, despite small absolute mass residuals. At n=8, one dual mass was only 5.27e-6 kg with a local imbalance of 1.26e-12 kg, leading to a 5.95e-8 m/s uniform-field error. At n=24, a 3.67e-7 kg dual mass had a 3.19e-14 kg imbalance, also enough to fail the velocity bound. These were numerical phase convergence failures, not physical accelerations.

## Locally scaled phase convergence

An explicit refined phase reference now evaluates the implicit water transport residual per cell relative to its actual transport diagonal D (new volume plus outgoing flux). The per-cell stopping allowance is the greater of 1e-14 × D and 1.1 times the already measured geometric continuity residual plus 7.2e-15 × D, covering unavoidable geometric and arithmetic roundoff. A zero diagonal has no active phase unknown and is skipped only on the tighter path. The original absolute-tolerance solver remains the default.

The opaque precise phase state can be constructed with a flat initial field or continued from the previously transported refined water array. The variable-density momentum method requires this precise state. It consumes the aggregated dual old/new masses and actual face/inward-boundary mass fluxes of water and air together. It uses the unchanged implicit upwind momentum balance and independently checks the kinetic-energy identity, including numerical dissipation. No post-solve velocity clipping, synthetic mass or pressure force is added.

## Native evidence

Identical 18 solved single-water displacement fields at horizontal widths 8, 12 and 24, both directions and all three MAC axes, transport two-phase water/air material on the common grid. Use two explicit component fields per case (uniform 0.25 m/s and a nonuniform field), giving 36 momentum tests. All 36 now pass with at most 13 phase iterations and six momentum iterations. Raw single-phase momentum receipts and original default octant authority receipts remain byte-identical.

| Check | Maximum absolute error |
|---|---:|
| Locally resolved water balance | 3.00e-17 m³ |
| Locally resolved air balance | 3.51e-17 m³ |
| Dual mass continuity | 3.00e-14 kg |
| Uniform velocity preservation | 1.78e-12 m/s |
| Velocity-bound violation | 1.78e-12 m/s |
| Local momentum balance | 1.20e-12 kg·m/s |
| Global momentum balance after boundary accounting | 5.92e-12 kg·m/s |
| Kinetic-energy identity | 5.33e-13 J |

The nonuniform cases report numerical dissipation (maximum 3.43e-4 J), rather than claiming a nondissipative transport. The focused test includes the four formerly rejected cases. A second test checks public precise-state momentum transport and carries the same water field through a second, reversed displacement without reseeding it.

Raw: [cloud-vof-octant-variable-momentum-2026-12-31.json](../benchmarks/results/cloud-vof-octant-variable-momentum-2026-12-31.json), including the initial failed cases and their diagnostics.

```sh
blood test --release -k 'locally resolved octant phase' --show-output
blood test --release -k 'precise phase continuation' --show-output
blood build vloodx.vof_octant_momentum_benchmark.main --release -o build/vof-octant-momentum
./build/vof-octant-momentum
```

This qualifies variable-density advection driven by the measured reference volume flux and prescribed component fields. The volume flux is still from the existing single-water pressure reference: it is not a jointly evolved water/air pressure and body trajectory. The next gate is using the transported mass and momentum as actual pressure inputs and validating coupled time evolution. Production PBF and default phase/pressure behavior are unchanged.

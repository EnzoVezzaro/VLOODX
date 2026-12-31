# One refined phase authority for primal and dual mass

A moving multiphase solver needs the same water/air mass flux on the pressure and all three staggered momentum lattices. Independently transporting phase on each dual lattice would produce competing mass states. This native Blood reference transports one phase field on a common 2× refined Cartesian lattice (eight octants per primal cell). The pressure-cell and all internal MAC dual mass and flux arrays are then aggregates of that one authority.

The approach follows the motivation of [Rudman's fine-grid volume tracking](https://onlinelibrary.wiley.com/doi/10.1002/%28SICI%291097-0363%2819980815%2928%3A2%3C357%3A%3AAID-FLD750%3E3.0.CO%3B2-D) and [consistent staggered VOF mass/momentum advection](https://doi.org/10.1016/j.compfluid.2020.104785). This is a bounded, first-order implicit upwind reference, not their higher-order interface reconstruction or complete flow solver.

## Volume and phase transport

For an accepted native primal pressure-driven volume flux, subdivide each primal face into four refined faces in proportion to their actual swept open apertures. The external fine fluxes preserve the primal flux, using the final subface for the exact remainder. The twelve possible internal octant faces in each parent cell form a small local graph: include only open apertures and solve the minimum weighted squared flux subject to each octant's exact volume change and external flux. The graph Laplacian has one pinned gauge per connected component; incompatible component volume balance or nonfinite arithmetic rejects the step. There is no invented volume source and no independent global fine-grid pressure solve.

The existing conservative phase transport is then executed once using the refined swept geometry and actual accepted refined flux. Water/air volumes, their shared actual mass flux and initial geometric flat fraction all belong to that one grid. The continuation API takes the previously transported fine water array rather than reinitializing it.

The primal view combines eight octants. Each MAC dual view combines the four octants on either side of its associated internal primal face. Internal fluxes cancel; flux crossing the trimmed dual boundary is explicitly retained. Recomputed primal and dual volume, water, air and mass balances must agree with the actual geometric volumes. The current fine-grid reference is bounded at 24 horizontal primal cells, with vertical travel no more than half a primal cell.

## Native evidence

Six actual accepted pressure-driven vertical displacement intervals (horizontal widths 8, 12 and 24, both directions) transport a flat two-phase material field at height 0.35 m through the refined topology. The pressure-driven volume flux in this fixture is from the existing single-water reference, not yet from transported two-phase pressure density. It is used as an actual transport input, not a claim of fully coupled two-phase trajectories. At width 24 the common phase grid contains 165,888 cells. All six phase steps and all eighteen dual aggregates passed. The independent focused test also transports the same fine phase through a second, reversed pressure-driven displacement without reseeding it, checks primal and all dual balances, and rejects incompatible zero and huge finite flux and an invalid phase array.

| Check | Maximum absolute error |
|---|---:|
| Swept subface aperture sum | 1.94e-18 m² |
| Fine volume continuity | 3.51e-17 m³ |
| Fine water drift | 3.41e-14 m³ |
| Fine air drift | 3.99e-15 m³ |
| Primal water balance | 1.34e-15 m³ |
| Primal local mass balance | 1.34e-12 kg |
| Primal global mass balance | 3.94e-12 kg |
| Dual geometric volume aggregation | 1.50e-19 m³ |
| Dual water/air balance | 1.86e-15 m³ |
| Dual local mass balance | 1.86e-12 kg |
| Dual global mass balance | 3.78e-12 kg |
| Mass flux through an absent dual face | 0 kg |

Raw results: [cloud-vof-octant-phase-authority-2026-12-31.json](../benchmarks/results/cloud-vof-octant-phase-authority-2026-12-31.json).

```sh
blood test --release -k 'one transported octant phase' --show-output
blood build vloodx.vof_octant_phase_benchmark.main --release -o build/vof-octant-phase
./build/vof-octant-phase
blood build vloodx.vof_octant_authority_benchmark.main --release -o build/vof-octant-authority
./build/vof-octant-authority
```

Next: consume these exact aggregate mass fluxes in variable-density dual momentum transport, update pressure using the evolved phase mass and real coupled motion, add wall/contact traction and validate longer trajectories. The production PBF path and existing default pressure solver remain unchanged.

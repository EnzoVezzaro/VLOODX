# Native retained runoff

Natural precipitation already enters the authoritative environment ledger. Previously, fractional water left on a non-porous surface remained in the column until another precipitation hit created a full voxel. Retained rain now travels from a higher surface column to a lower orthogonal neighbor and enters the existing soil infiltration / full liquid parcel placement path. There is no new water supply during transport.

The native solver schedules up to 128 nonempty columns per tick in deterministic round-robin order. A proposal uses old storage and terrain heights; all accepted transfers execute before infiltration, so water cannot be transported through multiple columns in one update. A neighbor needs strictly lower terrain; level retained films, finite-rate soil seepage, groundwater pressure, and complete 3D fluid-solid contact remain future work. Transport capacity is bounded and timestep-scaled; this is a conservative terrain runoff approximation, not validated continuum hydrology.

`environment.runoff_transport_nl` is a cumulative measurement of transported volume, not a separate inventory: water may appear in it multiple times. `environment.runoff_moves` reports transfers in the latest native tick. The existing rain ledger is unchanged:

```text
supply_nl = air_nl + soil_nl + retained_nl + removed_soil_nl + runoff_cells * parcel_nl
```

## Native evidence

Blood 0.0.26 / Apple Silicon, release Matter Lab executable. 3/3 new runoff tests, plus 7/7 existing natural weather, water phase, soil and thermal tests. Matched full and active solver traversal retains deterministic state. Two real landscape tests performed 60 native rain ticks followed by 60 ticks with no rain supply. Both had zero rain ledger residual and zero surface water balance residual.

| Landscape | Initial voxels | Water transported after rain ends (L, cumulative) | Soil water at tick 120 (L) | Median step ms | p95 step ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coastal plaza | 146,353 | 2,112.7604 | 1,070.3125 | 0.926 | 8.014 |
| River highlands | 216,689 | 1,815.8854 | 7,461.4583 | 0.492 | 11.659 |

Rain uses the existing accelerated precipitation input, not calibrated rainfall intensity. Timings include solver work but not transport, framebuffer rasterization or actual display frame rate. These results do not claim landscape-wide independent physical resizing or full CFD.

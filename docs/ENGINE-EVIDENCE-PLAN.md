# Engine integration and acceptance plan

**Goal:** a reusable, entirely Blood-native world simulator with metric physics and a separate presentation/capture path. The local MCP and C ABI expose supported engine operations and their limits. No external physics engine is a runtime dependency.

For each milestone: define the physical contract; implement in Blood; verify against analytic/reproducible ordinary natural cases; benchmark on the intended hardware; integrate into one owning runtime; rerun native, host, persistence, and showcase tests. An isolated solver is an implementation building block, not evidence of unified-world completion. A benchmark that misses its limit stays red.

| Priority | Native integration target | Evidence gate | State |
|---|---|---|---|
| P0 | Independent metric time | Exact rational native ticks, backlog visible, different presentation resolutions produce identical metric state | Exact model-clock and external MCP clock tests pass |
| P0 | Solid/liquid shared authority | Persistent stable IDs, equal-and-opposite coupling, conserved mass, temperature and phase ledgers, same-world contact across ticks | Bounded mixed world, indexed 2,048-particle neighborhoods and shared thermal water↔ice transitions with MCP/SDK proof; full landscape coupling remains open |
| P0 | Large world region lifecycle | Real allocation/eviction, restoration and continuation across resident seams; unavailable regions cannot masquerade as empty; stable logical occupancy and IDs | Native sparse region paging, heat/moisture ledger, independent checkpoint and host-owned C/MCP pages proven; coupled landscape migration remains open |
| P0 | General rigid body motion | SI mass/inertia, arbitrary orientation, one-dimensional analytic translation and rotation, stable support, conservation and convergence | Oriented cuboid primitive, rotated plane and shared-point angular contact tests pass and are available via a bounded MCP reference; automatic box-box manifold and integrated world orientation remain open |
| P1 | Constraints and deformable materials | Conservative ordinary tension/compression, bending and elastic response; stable constraints and reproducible convergence | Native implementation required |
| P1 | Natural flow and thermal | Hydrostatic rest, Poiseuille/Taylor–Green style convergence where applicable, mass/energy flux accounting, reversible heating/freezing and phase transitions | Existing bounded flow/thermal tests, ongoing shared mixed phase work |
| P1 | Scalable exact native presentation | RGB, owner and depth parity, workload/p95 evidence by scene. Physics performance measured separately from external 1080p60 capture | External capture passed; native Blood eight-stripe scheduler passes 60/60 combined FHD transactions for the dry landscape in matched tests, pending final integrated matrix |
| P1 | External reusable runtime | C SDK and local MCP operation/capability parity; deterministic state independent of visualization, cross-platform build and test | Native sparse page, clock, oriented and thermal SDK/MCP operations implemented; complete integrated runtime remains open |

**Release definition:** CI green at the exact candidate; integrated world effects and physical behavior covered by the stated tolerances; unsupported features explicitly bounded and not advertised; actual external client using the same Blood engine; optional Matter Lab showcases drive that engine. Do not equate photorealism, 60 FPS output, or test count with physical accuracy.

The [competitive physics review](COMPETITIVE-PHYSICS-REVIEW.md) records documented techniques and maps them to this plan. Learn the methods and validation criteria, not proprietary implementation code.

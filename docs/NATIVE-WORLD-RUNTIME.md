# Native world runtime: implementation gates

Vloodx is a reusable physical-pixel and voxel engine written in Blood 0.0.26. This work builds on the integrated material catalog, sparse chunk prototype, native Matter Lab raster, fractional basin, runtime detail, and independently verified Blood/Rust benchmarks. A checked box requires executable evidence at an exact commit; a design note, a renderer-only effect, or a passing isolated kernel does not establish end-to-end engine capability.

## Execution sequence

| Gate | Deliverable | Acceptance |
|---|---|---|
| 1. Authoritative sparse world | Make the existing voxel runtime use resident 16³ chunks through a compatible storage interface. Preserve the full voxel payload (stable ID, material, movement, velocity, heat, moisture, bonds, ownership), support/active indexes and native renderer access. Dense implementation remains a bounded oracle until parity. | Identical snapshots, ID sequence, supported/active state and conservation for seeded benign fixtures; edits and free falls across chunk seams; quota failure atomic; no unbounded dense-world allocation. |
| 2. Halo, streaming and persistence | One-cell read-only halos, deterministic cross-chunk exchange, resident lifecycle, chunk-coordinate invalidation and bounded paging; versioned save/load with checksums. | Boundary, corner, partial-edge, sleeping, erased and unallocated samples; no stale cached geometry after eviction; round-trip deterministic state and replay with corrupt/oversized inputs rejected. |
| 3. Fluids and solid interfaces | Couple gravity/pressure-driven water to authoritative volume and solids; support free surface, wetting and benign erosion in natural fixtures; preserve mass and identity with explicit boundary fluxes. | Resting basin, communicating vessels, gentle pouring and dam-free channel flow; volume ledger, timestep convergence, no leaking through solid walls, native geometry/optics verified. |
| 4. Thermal and material transitions | Heat conduction, phase changes, vapor transport, ordinary material and cooking-state transitions. Separate game approximations from scientifically validated models; ambient fire/combustion visualization is not an engineering prediction. | Closed insulated sample preserves energy within declared tolerance, cooling/freezing and warming/melting account for latent heat and mass, reaction/phase bookkeeping and stable timestep on benign scenes. |
| 5. Rigid assemblies and deformation | Generic rigid-body contacts, rotation, friction, joints, compliant deformation and breakable toy/material assemblies. Keep structural and continuous solvers separate where they require different numerical contracts. | Gravity stacks, hinge pendulum, resting contacts, elastic beam and benign toy-assembly fracture; measure angular momentum, contact penetration, repeatability and identity preservation. No real weapon/attack-damage modeling. |
| 6. Production rendering | Native extraction and raster, chunk mesh caching, LOD with hysteresis, supported asset import and clear ownership of simulation vs presentation. | Camera/depth/material parity, mesh seams, dirty chunk rebuild vs cold raster checksum, asset dimensions/provenance, memory and displayed frame pacing on actual native preview. |
| 7. SDK, runtime, multiplayer and agents | Versioned C ABI and external SDK, scene/entity lifecycle, input, bounded server-authoritative replication, CLI and MCP capabilities. | Build non-Blood example, ABI tests, invalid handles and malformed packets rejected, deterministic save/replay, bounded bandwidth and reconnect recovery, authenticated mutation and resource limits. |
| 8. Comparative benchmarks | Matched native Blood and Rust benchmarks for benign granular, fluid, thermal, contact and rendering workloads; then equivalent end-to-end Godot + Voxel Tools + Jolt and Luanti fixtures. | Named source commits/licenses, identical inputs and invariants, exact deterministic parity where appropriate, declared numerical tolerances otherwise, multiple runs, RSS, throughput, p50/p95/p99, renderer/CPU/GPU evidence. Never extrapolate microbenchmarks into a blanket engine ranking. |

## One physical world, not independent demos

The ten capability areas are physical storage, structural mechanics, granular and solid matter, liquids, thermal/material chemistry, general contact and forces, atmosphere, terrain and environmental interaction, rendering/spatial systems, and developer infrastructure. They map to the eight gates above, but must be exercised together. Establish the **unified physical world** first. The implementation order is storage/scheduling, solid and structural contracts, fluids/granular transport, thermal and atmospheric state, environmental coupling, production rendering, and developer platform.

### Shared state and cross-solver interface

- One authoritative cell/assembly identity and material-state record; solvers may hold bounded working sets or immutable snapshots, but may not maintain competing authoritative copies.
- Named, versioned state channels and consistent units. Specify solver ownership, read/write inputs, fixed-step ordering and explicit staged exchange at chunk seams. Preserve deterministic ordering when replay is enabled.
- Mass ledger: initial matter + declared inflow − declared outflow = represented matter, including phase/species changes. Momentum ledger: account for external forces and contact transfer. Energy ledger: track declared heat/work sources, sinks, and numerical dissipation. Record residuals and per-model tolerances rather than claiming perfect conservation.
- Validate both isolated kernels and coupled scenes. A small laboratory basin feeding a granular tray and buoyant toy assembly must use the **same** physical state, not three independent demos; flow and moisture change cells, mechanical contact changes positions, and the renderer observes every update. A separate thermal lab checks ice melting, liquid flow, and evaporation with declared energy and mass accounting.
- Environmental gates include buoyancy, transport, sediment/moisture, terrain stability, thermal phase change, natural atmospheric transport and visual feedback. Treat fictional game effects as game abstractions, not predictive real-world weapon or attack-damage models.

### End-to-end definition of done

A headless example creates a sparse world, assigns materials, adds benign objects and structures, applies supported generic controls, advances the fixed-step runtime, observes coupled physical state, saves/restores it, and integrates with a non-Blood host through a versioned public SDK. The same world is inspectable in Matter Lab and reproducible by deterministic replay. Independent benchmarking measures active-region scaling, memory, latency, residuals and throughput. No isolated solver, visual effect or screenshot alone satisfies this definition.

## Initial implementation in this PR

- `src/chunk_halo.blood` is a native read-only 18³ sample view of a logical 16³ chunk and its one-cell border, including diagonals. It returns the sampled world version, stable sparse cell IDs and an explicit in-world flag.
- An in-bounds absent chunk reads empty; out-of-world is distinguished; sleeping chunks remain readable. A reclaimed chunk disappears from later snapshots; the caller must reconcile coordinate keys with the resident set.
- The view reads the **standalone sparse prototype**. It does not make the current dense `voxel.World` sparse, allocate resident chunks, persist chunks, implement boundary exchange, or replace the rendering path. Those remain gate 1/2 work.
- Run the native test selector `blood test -k halo --show-output`. Full CI must remain green after subsequent integration.
- Every later change must keep a dense oracle for small worlds until full-payload parity is demonstrated; avoid introducing a second mutable source of truth. Physical pitch and render LOD are separate contracts.

## Verified integrated preview

The [v0.7.0 coastal-world verification](evidence/2026-12-29-v070-integrated/README.md) runs actual native gravity, live detail, water, phase change, heat contacts, weather and one fine edit in one unreset world, with reproducible state checks and browser pixel parity. It is a partial vertical slice, not acceptance of all eight gates.

## Benchmark and release rules

Use the measured baseline from [independent CI artifact verification](evidence/benchmarks/2026-12-29-ci-artifact-verification.md). The sample results are for distinct runner environments; preserve them individually. Use `benchmarks/` for reproducible raw data and methodology. Update the README capability table and public SDK/MCP contracts only once the corresponding acceptance gate passes.

A development PR remains draft until its declared integration scope passes native checks, deterministic regression tests, appropriate runtime/visual tests, and independent review. No publication, version tag, or merge is implied by opening the PR.

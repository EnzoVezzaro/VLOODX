# Architecture

## Status and decision policy

This document defines the initial architecture direction, not a description of a completed engine. Items marked **proposed** remain subject to implementation evidence. A design becomes an implemented contract only when code, tests, and documentation agree.

## Current implementation boundary (PR21 source `693ce28`)

All core implementation source under `src/` and the root physics kernel is Blood, pinned to 0.0.26. `package.blood` declares Blood-standard dependencies only. The C ABI is compiled from Blood exports; local stdio MCP is Blood. Python serves the native test interface and JavaScript presents native frame packets without owning simulation or scene rasterization. An external hardware encoder is a consumer of native RGB, not part of physics. `scripts/verify-native-core.py` guards this source/dependency boundary.

Implemented contracts and incomplete scope are tracked in [engine acceptance](docs/ENGINE-ACCEPTANCE.md), [direct checkpoints](docs/DIRECT-WORLD-CHECKPOINT.md), [mixed solids and water](docs/NATIVE-MIXED-WORLD.md), [independent cube sizing](docs/INDEPENDENT-CUBE-SIZE.md), [scientific contact acceptance](docs/SCIENTIFIC-ADAPTIVE-CONTACT.md), and [performance measurements](docs/NATIVE-RENDER-PERFORMANCE.md). Do not mistake a bounded verified module for a large integrated world. The initial architectural descriptions below document earlier direction and must not override a newer executable contract.

Current authoritative variants have explicit ownership: grid; independent dry cubes; bounded mixed solids/liquid/ice/vapor with retained moisture; dry owning oriented OBB; and rigid reference fixtures. Consuming transitions retire the source rather than run a duplicate simulation. Sparse region authority can consume eligible fully resident stationary matter into mixed; managed mixed stream then consumes actual resident state and separates empty/unavailable regions, up to eight isolated sleeping-stone pages or one strictly inactive cold liquid floor page. Their exact packet/persistence/clock guards preserve identity, not a promise of general moving fluid paging. See [spatial stream](docs/NATIVE-MIXED-STREAM-HOST.md).

## Product boundary

Vloodx is a reusable physical-pixel simulation engine. It is not a game, editor, film studio, or one-off falling-sand demo. Applications own their game loop, presentation, content, and product-specific rules. Vloodx owns physical world state and the simulation services exposed through its public interfaces.

Vloodx Studio may eventually provide an optional authoring experience. The core engine and SDK must remain usable without Studio.

## Core invariants

1. Simulation state is authoritative; rendering is a consumer of state.
2. A physical element has a documented authoritative identity; an output framebuffer pixel or addressable fine subdivision is not necessarily an independently simulated body.
3. Physical elements can change modes: free, connected, constrained/deformable, or inactive.
4. Supported connectivity/connector changes alter actual native state. General constitutive material fracture remains a target.
5. Determinism is an explicit capability with documented boundaries, not an assumed property.
6. Public API boundaries are versioned and tested independently of internal layout.
7. Performance claims require reproducible benchmark evidence.
8. Agents use supported APIs, CLI operations, and MCP tools rather than private memory layouts.

## Conceptual layers

- **Core:** identifiers, math, memory policy, world ownership, events, scheduling, and deterministic primitives.
- **World model:** chunk addressing, physical element storage, spatial queries, and dirty-region tracking.
- **Materials:** material definitions, physical parameters, thermal properties, and interaction rules.
- **Simulation:** motion, collision, constraints, fluids, particles, heat, reactions, and structural failure.
- **Runtime:** stepping, fixed-timestep policy, command queues, snapshots, and lifecycle.
- **Rendering:** derived visual representation, lighting, compositing, and renderer integration.
- **SDK:** stable public API and language interoperability, including a C ABI boundary.
- **Agent layer:** MCP server, skills, machine-readable diagnostics, and agent workflows.

These are logical boundaries. They do not require a separate package or shared library for every subsystem. Keep the initial workspace cohesive until compatibility and ownership boundaries are proven.

## Physical element model

A physical element has a stable identity within its documented lifetime, material identity, position/state, and mode-specific data. The implementation must define identity behavior when elements split, merge, are deleted, or are compacted.

### Simulation modes

- **Free:** independently moving elements with velocity, forces, collision, and material behavior.
- **Connected:** elements belonging to a structure with internal connectivity and load/support relationships.
- **Deformable:** connected elements or particles coupled by constraints that can stretch, compress, bend, and break.
- **Inactive:** sleeping or otherwise excluded from active work while preserving correct wake-up behavior.

These are behavioral modes, not separate asset formats. A connected structure can fracture and produce free fragments. Mode transitions must preserve material identity and any required conservation invariants.

## World storage

A chunked, data-oriented world remains the target direction. Candidate techniques include structure-of-arrays storage, compact material tables, stable handles, sparse chunk allocation, dirty-region tracking, and sleeping chunks.

The original 2D continuous reference (`physics.blood`) is an append-only dense structure-of-arrays prototype, not the current production-facing 3D storage model. It stores pixel IDs, material IDs, position components, velocity components, and mode in parallel vectors. Each world also owns a material registry keyed by nonzero 16-bit material IDs; initial material definitions contain positive density and restitution in [0, 1]. Pixel creation rejects unregistered materials. Stable IDs are monotonic and independent of vector indices. Lookup by ID is currently linear. The prototype has no deletion, compaction, chunk map, or spatial index; no final storage-layout decision should be inferred from it.

Do not commit prematurely to:
- a fixed chunk dimension;
- one universal element layout for every mode;
- a global object per pixel;
- a GPU-only authoritative state;
- a specific allocator or ECS dependency.

Measure memory overhead, iteration cost, mutation cost, cache behavior, and worst-case fragmentation before locking layouts.

## Simulation scheduling

The original 2D scalar reference world step advances free pixels under a uniform acceleration vector using semi-implicit Euler integration, then runs a pairwise free/free collision pass. The collision prototype treats each pixel as an axis-aligned unit square with equal mass. It resolves overlap along the least-penetration axis and exchanges normal velocity only for closing contacts.

The broadphase uses a one-unit uniform grid keyed by signed cell coordinates. Each free pixel checks its own cell and eight neighbors; candidate pairs are processed once in stable storage-index order. The grid is rebuilt for four deterministic passes. Dense-cell worst cases remain quadratic, so benchmarks and additional strategies (including hierarchical grids or chunk-local broadphases) are still needed before targeting large scenes. The narrow phase handles only free/free unit-square contacts. Density controls mass-weighted positional separation and the pair's minimum restitution controls normal impulse response. It does not yet model boundaries, connected obstacles, friction, rotation, or continuous collision detection.

The actual owning World already exposes explicit native committed ticks and separate exact host clock credit. Dry cubes use 60 outer Hz with two 120 Hz internal substeps; mixed/oriented owning worlds use 120 Hz; lattice rates follow metric profile. Failed native ticks preserve unexecuted credit, and rate-changing edits rebase only an empty host clock. A future unified step pipeline may include command application, broad-phase updates, motion, collision, constraints, material interactions, structural updates, and event publication. Exact ordering must be specified by tests because order affects behavior and determinism.

Irregular structural graphs and event-heavy operations may be best suited to CPU execution. Regular grid workloads may benefit from SIMD or GPU compute. The system should permit hybrid execution without making backend details part of gameplay-facing APIs.

## Physics and conservation

Each subsystem must document:
- units and coordinate conventions;
- timestep assumptions;
- collision and boundary semantics;
- numerical tolerances;
- deterministic guarantees and nondeterministic sources;
- conservation expectations and intentional losses;
- overflow, saturation, and invalid-state behavior.

The original 2D kernel uses world units, seconds, and world units per second for position, timestep, and velocity respectively. Actual owning dry/mixed/OBB authorities use SI centers, velocity, mass/inertia and elapsed native time; host metric size fields explicitly encode millimeters or tenths of millimeters. Physical resizing preserves density and explicit external volume/mass changes, independent of camera and framebuffer. Eligible bounded wet-grid resize consumes the grid into mixed; active hydrology and unqualified regimes reject. Gravity is in world units per second squared. The caller currently owns the timestep policy and must provide a non-negative timestep. Validation and numerical-stability limits remain to be added.

A visually plausible result is not sufficient evidence of physically correct behavior. Define domain-appropriate invariants and test them.

## Backend strategy

1. Establish a scalar CPU reference implementation.
2. Measure representative workloads and identify bottlenecks.
3. Add SIMD where it improves measured throughput without changing required semantics.
4. Evaluate GPU compute for regular, sufficiently large workloads.
5. Keep a backend conformance suite and compare outputs within documented tolerances.

Metal, Vulkan, WebGPU, or other backends are candidates only after validating the Blood compiler, native host integration, FFI, and target-platform support. Do not advertise a backend before a working implementation and tests exist.

## Public SDK and interoperability

The development engine exposes experimental ABI 1 opaque handles and explicit lifecycle operations; a stable production C ABI remains a gate. Current source capability bitmap bits 0–36, 16 scoped native MCP tools and generated headers document actual admission. Internal structs, allocator layouts, and scheduler details must not leak across the ABI. Define ownership, error reporting, thread-safety, callback lifetime, version negotiation, and ABI compatibility rules before shipping bindings.

Bindings for other languages can be generated or maintained on top of the C ABI. The host application must not need to be written in Blood.

## Agent-native layer

MCP is a first-class integration surface, alongside the SDK and CLI. MCP operations must call the same validated application services as other clients. See agent/mcp/README.md.

Agent workflows must be observable and verifiable: inspect state, apply an authorized change, run deterministic scenarios, assert expected outcomes, profile, and return structured diagnostics.

## Testing and observability

The architecture requires:
- unit tests for math, storage, materials, and local algorithms;
- deterministic scenario tests for world behavior;
- property tests for invariants where practical;
- backend conformance tests;
- API/ABI compatibility tests;
- fuzzing for parsers and untrusted inputs;
- structured diagnostics and profiler captures;
- reproducible benchmark fixtures.

## Open decisions

- Native host/FFI capabilities and supported target platforms.
- Coordinate representation, units, and fixed/variable timestep policy.
- Chunk dimensions and element identity/compaction strategy.
- Determinism scope across CPU, SIMD, and GPU backends.
- Material schema and extensibility rules.
- Public API versioning and ABI policy.
- Which workloads justify GPU execution.

Decisions must be recorded with rationale and evidence in follow-up design notes.

## Implemented backend boundaries

The native package contains distinct retained reference solvers (2D continuous, discrete grid, shallow-water/CFD, XPBD) and actual 3D owning authorities. The C ABI, local stdio MCP and headless CLI share native services. The renderer derives Blood CPU RGB, depth and owner packets from actual native poses/occupancy; JavaScript presents pixels, not a shadow solver. Optional native grid surface material quality is a palette/appearance study, not material mechanics. No external runtime physics or renderer.

Oriented dry native contact supports actual center/local-anchor links, angular cone limits and caller-declared tensile connector retirement. Native Blood-only small-strain axial material bars for stone, wood, steel and quartz are separate from public C/MCP admission; no general plasticity/fracture. Mixed solid/water/vapor/thermal contacts remain bounded. Separate conservative VOF/cut-cell pressure projection jointly updates actual fluid and rigid body velocities in fixed geometry; full moving geometry and owning mixed hydrostatic conformance remain open. See [axial contract](docs/NATIVE-AXIAL-MATERIAL-ELASTICITY.md), [coupled projection](docs/NATIVE-VOF-COUPLED-PROJECTION.md), and [production gate](docs/PRODUCTION-READINESS.md).

Measured performance on the named fixtures guides backend changes: current fixed FHD six-landscape M2 native phase evidence meets 16.667 ms p95, but sustained mixed 120Hz target is still missed. Preserve exact state, resolution, owner/depth and physical clock. A 100× speedup is research ambition, not engineering evidence. Native CPU SIMD and scheduling experiments must beat matched target workload before promotion; no qualified GPU hardware renderer is implied by Blood shader/gpu package metadata.

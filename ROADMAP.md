# Roadmap

This roadmap is staged around verifiable deliverables. It is not a promise that every listed capability already exists.

## M0 — Repository and toolchain foundation

**Goal:** establish a trustworthy development baseline.

- [x] Verify current Blood compiler/toolchain release and supported version from upstream documentation.
- [x] Pin the initial Blood compiler version in the root package manifest.
- [x] Add CI for type-checking, tests, and linting using the pinned compiler.
- [x] Confirm CI passes on a clean checkout.
- [ ] Record minimal format and package workflows.
- [ ] Decide license with repository owner.
- [ ] Define full coordinate, timestep, error, and determinism contracts.

## M1 — Scalar world core

**Goal:** represent and inspect a physical-pixel world.

- [x] World creation and append-only pixel storage.
- [x] Dense structure-of-arrays storage prototype.
- [x] Monotonic stable pixel IDs and lookup by ID.
- [x] Basic world inspection and pixel count.
- [ ] Chunk addressing and sparse allocation.
- [x] Per-world material registry with validated density and restitution.
- [x] Shared typed material catalogue with stable IDs and validated physical-property metadata.\n- [ ] Compact material identifiers and material schema/version policy.
- [ ] Safe removal, compaction, and documented ID lifetime semantics.
- [ ] Snapshot/restore and deterministic command application.
- [ ] Structured diagnostics and memory accounting.

## M2 — Motion and collision

**Goal:** make free physical elements behave as matter.

- [x] Semi-implicit Euler integration for free pixels.
- [x] Scalar world-step operation for free pixels under uniform acceleration.
- [x] Uniform-grid broadphase over one-unit cells and neighboring buckets.
- [x] AABB contact resolution for free, equal-mass, unit-square pixels.
- [x] Separate overlapping pixels and exchange normal velocity for closing contacts.
- [x] Density-weighted contact separation and restitution-aware normal impulse.
- [ ] Improve dense-cell worst-case behavior and add measured broadphase benchmarks.
- [ ] World boundaries and static obstacles.
- [x] Material-dependent mass and restitution.
- [ ] Material-dependent friction.
- [ ] Robust contact iteration and resting/stability behavior.
- [ ] Continuous collision handling for fast-moving pixels.
- [ ] Deterministic reference scenarios across mixed scenes.

## M3 — Structures and fracture

**Goal:** support connected matter and real structural failure.

- [ ] Connectivity and support representation.
- [ ] Load/support evaluation.
- [ ] Break thresholds and fracture events.
- [ ] Fragment creation and transition to free simulation.
- [ ] Tests for unsupported collapse and fragmentation.

## M4 — Deformation and material interactions

**Goal:** broaden physical behavior without losing testability.

- [ ] Constraint-based deformation prototype.
- [ ] Breakable constraints and stable failure semantics.
- [ ] Heat transfer and thermal state.
- [ ] Declarative mass/energy-conserving reaction registry.\n- [ ] Burning, melting, freezing, cooking, drying, decomposition and reaction execution.
- [ ] Conservation and stability tests.

## M5 — Fluids and large-world scheduling

**Goal:** support fluid-like behavior and scale active simulation.

- [ ] Water and gas simulation prototypes.
- [ ] Flow through gaps and interaction with solids.
- [ ] Active-region scheduling and sleeping chunks.
- [ ] Dirty-region propagation.
- [ ] Large-world stress fixtures.

## M6 — Rendering and SDK

**Goal:** make the engine usable by external applications.

- [ ] Derived render data and backend abstraction.
- [ ] First validated renderer integration.
- [ ] Public API and C ABI.
- [ ] Ownership, errors, thread safety, and ABI version policy.
- [ ] Minimal host-language integration example.

## M7 — Performance backends

**Goal:** improve throughput based on evidence.

- [ ] Establish baseline benchmark suite and hardware reporting.
- [ ] Profile memory bandwidth, scheduling, collision, and structural workloads.
- [ ] SIMD implementation where justified.
- [ ] GPU compute prototype where justified and supported.
- [ ] Backend conformance and regression suite.

## M8 — Agent-native release

**Goal:** make engine workflows discoverable and safely operable by agents.

- [ ] MCP server with tools, resources, prompts, schemas, and tests.
- [ ] Stable CLI with machine-readable output and exit codes.
- [ ] Core skills for world building, simulation, debugging, profiling, and engine development.
- [ ] Headless verification workflows.
- [ ] Agent compatibility and security documentation.

## Performance targets

Performance goals must not be treated as results. Candidate workloads include 100k, 1M, and 10M active physical elements, with separate measurements for free motion, collision, structures, fluids, and mixed scenes. Report hardware, build mode, timestep, world dimensions, active fraction, backend, warm-up, repetitions, and percentile timings. Establish numeric budgets only after a baseline is measured.

## Release policy

A milestone is complete only when its exit criteria are met, tests are reproducible, documentation matches implementation, and unsupported features are clearly labeled.

## Implementation checkpoint: scalar world and MCP

- [x] Verified Blood v0.0.26 compiler locally on Apple Silicon.
- [x] Dense bounded world API, stable identity, fixed material catalog, deterministic
  cellular movement and closed boundaries, conservation/scenario tests.
- [x] Native executable CLI and bounded MCP tool/resource/prompt; real protocol tests.
- [x] Native release benchmark entry with repeat measurements.
- [ ] Complete M1 sparse chunk storage and general material registry.
- [ ] Complete M2 continuous force/collision integration, support and structural solver.
- [ ] C ABI, renderer, GPU/SIMD and production-grade physical effects remain open.

- [x] Native 3D voxel world, six live scenarios, editable isometric city, connectivity collapse, dense and active-cell exact parity, and WebGL2/Canvas presentation.
- [ ] Spatial chunked storage, chunk-local render updates, structural stress, more realistic fluids, C ABI and hardware-accelerated simulation.

- [x] Live artistic native material effects, clickable fictional throw marker, two original-identity micro-pixel assembly/fragment fixtures and one-device-pixel inspection.
- [ ] General rigid-body/fracture stress model, adaptive micro-pixel chunk storage, production atmospheric renderer and GPU simulation.

- [x] Persistent authored bond graph, loose fixed-point gravity and material contact response, grid sweep/miss events, native airborne diagnostics and regression settlement.
- [x] Source-backed ten-engine physics playbook and user-directed visual acceptance ladder.
- [ ] Unified rotational/contact manifold and constraint solver, dirty chunks, textured physical surfaces and playable Caribbean plaza.

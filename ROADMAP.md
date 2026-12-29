# Roadmap

This roadmap is staged around verifiable deliverables. It is not a promise that every listed capability already exists.

## M0 — Repository and toolchain foundation

**Goal:** establish a trustworthy development baseline.

- [x] Verify current Blood compiler/toolchain release and supported version from upstream documentation.
- [x] Pin the initial Blood compiler version in the root package manifest.
- [x] Add CI for type-checking, tests, and linting using the pinned compiler.
- [x] Confirm the initial CI run passes on a clean checkout.
- [ ] Record minimal compile, test, format, and package workflows using verified commands.
- [ ] Decide license with repository owner.
- [ ] Define coordinate units, timestep vocabulary, error conventions, and test organization.

**Exit criteria:** a clean checkout can run documented validation commands; toolchain version is pinned or constrained with evidence.

## M1 — Scalar world core

**Goal:** represent and inspect a physical-pixel world.

- [x] World creation and append-only pixel storage.
- [x] Dense structure-of-arrays storage prototype.
- [x] Monotonic stable pixel IDs and lookup by ID.
- [x] Basic world inspection and pixel count.
- [ ] Chunk addressing and sparse allocation.
- [ ] Material registry and compact material identifiers.
- [ ] Safe removal, compaction, and documented ID lifetime semantics.
- [ ] Snapshot/restore and deterministic command application.
- [ ] Headless test harness and structured failure output.

**Exit criteria:** tests create, mutate, inspect, snapshot, and destroy worlds; storage invariants and memory accounting are tested.

## M2 — Motion and collision

**Goal:** make free physical elements behave as matter.

- [x] Minimal free-pixel semi-implicit Euler integration kernel.
- [x] Scalar world-step operation for free pixels under uniform acceleration.
- [ ] Collision and boundary handling.
- [ ] Movement, sliding, resting, and wake/sleep behavior.
- [ ] Material-dependent physical parameters.
- [ ] Deterministic reference scenarios for collision and contact.

**Exit criteria:** scenario tests verify trajectories and collision outcomes within declared tolerances; no performance claims without benchmark results.

## M3 — Structures and fracture

**Goal:** support connected matter and real structural failure.

- [ ] Connectivity and support representation.
- [ ] Load/support evaluation.
- [ ] Break thresholds and fracture events.
- [ ] Fragment creation and transition to free simulation.
- [ ] Tests for unsupported collapse and fragmentation.

**Exit criteria:** a structure loses support, fractures, and its fragments continue through the ordinary physical simulation path.

## M4 — Deformation and material interactions

**Goal:** broaden physical behavior without losing testability.

- [ ] Constraint-based deformation prototype.
- [ ] Breakable constraints and stable failure semantics.
- [ ] Heat transfer and thermal state.
- [ ] Burning, melting, freezing, and reaction framework.
- [ ] Conservation and stability tests.

**Exit criteria:** representative material and deformation scenarios pass correctness and stability tests.

## M5 — Fluids and large-world scheduling

**Goal:** support fluid-like behavior and scale active simulation.

- [ ] Water and gas simulation prototypes.
- [ ] Flow through gaps and interaction with solids.
- [ ] Active-region scheduling and sleeping chunks.
- [ ] Dirty-region propagation.
- [ ] Large-world stress fixtures.

**Exit criteria:** fluids respond to openings and obstacles; scheduler behavior is covered by deterministic tests.

## M6 — Rendering and SDK

**Goal:** make the engine usable by external applications.

- [ ] Derived render data and backend abstraction.
- [ ] First validated renderer integration.
- [ ] Public API and C ABI.
- [ ] Ownership, errors, thread safety, and ABI version policy.
- [ ] Minimal host-language integration example.

**Exit criteria:** an external non-Blood host can create a world, step simulation, inspect state, and render or consume output through documented interfaces.

## M7 — Performance backends

**Goal:** improve throughput based on evidence.

- [ ] Establish baseline benchmark suite and hardware reporting.
- [ ] Profile memory bandwidth, scheduling, collision, and structural workloads.
- [ ] SIMD implementation where justified.
- [ ] GPU compute prototype where justified and supported.
- [ ] Backend conformance and regression suite.

**Exit criteria:** published benchmark methodology and repeatable results; accelerated backends meet correctness criteria.

## M8 — Agent-native release

**Goal:** make engine workflows discoverable and safely operable by agents.

- [ ] MCP server with tools, resources, prompts, schemas, and tests.
- [ ] Stable CLI with machine-readable output and exit codes.
- [ ] Core skills for world building, simulation, debugging, profiling, and engine development.
- [ ] Headless verification workflows.
- [ ] Agent compatibility and security documentation.

**Exit criteria:** an agent can create or modify a supported project through documented interfaces, run validation, and receive actionable structured diagnostics.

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

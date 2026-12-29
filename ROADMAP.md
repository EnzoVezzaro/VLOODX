# Roadmap

This roadmap is staged around verifiable deliverables. It is not a promise that every listed capability already exists. The [complete engine platform plan](docs/ENGINE-PLATFORM-PLAN.md) contains the full capability catalogue, current implementation status, reference research and Blood module ownership.

## M0 — Toolchain and repository foundation
- [x] Pin Blood 0.0.26 and add CI for check, test, lint and build.
- [ ] Decide the repository license.
- [ ] Finalize coordinate, unit, timestep, error and determinism contracts.

## M1 — World core and identity
- [x] Bounded 2D and 3D world prototypes with stable voxel/pixel identity.
- [x] Dense SoA continuous-motion prototype.
- [x] Typed 24-material catalogue.
- [ ] Stable public handles, schema versioning, safe compaction and canonical snapshots.
- [x] Standalone 16³ sparse chunk prototype with stable cell IDs, quotas, dirty versions, sleep/wake and boundary tests.\n- [x] Deterministic active-chunk worklist with O(1) sleep/wake membership updates.\n- [ ] Integrate sparse storage into `voxel.World`, add chunk halos, memory accounting and deterministic cross-chunk updates.

## M2 — Motion and collision
- [x] Discrete cellular motion and limited continuous free-pixel contacts.
- [x] Experimental sparse granular solver with active-cell worklist, downward/diagonal motion, settled-cell sleep and neighbor wake-up.\n- [ ] General 3D collision manifolds, friction, resting contacts, collision filters and CCD.
- [ ] Deterministic mixed-world reference scenarios.

## M3 — Structures and deformation
- [x] Authored voxel bonds and connectivity-based support release.
- [ ] Rigid assemblies with mass, inertia and angular motion.
- [ ] Joints, constraints, sleeping/waking and solver islands.
- [ ] Stress/strain, deformable structures, crack propagation and fracture.

## M4 — Unified material physics
- [ ] Wire the shared material catalogue into applicable solvers.
- [ ] Declarative reaction registry with mass/species and energy ledgers.
- [ ] Coupled heat transfer, combustion, cooking, drying, phase change and decomposition.
- [ ] Typed exchange adapters across solids, fluids, gases and thermal domains.

## M5 — Fluids and atmosphere
- [x] Separate shallow-water, particle-fluid, CFD and atmospheric prototypes.
- [ ] Fluid-solid momentum exchange, wetting/porosity and coupled thermal effects.
- [ ] Clearly bounded model selection and conformance tests.

## M6 — Sparse worlds, scheduling and persistence
- [ ] Benchmark-selected sparse chunks, halo exchange and chunk lifecycle.
- [x] Fixed-step integer-nanosecond accumulator with bounded catch-up, interpolation remainder and dropped-time accounting (utility, not yet wired into every solver).\n- [ ] Integrate scheduler with solver stepping, active sets, dirty regions and wake propagation.
- [ ] Versioned save/load, snapshots, deltas, migration and deterministic replay.
- [ ] Seeded world generation and world streaming.

## M7 — Rendering and asset pipeline
- [x] Native snapshot presentation in local WebGL2/Canvas Matter Lab.
- [ ] Renderer-independent extraction, greedy/exposed-face meshers and chunk mesh cache.
- [ ] Smooth meshing and LOD as optional presentation paths.
- [ ] Volume ray traversal, occlusion acceleration, lighting and debug views.
- [ ] MagicaVoxel VOX, glTF and image-slice import/export with palette/hierarchy preservation.

## M8 — Performance backends
- [x] Scalar CPU baseline and measured workloads.\n- [x] Matched Blood/Rust sparse storage benchmark harness with deterministic state-parity checks; collect repeated platform-specific evidence before conclusions.
- [ ] Job graph with safe parallel chunk/island execution.
- [ ] SIMD where Blood/toolchain support and profiling justify it.
- [ ] GPU compute/render backend and scalar conformance suite.

## M9 — Developer SDK and agent tooling
- [x] Native CLI, bounded MCP foundation and initial skills.
- [ ] Stable versioned C ABI, host bindings, ownership and thread-safety rules.
- [ ] CLI for import, validate, simulate, inspect, benchmark, replay and package.
- [ ] Full MCP tool/resource/prompt coverage with authorization and resource limits.
- [ ] Headless CI fixtures, structured diagnostics and regression reports.

## M10 — Game/runtime layer
- [ ] Entity/component or archetype runtime and stable entity handles.
- [ ] Scenes, transforms, prefabs, events and gameplay command queue.
- [ ] Input, camera, character controllers, animation/rig hooks and navigation.
- [ ] Audio integration and spatial audio hooks.
- [ ] Sandboxed scripting/plugin boundary and public-SDK examples.

## M11 — Multiplayer and distributed worlds
- [ ] Server-authoritative world and validated destructive commands.
- [ ] Ownership leases and optional client prediction.
- [ ] Snapshot/delta replication, quantization, reconciliation and supported rollback.
- [ ] Interest management, chunk streaming and atomic assembly streaming.
- [ ] Network security, abuse limits and bandwidth/latency benchmarks.

## M12 — Studio, packaging and release
- [ ] Optional authoring Studio for worlds, materials, constraints and physics debugging.
- [ ] Reproducible project manifests, build/package CLI and content delivery.
- [ ] Desktop/mobile/server capability matrix and platform CI.
- [ ] Documentation, examples, migration policy and compatibility guarantees.

## Performance and completion policy

Candidate workloads include 100k, 1M and 10M active physical elements, with separate measurements for motion, collision, structures, fluids, chunk streaming, rendering and mixed scenes. Report hardware, compiler, build mode, timestep, dimensions, active fraction, backend, warm-up, repetitions and percentiles. Targets are not results.

A milestone is complete only when native Blood implementation, public contract, tests/invariants, runnable example, diagnostics and relevant measurements exist. A reference-engine feature, roadmap entry, screenshot or demo alone is not implementation evidence.

# Roadmap

Source snapshot reviewed: PR21 `693ce28` (development source, not a published stable release). This roadmap is staged around verifiable deliverables. It is not a promise that every listed capability already exists. The [complete engine platform plan](docs/ENGINE-PLATFORM-PLAN.md) contains the full capability catalogue, current implementation status, reference research and Blood module ownership.

## M0 — Toolchain and repository foundation
- [x] Pin Blood 0.0.26 and add CI for check, test, lint and build.
- [x] Adopt the MIT license.
- [ ] Finalize coordinate, unit, timestep, error and determinism contracts.

## M1 — World core and identity
- [x] Bounded 2D and 3D world prototypes with stable voxel/pixel identity.
- [x] Dense SoA continuous-motion prototype.
- [x] Typed 28-reference-material catalogue with solver-specific admission and 16 dry solid identities qualified against analytic gravity, physical scaling and exact Linux/M2 native checkpoint traces.
- [ ] Stable public handles, schema versioning, safe compaction and canonical snapshots.
- [x] Standalone 16³ sparse chunk prototype with stable cell IDs, quotas, dirty versions, sleep/wake and boundary tests.
- [x] Deterministic active-chunk worklist with O(1) sleep/wake membership updates.
- [x] Fully resident bounded consuming sparse→mixed bridge; native guarded mixed spatial paging of empty regions, isolated sleeping stone or strictly inactive floor-liquid pages.
- [ ] General live moving wet/thermal/rotating matter paging, durable region recovery and cross-chunk coupling.

## M2 — Motion and collision
- [x] Discrete cellular motion and limited continuous free-pixel contacts.
- [x] Experimental sparse granular solver with active-cell worklist, downward/diagonal motion, settled-cell sleep and neighbor wake-up.
- [x] Bounded axis-aligned dry/native mixed contact and owning/standalone dry oriented OBB manifolds and six-plane containment.
- [ ] Production arbitrary 3D contact, collision filters, CCD, broad physical qualification and coupled orientation.
- [x] Bounded deterministic mixed world reference scenarios, checkpoint-safe phase and material identities.
- [ ] Integrated arbitrary landscape and moving fluid/solid pressure coupling.

## M3 — Structures and deformation
- [x] Authored voxel bonds and connectivity-based support release.
- [x] Bounded native dry OBB body mass/inertia, quaternion poses and actual angular contacts.
- [ ] General rigid assemblies across authorities.
- [x] Bounded owning/standalone center/local-anchor links, angular cone constraints, caller-declared tensile connector retirement and native-only four-material small-strain axial bars.
- [ ] Large mixed constraint islands, production joint/material APIs and qualified generalized wake/sleep.
- [ ] Stress/strain, deformable structures, crack propagation and fracture.

## M4 — Unified material physics
- [x] Wire explicit admitted catalogue profiles and legacy bulk densities into bounded dry/mixed solvers.
- [ ] General calibrated constitutive response and wider material/phase admission.
- [ ] Declarative reaction registry with mass/species and energy ledgers.
- [x] Bounded mixed ordinary sensible heat, water/ice/vapor identity-preserving phase changes and retained soil moisture/drainage.
- [ ] General thermal/chemical and multicomponent material physics.
- [ ] Typed exchange adapters across solids, fluids, gases and thermal domains.

## M5 — Fluids and atmosphere
- [x] Separate shallow-water, particle-fluid, CFD and atmospheric prototypes.
- [x] Bounded actual mixed solid/liquid contacts, phase and moisture transport; separate conservative VOF/cut-cell simultaneous fluid/rigid velocity pressure stage.
- [ ] Owning mixed hydrostatic/float/sink qualification, moving geometry conservation, general atmosphere and fluid/solid exchanges.
- [ ] Clearly bounded model selection and conformance tests.

## M6 — Sparse worlds, scheduling and persistence
- [x] Bounded native sparse regions, halo and chunk/page lifecycle plus exact managed empty/inactive occupied mixed page handling.
- [ ] General active coupled spatial stream with region seams, safe durable host lease and memory bounds.
- [x] Exact rational native clocks with fractional/backlogged credit, rate-change atomicity and failed-tick refunds for owning world and stream APIs.
- [ ] Integrate scheduler with solver stepping, active sets, dirty regions and wake propagation.
- [x] Bounded native owning world and stream checkpoints, exact packet readback and deterministic same-source restore.
- [ ] Complete cross-version migration, supported-host durable recovery and production save policy.
- [ ] Seeded world generation and world streaming.

## M7 — Rendering and asset pipeline
- [x] Native Blood CPU framebuffer/depth/owner raster; Matter Lab Canvas only displays native packets. Fixed physical scale/clock separate from camera/viewport; opt-in dry material quality.
- [ ] Renderer-independent extraction, greedy/exposed-face meshers and chunk mesh cache.
- [ ] Smooth meshing and LOD as optional presentation paths.
- [ ] Volume ray traversal, occlusion acceleration, lighting and debug views.
- [ ] MagicaVoxel VOX, glTF and image-slice import/export with palette/hierarchy preservation.

## M8 — Performance backends
- [x] Scalar CPU baseline and measured workloads.
- [x] Matched Blood/Rust sparse storage benchmark harness with deterministic state-parity checks; collect repeated platform-specific evidence before conclusions.
- [x] Measured native Blood pooled raster stripes and exact solver-path locality optimizations.
- [ ] General job graph with safe parallel chunk/island execution.
- [x] Pinned Blood SoA and native SIMD proof with exact outputs and measured regressions; no automatic SIMD substitution.
- [ ] Integrate only target-verified SIMD/SoA paths with actual workload gains.
- [ ] GPU compute/render backend and scalar conformance suite.

## M9 — Developer SDK and agent tooling
- [x] Native headless 3D CLI, experimental C ABI 1, 16 scoped development MCP tools, installer/agent helper and skills.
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

Candidate workloads include 100k, 1M and 10M active physical elements, with separate measurements for motion, collision, structures, fluids, chunk streaming, rendering and mixed scenes. Report hardware, compiler, build mode, timestep, dimensions, active fraction, backend, warm-up, repetitions and percentiles. Targets are not results. Full-HD 60/120 and the ambitious 100× performance research objective must use identical physical workload, quality, hardware, camera, time and model semantics. The latest M2 six-fixture native p95 evidence meets the combined 16.667 ms budget, while sustained 5,120-element mixed median p95 18.511 ms still misses 8.333 ms. Separate actual display/capture delivery and full game workload from internal core transactions. No 100× claim. See [native evidence](docs/NATIVE-ASTRA-JACOBI-FILTER.md) and [landscape results](docs/NATIVE-WET-STRIPS.md).

A milestone is complete only when native Blood implementation, public contract, tests/invariants, runnable example, diagnostics and relevant measurements exist. A reference-engine feature, roadmap entry, screenshot or demo alone is not implementation evidence.

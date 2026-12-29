# Vloodx: complete engine capability and Blood implementation plan

Research checkpoint: 2026-12-29. This is an architecture/technique plan, not a claim of feature parity or a completed implementation.

## Product boundary

Vloodx is a reusable physical-pixel and voxel simulation engine for games and simulations. It is not a game template, a renderer-only voxel toolkit or a falling-sand toy. Physical world state is authoritative; meshes, editor views, gameplay presentation and network snapshots are derived.

Support both grid-native worlds (2D pixels, 3D voxels, sparse microcells) and hybrid continuous domains (particles, rigid assemblies, deformables, fluids and fields). Developers must be able to consume Vloodx through a stable SDK from a non-Blood host. Blood is the implementation language, not a requirement imposed on the game.

## Status vocabulary and current state

- **Implemented:** present in the repository and backed by tests or reproducible execution.
- **Partial:** a working prototype exists but general cases are not solved.
- **Planned:** target capability, not implemented.
- **Reference:** upstream technique studied; no Vloodx implementation implied.

| Subsystem | Current status | Evidence / missing scope |
|---|---|---|
| Blood 0.0.26 toolchain / CI | Implemented | Native check, test, lint, build and integration workflows. |
| 2D pixel world | Partial | Bounded grid, stable IDs, stone/sand/water-like movement and conservation tests. |
| Sparse granular solver | Partial | Native Blood cell-granular step with deterministic active-cell order, gravity/diagonal movement, settled-cell sleep and local neighbor wake-up; no continuous contact, fluid coupling or general granular friction model. |\n| 3D voxel world | Partial | Individually editable cells, authored bonds, connectivity support release and limited loose-cell motion. |
| Fine microcells | Partial | Sparse microcell prototype and Matter Lab microscope; not a general world storage backend. |
| Materials | Partial | 24 typed starter material definitions; not yet wired into every solver. |
| Continuous motion | Partial | SoA and uniform-grid collision prototype; limited contacts, not unified with grid solver. |
| Rigid bodies / constraints | Partial | Bonds and limited assembly translation; no general angular solver or joint system. |
| Deformables / fracture | Planned | No general stretch, bend, shear, strain or crack propagation. |
| Fluids / atmosphere | Partial | Separate shallow-water, particle-fluid, CFD and atmosphere prototypes; no complete coupled multiphase system. |
| Thermal / reactions | Partial | Thermal experiments and material metadata; no complete coupled reaction lifecycle. |
| Rendering | Partial | WebGL2/Canvas Matter Lab derived from native snapshots; not a production renderer. |
| Fixed-step scheduler | Partial | Integer-nanosecond accumulator, bounded catch-up, interpolation remainder and dropped-time accounting; not yet wired into every solver. |\n| Chunk storage / streaming | Partial | New native 16³ sparse storage prototype has stable IDs, allocation quotas, dirty versions and explicit sleep/wake; it is not yet the authoritative storage for `voxel.World`; it now exposes a stable sorted active-chunk worklist but has no paging, halos or streaming. |
| Game runtime | Planned | No complete entity/component runtime, scenes, input, animation, audio or navigation. |
| Asset pipeline | Planned | No production VOX/glTF/image-slice import, asset registry or packaging. |
| Multiplayer | Planned | No authoritative replication, rollback, prediction or interest management. |
| SDK / C ABI | Planned | No stable external ABI. |
| Persistence / replay | Partial | Recorded raster replay exists; canonical save files, snapshots and deterministic command replay remain open. |
| CLI / MCP / skills | Partial | Native CLI and bounded MCP foundation; not complete API coverage. |
| SIMD / GPU / parallel jobs | Partial/planned | Scalar CPU baselines and measurements exist; production accelerated backends do not. |

## Capability target

### World and storage
- 2D pixel grids, 3D voxel grids, sparse microcells, continuous particles and field domains.
- Sparse chunks with benchmark-selected dimensions; distinguish storage chunks, generation regions and render chunks.
- Palette-compressed material IDs, optional per-cell channels, stable public handles and generation counters.
- Dense hot working sets for active regions and sparse backing storage for large worlds.
- Dirty cell/region/chunk versions, active-cell indices, sleeping chunks, halo/ghost cells and deterministic boundary exchange.
- Chunk lifecycle: absent, requested, generating, resident, active, sleeping, dirty, saving, unloading, failed.
- Versioned snapshots, deltas, checkpoints, save/load, migration and corruption detection.

### Physics and material systems
- Free particles; static, kinematic and dynamic bodies; rigid assemblies; deformable structures; fluids and fields.
- Translation, rotation, angular momentum, contact manifolds, friction, restitution, adhesion, buoyancy, drag and constraints.
- Broadphase spatial hash/grid, sweep-and-prune or BVH as workloads justify; specialized narrowphase for voxel/body, particle and fluid contacts.
- CCD for fast movers, stable resting contacts, bounded solver iterations and explicit collision filters.
- Constraints: fixed, hinge, slider, spring, rope, weld, motor, distance and soft-body constraints.
- Structural graph: bonds, supports, load paths, strain/stress estimates, break thresholds, crack propagation and fragment-island extraction.
- Materials with solid, granular, liquid, gas and reaction states; transitions preserve mass and account for energy.
- Heat transfer, heat capacity, conductivity, latent heat, combustion, oxidation, cooking, drying, freezing, melting, vaporization, corrosion and decomposition.
- Distinct fluid models: cellular liquids, particle fluids, shallow-water terrain flow, incompressible grid fluids and gases. Every solver declares its assumptions and limits.
- Explosions as real impulses, pressure/heat sources and world-state changes—not canned destruction animations.
- Conservation ledgers for mass/species, momentum, energy and water content, with explicit boundary sources/sinks.

### Scheduling and performance
- Fixed-step deterministic reference mode with bounded real-time catch-up.
- Adaptive substeps / solver islands: difficult high-speed or high-strain assemblies receive finer steps; stable islands can run slower.
- Sleep/wake with hysteresis and explicit wake reasons.
- Job graph with read/write sets, safe barriers and staged boundary commits.
- Deterministic reductions/order when replay or lockstep requires it.
- Scalar CPU as correctness oracle. SIMD, parallel and GPU backends must pass the same conformance suite.
- Profile memory bandwidth, active-set construction, broadphase, narrowphase, solver iterations, chunk IO, mesh extraction and GPU execution separately.

### Rendering and presentation
- Immutable render snapshots and renderer-independent extraction.
- Exposed-face and greedy meshers, mesh cache and chunk-local rebuild.
- Optional smooth terrain via marching cubes / dual contouring / Transvoxel-style LOD; preserve blocky voxel art as a first-class path.
- Volume ray traversal for volumetric assets with occupancy/occlusion acceleration structures.
- Palette/material lookup, texture arrays, vertex colors, baked/dynamic AO, shadows, reflections, fog, emissive materials and water surfaces.
- LOD for geometry, material detail, simulation rate and replication, with hysteresis.
- Render interpolation between physics snapshots; presentation never mutates physical state.
- Debug views for contacts, constraints, stress, velocity, temperature, materials, chunks and profiler counters.

### Game/runtime systems
- Entity/component or archetype runtime with stable IDs and explicit ownership.
- Scene lifecycle, transforms, parenting, prefabs/blueprints, tags, layers and event bus.
- Camera, input mapping, timers, animation, skeletal/rig hooks, IK and character controllers.
- Raycasts, overlap queries, triggers, collision filters and navigation/pathfinding.
- Audio source/listener, spatial audio and event hooks.
- UI integration hooks without coupling UI frameworks into the core.
- Sandboxed scripting/plugin boundary with versioned APIs and capability permissions.
- Deterministic command/event API for gameplay, tools, replay and network authority.

### Assets and world generation
- Seeded procedural worlds, biomes, caves, erosion, vegetation and structures.
- MagicaVoxel VOX, glTF, image slices, heightmaps, point clouds and documented Vloodx packages.
- Preserve transforms, palette, hierarchy, object groups and metadata where supported.
- Separate authored visual materials from physical material definitions.
- Asset registry, content hashes, dependency graph, streaming and hot reload.
- Audit all formats, datasets and bundled assets for licensing.

### Multiplayer / distribution
- Server-authoritative mode by default; optional client prediction for responsiveness.
- Ownership leases, authority transfer, relevance/interest management and bandwidth budgets.
- Chunk streaming, atomic assembly streaming, persistent regions and per-client visibility.
- Snapshot/delta replication, quantization, interpolation, prediction and rollback/reconciliation.
- Deterministic command logs and server validation for destructive edits.
- Distributed simulation only where boundaries, ownership and determinism are explicit.

### Developer tooling
- Stable C ABI and host bindings; opaque handles, versioned POD structs, explicit buffer lengths and stable error codes.
- CLI for import, validate, simulate, inspect, benchmark, replay, bake and package; structured JSON and stable exit codes.
- Optional Studio/editor for world authoring, materials, physics debugging, profiling and packaging.
- MCP tools/resources/prompts with read-only defaults, explicit mutation authorization and resource limits.
- Agent skills for world building, materials, structures, fluids, rendering, runtime, networking, profiling, debugging and tests.
- Headless CI, deterministic fixtures, conservation assertions, fuzz/property tests and performance regression reports.

## Lessons from reference engines

| Reference | Adopt | Restrictions / adaptation |
|---|---|---|
| **Roblox** | Assemblies, constraints, adaptive timesteps, sleep, network ownership, instance streaming, parallel task boundaries and creator APIs. | Proprietary: documentation-only. Reimplement independently. Keep server authority and security explicit; don't blindly trust clients. |
| **Unity** | Data-oriented/archetype storage, chunk iteration, job dependencies, fixed-step simulation, render/physics separation, profiling and editor/import workflows. | Proprietary runtime: architecture reference only. No Unity runtime or C# dependency in Vloodx. |
| **Luanti** | Mapblock storage, map/sector abstraction, compact node records, persistent worlds, client/server split, content registration and modding. | LGPL-2.1-or-later: reference-only under current permissive-core policy unless licensing is explicitly approved. Benchmark chunk sizes rather than copying 16³ blindly. |
| **Teardown** | Independent object-local voxel volumes, voxel-aware collision, volumetric destruction, GPU volume ray traversal and CPU/GPU division; SIMD and multithreading for hot paths. | Proprietary: public technical interviews only, no source/assets copying. |
| **Godot Voxel Tools** | Editable paged volumes, storage channels, multiple meshers, smooth LOD, terrain streaming and instancing. | MIT repository license; audit exact commit, files, dependencies and assets. Do not port Godot scene/editor integration. |

### Upstream research links

**Roblox**
- https://create.roblox.com/docs/physics
- https://create.roblox.com/docs/physics/adaptive-timestepping
- https://create.roblox.com/docs/physics/network-ownership
- https://create.roblox.com/docs/scripting/multithreading
- https://create.roblox.com/docs/workspace/streaming

**Unity**
- https://docs.unity3d.com/Manual/com.unity.entities.html
- https://docs.unity3d.com/Manual/physics-optimization-cpu.html
- https://docs.unity3d.com/Manual/job-system-jobs.html

**Luanti**
- https://docs.luanti.org/for-engine-devs/structure/
- https://docs.luanti.org/for-engine-devs/basic-data-structures/
- https://api.luanti.org/map-terminology-and-coordinates/
- https://docs.luanti.org/for-creators/licensing/

**Teardown**
- https://80.lv/articles/teardown-developer-breaks-down-multiplayer-and-voxel-destruction-tech
- https://www.gamedeveloper.com/design/how-beautiful-voxels-laid-the-way-for-i-teardown-i-s-heist-y-framework
- https://www.voxagon.se/

**Godot Voxel Tools**
- https://github.com/Zylann/godot_voxel
- https://github.com/Zylann/godot_voxel/blob/master/LICENSE.md

## Native Blood module ownership

These are module boundaries, not instructions to create empty files. Add code only when behavior and tests are ready.

| Concern | Intended Blood ownership |
|---|---|
| Core IDs, units, math, errors | `src/core/` |
| Existing 2D/3D world facade | `src/world.blood`, `src/voxel.blood` |
| Sparse chunks / halo / paging | `src/chunks.blood` |
| Fine cells | existing `src/microcells.blood` |
| Material registry / schema | existing `src/materials.blood` |
| Spatial hash, raycast, sweep, overlap | `src/spatial.blood` |
| Contact manifolds / CCD / filters | `src/collision.blood` |
| Joints / constraints | `src/constraints.blood` |
| Rigid islands / angular motion / sleep | `src/rigid.blood` |
| Deformation / strain / fracture | `src/deformable.blood` |
| Thermal / reactions | existing thermal modules plus `src/reactions.blood` |
| Fluids | existing hydrodynamics, particle-fluid, CFD and atmosphere modules with typed exchange adapters |
| Fixed-step / work graph / wake | `src/scheduler.blood` |
| Render snapshots / meshers / LOD | `src/render/` |
| Entities / scenes / gameplay commands | `src/runtime/` |
| Asset import / content hashes | `src/assets/` |
| Save / replay / migration | `src/persistence/` |
| Authority / replication / prediction | `src/network/` |
| Public API / C ABI | `src/api/`, `include/vloodx/` |
| Agent interfaces | existing `agent/mcp/`, `agent/skills/` |

Avoid duplicate solvers and premature separately-versioned packages. One clear owner per behavior; public handles must not expose internal array indices or chunk pointers.

See [ALTERNATIVE-ENGINE-COMPARISON.md](ALTERNATIVE-ENGINE-COMPARISON.md) for the practical Godot + Voxel Tools + Jolt alternative, Luanti and Unity trade-offs.\n\n## First scheduler and active-region milestone\n\n`src/scheduler.blood` provides a fixed-step integer-nanosecond accumulator, bounded catch-up, interpolation remainder and explicit discarded-wall-time accounting. `src/chunks.blood` now maintains an O(1) active-chunk membership index and returns a deterministic key-sorted coordinate snapshot. These are tested utilities; the scheduler is not yet driving the existing dense voxel/rigid/fluid solvers, and adaptive 60/120/240 Hz solver islands are not implemented.\n\n## First native/non-Blood benchmark baseline\n\n`src/chunks.blood` is the first standalone Blood sparse chunk store. `benchmarks/reference/rust_sparse_voxels.rs` is a deliberately matched Rust reference kernel. Both run the same 128×128×64, 16³-chunk allocation, query, edit and checksum workload. CI compares final occupancy/chunk counts and deterministic checksums before reporting timing ratios. This is a language/runtime microbenchmark only: it is not yet a comparison against a complete alternative game engine, a physics-fidelity benchmark, or a GPU benchmark. See `benchmarks/README.md`.\n\n## World-step contract

The eventual full world step should have explicit phases:

1. Apply ordered, bounded and authorized commands.
2. Update chunk residency and active regions.
3. Propagate wake events and construct solver islands.
4. Sample forces, fields, materials and boundary conditions.
5. Integrate predicted motion with fixed base timestep and selected substeps.
6. Generate broadphase candidates and narrowphase contacts.
7. Solve contacts, joints, structural constraints and fluid-solid exchange.
8. Commit motion, material transitions and reaction products.
9. Update connectivity, fracture, chunk dirtiness and derived-field versions.
10. Emit immutable events/diagnostics for render, gameplay, persistence and replication.

Roblox-inspired assembly scheduling and Unity-inspired jobs must never introduce untracked write races. Scalar deterministic execution remains the conformance reference.

## Public SDK / C ABI contract

Do not expose Blood-specific generic types, internal Vec arrays, allocators or storage pointers. Use opaque world/scene handles, versioned POD structs, explicit lengths, documented ownership/release pairs, stable error codes, thread-safety rules and capability queries.

Minimum API families: world create/destroy; pixel/voxel edit/query; materials and constraints; force/impulse and command batches; fixed stepping; raycast/overlap/contact queries; snapshots/replay/state hashes; render extraction/events; runtime entities; version/ABI/backend capability queries.

## Source-port checklist

Before translating upstream source:
1. Pin exact repository commit SHA.
2. Verify license for that commit and each file/submodule.
3. Record source file, algorithm, Blood destination and modifications.
4. Preserve copyright, license and NOTICE obligations.
5. Exclude proprietary, GPL/AGPL and all-rights-reserved sources unless the owner explicitly approves a compatible licensing change.
6. Add independent tests, golden fixtures, invariant checks and benchmarks.
7. Document semantic differences and known limitations.

## Next implementation order

1. General sparse chunk store, lifecycle, dirty versions and benchmark-selected dimensions.
2. Fixed-step scheduler, active sets, sleeping/waking and deterministic chunk boundaries.
3. Rigid islands, angular motion, constraints and robust voxel-aware contacts/CCD.
4. Couple materials and existing thermal/fluid solvers through mass/energy/momentum ledgers.
5. Deformable structures and physical fracture.
6. Render extraction, mesh caching, LOD and asset import.
7. Public C ABI, runtime systems and examples.
8. Multiplayer authority, replication, prediction and streaming.
9. Optional Studio and production packaging.

## Acceptance rule

A capability is complete only when a native Blood implementation, public contract, edge-case tests, invariants, runnable example, diagnostics and (when performance-sensitive) reproducible measurements exist. A matrix entry, design doc, screenshot or demo alone is not implementation evidence.

# Vloodx integration and repository review — 2026-12-30

> Review snapshot: `main` at `5a914092991f7a6c8bfb723ed883c1069e22499b` (2026-12-30). This document is a source-and-evidence review, not a claim that every line was manually audited or that the complete test suite was rerun in this review environment.

## Executive assessment

Vloodx is a substantial experimental native physical-world codebase, but it is not yet a production-complete universal matter engine or a complete game engine. Its components are integrated through a growing set of native APIs and explicitly bounded transitions. They do not yet form one unrestricted, continuously coupled world authority for every material, solver, region, and body representation.

The current release posture should remain **experimental / pre-alpha**. Do not promote the API or physics scope to stable based on the number of modules, tests, or benchmark fixtures.

## Review scope and method

Reviewed the current default-branch tree and commit metadata; package and dependency manifest; core entrypoints and representative world, voxel, SDK, scheduler, material, fluid, thermal, and coupled-solver modules; CI, release, and distribution workflows; the validation script; architecture, acceptance, production-readiness, and release-gate documentation; and recent merged/open PR metadata.

Repository snapshot:
- Default branch: `main`
- Reviewed HEAD: `5a914092991f7a6c8bfb723ed883c1069e22499b`
- Package version: `0.8.1`
- Pinned Blood toolchain: `0.0.26`
- Tree: 911 tracked files; 261 under `src/`; 100 under `scripts/`; 150 under `benchmarks/`; 289 under `docs/`.
- Open PR at review time: #52, a draft WebGPU world experiment.
- Recent merged work includes #54 (v0.8.1 preparation), #55 (distribution namespace correction), #56 (Tidefall SDK benchmark), and #57 (optional LZ4 checkpoint compression).

This review did not execute Blood compilation, native tests, packaging, browser tests, or target-hardware benchmarks. Results quoted from repository evidence are identified as checked-in claims/records, not newly reproduced results.

## Integration findings

### 1. Build and dependency configuration

Positive findings:
- `package.blood` pins the project to Blood 0.0.26 and declares the executable entrypoint, capabilities, FFI symbols, and Blood dependencies.
- `scripts/validate.sh` is a broad, fail-fast validation entrypoint. It checks the compiler, source, tests and lint; builds the CLI and MCP server; runs MCP, engine acceptance, material, physics, checkpoint, region, SDK, rendering and scientific-property verifiers; and builds additional benchmark/runtime targets.
- `.github/workflows/ci.yml` installs the pinned Blood toolchain and runs that validation script on Ubuntu 24.04 for pushes and pull requests.
- Distribution CI separately rebuilds the hosted WebAssembly engine and checks that the committed artifact matches the rebuild, then exercises hosted Lab flows.

Risks and gaps:
- The validation script is comprehensive but this review did not run it. A green historical CI run is evidence for that exact commit/run, not for uncommitted local changes or every supported host.
- The release workflow currently has only the Linux x64 package target; its macOS packaging matrix entry is explicitly paused. Do not claim a current macOS release artifact from the workflow configuration.
- Toolchain pinning is good, but reproducibility still depends on external action availability, dependency resolution, platform-specific FFI/linker behavior, and the exact release artifact being tested.

### 2. World authority and subsystem integration

The codebase contains several distinct world models and solver authorities: grid/voxel, sparse/chunk/region, mixed solid-liquid, oriented rigid bodies, particle fluids, shallow-water, thermal, and specialized VOF/pressure research modules.

The top-level voxel world composes or transitions into several of these authorities. That is meaningful integration, but it is not equivalent to all domains sharing one general-purpose solver. The code and current production-readiness record explicitly retain bounded modes, admission checks, and unsupported transitions.

Important remaining integration work:
- Define one stable public world/capability contract with consistent units and per-world capability discovery.
- Make stable identity, mass, momentum, energy, enthalpy, and clock semantics explicit at every representation and region transition.
- Qualify active interacting fluid/solid/thermal matter across region boundaries, rather than only inactive pages or bounded resident bridges.
- Integrate general oriented contacts and deformable constraints into the same streamed mixed authority.
- Define deterministic ordering and failure/rollback semantics for every multi-subsystem tick and migration.
- Keep rendering, capture, camera, and readback strictly downstream of authoritative physical state.

### 3. Materials and scientific claims

The repository has real material profiles and multiple physical models, plus extensive verification scripts and benchmark fixtures. However, material catalogue presence does not establish that every material has a calibrated constitutive law or is supported by every solver.

The source itself labels some models as bounded references or illustrative systems. For example, the standalone thermal-elements module documents fixed-step, approximate phase-equilibrium assumptions and explicitly excludes steam transport, pressure buildup, expansion, soil hydrology, combustion, and ignition. The particle-fluid module explicitly describes itself as a scalar visual/game-physics reference rather than validated incompressible CFD.

Required work:
- Publish a solver-by-material support matrix with explicit unsupported combinations.
- Separate calibrated/validated physical laws from game-oriented approximations and research prototypes.
- Keep conservation ledgers and analytical convergence tests for each admitted coupled path.
- Do not describe bounded water/ice/vapor transitions as general gas CFD or general multiphase fluid simulation.
- Do not describe isolated hydrostatic fixtures as general buoyancy: the current production-readiness record says the nine-case general mixed-world hydrostatic tank qualification failed its settling/height criteria on both recorded hosts.

### 4. Persistence, regions, and lifecycle

Checkpoint schemas, compression, stable IDs, managed handles, region residency, and restart tests are substantial strengths.

Remaining gaps documented by the project include:
- General active mixed-fluid paging and halo exchange across occupied regions.
- Durable host-side two-phase persistence and crash/recovery guarantees.
- Broad resource quotas covering process-level allocations, frame history, host buffers, and all independent contexts.
- Long-running multiworld resource and memory qualification.
- Fully general atomic migration across wet, oriented, bonded, constrained, and deformable states.

LZ4 checkpoint compression is optional and should remain lossless; compression benchmarks do not establish complete persistence/recovery guarantees.

### 5. Public API, SDK, MCP, and consumers

The repository has a native C ABI, CLI, MCP server, SDK consumers, and Tidefall as a public SDK example. These are important integration surfaces.

They remain experimental until the project completes:
- Versioned ABI/API freeze and compatibility policy.
- Capability discovery scoped to each world and operation, not only global module availability.
- Full lifecycle, error, buffer-size, invalid-input, threading, and allocation-failure contracts.
- Independent consumer tests across every advertised OS/architecture and C/C++ integration.
- Documentation generated or checked against the actual exported symbols and runtime behavior.

Tidefall is a useful SDK consumer/benchmark, not evidence that Vloodx already ships a full game runtime.

### 6. GPU and performance

The WebGPU work remains an open draft (#52). GPU parity and performance must be evaluated on actual supported GPU hardware; software rasterization/emulation results cannot establish GPU acceleration.

The checked-in production-readiness evidence continues to identify:
- Sustained dense mixed-world p95 misses against the 120 Hz budget in recorded workloads.
- A separate high-zoom rendering performance regression/workload not covered by ordinary frame budgets.
- General mixed-world hydrostatics as unqualified.
- GPU/product-host options and independent game-runtime integration as open.

Use matched hardware, identical physical and visual workloads, repeat runs, raw logs, and exact source/binary digests. Keep offscreen raster throughput, model tick rate, external capture rate, and actual display refresh as separate metrics.

### 7. Game-engine completeness

Vloodx currently provides engine and SDK primitives plus demos/consumers. It does not yet provide a complete general-purpose game runtime. The project still needs a coherent, supported layer for scene/entity lifecycle, input, animation, audio, navigation, scripting, asset import/management, editor tooling, save-game UX, networking/multiplayer, and production deployment.

These are a distinct product layer from the physical solver. They should not be represented as implemented merely because Tidefall can move a character and edit the voxel world.

## Prioritized action list

| Priority | Work | Exit evidence |
|---|---|---|
| P0 | Unified owning-world contract | Cross-domain identity, units, clock, conservation, deterministic transitions and rollback tests |
| P0 | General coupled mixed world | Active fluid/solid/thermal/region interactions with analytical and seeded conservation tests |
| P0 | Hydrostatic and moving-body qualification | General tank, floating/sinking, moving-body and boundary tests pass on supported hosts |
| P0 | API/ABI and resource contract | Versioned public ABI, per-world capabilities, lifecycle/error/buffer/thread and process-budget tests |
| P1 | General fracture and deformation | Structural support loss, fragment bodies, contact, elastic/plastic response and repeatable energy/momentum accounting |
| P1 | Material/reaction model coverage | Explicit material/solver matrix; calibrated heat, phase, combustion and gas models with documented limits |
| P1 | GPU qualification | Real-hardware parity, correctness, performance, fallback, memory and device-loss tests |
| P1 | Sustained performance | 60/120 Hz gates on representative long-duration mixed scenes and high-zoom rendering |
| P2 | Production distribution | Linux and macOS artifacts as advertised, install/upgrade/uninstall, checksums, provenance and independent consumer smoke tests |
| P2 | Game runtime | Supported scene, input, animation, audio, assets, scripting, navigation, editor and networking layers |

## Recommended acceptance policy

1. Keep pre-alpha status until the release gate is explicitly satisfied.
2. Treat each bounded solver capability as a separately admitted feature; reject unsupported combinations clearly and atomically.
3. Require exact-candidate CI, target-hardware evidence, raw benchmark logs, and artifact checksums for release claims.
4. Keep the current production gate fail-closed. A report generator or passing isolated fixture must not automatically certify a release.
5. Maintain this review as a dated snapshot and refresh it whenever the default-branch head changes materially.

## Conclusion

The project is integrated enough to expose meaningful native worlds through SDK, CLI, MCP, and public examples. It is not yet integrated enough to claim one unrestricted physical world across all materials and solver authorities, and it is not a complete game engine.

The most important next engineering milestone is not another isolated solver. It is a demonstrably unified owning world with explicit capability contracts, conserved transfers, active cross-region coupling, and reproducible end-to-end acceptance evidence.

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

This review began as a source-and-evidence audit. After the initial document was opened, exact-commit CI was run on the PR head (`45c2edd219875fbc109a11107708f357a37bd7e0`) with Blood 0.0.26. The reproduced CI evidence is recorded in the end-to-end validation section below. This remains a bounded CI-host validation, not a manual audit of every source line or a qualification on every target OS/GPU.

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


## End-to-end validation executed on the PR commit

The following GitHub Actions runs all checked out the exact PR head commit
`45c2edd219875fbc109a11107708f357a37bd7e0` from
`docs/integration-audit-2026-12-30`. All three runs completed with conclusion
`success` on 2026-12-30. The pinned Blood toolchain installation completed
successfully in the native and Linux package jobs.

| Run | Result | What was actually exercised |
|---|---|---|
| [Native validation](https://github.com/EnzoVezzaro/vloodx/actions/runs/52794670526) | PASS | `scripts/validate.sh`: compiler check/test/lint, CLI and MCP builds, SDK, material and physics verifiers, checkpoints, region/residency, rendering, scientific properties, weather, microcells, rigid bodies, environment and raster benchmarks. |
| [Linux package + WebAssembly](https://github.com/EnzoVezzaro/vloodx/actions/runs/52794670534) | PASS | Linux x64 SDK/agent-tools/distribution build and package checksum/install checks; WebAssembly rebuild equality, hosted worker, water refill, shallow-pool worker/Lab handlers, and display transport. |
| [Blood/Rust benchmark](https://github.com/EnzoVezzaro/vloodx/actions/runs/52794670538) | PASS | Native Blood tests, sparse and granular benchmark executables, deterministic parity checks, and benchmark artifact upload. |

### Verified integration paths from the native validation log

The native validation log contains successful end-to-end checks for:
- Native C SDK ↔ MCP exact snapshots, stable IDs, framebuffer owner/RGB parity, and checkpoint continuation.
- CLI ↔ MCP world parity for dense grid, water/sand, mixed soil/water phase changes, body resize, invalid requests, and restore behavior.
- Water/ice/water transitions retaining identity, mass and enthalpy; water/ice/vapor/condensation paths and mass ledgers.
- Mixed soil, steel, quartz, liquid, heat, contacts, and checkpoint state; all 28 catalogue views agree across C/MCP interfaces.
- Native collision and thermal fixtures with measured mass and energy residuals.
- Sparse pages, seams/halos, sleep/wake, region plans, region durability, fresh-process restart and exact continuation.
- Oriented rigid bodies, angular state, pins, connectors, XPBD constraints, and checkpoint parity across C/MCP.
- Rendering and readback parity, stable ownership, depth-aware picking, worker synchronization, and proof that rendering does not advance physics.
- Weather modes, rainfall, wind effects, shallow-water flow, microcell grain settling, and environmental benchmarks.
- Managed SDK resource lifecycle, allocation rollback, quotas, wrong-thread rejection, and independent context ownership.

The log also explicitly reports:
`SKIP real Codex CLI registration: client not installed; native stdio lifecycle passed.`
Therefore native MCP stdio lifecycle is tested, but registration against an installed real Codex CLI was not tested in this run.

### What these green runs establish

They establish that the pinned toolchain can build and test the exact PR commit on the available Linux CI host, that the native validation script completed, that the Linux package can be built and staged/installed in the tested flow, and that the listed C/MCP/CLI/WebAssembly integration fixtures passed.

They do **not** establish:
- Every advertised material has a calibrated physical model or is supported by every solver.
- Every possible combination of fluid, solid, gas, thermal, oriented, deformable, and region state is supported.
- General CFD, combustion, fracture, or universal multiphase behavior.
- macOS packaging/runtime correctness, physical GPU acceleration, or performance on other hardware.
- Real Codex CLI registration (explicitly skipped because the client was not installed).
- A full game runtime or production release readiness.

The CI log also contains non-blocking cache-path warnings and Node.js action deprecation warnings. They did not fail the workflows, but should be cleaned up in CI maintenance.

### Revised validation verdict

**The tested Linux-native integration paths are materially stronger than the initial source-only review could establish.** In particular, the native C SDK, MCP, CLI, mixed material/thermal fixtures, checkpoint/region flows, and rendering boundary have actual passing cross-interface evidence. The earlier broad statement that these authorities were not demonstrated to work together needs this qualification: several bounded cross-authority paths are demonstrated and tested. The remaining limitation is generality and coverage of all combinations, not an absence of integration.

Keep the project experimental/pre-alpha, but base the next gap analysis on the explicit unsupported combinations and unqualified target environments above—not on an assumption that the existing native integration is merely disconnected.


## Performance analysis — exact PR head benchmark

A fresh benchmark workflow completed successfully on the updated PR head
`7151998c6e3ba0637c10ca937ba67b288bab32c9` (Blood 0.0.26, Rust 1.101.0,
Ubuntu 24.04 x86_64 Azure runner). Each implementation had five fresh-world
samples. Both workloads passed deterministic final-state/checksum parity.
Raw results are attached to [workflow run 52795456177](https://github.com/EnzoVezzaro/vloodx/actions/runs/52795456177),
artifact `vloodx-blood-rust-sparse-benchmark` (artifact ID 18259346817).

### Sparse storage, 128×128×64 logical world

16³ chunks, 512-chunk cap, deterministic 18% fill, 500,000 random reads,
50,000 edit attempts, full-volume checksum. Final state matched exactly:
188,799 occupied cells, 256 active/allocated chunks, matching query and
world checksums.

| Phase | Blood median | Rust median | Interpretation |
|---|---:|---:|---|
| Build/fill | 13.294 ms | 27.783 ms | Blood 2.09× faster (52.1% less time) |
| 50k edits | 8.404 ms | 7.089 ms | Rust 18.5% faster |
| 500k random reads | 4.512 ms | 1.863 ms | Rust 2.42× faster |
| Full-volume scan/checksum | 9.300 ms | 5.953 ms | Rust 56.2% faster |

Peak process RSS: Blood 35,916 KiB; Rust 26,804 KiB. Blood used 34.0% more
peak resident memory in this workload. This is process RSS, not per-cell
payload or allocator-independent memory.

### Sparse granular solver, 32×32×128 world

Fixed floor and 16×16×8 sand pile; one warm-up tick and 100 measured ticks,
five fresh worlds. Final occupied/active/move/scan counts and checksum matched.

| Metric | Blood median | Rust median | Blood advantage |
|---|---:|---:|---:|
| Median step | 0.694 ms | 0.872 ms | 20.4% |
| p95 step | 0.726 ms | 0.895 ms | 18.9% |
| p99 step | 0.787 ms | 0.996 ms | 20.9% |
| Total 100 steps | 70.173 ms | 87.622 ms | 19.9% |

Peak RSS: Blood 3,608 KiB; Rust 3,712 KiB (about 2.8% lower for Blood).

### Native engine performance limits already measured in the repository

The above are microbenchmarks, not whole-engine performance. Existing
same-hardware native FHD evidence in
[`docs/NATIVE-RENDER-PERFORMANCE.md`](NATIVE-RENDER-PERFORMANCE.md)
records this 60-tick, 1920×1080, LOD8 scene matrix:

| Scene | Solver p95 | Raster p95 | Combined p95 | 60 FPS gate |
|---|---:|---:|---:|---|
| Fountain | 0.24 ms | 5.95 ms | 6.18 ms | Pass |
| Coast | 5.50 ms | 8.54 ms | 13.70 ms | Pass |
| Highlands | 7.34 ms | 7.79 ms | 14.62 ms | Pass |
| Archipelago | 6.55 ms | 10.36 ms | 16.676 ms | Fail, narrowly |
| Spillway | 0.79 ms | 7.97 ms | 8.64 ms | Pass |
| Dry Highlands, 215,448 bodies | 5.35 ms | 32.04 ms | 37.22 ms | Fail |

A subsequent exact raster specialization in that evidence reduced Dry Highlands
median raster from 30.93 ms to 18.92 ms and combined p95 from 37.22 ms to
25.42 ms, preserving physical state and visual detail; it still misses the
16.67 ms 60 FPS combined budget. The fixed-camera high-zoom M2 study reports
all 240 moving-camera transactions above the 8.33 ms 120 Hz budget, while a
separate warm fixed-camera trace passes. These are different workloads and
must not be conflated.

The dense coupled pressure profile also measured about 1,013 ms in pressure
plus first mixed-contact work over 60 ticks of a 5,120-element fixture;
that stage is the largest scalar solver component. A fused/reuse optimization
improved matched M2 median p50 by 9.3% and p95 by 6.2%, but the complete
dense world remained below real-time physical throughput.

### Performance verdict and next work

1. **Keep the granular Blood path:** it is measurably faster than its matched
   Rust reference in this bounded cellular solver and preserves exact parity.
2. **Optimize sparse lookup/edit/scan and memory:** the current sparse storage
   comparison shows Blood's main weakness in random reads, edits, full scans,
   and peak RSS. Profile cache locality, chunk index lookup, allocator cost,
   and scan strategy before changing representation.
3. **Prioritize raster cost for large scenes:** the 215,448-body dry scene is
   render-bound, not solver-bound. Profile cold/high-zoom body binning and
   material/optics work; retain exact RGB/depth/owner parity.
4. **Profile dense pressure/contact separately:** do not infer that the
   granular result predicts pressure-fluid performance. Preserve all physical
   iterations and conservation while reducing repeated neighbor construction.
5. **Repeat on the target M2 and dedicated Linux hardware:** these new
   cross-language results are one shared Azure runner, five samples, no
   confidence intervals. Do not claim a universal Blood-versus-Rust ranking.

The updated-head benchmark run is green. At the time this section was written,
the updated-head native validation and distribution/package workflows were
still running; their earlier green runs were on the previous PR head
`45c2edd219875fbc109a11107708f357a37bd7e0`. Do not treat the newer
native/package workflows as passed until GitHub reports their final success.


## Historical PR reconciliation and validated improvement backlog

This section reconciles the performance and integration observations above against
the subsequent merged pull requests reviewed on 2026-12-30. It supersedes any
earlier wording that could imply these improvements had not yet been attempted.
A merged PR is evidence that a change landed; the measurements below are the
evidence for the specific workloads reported by that PR. Neither alone proves
that every related workload is solved.

### Already addressed or materially improved

| Area | Historical PR evidence | Current assessment |
|---|---|---|
| Owning-world sparse halo reads | [#47](https://github.com/EnzoVezzaro/vloodx/pull/47): direct single-sample sparse halo reads; reported SDK median speedup 25.11× and MCP 2.67×. MCP p95 for the 64-repeat workload fell from 13.136 ms to 5.111 ms. | **Resolved for the measured SDK/MCP halo-query path.** Do not reopen this as a generic missing optimization. The independent raw chunk-store random-read benchmark below remains slower than Rust and is a different code path. |
| Renderer intermediate buffers/copies | [#50](https://github.com/EnzoVezzaro/vloodx/pull/50): direct writes into caller-owned output buffers; reported FHD public C ABI median reductions of 22.4–30.2%, with p95/p99 improvements and exact RGB/depth/identity parity over 240 frames. | **Materially improved.** #50 is the merged integrated successor; [#46](https://github.com/EnzoVezzaro/vloodx/pull/46) did not merge independently. Large-scene and high-zoom tails still need their own workload gates. |
| Perspective projection/raster path | [#49](https://github.com/EnzoVezzaro/vloodx/pull/49): indexed perspective projection and DDA; reported 10.7% coast median improvement in the 640×360 workload and about 2% in the active-water case. [#51](https://github.com/EnzoVezzaro/vloodx/pull/51) subsequently audited perspective correctness. | **Improved, with correctness work landed.** These results do not establish that all FHD/high-zoom scenes meet 60 or 120 FPS. |
| Dense pressure/contact allocation churn | [#14](https://github.com/EnzoVezzaro/vloodx/pull/14) and [#15](https://github.com/EnzoVezzaro/vloodx/pull/15): reuse and solver-path improvements. #15 reduced aggregate allocations from 498,556 to 39,733 and allocated bytes from 5.614 GB to 1.527 GB over the recorded 600-step M2 trace. Its p95 changed only from 23.529 ms to 23.290 ms. | **Allocation pressure materially improved; latency bottleneck not solved.** The measured p95 remains above both the 16.67 ms 60 Hz and 8.33 ms 120 Hz budgets. Do not repeat allocation-reduction work without a new profile showing remaining churn. |
| Checkpoint compression | [#57](https://github.com/EnzoVezzaro/vloodx/pull/57): optional lossless LZ4 checkpoint compression; reported encode around 30→10 ms and decode around 17→7 ms. | **Resolved for the measured checkpoint encode/decode workload.** This is persistence-path performance, not simulation throughput or proof of lower global process RSS. |

### Partially addressed; retain as targeted follow-up work

- **Large-scene raster performance:** the native FHD evidence records Dry Highlands
  (215,448 bodies) improving from 37.22 ms combined p95 to 25.42 ms after exact
  raster specialization. That is a substantial improvement, but it still misses
  the 16.67 ms 60 FPS frame budget. Keep the large-scene render target open.
- **Moving-camera high zoom:** the recorded M2 study still has all 240
  moving-camera transactions above the 8.33 ms 120 Hz budget. A separate warm
  fixed-camera trace passes. Treat these as distinct workloads; the fixed-camera
  pass does not close the moving-camera issue.
- **Dense pressure/contact latency:** solver reuse and allocation work landed,
  but the recorded dense coupled workload remains above real-time budgets.
  Further work must be driven by a fresh stage-level profile, not a re-run of
  already merged allocation changes.
- **Sparse storage performance and memory:** #47 addresses owning-world halo
  reads, but the separate Blood/Rust microbenchmark still reports Blood random
  reads at 4.512 ms vs Rust 1.863 ms, full scan/checksum at 9.300 ms vs
  5.953 ms, edits at 8.404 ms vs 7.089 ms, and peak RSS 35,916 KiB vs
  26,804 KiB. These are not contradictory: they measure different interfaces
  and operations. Retain raw chunk-store lookup/scan/RSS as a distinct target.
- **GPU acceleration:** [#52](https://github.com/EnzoVezzaro/vloodx/pull/52)
  remains a draft/open WebGPU experiment in the reviewed snapshot. Software
  renderer results are not hardware-GPU qualification. Do not claim GPU
  acceleration until supported physical devices pass parity and performance tests.

### Revised gap status

| Previous observation | Reconciled status | Next action |
|---|---|---|
| Sparse SDK/MCP halo query latency | Resolved on the measured path by #47 | Regression guard only; do not duplicate optimization |
| Renderer copies/intermediate output buffers | Materially improved by #50 | Preserve parity; target only remaining measured tails |
| Perspective/DDA renderer work | Improved by #49; correctness audited by #51 | Keep scene-specific frame-budget tests |
| Solver allocation churn | Materially improved by #15 | Profile latency separately |
| Checkpoint encode/decode cost | Improved by #57 | Keep lossless round-trip and restart tests |
| Large-scene rendering | Partially improved | Reduce 25.42 ms combined p95 below 16.67 ms on the same workload |
| Moving-camera high-zoom 120 Hz | Open | Optimize camera transaction and cold/high-zoom path |
| Dense pressure/contact throughput | Open | Fresh profile, then one bottleneck-specific change at a time |
| Raw sparse random-read/scan/RSS | Open, separate from #47 | Improve locality/index/scan/memory only with matched parity benchmarks |
| Physical GPU qualification | Open | Real hardware, parity, device-loss/fallback and frame-time evidence |

### Improvement-series protocol

Future performance work recorded in this PR must follow the same evidence contract:

1. **Baseline first:** record exact base commit, toolchain, host/OS/CPU/GPU,
   build flags, fixture dimensions, seed, warm-up, sample count, and raw output.
2. **One hypothesis per change:** use a profile to identify the dominant stage;
   avoid bundling unrelated optimizations that obscure causality.
3. **Matched comparison:** run baseline and candidate with the same workload,
   repeat count, machine, and measurement method. Report median, p95, p99,
   throughput, and peak RSS where relevant—not only the best run.
4. **Correctness gate:** require deterministic state/checksum parity where
   applicable, plus the relevant physical invariants (mass, momentum, energy,
   enthalpy, identity, contact/constraint state) and rendering RGB/depth/owner
   parity where applicable.
5. **Regression gate:** run the targeted tests and the repository validation
   workflow. Record failures and skipped environments explicitly.
6. **Accept only measured wins:** add a result to the validated-improvements
   log only when the candidate beats the baseline beyond normal run noise and
   all correctness gates pass. If it does not, record it as neutral/regressed
   and do not present it as an improvement.
7. **Land and re-measure:** merge only after review/CI; then rerun or verify the
   merged commit and add the final commit SHA, workflow links, and artifact/raw
   log location here.

For each accepted item, append a dated entry with: problem, hypothesis, code
paths changed, baseline/candidate commit, workload, environment, sample count,
before/after metrics, correctness results, CI runs, and remaining limitations.
Keep this PR as the audit/evidence index; implementation changes belong in
focused code PRs linked from the log.

### Initial validated-improvement series

The already merged PRs above form the historical baseline. The next experiments
should be new, narrowly scoped PRs in this order:

1. **Dense pressure/contact:** profile the current main branch by solver stage
   and allocation/neighbor-build cost; establish a fresh baseline before coding.
2. **Large-scene raster:** profile the 215,448-body scene and moving-camera
   high-zoom path separately; preserve the existing exact output parity gate.
3. **Raw sparse storage:** isolate random lookup, edit, scan, and RSS costs from
   owning-world halo APIs; compare candidate data structures with identical
   checksums and occupancy.
4. **GPU path:** only after a real supported GPU runner/device is available;
   compare against CPU on identical state and output fixtures.

No new performance claim is made by this backlog section. It records the
historical PR reconciliation and defines the acceptance method for the next
series; new improvements will be added only after measured candidate results
and correctness/CI evidence exist.


## Addendum — latest dense-pressure evidence and first profiling-series PR

The historical reconciliation above is further refined by the integrated native
qualification recorded in [PR #14](https://github.com/EnzoVezzaro/vloodx/pull/14)
and the sustained-indexing work in
[PR #15](https://github.com/EnzoVezzaro/vloodx/pull/15). In particular, the
older #15 p95 comparison (23.529→23.290 ms) is not the latest short-run
pressure result and must not be used as the sole current baseline.

### Dense pressure: what is already implemented

- The native pressure path already has bounded reusable Jacobi scratch and
  compact ordered adjacency/neighbor storage. The current
  `src/particle_fluid.blood` contains `NeighborGraph` with row offsets and
  compact u16 parcel indices; its sorted rows preserve scalar summation order.
  **Do not implement this proposal again.**
- The exact pressure-neighbor buffer has already improved the measured
  5,120-element, 60-tick workload. On M2, three matched pairs report median
  p50 10.060→8.828 ms and median p95 14.532→13.329 ms, with identical
  snapshot/checkpoint hashes, zero mass residual and energy residual
  5.2333e-5 J. On the recorded Linux x86_64 run, median p95 fell
  32.460→22.657 ms. This is a material improvement, but it does not meet the
  8.33 ms 120 Hz model-step budget.
- A separate experimental single-scenario PGO/LTO build reports M2 p95 values
  12.056, 11.754 and 11.657 ms for the short 60-tick fixture, with exact
  legacy state/checkpoint and conservation. The recorded profile covers only
  249 live functions and leaves 26/94 units unprofiled; the portable default
  remains unchanged. Treat this as an experiment, not a shipped default or
  proof of sustained 120 Hz.

### The real remaining pressure problem: sustained evolution

The existing raw M2 600-tick trace
[`m2-native-dense-600-tick-2026-12-29.json`](../benchmarks/results/m2-native-dense-600-tick-2026-12-29.json)
contains three sequential 600-tick runs of the same evolving 5,120-element
water/solid fixture on a MacBook Pro M2 16 GB, model clock 120 Hz, without
rendering:

| Run | p50 | p95 | p99 | Ticks ≤16.67 ms | Ticks ≤8.33 ms |
|---|---:|---:|---:|---:|---:|
| 1 | 21.691 ms | 23.095 ms | 24.298 ms | 77/600 | 21/600 |
| 2 | 21.383 ms | 30.654 ms | 38.147 ms | 40/600 | 12/600 |
| 3 | 21.083 ms | 23.498 ms | 24.446 ms | 84/600 | 28/600 |

All three runs retained the same final state and complete checkpoint hashes,
zero mass residual, energy residual 7.3314e-5 J, 10,726,705 fluid contacts and
6,177,421 thermal contacts. The variability and worsening tails are precisely
why a short 60-tick microbenchmark is insufficient. This sustained workload
does not meet a 60 Hz per-tick budget, let alone 120 Hz.

### First series step: instrument the sustained workload before changing physics

[PR #59](https://github.com/EnzoVezzaro/vloodx/pull/59) adds a dedicated
Blood 0.0.26 workflow and an explicit instrumented entrypoint for the existing
600-tick exact-state fixture. It records per-tick phase timings, outer
unattributed time, p50/p95/p99, 60/120 Hz budget counts, allocation/copy
counters, and raw JSON. It fails closed on the pinned final state/checkpoint,
contact counts and conservation values.

This first PR is profiling infrastructure, **not an optimization**. The GitHub
Ubuntu runner is for phase attribution and regression detection only; target
M2 performance claims still require matched M2 runs. Once the workflow
identifies the dominant current phase, the first implementation PR should
change one bottleneck only, preserve the four Jacobi iterations and all
participants, and pass the same 600-tick state/checkpoint/conservation gate
before its before/after evidence is added here.


## Performance north star: pursue structural 10×–100× opportunities

The long-term ambition is to keep finding and validating large acceleration
opportunities across VLOODX—not to stop after incremental improvements. A
10×–100× result is a target for investigation, not a claim or a promise that
every subsystem can achieve it. Large gains are most likely when an algorithm
or representation removes repeated work, improves locality, reduces
synchronization, or avoids evaluating inactive state.

### Optimization principles

1. **Measure the work, not just the function.** Attribute end-to-end frame/tick
   time to simulation, neighbor construction, pressure, phase transitions,
   thermal transport, region streaming, checkpointing, rendering, and host/API
   overhead.
2. **Search for algorithmic leverage first.** Before micro-optimizing arithmetic,
   test whether work can be made incremental, spatially local, sparse,
   hierarchical, batched, fused, cached with correct invalidation, or skipped
   when state is unchanged.
3. **Exploit temporal coherence safely.** Reuse stable topology, active sets,
   contact candidates, dirty regions, and render data when validity can be
   proven. Invalidation must be explicit and covered by adversarial tests.
4. **Separate simulation from presentation.** Rendering, camera movement,
   readback, and diagnostics must not trigger unnecessary physics work or
   serialize independent pipelines.
5. **Scale by active work.** Track cost against active cells/particles/contacts
   as well as total world size. A sparse world should not pay dense-world costs.
6. **Parallelize only after profiling.** Measure partitioning, scheduling,
   synchronization, memory bandwidth and determinism costs. Parallel code that
   merely moves the bottleneck or changes physical results is not a win.
7. **Preserve scientific behavior.** No speedup is accepted by silently
   reducing solver iterations, dropping participants, weakening conservation,
   changing collision semantics, or lowering output quality. Any approximation
   must be an explicit, separately qualified accuracy/performance mode.

### Cross-engine optimization map

| Subsystem | High-leverage opportunities to investigate | Required evidence |
|---|---|---|
| Dense fluids and pressure | Incremental neighbor topology; cell-linked or hierarchical search; reuse of stable pair sets; local pressure updates; SIMD-friendly SoA; fused passes where dependency-safe | Per-stage profile, exact state/checkpoint parity, mass/energy residuals, convergence and stability |
| Sparse voxel/chunk storage | Better hash/index layout; compact hot/cold data; active-chunk iteration; batched queries/edits; cache-aware scans; allocator and page-residency reduction | Lookup/edit/scan throughput, occupancy scaling, peak RSS, checksums and boundary/halo parity |
| Thermal and phase changes | Dirty-frontier propagation; local material-row specialization; event-driven updates where physically valid; reuse of conductivity/material data | Energy ledger, phase identity, latent heat and cross-boundary tests |
| Rigid bodies and contacts | Broadphase hierarchy; persistent contact manifolds; swept bounds; island decomposition; warm starts with deterministic ordering | Contact/constraint parity, penetration and energy drift, dense and sparse scaling |
| Granular and deformable matter | Active-frontier scheduling; chunk-local updates; conflict-free batches; material-specific kernels | Exact deterministic fixture results, settling/compaction behavior, conservation |
| Rendering and camera | Visibility/occlusion culling; tile/strip raster work; incremental invalidation; lower-copy output; asynchronous readback; camera-space cache reuse | RGB/depth/owner parity, p50/p95/p99 at 720p/FHD/4K, cold and moving-camera traces |
| Regions and streaming | Demand-driven activation; hierarchical residency; batched cross-region exchange; asynchronous persistence; avoiding global scans | Seam/halo continuity, restart/replay, bounded memory and latency under churn |
| Checkpoints and replay | Incremental/delta snapshots; deduplicated immutable pages; parallel codec work; zero-copy serialization where safe | Byte-exact/lossless restore, continuation parity, encode/decode latency and peak memory |
| Runtime, SDK and MCP | Batch APIs; fewer boundary crossings; caller-owned buffers; amortized validation; reduced copying and allocation | End-to-end application latency, lifecycle/rollback tests, stable IDs and API parity |

### Benchmark ladder and targets

Use several workload scales so an optimization cannot win only on a toy fixture:

- **Kernel:** isolated operation and data-structure cost.
- **Subsystem:** representative dense, sparse, boundary-heavy and worst-case fixture.
- **World:** multi-material, multi-region 600+ tick evolution.
- **End-to-end:** physics + render + camera + API/streaming, with realistic
  resolution and interaction.
- **Sustained:** long-running workloads that expose thermal/cache/allocator
  drift and p95/p99 regressions.

For each subsystem, maintain its own baseline and budgets. The current reference
budgets remain 16.67 ms per tick/frame for 60 Hz and 8.33 ms for 120 Hz; they
must be measured end-to-end as well as per-stage. Track throughput per active
element, memory per active element, scaling curves, p50/p95/p99 and worst-case
tails. A 100× kernel speedup is not an engine-level 100× improvement unless
the complete workload benefits.

### How a 100× claim is accepted

A claimed 100× acceleration must name the exact operation and workload, show
matched before/after runs on the same hardware and toolchain, publish raw
samples and scaling curves, and pass all relevant correctness gates. Report
whether the gain is kernel-only, subsystem-level or end-to-end. Include any
trade-offs (memory, startup, accuracy, energy, determinism, device dependence).
Where no 100× opportunity is found, record the measured ceiling and move to the
next bottleneck rather than distorting the benchmark.

### Ongoing discovery loop

After each accepted improvement:

1. Re-profile the full representative workload; the bottleneck may have moved.
2. Inspect flamegraphs/counters and source paths for newly dominant costs.
3. Search the repository's existing benchmark history and merged PRs before
   proposing a change; mark solved paths as regression guards.
4. Create one focused experiment and compare against a reproducible baseline.
5. Add only validated results to this audit, then repeat across the next
   highest-impact subsystem.

This is an ongoing engineering objective, not a finite optimization checklist.
The engine is not considered "fast enough" merely because one benchmark passes;
the goal is scalable physical simulation and rendering with explicit, preserved
correctness.


### First instrumented CI profile result — 2026-12-30

The first run of the new 600-tick profile completed successfully on GitHub
Actions Ubuntu 24.04 x86_64 with Blood 0.0.26:

- Candidate: `087a7b41a84f7d1c98694cd76b7727365a220e1a`
- Workload: 1,025 solids + 4,095 liquid parcels, 600 ticks.
- Whole tick: p50 **19.238 ms**, p95 **22.351 ms**, p99 **22.784 ms**.
- Tick budget: 99/600 under 16.67 ms (60 Hz); 17/600 under 8.33 ms (120 Hz).
- Phase p50/p95: gravity + solid support **1.830/2.105 ms**; liquid pressure
  **9.284/9.515 ms**; mixed coupling **5.600/6.429 ms**; thermal + phase
  **2.172/4.451 ms**; diagnostics **0.219/0.233 ms**. Vapor + moisture was
  zero for this fixture.
- Heap allocations: **23,217**; allocated bytes: **969,249,348**; buffer copies: **0**.
- Correctness gate: PASS — exact pinned final-state and checkpoint hashes,
  10,726,705 water contacts, 6,177,421 thermal contacts, zero mass residual,
  energy residual 7.33137130737e-5 J.
- Workflow: [run 52803986242](https://github.com/EnzoVezzaro/vloodx/actions/runs/52803986242).
  Raw profile artifact: [dense-mixed-pressure-profile](https://github.com/EnzoVezzaro/vloodx/actions/runs/52803986242/artifacts/18263141209).

**Interpretation:** on this CI host and instrumented workload, liquid pressure
is the largest measured phase by p50, followed by mixed coupling. This is the
first actionable profiling result, not yet a code-speedup claim. The run is
not a matched M2 comparison; use it to choose and validate the next experiment,
then confirm any claimed device-level gain on matched M2 runs. The workflow,
native validation, language comparison and distribution checks all completed
successfully for this candidate.

# Vloodx

**Vloodx is a reusable physical-pixel and voxel simulation engine.**

It treats pixels and voxels as physical matter: independently addressable elements that can move, collide, deform, connect, fracture, flow, burn, melt and interact with fields and forces. Vloodx is infrastructure for developers building games, interactive worlds and physical simulations—not a game template or a falling-sand toy.

> **Current status:** experimental native Blood 0.0.26 scalar CPU engine. The repository contains discrete 2D and 3D world cores, a continuous-motion SoA prototype, separate fluid/thermal/atmospheric experiments, a 24-material catalogue, native CLI/MCP integration and a browser Matter Lab using native snapshots. A standalone sparse chunk-storage prototype now exists, but it is not yet integrated into the authoritative voxel world. General chunk streaming, a complete coupled physics solver, production renderer, full game runtime, multiplayer replication, stable C ABI and production SIMD/GPU backends are not implemented. See the [complete engine plan](docs/ENGINE-PLATFORM-PLAN.md).

## Principles

- **Physical state is authoritative.** Rendering, editor views and network presentation are derived.
- **Pixels are matter.** Cells can move, collide, connect, deform, separate and transition between simulation modes.
- **Volume matters.** Destruction changes real world data, not just a surface mesh or canned animation.
- **One engine, multiple solver models.** Grid cells, particles, rigid islands, deformables, fluids and fields coexist through explicit adapters.
- **Performance is measured.** Scalar CPU is the correctness reference; SIMD, threads and GPU backends require profiling and conformance tests.
- **Developer-first.** Games integrate through a stable SDK and C ABI without being written in Blood.
- **Agent-native.** CLI, MCP, skills, diagnostics and verifiable workflows are first-class.

## What exists today

- Native Blood 0.0.26 toolchain, CI, tests and validation scripts.
- Bounded 2D world with stable pixel identity and deterministic cellular motion.
- Bounded 3D voxel world with individually editable cells, authored bonds, support connectivity and limited loose-cell motion.
- Sparse fine-microcell prototype and local Matter Lab.\n- Standalone 16³ sparse chunk store with quotas, stable cell IDs, dirty versions, deterministic active-chunk worklists and sleep/wake state; integration into the current voxel world remains in progress.\n- Experimental sparse granular solver with deterministic active-cell scheduling, downward/diagonal movement, settled-cell sleep and neighbor wake-up; not yet a general rigid/deformable/fluid solver.\n- Fixed-step scheduler utility with bounded catch-up and explicit dropped-time accounting; not yet wired into every solver.\n- Matched Blood/Rust storage benchmark with deterministic parity assertions.
- Separate continuous free-pixel SoA/collision prototype.
- Typed 24-material catalogue; not yet wired into every solver.
- Independent hydrodynamics, particle-fluid, incompressible CFD, atmosphere and thermal experiments; not yet one coupled multiphase solver.
- Native CLI and bounded MCP workflows; WebGL2/Canvas Matter Lab presentation is derived from native snapshots.

These are foundations, not claims of full engine parity. The [capability matrix and architecture plan](docs/ENGINE-PLATFORM-PLAN.md) labels implemented, partial and planned systems.

## Reference-engine research

The architecture learns from Roblox's assemblies, constraints, adaptive timesteps, sleep, streaming and network ownership; Unity's data-oriented storage and job scheduling; Luanti's chunked world/content model; Teardown's object-local volumetric destruction; and Godot Voxel Tools' editable paged terrain, meshers and LOD. Proprietary engines are documentation-only references. Open-source source ports require exact commit and license audits.

Read the [complete engine capability and Blood implementation plan](docs/ENGINE-PLATFORM-PLAN.md), [non-Blood alternative-engine comparison](docs/ALTERNATIVE-ENGINE-COMPARISON.md), [Roadmap](ROADMAP.md), [physics playbook](docs/physics/ENGINE-PLAYBOOK.md), [material contract](docs/physics/MATERIAL-CONTRACT.md) and [open-source port plan](docs/physics/PORTING-PLAN.md).

## Build and validate

With Blood 0.0.26 installed:

```sh
blood --version
./scripts/validate.sh
./build/vloodx doctor
./build/vloodx simulate 48 32 120
```

Optional native benchmark:

```sh
blood build vloodx.benchmark.main --release -o build/vloodx-bench
./build/vloodx-bench
```

## Cross-language benchmarks\n\nThe CI compares both sparse storage and the granular solver against matched Rust reference kernels. See [benchmark methodology](benchmarks/README.md).\n\n## Cross-language storage benchmark\n\nRun the native Blood and Rust reference workloads and verify identical final state with:\n\n```sh\nblood build vloodx.chunks_benchmark.main --release -o build/vloodx-chunks-bench\n./build/vloodx-chunks-bench > build/blood-sparse.json\nrustc --edition=2021 -C opt-level=3 benchmarks/reference/rust_sparse_voxels.rs -o build/rust-sparse-voxels\n./build/rust-sparse-voxels > build/rust-sparse.json\npython3 scripts/compare_sparse_benchmarks.py build/blood-sparse.json build/rust-sparse.json\n```\n\nSee [benchmark methodology and limitations](benchmarks/README.md).\n\n## Interactive Matter Lab

Run `./scripts/validate.sh`, then `python3 studio/serve.py --port 4193` and open http://127.0.0.1:4193/. The lab supports native scenarios, pixel/voxel edits, support collapse, effects, fine microcells, surface extraction, camera controls and native snapshot inspection. It is a local development lab, not a production editor or multiplayer runtime.

See [Matter Lab contract](docs/VOXEL-LAB.md), [benchmarks](benchmarks/README.md) and [visual target](docs/VISUAL-TARGET.md).

## Agent-native development

- [Agent integration](agent/README.md)
- [MCP architecture](agent/mcp/README.md)
- [Skills catalog](agent/skills/README.md)
- [Engine architecture skill](agent/skills/vloodx-engine-architecture/SKILL.md)
- [Agent workflows](agent/workflows/README.md)

## Repository map

- `physics.blood` — continuous free-pixel integration kernel and SoA prototype.
- `src/` — native world, voxel, sparse chunk storage, scheduler, material, fluid, thermal, environment, CLI, MCP, tests and benchmarks.\n- `benchmarks/reference/` — matched non-Blood reference kernels for cross-language comparison.
- `studio/` — local Matter Lab presentation and interaction host.
- `scripts/` — reproducible validation and integration tests.
- `agent/` — MCP documentation, skills and workflows.
- `docs/` — architecture, physics contracts, decisions and developer guides.

New modules should be added alongside a working implementation and tests, never as empty placeholders.

## License

No project license has been selected yet. MIT and Apache-2.0 are under consideration. No license grant should be inferred until a LICENSE file is committed.

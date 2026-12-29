# Instructions for coding agents

## Project identity

Vloodx is a reusable physical-pixel and voxel simulation engine. It is not a game, a game-specific framework, or a visual falling-sand toy. Keep physical world state, public SDK and agent integration independent and reusable.

## Native implementation boundary

All simulation, authoritative storage, contact/constraint solvers, thermal/material laws, native rasterization, public engine bindings, and local stdio MCP operations must be implemented in Blood. External adapters may forward requests, present or capture native pixels, and exercise public contracts, but must not compute an alternate simulation or modify physical state outside the native API. The physical clock and geometry are independent of framebuffer resolution and external recording cadence.

GPU world exception ([GPU-WORLD.md](docs/GPU-WORLD.md)): for worlds Blood accepts for the GPU, matter transport, rigid parts and the raster run as WGSL kernels in `studio/gpu/`, executing a dispatch plan, camera and edits that Blood writes. The host binding only moves Blood's bytes and records its dispatches. Blood remains the reference: every GPU kernel needs a parity measurement against the native engine, and a world law without a kernel must be refused by name, never approximated silently.

## Non-negotiable engineering rules

1. Do not claim a feature, backend, platform, benchmark or toolchain works without executable evidence.
2. Do not invent Blood syntax, compiler commands, package APIs or dependency versions. Verify against the pinned toolchain and repository patterns.
3. Read [ENGINE-PLATFORM-PLAN.md](docs/ENGINE-PLATFORM-PLAN.md) and [ROADMAP.md](ROADMAP.md) before foundational changes.
4. Keep simulation state authoritative and rendering derived.
5. Prefer data-oriented designs, but measure before fixing memory layouts, chunk dimensions or solver rates.
6. Keep public API/ABI boundaries independent from internal storage.
7. Treat determinism, units, tolerances, ownership and concurrency as explicit contracts.
8. Do not create empty placeholder modules or duplicate existing solvers.
9. Add tests with behavior changes and benchmarks for performance-sensitive changes.
10. Update docs, MCP schemas, skills and capability status when public behavior changes.

## Working procedure

Before editing: inspect repository state and relevant source; identify the owning subsystem and public contract; check tests and conventions; audit upstream provenance and license; record assumptions that cannot yet be verified.

After editing: run narrow tests then full validation; report exact commands and outcomes; distinguish passed, failed, skipped and unavailable checks; include benchmark environment/methodology; update agent-facing interfaces together with public behavior.

## Simulation quality

For physics changes, consider timestep sensitivity, numerical stability, tunneling, contact edge cases, material/mode transitions, identity after split/merge/deletion/compaction, conservation or intentional dissipation, deterministic replay and worst-case memory/scheduling behavior. A visual demo is not a substitute for tests.

## Agent and MCP safety

Use supported Vloodx APIs. Read-only inspection should be the default. Mutations must be scoped, validated and authorized. Do not expose unrestricted native code execution or raw memory editing through MCP. Apply resource limits to simulation and profiling operations.

## Pull request checklist

- [ ] Scope and design rationale are clear.
- [ ] Tests cover changed behavior.
- [ ] Relevant validation commands and results are recorded.
- [ ] No unsupported claims or invented toolchain steps.
- [ ] Public API/ABI changes are versioned and documented.
- [ ] MCP schemas, skills and workflows are updated where relevant.
- [ ] Security, licensing and resource implications are considered.

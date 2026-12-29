---
name: vloodx-engine-architecture
description: Plan and implement Vloodx engine subsystems in native Blood using verified references, clear module ownership and measurable acceptance criteria.
---

# Vloodx engine architecture

## Identity

Vloodx is a reusable physical-pixel and voxel simulation engine, not a game template or renderer-only toolkit. The physical world is authoritative. Host applications should be able to use the public SDK without being written in Blood.

## Before changing architecture

1. Read `AGENTS.md`, `docs/ENGINE-PLATFORM-PLAN.md` and `ROADMAP.md`.
2. Inspect existing source and tests; do not create a duplicate solver.
3. Identify the owning layer: core, world, simulation, presentation, runtime, integration or distribution.
4. Verify Blood syntax and APIs against the pinned compiler and current source patterns.
5. Audit upstream licenses at exact commit and file level.

## Implementation rules

- Keep physical state authoritative; rendering is derived.
- Keep public handles stable across compaction and chunk paging.
- Separate material identity from simulation mode and body type.
- Declare units, coordinate spaces, timestep, ownership and error behavior.
- Preserve mass/species, momentum and energy, or record explicit sources/sinks.
- Define identity lineage for split, merge, phase change and reaction.
- Use scalar deterministic execution as the correctness reference.
- Declare job read/write sets and synchronization; stage shared-boundary writes.
- Add boundary/adversarial tests, invariants and deterministic replay fixtures.
- Benchmark with hardware, compiler, build mode, workload, warm-up, repetitions and percentiles.
- Never claim feature parity from a visual demo.

## Reference policy

- Roblox, Unity and Teardown: proprietary; public documentation/interviews only.
- Luanti: LGPL-2.1-or-later; reference-only unless licensing is explicitly approved.
- Godot Voxel Tools: MIT candidate; pin exact commit and preserve notices before source translation.
- Other projects: audit dependencies, assets and per-file licenses, not only the repository badge.

## Completion checklist

A subsystem is ready only when native Blood implementation, API/ownership contract, tests/invariants, runnable example, diagnostics and appropriate benchmarks exist. Update the capability matrix and roadmap. Update CLI/MCP/skills whenever public workflows change.

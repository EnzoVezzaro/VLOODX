# Instructions for coding agents

## Project identity

Vloodx is a reusable physical-pixel simulation engine. It is not a game, a game-specific framework, or a visual falling-sand toy. Keep the physical world model, public SDK, and agent integration as independent reusable infrastructure.

## Non-negotiable engineering rules

1. Do not claim a feature, backend, platform, benchmark, or toolchain works without executable evidence.
2. Do not invent Blood syntax, compiler commands, package APIs, or dependency versions. Verify against the checked-in toolchain and compiler.
3. Read [ARCHITECTURE.md](ARCHITECTURE.md) and [ROADMAP.md](ROADMAP.md) before making foundational changes.
4. Keep simulation state authoritative and rendering derived.
5. Prefer data-oriented designs, but measure before fixing memory layouts or chunk dimensions.
6. Keep public API and ABI boundaries independent from internal storage.
7. Treat deterministic behavior, numeric tolerances, ownership, and concurrency as explicit contracts.
8. Do not add empty placeholder directories or speculative backend implementations.
9. Add tests with behavior changes. Add benchmark fixtures when changing performance-sensitive paths.
10. Update docs, MCP schemas, and skills when public behavior or workflows change.

## Working procedure

Before editing:
- inspect repository state and relevant source;
- identify the owning subsystem and public contract;
- check existing tests and conventions;
- state assumptions that cannot yet be verified.

After editing:
- run the narrowest relevant tests, then broader validation;
- report exact commands and outcomes;
- distinguish passed, failed, skipped, and unavailable checks;
- include benchmark environment and methodology for performance claims;
- update documentation and agent-facing interfaces together.

## Toolchain verification

The repository is initially documenting architecture. The Blood compiler version and command-line workflow must be established from the current upstream toolchain and local environment before writing source files or CI scripts. Do not copy an old dependency pin from another project without checking compatibility.

## Simulation quality

For physics changes, consider:
- timestep sensitivity and numerical stability;
- collision edge cases and tunneling;
- material and mode transitions;
- identity/ownership after split, merge, deletion, or compaction;
- conservation or intentional dissipation;
- deterministic replay;
- worst-case memory and scheduling behavior.

A visual demo is not a substitute for tests.

## Agent and MCP safety

Use supported Vloodx APIs. Read-only inspection should be the default. Mutations must be scoped, validated, and authorized. Do not expose unrestricted native code execution or raw memory editing through MCP. Apply resource limits to simulation and profiling operations.

## Pull request checklist

- [ ] Scope and design rationale are clear.
- [ ] Tests cover changed behavior.
- [ ] Relevant validation commands and results are recorded.
- [ ] No unsupported claims or invented toolchain steps.
- [ ] Public API/ABI changes are versioned and documented.
- [ ] MCP schemas, skills, and workflows are updated where relevant.
- [ ] Security and resource implications are considered.

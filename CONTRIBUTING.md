# Contributing

Thanks for helping build Vloodx, a reusable physical-pixel simulation engine.

## Before opening a change

1. Read [README.md](README.md), [ARCHITECTURE.md](ARCHITECTURE.md), and [AGENTS.md](AGENTS.md).
2. Check the [roadmap](ROADMAP.md) and existing issues/changes to avoid duplicating work.
3. For foundational design changes, explain alternatives and trade-offs before locking an implementation.
4. Do not assume the Blood compiler version or build commands; use the verified toolchain instructions once established.

## Engineering expectations

- Keep changes focused and reviewable.
- Prefer clear contracts over premature abstraction.
- Add tests for behavior and edge cases.
- Keep simulation state separate from rendering state.
- Document units, timestep assumptions, tolerances, and determinism where relevant.
- Measure performance changes with repeatable workloads and report the environment.
- Avoid claiming support for untested platforms or backends.
- Update SDK, MCP schemas, skills, and documentation together when public workflows change.

## Physics changes

A physics pull request should describe the model, numerical assumptions, boundary conditions, and expected invariants. Include deterministic scenarios for important behavior and regression tests for discovered failures.

## Agent-facing changes

MCP tools and CLI commands must have typed inputs, structured outputs, stable error categories, bounded execution, and tests. Skills should teach workflows and validation, not merely enumerate commands. Never expose arbitrary native execution as a convenience feature.

## Pull request description

Include:
- problem and intended outcome;
- design summary and alternatives considered;
- changed interfaces and compatibility impact;
- tests and exact commands run;
- benchmark method and results, if applicable;
- known limitations and follow-up work.

## Licensing

Do not copy third-party code or assets into the repository without checking their license and attribution requirements. The project license is not yet selected; contributors should not assume a license grant until the owner commits one.

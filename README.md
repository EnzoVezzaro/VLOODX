# Vloodx

**Vloodx is an open-source, reusable physical-pixel simulation engine.**

It treats pixels as physical matter: independently addressable elements that can move, collide, deform, connect, fracture, and interact with materials, fluids, heat, and forces.

Vloodx is an engine, not a game and not a falling-sand toy. It is infrastructure for developers building games, interactive worlds, and physical simulations.

> Project status: foundation stage. No engine capability is considered implemented until backed by executable code, tests, and reproducible measurements.

## Principles

- **Physical state is authoritative.** Rendering is derived from simulation state.
- **Pixels are matter.** They can move, collide, deform, connect, separate, and transfer between simulation modes.
- **Structures are real.** Supports, constraints, fracture, and collapse are modeled rather than faked with visual effects.
- **Performance is measured.** CPU, SIMD, and GPU approaches are selected through profiling and reproducible benchmarks.
- **Developer-first.** A stable SDK and language interoperability let games use Vloodx without being written in Blood.
- **Agent-native.** MCP, skills, machine-readable diagnostics, and verifiable workflows are first-class capabilities.

## Target capabilities

These are design goals, not claims of current implementation: free physical pixels; connected and deformable structures; fluids and gases; heat and material reactions; explosions that modify actual world state; deterministic headless simulation; rendering and runtime integration; a native SDK with a stable C ABI; and MCP, agent skills, and CLI workflows.

## Architecture direction

The engine will use a data-oriented, chunked world model. Compact storage, structure-of-arrays layouts, dirty-region tracking, sleeping chunks, and material tables are candidate techniques to validate. CPU scalar execution is the correctness baseline. SIMD and GPU backends will be introduced only where profiling demonstrates a benefit and the target toolchain supports them.

See [ARCHITECTURE.md](ARCHITECTURE.md), [ROADMAP.md](ROADMAP.md), and [AGENTS.md](AGENTS.md).

## Agent-native development

- [Agent integration](agent/README.md)
- [MCP architecture](agent/mcp/README.md)
- [Skills catalog](agent/skills/README.md)
- [Agent workflows](agent/workflows/README.md)

## Repository map

- `src/` — engine source, introduced as the Blood toolchain is verified.
- `backends/` — validated execution and rendering backends.
- `sdk/` — public developer interfaces and language bindings.
- `agent/` — MCP server, schemas, skills, and workflows.
- `examples/` — editable reference projects and simulation scenarios.
- `tests/` — correctness, determinism, regression, and integration tests.
- `benchmarks/` — reproducible performance workloads.
- `docs/` — design notes, API references, and developer guides.

Directories will be added alongside working implementations rather than created as empty placeholders.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and review the open decisions in the architecture document.

## License

No license has been selected yet. MIT and Apache-2.0 are under consideration; no license grant should be inferred until a `LICENSE` file is committed.

# Vloodx

**Vloodx is an open-source, reusable physical-pixel simulation engine.**

It treats pixels as physical matter: independently addressable elements that can move, collide, deform, connect, fracture, and interact with materials, fluids, heat, and forces.

Vloodx is an engine, not a game and not a falling-sand toy. It is infrastructure for developers building games, interactive worlds, and physical simulations.

> Project status: early implementation. The first Blood physics primitives and deterministic unit scenarios are now in the repository. The world model, collision solver, structures, fluids, rendering, SDK, and MCP server are not implemented yet. CI must validate every source change.

## Principles

- **Physical state is authoritative.** Rendering is derived from simulation state.
- **Pixels are matter.** They can move, collide, deform, connect, separate, and transfer between simulation modes.
- **Structures are real.** Supports, constraints, fracture, and collapse are modeled rather than faked with visual effects.
- **Performance is measured.** CPU, SIMD, and GPU approaches are selected through profiling and reproducible benchmarks.
- **Developer-first.** A stable SDK and language interoperability let games use Vloodx without being written in Blood.
- **Agent-native.** MCP, skills, machine-readable diagnostics, and verifiable workflows are first-class capabilities.

## Implemented slice

The initial physics.blood module defines:
- A compact Vec2 value.
- A physical-pixel state record with stable ID, material ID, position, velocity, and simulation mode.
- Vector addition and scalar multiplication.
- Semi-implicit Euler integration for free pixels under a uniform acceleration vector.
- Tests for vector arithmetic, gravity integration, zero timestep, and leaving non-free modes untouched.

This is a deliberately small CPU reference slice, not yet a complete world simulation. It does not implement collision, bounds, chunks, materials registry, connectivity, deformation, or conservation handling.

## Target capabilities

These remain design goals, not claims of current implementation: connected and deformable structures; fluids and gases; heat and material reactions; explosions that modify actual world state; deterministic headless simulation; rendering and runtime integration; a native SDK with a stable C ABI; and MCP, agent skills, and CLI workflows.

## Build and validate

The compiler is pinned in package.blood. With Blood 0.0.26 installed:

```sh
blood --version
blood check
blood test
blood lint
```

GitHub Actions runs the same checks on pushes and pull requests. See [the toolchain decision](docs/decisions/0001-blood-toolchain.md).

## Architecture direction

The engine will use a data-oriented, chunked world model. Compact storage, structure-of-arrays layouts, dirty-region tracking, sleeping chunks, and material tables are candidate techniques to validate. CPU scalar execution is the correctness baseline. SIMD and GPU backends will be introduced only where profiling demonstrates a benefit and the target toolchain supports them.

See [ARCHITECTURE.md](ARCHITECTURE.md), [ROADMAP.md](ROADMAP.md), and [AGENTS.md](AGENTS.md).

## Agent-native development

- [Agent integration](agent/README.md)
- [MCP architecture](agent/mcp/README.md)
- [Skills catalog](agent/skills/README.md)
- [Agent workflows](agent/workflows/README.md)

## Repository map

- physics.blood — initial pixel-state and free-pixel integration kernel.
- physics_tests.blood — deterministic unit scenarios for the initial kernel.
- agent/ — MCP architecture, skills, and workflows; the MCP server is not implemented yet.
- docs/ — architecture, decisions, API references, and developer guides.
- .github/workflows/ci.yml — pinned Blood type-check, test, and lint workflow.

Further directories will be added alongside working implementations rather than created as empty placeholders.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and review the open decisions in the architecture document.

## License

No license has been selected yet. MIT and Apache-2.0 are under consideration; no license grant should be inferred until a LICENSE file is committed.

# Vloodx

**Vloodx is an open-source, reusable physical-pixel simulation engine.**

It treats pixels as physical matter: independently addressable elements that can move, collide, deform, connect, fracture, and interact with materials, fluids, heat, and forces.

Vloodx is an engine, not a game and not a falling-sand toy. It is infrastructure for developers building games, interactive worlds, and physical simulations.

> Project status: early implementation. Vloodx now has a Blood-based scalar physics kernel and an append-only structure-of-arrays world prototype. It is not yet a complete world simulation: chunking, collision, materials registry, structural solvers, fluids, rendering, SDK, and MCP are still missing.

## Principles

- **Physical state is authoritative.** Rendering is derived from simulation state.
- **Pixels are matter.** They can move, collide, deform, connect, separate, and transfer between simulation modes.
- **Structures are real.** Supports, constraints, fracture, and collapse are modeled rather than faked with visual effects.
- **Performance is measured.** CPU, SIMD, and GPU approaches are selected through profiling and reproducible benchmarks.
- **Developer-first.** A stable SDK and language interoperability let games use Vloodx without being written in Blood.
- **Agent-native.** MCP, skills, machine-readable diagnostics, and verifiable workflows are first-class capabilities.

## Implemented slice

The initial Blood package includes:

- Vec2 arithmetic and a physical-pixel state record with stable ID, material ID, position, velocity, and simulation mode.
- A dense structure-of-arrays storage prototype for pixel IDs, material IDs, positions, velocities, and modes.
- Monotonic pixel ID allocation and lookup by stable ID.
- Semi-implicit Euler integration for free pixels under uniform acceleration.
- A scalar world-step operation that advances free pixels and leaves other modes untouched.
- Deterministic tests for vector arithmetic, integration, zero timestep, mode gating, world storage, stable IDs, and stepping.

This is a correctness-first reference implementation. It has no deletion/compaction, chunk addressing, spatial index, collision detection, material registry, connectivity solver, deformation, or conservation handling. The dense store is a prototype, not a final world-layout commitment.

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

GitHub Actions runs the same checks on pushes and pull requests. See the toolchain decision in docs/decisions/0001-blood-toolchain.md.

## Architecture direction

The long-term world model remains chunked and data-oriented. The current dense SoA store is an initial benchmarkable baseline, not proof that one global dense allocation is the right final layout. Compact material tables, dirty-region tracking, sleeping chunks, and sparse allocation remain to be validated. CPU scalar execution is the correctness baseline. SIMD and GPU backends will be introduced only where profiling demonstrates a benefit and the target toolchain supports them.

See ARCHITECTURE.md, ROADMAP.md, and AGENTS.md.

## Agent-native development

- Agent integration: agent/README.md
- MCP architecture: agent/mcp/README.md
- Skills catalog: agent/skills/README.md
- Agent workflows: agent/workflows/README.md

## Repository map

- physics.blood — pixel state, dense SoA world storage, and scalar free-pixel integration.
- physics_tests.blood — deterministic unit scenarios for the physics and world prototype.
- agent/ — MCP architecture, skills, and workflows; the MCP server is not implemented yet.
- docs/ — architecture, decisions, API references, and developer guides.
- .github/workflows/ci.yml — pinned Blood type-check, test, and lint workflow.

Further directories will be added alongside working implementations rather than created as empty placeholders.

## Contributing

Read CONTRIBUTING.md and review the open decisions in the architecture document.

## License

No license has been selected yet. MIT and Apache-2.0 are under consideration; no license grant should be inferred until a LICENSE file is committed.

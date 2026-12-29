# Vloodx

**Vloodx is an open-source, reusable physical-pixel simulation engine.**

It treats pixels as physical matter: independently addressable elements that can move, collide, deform, connect, fracture, and interact with materials, fluids, heat, and forces.

Vloodx is an engine, not a game and not a falling-sand toy. It is infrastructure for developers building games, interactive worlds, and physical simulations.

> Project status: experimental native Blood 0.0.26 scalar CPU engine. The reusable discrete 2D and 3D voxel world cores, continuous-motion SoA prototype with uniform-grid, density/restitution-aware free-contact solver, CLI and MCP adapter compile and run. Continuous collision detection, rigid/deformable structures, chunk scheduling, thermal reactions, C ABI, production rendering and GPU physics are not implemented. The local Matter Lab renders native voxel snapshots via WebGL2 or Canvas.

## Principles

- **Physical state is authoritative.** Rendering is derived from simulation state.
- **Pixels are matter.** They can move, collide, deform, connect, separate, and transfer between simulation modes.
- **Structures are real.** Supports, constraints, fracture, and collapse are modeled rather than faked with visual effects.
- **Performance is measured.** CPU, SIMD, and GPU approaches are selected through profiling and reproducible benchmarks.
- **Developer-first.** A stable SDK and language interoperability let games use Vloodx without being written in Blood.
- **Agent-native.** MCP, skills, machine-readable diagnostics, and verifiable workflows are first-class capabilities.

## Implemented slice

The initial `physics.blood` module defines:
- A compact Vec2 value.
- A physical-pixel state record with stable ID, material ID, position, velocity, and simulation mode.
- Vector addition and scalar multiplication.
- Semi-implicit Euler integration for free pixels under a uniform acceleration vector.
- Append-only structure-of-arrays storage for stable IDs, materials, positions, velocities and modes; scalar world stepping.
- Per-world material registry with validated density and restitution.
- Uniform-grid broadphase and material-aware free/free unit-square collision, with four deterministic passes. Worst-case dense-cell behavior remains quadratic; no continuous/static collision or friction yet.
- Tests for vector arithmetic, gravity integration, zero timestep, stable IDs, and leaving non-free modes untouched.

The bounded world core in `src/world.blood` adds cell occupancy, stable pixel identities, stone/sand/water, deterministic gravity and lateral motion, insertion/removal, raster inspection and conservation tests. The continuous-motion SoA solver above is a separate experimental backend, not wired into the cellular solver. The two representations have different numerical semantics; a shared abstraction and conformance plan are future work.

The 3D voxel core adds bounded, individually editable cells, persistent reciprocal authored bonds, detached-cell fixed-point translational gravity/contact response, swept grid contact queries and a cached active-cell solver; the interactive lab uses this backend.

The shared material catalogue in `src/materials.blood` defines stable IDs and typed mechanical, thermal, fluid, moisture and combustion metadata for 24 starter materials. It is not yet wired into every solver; see the [material contract](docs/physics/MATERIAL-CONTRACT.md) and [open-source port plan](docs/physics/PORTING-PLAN.md).\n\nThe same native scenario API drives CLI and MCP output. See [World contract](docs/WORLD-CORE.md) and [MCP quickstart](agent/mcp/README.md#working-native-server).

## Target capabilities

These remain design goals, not claims of current implementation: connected and deformable structures; fluids and gases; heat and material reactions; explosions that modify actual world state; deterministic headless simulation; rendering and runtime integration; a native SDK with a stable C ABI; and MCP, agent skills, and CLI workflows.

## Build and validate

The compiler is pinned in package.blood. With Blood 0.0.26 installed:

```sh
blood --version
./scripts/validate.sh
./build/vloodx doctor
./build/vloodx simulate 48 32 120
# Native benchmark (optional)
blood build vloodx.benchmark.main --release -o build/vloodx-bench
./build/vloodx-bench
```

GitHub Actions runs the same checks on pushes and pull requests. See [the toolchain decision](docs/decisions/0001-blood-toolchain.md).

## Interactive Matter Lab

Run `./scripts/validate.sh` then `python3 studio/serve.py --port 4193`. Open http://127.0.0.1:4193/. Eighteen live scenarios, pixel-by-pixel edits, support collapse, cinematic prism burst / tornado / fountain, throwable fictional orb, 1-device-pixel view, moving glass and ceramic micro-assemblies, camera controls, native surface extraction and depth-buffer rendering, three detailed fine-grid landscapes, conservative native surface waves, wind and rain recirculation, a 100× sparse microcell microscope and local 240 Hz grain physics, a scaled cube workshop, planar rigid disks, and a hydraulic spillway with bank erosion. See [technical contract](docs/VOXEL-LAB.md), [physics engine playbook](docs/physics/ENGINE-PLAYBOOK.md), [visual target](docs/VISUAL-TARGET.md) and [measured benchmarks](benchmarks/README.md).

## Inspect a recorded simulation

After building, run `python3 examples/export_replay.py` and open `build/replay.html`. The frames come from the native engine; playback is a recorded raster replay, not a browser simulation.

## Architecture direction

The engine will use a data-oriented, chunked world model. Compact storage, structure-of-arrays layouts, dirty-region tracking, sleeping chunks, and material tables are candidate techniques to validate. CPU scalar execution is the correctness baseline. SIMD and GPU backends will be introduced only where profiling demonstrates a benefit and the target toolchain supports them.

See [ARCHITECTURE.md](ARCHITECTURE.md), [ROADMAP.md](ROADMAP.md), and [AGENTS.md](AGENTS.md).

## Agent-native development

- [Agent integration](agent/README.md)
- [MCP architecture](agent/mcp/README.md)
- [Skills catalog](agent/skills/README.md)
- [Agent workflows](agent/workflows/README.md)

## Repository map

- `physics.blood` — continuous free-pixel integration kernel and SoA world prototype.
- `physics_tests.blood` — deterministic unit scenarios for the continuous solver.
- `src/` — scalar world, scenario SDK, native CLI and MCP entries, tests and benchmark.
- `scripts/` — reproducible validation including a real stdio MCP client.
- `agent/` — MCP documentation, skills and workflows.
- docs/ — architecture, decisions, API references, and developer guides.
- .github/workflows/ci.yml — pinned Blood type-check, test, and lint workflow.

Further directories will be added alongside working implementations rather than created as empty placeholders.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and review the open decisions in the architecture document.

## License

No license has been selected yet. MIT and Apache-2.0 are under consideration; no license grant should be inferred until a LICENSE file is committed.

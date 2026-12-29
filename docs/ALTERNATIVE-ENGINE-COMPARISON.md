# Non-Blood alternatives vs Vloodx

This comparison separates two different questions:

1. **Which existing engine stack can ship a voxel game today?**
2. **Can a native Blood Vloodx core compete on a matched physical-pixel/voxel workload?**

Do not confuse a language microbenchmark with a complete engine comparison. Vloodx is still experimental and several production systems are not implemented.

## Candidate stacks

| Solution | Main implementation | Strongest use | What it gives you | Missing for Vloodx's target |
|---|---|---|---|---|
| **Godot 4 + Godot Voxel Tools + Jolt Physics** | C++ engine/modules, GDScript/C# app layer | Best permissive open-source general-purpose alternative | Full editor/runtime, rendering, input/audio/scene tools; editable chunked voxel terrain, streaming, blocky and smooth LOD; robust multithread-friendly rigid-body and constraint solver | Does not automatically provide independent physical matter per voxel, granular/soil/water/fire/tissue chemistry, cell-by-cell fracture, or a single conserved coupled material simulation. These need custom systems. |
| **Luanti** | C++ engine + Lua content API | Most complete dedicated open-source voxel game platform | 16³ mapblocks, persistent world storage, client/server split, modding/content ecosystem and multiplayer | Node/block semantics and game scripting are not a drop-in continuous physical-pixel engine; complex voxel destruction/material physics still need custom implementation. LGPL-2.1-or-later needs licensing review for embedding/derivatives. |
| **Rust custom engine/kernel** | Rust | A strong systems-language baseline for custom storage and simulation | Memory safety, native compilation, mature ecosystem and easy standalone benchmarking | Still requires a renderer, runtime, physics, asset pipeline, editor and networking to become a full engine. |
| **Unity + voxel toolkit** | Proprietary C# runtime and native engine | Commercial game production with broad plugin ecosystem | Mature editor, platform/export pipeline, large asset/tool ecosystem and DOTS/job options | Not open source; runtime licensing and toolkit dependency. Voxel plugins vary substantially in capabilities and license. |
| **Roblox** | Proprietary engine and Luau | Multiplayer creator platform | Assemblies, constraints, adaptive stepping, sleep, streaming, distributed physics ownership and creator distribution | Not an embeddable open engine or reusable physics library. Client network ownership introduces trust/validation concerns. |
| **Vloodx (Blood)** | Native Blood | Purpose-built physical-pixel/voxel simulation core | Control of the physical cell model, deterministic reference behavior, agent-native tooling and a future stable cross-language SDK | Still needs major implementation: authoritative sparse chunks, unified solvers, production renderer, SDK/ABI, runtime, assets, persistence, streaming and multiplayer. No measured claim that Blood is faster than C++/Rust. |

## Best practical non-Blood alternative

**Godot 4 + Godot Voxel Tools + Jolt Physics** is the strongest permissive open-source stack to prototype against:

- Godot provides the general game runtime and MIT-licensed engine.
- Godot Voxel Tools provides editable volumetric terrain, chunked mesh generation, paging/streaming, blocky and smooth terrain, and Transvoxel LOD.
- Jolt provides a multithread-friendly rigid-body and collision library, including continuous collision detection and a broad set of constraints.

This is not a complete substitute for Vloodx's target physics. Voxel Tools is primarily a terrain/storage/meshing system; Jolt is primarily rigid-body physics. Neither automatically simulates every voxel as a freely moving, chemically reactive, deformable material particle. A Godot-based alternative still needs a custom matter simulation layer.

Useful upstream sources:
- Godot license: https://godotengine.org/license/
- Godot Voxel Tools: https://github.com/Zylann/godot_voxel
- Godot Voxel Tools feature/API docs: https://voxel-tools.readthedocs.io/
- Jolt Physics: https://github.com/jrouwe/JoltPhysics
- Luanti architecture: https://docs.luanti.org/for-engine-devs/structure/
- Luanti mapblock structures: https://docs.luanti.org/for-engine-devs/basic-data-structures/
- Roblox physics: https://create.roblox.com/docs/physics

## What to learn and reimplement

### Roblox
- Treat connected mechanisms as solver assemblies rather than independent bodies.
- Give stable assemblies their own solver islands and adapt timestep by difficulty.
- Sleep stable islands and wake them from explicit contact/force/command events.
- Stream complete assemblies with their constraints/attachments.
- Keep network ownership and authority separate; validate client-authored state on the server.

Roblox documents 60/120/240 Hz adaptive stepping, assembly-level physics, sleep and network ownership. Its documentation also warns that client-owned physics can be manipulated, so Vloodx should default to authoritative server simulation for gameplay-critical state.

### Godot Voxel Tools
- Keep storage, generation, meshing and collision update lifecycles separate.
- Use chunk paging and asynchronous data sources for large worlds.
- Preserve independent storage channels instead of encoding all state in one material byte.
- Support blocky meshes and smooth Transvoxel LOD as separate render paths.
- Keep mesh generation derived from authoritative voxel data.

### Jolt
- Use a mature rigid-body solver for rigid assemblies and collision where appropriate.
- Learn its job-system integration, broadphase/narrowphase separation, CCD and sleeping/wake behavior.
- Do not force cell-by-cell granular matter into rigid-body objects; use specialized grid/particle solvers and couple them through explicit exchange.

### Luanti
- Separate server world ownership from client rendering and content.
- Use mapblocks as a storage/streaming boundary, but benchmark chunk dimensions for Vloodx's access patterns.
- Cache recently accessed chunk/sector coordinates.
- Persist world data independently from transient simulation state.

## Benchmark strategy

### A. Language/runtime microbenchmark — currently implemented
The Blood and Rust kernels execute the same sparse storage workload:
- identical 128×128×64 dimensions;
- identical 16³ chunks and allocation quota;
- identical initial material fill, random queries, edits and checksum;
- identical final state checks before timing is compared.

This isolates storage/query/edit cost. It does not compare game engines or physics.

### B. Physics workload comparison — next
Implement the same scenarios in Blood and Rust:
1. Free-falling granular pile with floor and wall contacts.
2. 100k independently moving grains with a controlled active fraction.
3. A voxel structure with a removed support and resulting fragment collapse.
4. A fluid basin draining through a breach.
5. Heat transfer and phase transitions with mass/energy accounting.

Measure step p50/p95/p99, cells/particles simulated per second, memory/RSS, allocations, active vs sleeping work, determinism, mass/energy drift and collision errors. Run optimized release builds on the same machine and pin compiler versions.

### C. Full engine-stack evaluation — later
Build a small identical game/simulation fixture in:
- Godot + Voxel Tools + Jolt;
- Luanti;
- Vloodx via its public SDK once the SDK is real.

Compare editor/runtime maturity, import pipeline, renderer, world streaming, physics fidelity, multiplayer, deployment size, platform support, integration effort and performance. The Godot/Luanti tests must use each engine's intended architecture; do not artificially strip away their built-in systems.

## Decision

- If the priority is **shipping a voxel game immediately**, start with Godot + Voxel Tools + Jolt. It has the most complete permissive game-development toolchain.
- If the priority is **a dedicated voxel multiplayer/content platform**, evaluate Luanti.
- If the priority is **owning a reusable physical-pixel/voxel simulation engine with a Blood-native core**, continue Vloodx.
- Keep the core's language boundary clean. Even if Blood wins the internal implementation experiment, developers should be able to use Vloodx from C/C++, Rust, C#, Python or other hosts through a stable C ABI.

No language should be declared the winner until the matched physics benchmarks and representative end-to-end scenarios have been measured.

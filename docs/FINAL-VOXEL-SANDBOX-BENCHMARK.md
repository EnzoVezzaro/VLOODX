# Final engine acceptance: original voxel sandbox

Enzo's final product gate: build a complete original voxel sandbox inspired by block-building survival/exploration games, in a separate `examples/voxel-sandbox/` directory in the Vloodx repository. **Do not begin the game implementation until the engine prerequisites in ENGINE-EVIDENCE-PLAN.md are qualified.** The sandbox is an integration client, not a second implementation of the engine. The Vloodx library and local MCP remain reusable independently.

## Scope and separation

- Original terrain, textures, models, interface, sounds and gameplay content. No proprietary Minecraft assets, source, music or branding.
- An interactive chunked landscape, navigation/controller, construction and ordinary material editing, inventory/crafting interactions and original simple world progression.
- Real native physical matter: support and falling ordinary blocks, solid contacts, water flow, heat and freezing/thawing, stable IDs and conservation accounting.
- Region paging and persistent world save/restore, including edits, material state, simulation clock and entity identity. Unavailable regions are not empty.
- The game uses the reusable Blood SDK/public engine APIs; game logic/input is separate. No JavaScript or another physics/renderer implementation substituted for Vloodx. The local MCP drives the real world through the same native interfaces.
- Optional web presentation is a client, not part of the physics engine. External capture must be qualified at 1920×1080/60 independently of the native physics timestep.

## Acceptance gates before calling it complete

1. Complete a fresh-world start through exploration, ordinary building/editing and save/restore; repeat deterministically with recorded input. Test collision, support, fluid and thermal results against analytic/controlled fixtures, not merely video resemblance.
2. Traverse several regions while moving, load and unload actual chunks, and revisit modified areas. Record stable identities, conservation, resident memory, load times, and exact checkpoint behavior where supported.
3. Measure native model ticks, raw rendering, transport, displayed unique frames and external recording separately. Stress increasing active regions, physical bodies, fluid parcels and editable cells at matching resolution, quality, material properties, physical duration and hardware. Record p50/p95/p99, memory, stalls and limits.
4. Compare with appropriate existing references (e.g. [Luanti](https://github.com/luanti-org/luanti) for voxel world lifecycle and [Rapier](https://rapier.rs/) / [Jolt](https://github.com/jrouwe/JoltPhysics) for ordinary physics fixtures). Use the competitive review's matched-test methodology; compare only common supported behavior with the same numerical error budget and disclose any capability differences. Do not claim faster than the market from unmatched demos or an individual kernel measurement.
5. Demonstrate a real external client can implement the sandbox using Vloodx's documented native APIs. All simulation, physical materials, native raster and core storage remain Blood. Produce a reproducible benchmark script, actual gameplay evidence, versioned result manifest and CI validation.

The final game is a release qualification artifact, not a prerequisite to construct the native engine itself. Keep it isolated from the core, and defer the project directory until the engine is ready.

## Minecraft reference run

Minecraft itself is an external end-to-end reference, not a redistributable Vloodx dependency. On this Mac the directly supported edition is [Minecraft Java Edition](https://www.minecraft.net/en-us/store/minecraft-java-bedrock-edition-pc); use an authorized existing installation if available. Bedrock is a separate reference only on its supported device. Do not buy, download a protected copy, extract proprietary engine code, or reuse game assets without permission.

Pin the edition, version, hardware, JVM/runtime settings and game configuration. Prepare equivalent original test worlds and scripted ordinary operations (walking/building, chunk traversal and reload, water flow, supported block relocation). Explicitly match **render distance** and **simulation distance**; Minecraft documents why the two have different costs in its [official performance guide](https://learn.microsoft.com/en-us/minecraft/creator/documents/simulationrenderdistanceguide), and [Java Edition settings guide](https://help.minecraft.net/hc/en-us/articles/36136728320013-Optimizing-Minecraft-Java-Edition-Video-Settings-and-Performance). Use local worlds, fixed time of day and comparable visual quality. Add an open-source Luanti benchmark for reproducible engine-level instrumentation. Separate shared comparable gameplay from Vloodx-only physically richer workloads: Minecraft's material simulation has different semantics, so raw FPS alone is not an equal-accuracy physics benchmark.

### Published baseline targets (not our own measurements)

- Minecraft Java defaults to 20 simulation ticks/s, i.e. a 50 ms tick interval; its official [tick control and profiling documentation](https://www.minecraft.net/en-us/article/minecraft-java-edition-1-20-3) describes tick queries and sprint tests. This is a game model tick, not an FPS target or an equal numerical physics workload.
- Mojang's [July 2026 system-requirements update](https://www.minecraft.net/en-us/article/minecraft-java-edition-system-requirements) gives a recommended play target of 1080p60 at the Fancy preset and minimum 1080p30 at Fast. Vloodx's separate external 1080p60 capture is already demonstrated, but a matched playable game benchmark is not.
- An independently reported [M2 MacBook Air / Java 1.21.5 comparison](https://darke.me/apple-m1-vs-m2-vs-m4-minecraft-1-21-5-performance-showdown-testing-fps-results) used 2560×1600, maximum settings, 32 render chunks and a 4GB Java heap: vanilla reported 120 FPS average and 90 reported low, Sodium reported 140 average and 115 low. The source used periodic readings rather than an instrumented continuous frame-time trace; use these as provisional target figures only. The M2 MacBook Pro final comparison must be measured independently with pinned identical settings, fixed scene traversal and a real frame-time trace.
- Initial performance ambition: exceed that reference's vanilla average and low FPS at equal comparable visual/world work, report native physical step latency and memory separately, and separately demonstrate physically richer scenarios that Minecraft does not simulate equivalently. No claim of market superiority from these provisional targets.

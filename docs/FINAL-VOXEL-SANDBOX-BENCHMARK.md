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

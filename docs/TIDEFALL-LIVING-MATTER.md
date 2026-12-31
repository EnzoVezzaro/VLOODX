# Living matter and atom blocks

Tidefall is the gameplay client of Vloodx. A mined rock must become matter that can still be seen, touched, moved and broken. A grass surface must respond to footsteps, water and heat. None of those states belong to the graphics client.

The long-term model is an adaptive hierarchy: atom block → homogeneous material or heterogeneous assembly → object → world. The smallest atom block is a numerical resolution, not a literal atom. Material definitions come from the Vloodx catalogue; multiple materials can occupy an assembly independently. Refinement and compression must preserve composition, mass, moisture, energy and momentum. Camera zoom changes visibility and representation, not the world state. Wind is moving gas, rain is water, and fire is a reactive process, rather than separate visual effects.

## Current candidate

- Native axis-aligned mineral fragments: an intact 50 cm cell becomes eight 25 cm children, down to 6.25 cm, with stable lineage, metric size and position, bounded 120 Hz contact and persistent volume. Dry mineral scope only, no general angular fracture or calibrated material failure.
- Native surface ecology: exposed soil carries a bounded vegetation state, footprint depression, moisture exchange and a fuel/char/emission/heat ledger. The current water exchange is one representative gram, not a calibrated porous fluid solver. Wet grass refuses ignition.
- Regions previously visited are unavailable to the physical solver until restored. For display, the journal renderer verifies the cold packet against the native reservation and uses its saved materials. An edited void stays a void; no procedural regeneration and no cold selectable ID. The previous frame API remains explicitly unresolved without supplied data. Cold optical ecology and fragments still require full parity coverage.
- Atom block spans: a Morton-aligned uniform span represents 8^level equal material slots. Mixed assemblies remain disjoint spans rather than a mean material. The first pure native API validates coverage and computes mass and extensive ledgers; it is not yet wired into the authoritative world solver. The test represents 1,073,741,824 homogeneous atoms with one span and verifies a conservative subdivision. This is representation capacity, not a billion active physical bodies.

## References and decisions

- [NVIDIA Blast](https://github.com/NVIDIAGameWorks/Blast): support graphs and hierarchical chunks suggest releasing real fragments only when necessary. Vloodx implements its own native bounded refinement; no external runtime.
- [Project Chrono SCM terrain](https://api.projectchrono.org/9.0.0/vehicle_terrain.html): local deformation and persistent modified nodes; the current footprint is a bounded gameplay model, not Chrono's validated soil mechanics.
- [Patch Engine](https://github.com/rmguney/patch-engine): hierarchical ray traversal and voxel connectivity. Useful for the future broadphase and optical cache.
- [Jolteon](https://github.com/wrong-nebula/jolteon): visibility and mathematical render oracle, not an imported backend.
- [MicroDuckventure](https://github.com/RemiFabre/microduckventure): procedural world streaming and compact scene representation; Vloodx keeps physical and optical provenance separate.
- [Blood documentation](https://github.com/anomalyco/blood/tree/dev/docs), [Awesome Blood](https://github.com/awesome-blood/awesome-blood): native data ownership and language capabilities; the implementation is checked against the pinned compiler, not guessed from newer docs.

## Release criteria

Test native fracture volume and contacts, grass moisture and burn state, actual gameplay controls, full save/load, cold journal visual continuity (including excavated holes), performance during walking across multiple regions, and stable physical state independent of render and zoom. Do not describe this candidate as a general physical chemistry, atmospheric or production engine until the missing coupled models and their scientific validation exist.

## Further reference implementation work

The PR discussion contains the [living world checklist](https://github.com/EnzoVezzaro/vloodx/pull/69#issuecomment-8258311466). The native implementations remain incremental and testable.

- [Project Chrono](https://github.com/projectchrono/chrono) for coupled rigid/flexible dynamics and contact with deformable terrain.
- [Jolt](https://github.com/jrouwe/JoltPhysics/blob/master/Docs/Architecture.md) for separation of broadphase, contact constraints, sleep and continuous collision. Its soft-body features are not a complete two-way deformable-world solver.
- [SPlisHSPlasH](https://github.com/InteractiveComputerGraphics/SPlisHSPlasH) for incompressibility, viscosity, surface tension and moving boundary coupling; compare pressure and reciprocal impulse before adopting a method.
- [Taichi Elements](https://github.com/taichi-dev/taichi_elements/blob/master/engine/mpm_solver.py) for material-point transfer and constitutive models. Treat unresolved cases in that implementation as limitations, not verified models.
- [AMReX](https://github.com/AMReX-Codes/amrex) for conservative adaptive simulation on block-structured meshes; [NanoVDB](https://github.com/AcademySoftwareFoundation/openvdb/blob/master/doc/nanovdb/FAQ.md) for compact sparse optical queries. Use separate physical and rendering resolution.

The first native organic component test passes: an anchored tree remains still, removing the bottom wood leaves an unsupported connected wood/foliage component, gravity-zero leaves the checkpoint unchanged, and a downward relaxed component retains both IDs and stops at the ground. This is a discrete support relaxation; real angular motion, contact-driven fracture and changing gravity fields remain separate requirements.

### Cloud gameplay replay

The portable native replay (`examples/voxel-sandbox/desktop/headless.sh`) uses the actual Tidefall gameplay/controller code and the exact Blood 0.0.28 compiler. It renders at 480 × 270 and composes the actual 960 × 540 framebuffer. It does not test Metal presentation.

Eight matched, interleaved runs (20 look frames and 20 frames after a round-trip region switch per run) compared uncached versus cached authenticated journal decode. Both exported PPM frames matched byte-for-byte in every run. Median of run medians for cold rendering: 52.591 → 33.875 ms (1.55×); median p95: 79.459 → 59.154 ms. The ordinary look median was variable and slightly slower (34.605 → 38.089 ms), so this is a scoped cold-page improvement, not a whole-game speedup. The target 60/120 FPS is not met on this Cloud replay. Raw timing and SHA-256 receipts: [benchmark JSON](../benchmarks/results/cloud-tidefall-cold-optical-cache-2026-12-31.json).

### Actual framebuffer captures

![Native Tidefall starting valley](screenshots/tidefall/native-valley.png)

![Native Tidefall after a round-trip region switch and camera motion](screenshots/tidefall/native-returned-valley.png)

These captures are from the native headless replay, not concept artwork and not proof of macOS display timing. The captured view contains actual terrain/material IDs and the live game's HUD.

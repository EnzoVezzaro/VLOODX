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

### Fragment visibility acceleration

In eight interleaved runs of the native 480 × 270 fragment view benchmark (128 real fragments, 12 camera frames each), a frame-local immutable AABB index and conservative aggregate bounds reduced median-of-median render time from 115.84 ms to 19.39 ms (5.98×). Median nearest-rank p95 was 180.45 → 38.31 ms. Every frame's six-word pixel receipt, physical checkpoint hash and visible fragment pixel count matched the scalar baseline. This measures fragment-heavy rendering, not all scenes or external 60/120 FPS presentation. The bounds and fragment snapshots are derived, never persisted or used to change physics. A newly added regression also verifies that cold fragment matter remains visible without granting a selectable physical ID.

Raw receipts: [benchmark JSON](../benchmarks/results/cloud-tidefall-fragment-optics-2026-12-31.json).

### Native gravity and agent access

The seeded session now persists a configurable downward gravity magnitude in SI units. Default Earth checkpoints retain the existing formats; nondefault gravity uses a new versioned envelope. Player and fragment acceleration use the same field. Zero gravity preserves free inertial motion and stops the discrete granular gravity step without stopping the clock. The negative-input, zero-field, Moon/Earth acceleration and exact save/load tests pass. This is not yet a vector field with arbitrary celestial bodies or a calibrated variable-gravity granular solver.

The additive C SDK and local `vloodx_seeded` MCP operations expose gravity get/set, mineral/wood fragmentation and its 120 Hz step, footfall, vegetation heat, water infiltration and the bounded ecology step. A managed C client loaded the exact MCP checkpoint, changed gravity, advanced fragments, and returned the identical subsequent checkpoint. The existing seeded MCP and five SDK consumer paths passed. The explicit fragment and ecology steps have different time domains; a unified physical scheduler is still required.

### Gameplay interaction captures

The portable replay passed all 20 native game/controller tests and exported actual interaction framebuffers.

![Controlled stone before mining](screenshots/tidefall/mining-before.png)
![The same stone after fragmentation and ten game ticks](screenshots/tidefall/mining-after.png)

The second frame contains 4,364 visible fragment-owned pixels at native resolution; eight fragments remain in the session. This is a controlled gameplay fixture, not a realistic angular rockfall claim.

![Footsteps on soil](screenshots/tidefall/grass-footsteps.png)
![Vegetation heated](screenshots/tidefall/grass-heated.png)
![Soil after the water pour](screenshots/tidefall/grass-wet.png)

The orange surface indicates native burning state, not a volumetric flame solver. The wet target records 345 mg from a representative water parcel and is no longer burning. Forty camera frames during normal and returned-region views reported zero unresolved pixels. The exact timings and native evidence counters are recorded in [the replay log](../benchmarks/results/cloud-tidefall-native-replay-2026-12-31.log).

### Reciprocal fragment contacts

Native ordinary fragment-to-fragment collisions now use a mass-weighted normal impulse, with restitution taken from the material catalogue; the equal and opposite impulses replace a unilateral velocity reset. The unequal-mass stone/wood zero-gravity test preserves normal linear momentum and checks no positive-volume intersection. This is still an axis-aligned, ordered contact path, not a general angular solver or calibrated impact fracture.

A swept-axis candidate list is prepared once and reused across contact and bisection queries. Eight interleaved runs of 128 actual fragments over 120 native steps produced identical physical checkpoint SHA-256, 8,192 volume units and 3,300 kg. Median-of-run p50: 0.597 → 0.323 ms (1.85×); median p95: 1.182 → 0.678 ms. [Raw receipts](../benchmarks/results/cloud-tidefall-fragment-contact-2026-12-31.json).

### Continuous water transfer

The existing Blood pressure solver now accepts a native read-only lattice boundary and explicit gravity vector. Static boundary collisions use swept particle contact, not duplicate active solids. No-boundary checkpoint parity, aperture flow, and opening a hole in the same physical state pass. This is a post-pressure boundary projection, not a complete two-phase pressure solve.

A bounded seeded-region transfer replaces each actual coarse water cell (0.5 m) with eight 0.25 m native parcels. The original cell is retired atomically. The one-cell test conserves 0.125 m³/125 kg, drains through an edited terrain hole, and resumes with exact V4 checkpoint identity. Coarse occupancy stays authoritative for solids; a derived mask of native chunk revisions is used by the fluid boundary. Native water particle geometry, visibility and selection match the scalar/indexed oracle; the small voxel surface normal determines the active water's sky reflection.

The headless game has a continuous-water trial path using its actual starting basin, player and native tick/render routines. This is not the default game yet: general moving boundaries, calibrated buoyancy, region streaming, real metric infiltration/thermal transfer and weather still require integration and measured performance. Unlike the earlier representative-gram soil model, this liquid transfer uses physical metric volume and mass.

In the controlled native Tidefall basin trial, 415 transferred source cells become 3,320 actual particles with 51.875 m³ and 51,875 kg total water. The gameplay draw/step/save path runs against that state. In the initial 12-frame Cloud replay, median physics tick was 8.50 ms and median draw 48.22 ms, with substantial tails; these are not production frame-rate numbers. [Raw replay](../benchmarks/results/cloud-tidefall-continuous-water-replay-2026-12-31.log).

![Water parcel geometry at initial transfer](screenshots/tidefall/liquid-before.png)
![Native continuous water after twelve steps](screenshots/tidefall/liquid-after.png)

The images are the initial physical-liquid trial, not a quality or performance target. The newer compact CSR bins and surface-normal estimates derive from current parcel positions, not a scripted wave animation. An opt-in continuous gameplay trial remains separate from the default start until the remaining interactions are verified.

Reciprocal coupling uses the existing native sphere/cube contact solver to transfer the real fragment poses and velocities into and out of the contact stage; static occupancy is checked again after projection. A bounded iterative residual gate rejects nonconvergent coupling instead of silently accepting intersection. A controlled 360-step tank test retains 8,000 kg of water, with the wood fragment above 1.25m and the stone below 1.25m; it demonstrates differential density behavior, not a calibrated equilibrium or generalized flotation guarantee.

The full native suite passed 702 tests. All five external C SDK consumers and the local MCP integration passed on the same source, including opening a 125 kg native patch, rejecting a second open, advancing it via both SDK and MCP, and comparing exact subsequent checkpoint bytes. [API test output](../benchmarks/results/cloud-tidefall-liquid-sdk-mcp-2026-12-31.log).

The updated replay passed all 21 game/controller tests, 40 ordinary camera frames and 12 continuous-water frames with zero unresolved pixels. Eight interleaved Cloud runs comparing the two actual replay binaries had identical per-frame water-owned pixel counts and water mass; captures are repeatable within each version. The updated shading deliberately changes the RGB image. Median-of-run draw p50 for the 12-frame basin was 34.64 → 27.57 ms (1.26×); step p50 was 6.82 → 5.73 ms. Nearest-rank p95 draw was 48.74 → 34.53 ms. These short, noisy CPU tests are not a claim of 60/120 FPS or a calibrated equilibrium. [Raw receipts](../benchmarks/results/cloud-tidefall-water-optics-abba-2026-12-31.json), [latest replay](../benchmarks/results/cloud-tidefall-continuous-water-replay-v5-2026-12-31.log).

![Actual initial water geometry with updated native shading](screenshots/tidefall/liquid-before-v5.png)
![Actual water geometry after twelve native steps](screenshots/tidefall/liquid-after-v5.png)

### Explicit continuous-water sources and cold-region continuity

The continuous patch accepts an explicit external water source in an empty resident half-metre cell. Each accepted source adds eight existing-size native parcels (0.125 m³, 125 kg) and reserves a unique native root identity without leaving a second coarse cell. Rejected occupied, duplicate, out-of-window, fragment-overlap and capacity cases do not change the checkpoint. A V5 envelope persists the count of injected roots; unmodified V4 checkpoints keep their existing encoding. The local MCP and C SDK expose the explicit source (the previous six-word liquid statistics ABI is unchanged).

The actual Tidefall G action in the continuous trial now calls the native source after the player-placement gate; it reports a pour, not a fictitious metric infiltration. Existing representative-parcel ecology remains a separate legacy route. The native water path no longer triggers the old local animated lagoon wave or click ripple, and water cannot be collected as a solid fragment. The 125 kg source is a coarse test quantity, not a realistic handheld watering-can dose.

Cold native water is retained optically with the same depth and parcel-based surface calculation, but the framebuffer exposes no selectable owner for it. A V5 checkpoint test evicts the patch, rejects physical picking, confirms no progression while dormant, restores the exact particle state and original frame, and preserves the injection count. Physical flow across active/inactive regions is not implemented yet. The reserved identity range is checked at injection, conversion, fragmentation, ordinary insertion and staged region restore; ordinary legacy sessions retain their existing high-counter encoding.

The updated full core suite passed 705 native tests; all five C consumers and the exact SDK/MCP V5 continuation passed. All 22 native game/controller tests passed. The actual headless G action added eight parcels and 125 kg, with 2,732 visible newly injected parcel-owned pixels and zero unresolved pixels after eight physical steps. [Gameplay receipt](../benchmarks/results/cloud-tidefall-water-injection-2026-12-31.log), [SDK/MCP output](../benchmarks/results/cloud-tidefall-water-injection-sdk-mcp-2026-12-31.log).

![Dry source location](screenshots/tidefall/pour-before.png)
![New native liquid source](screenshots/tidefall/pour-after.png)
![The same source after eight physical steps](screenshots/tidefall/pour-settling.png)

### Hydrostatic validation: not yet qualified

A native 1.2 m × 1.2 m ordinary tank with 864 kg of water was tested for 720 ticks at 120 Hz. For a 0.5 m cube of catalogue wood (600 kg/m³), Archimedes predicts a 0.30 m equilibrium draft. The existing contact-only PBF model measured 0.149 and 0.158 m from two initial depths; the 990 kg/m³ control gave 0.293 m instead of 0.495 m. The free surface estimator uses observed particle centers away from the box and walls; it is not a reconstructed continuum surface. Results also show resolution dependence and inadequate geometric water height despite near-rest kernel density. [Baseline receipts](../benchmarks/results/cloud-tidefall-buoyancy-baseline-2026-12-31.log).

An opt-in reference adds unique static wall volume quadrature and moving cube volume samples to the same density constraint, with equal-and-opposite mass-weighted translation rather than a prescribed buoyancy force. Its boundary samples are not simulated mass. Based on [Akinci et al.](https://cgl.ethz.ch/publications/papers/paperSol12.php) and [Macklin/Müller](https://mmacklin.com/pbf_sig_preprint.pdf), this independently implemented translation-only trial improves apparent water height but fails the draft target and initial-state convergence. The latest reproducible diagnostic re-expresses the initialization and free-surface bin arithmetic; at 0.5 m the uncorrected drafts are 0.145 and 0.151 m, also failing. At matched 0.6 m body and 864 kg water, refining from 0.10 m to 0.075 m pitch did not produce consistent equilibrium; one baseline case approaches the target but the other does not, and the boundary trial remains inaccurate. [First trial](../benchmarks/results/cloud-tidefall-boundary-pressure-first-trial-2026-12-31.log), [resolution diagnostic](../benchmarks/results/cloud-tidefall-buoyancy-resolution-2026-12-31.log). No production solver or Tidefall default is changed by this failed qualification. The native finite-volume cut-cell references remain a candidate for genuinely pressure-derived dynamic coupling.

### Atom hierarchy over the actual seeded world

The native C SDK and local MCP can inspect an aligned resident region as Morton-ordered atom spans. The current numerical leaf pitch is 62.5 mm, matching the smallest solid fragments implemented so far. Each ordinary 0.5 m cell is represented by 512 atom slots; equal-volume sibling spans coalesce only when their material and extensive moisture/energy state agree exactly. A 1 m cube of eight actual homogeneous stone cells becomes one span (4,096 atom slots); replacing two upper cells with soil and leaves preserves those separate material volumes and the catalogue-density mass sum in eight spans. The query does not create bodies or modify the physical checkpoint. Unloaded cells or geometry intersecting live fragments/water are refused rather than treated as air. Ordinary cell heat/moisture are the existing representative-parcel values, not yet a calibrated bulk thermal state. This is actual sparse-world material inspection, not general composite-body dynamics or atom-level physics.

MCP operation: `atom_region` with explicit `x`, `y`, `z` and `atom_level` (0–4 coarse octree levels). The C SDK `vloodx_seeded_atom_region` returns the same exact JSON receipt using the existing size-query/short-output convention. Native mixed material, alignment, unavailable and live-fragment rejection tests pass.

The native C/MCP atom receipt matches exactly, including the mixed native material spans, stable volume, unchanged read-only checkpoint, and rejection of short C output without writes. The full Blood core suite passed 707 tests. [C/MCP results](../benchmarks/results/cloud-tidefall-atom-region-sdk-mcp-2026-12-31.log).

All 22 native Tidefall gameplay tests passed again after adding the query and research-only pressure trial. The actual replay retains all water ownership/mass receipts and all 12 PPM captures are byte-identical to the previous source revision. [Replay](../benchmarks/results/cloud-tidefall-atom-region-game-replay-2026-12-31.log), [frame SHA-256 receipts](../benchmarks/results/cloud-tidefall-atom-region-frame-parity-2026-12-31.json).

### Exact contact-path latency

The combined path defers density diagnostics until the last static/dynamic contact projection, rejects a parcel's box distance when the nonnegative partial squared distance is already too large, and skips residual scans for boxes outside the exact aggregate parcel-center AABB. These changes affect only derived calculations; the contact order, solver, residual tolerance, and authoritative state remain the same. In two matched interleaved 512-parcel/16-fragment tanks of 360 steps, all 48 runs (including the individual variants) retained the exact final checkpoint SHA-256 `948b9ee8d78d7d48e77380269f82ea60100818eecbe4f1a19b774330949c235b`, 8,000 kg and identical final solid positions. A 180-step regression also compares complete checkpoint bytes after every step. The combined mode reduced median contact p50 1.854 → 1.594 ms and 1.920 → 1.691 ms, p95 3.398 → 2.612 ms and 3.677 → 2.680 ms. Total measured contact time 728.80 → 640.46 ms and 749.26 → 651.27 ms. Individual variants sometimes regressed; the accepted combined mode is not a general frame-rate claim. [Trial](../benchmarks/results/cloud-tidefall-contact-aggregate-2026-12-31.log), [repeat](../benchmarks/results/cloud-tidefall-contact-aggregate-repeat-2026-12-31.log), [earlier alternatives](../benchmarks/results/cloud-tidefall-contact-density-refresh-2026-12-31.log).

### Metric soil retention and progressive contact-limited wetting

A continuous water parcel occupies 0.015625 m³ and has 15.625 kg of water. A contacting parcel can move from the live native particle array into the pores of an actual soil cell, using the catalogue connected pore fraction and actual half-metre cell volume to bound retention. A V6 envelope persists the original parcel ID, source root, soil host ID and incident velocity receipt; active ID order is explicit after absorption, and older canonical V4/V5 encodings remain unchanged. The same parcel can drain back to an adjacent empty cell at rest. Total water mass includes active and retained water; the old representative-gram cell state is not modified. Legacy wetting and unsupported soil movement are refused while it holds metric water, rather than deleting stored water. Explicit soil erasure now stages the removal and returns the retained water parcels to distinct positions in the freed cell, preserving their original identities and mass. This is an explicit edit of the solid, not a wet-soil fragmentation model. Metric wetness prevents vegetation ignition and drives the native optical darkening. Atom-region inspection accounts for retained metric water. This first version does not solve heat or deformation of wet soil, and the static host receives the contact momentum rather than simulating its motion.

The continuous gameplay trial schedules a bounded 100 ms material update against actual advancing native liquid ticks. Each contact interval integrates an explicit permeability approximation `K × wetted area × dt`, capped at one cell face. The unapplied flux credit persists, and moves a whole parcel only when enough volume has accumulated; repeated calls without advancing physical time cannot create absorption. The illustrative default conductivity is 0.01 m/s; the controlled proof uses 0.10 m/s to demonstrate transfer in a short replay. These are explicit test/model values, not calibrated soil parameters. The actual 23-test Tidefall route poured water, advanced 84 ticks, transferred a parcel from that exact newly injected source into the pores, and retained 250 kg total (two retained water parcels, 31.25 kg total). The selected host records 15,625,000 mg. [Gameplay record](../benchmarks/results/cloud-tidefall-metric-soil-game-2026-12-31.log).

![Before the native soil-water test](screenshots/tidefall/metric-soil-before.png)
![After actual progressive retention](screenshots/tidefall/metric-soil-after.png)

Reproduce the scoped contact timing on a quiet native host with Blood 0.0.26:

```sh
blood build vloodx.chunks.main --release --opt 3 -o build/tidefall-contact-refresh
build/tidefall-contact-refresh
```

The benchmark exercises a fixed bounded contact/pressure fixture, not the entire game. The native wetting operation requires an explicit interval (`dt_ms`, multiples of 25 up to 100) and `conductivity_um_s` (0–100,000). The native liquid physics clock must have advanced; a repeated wetting call at the same tick does nothing. `liquid_contact`, `liquid_absorb`, `liquid_release` and `metric_soil` expose the exact parcel and soil host identities through MCP; the additive C SDK has matching operations. These are ordinary local physical-model interfaces, not a separate visual simulation.

The latest combined source passed 710 native Blood tests, all five C SDK consumers and the native MCP integration including exact V6 absorption, release, source identity, wetting-rate receipt and same-tick no-op. All 23 actual Tidefall native gameplay/controller tests passed. [SDK/MCP evidence](../benchmarks/results/cloud-tidefall-metric-soil-sdk-mcp-2026-12-31.log). The final actual gameplay screenshot above reports the absorbed 31.25 kg directly from native retained-particle counts, not an independent visual animation.

A separate eight-run interleaved v9/v12 actual gameplay comparison retained identical per-frame native water ownership counts and mass, but the new feature revision had higher observed basin p50 draw (32.38 → 39.33 ms) and physics step (6.37 → 7.82 ms); p95 draw 43.77 → 48.50 ms. This noisy Cloud comparison includes additional material state and scheduling. It is not a qualified overall performance improvement; the scoped contact microbenchmark is separate. Further profiling is needed before default enablement. [Raw matched runs](../benchmarks/results/cloud-tidefall-metric-soil-game-abba-2026-12-31.json).

The following measured optimization removes repeated material catalogue construction and aggregates retained-water counts by host during wet-contact discovery and indexed rendering. Eight matched Cloud gameplay runs against the immediately previous source each produced identical SHA-256 for every captured framebuffer, including the metric wetting scene. Median-of-run basin draw p50 was 29.30 → 27.41 ms, step p50 6.46 → 5.88 ms, draw p95 44.14 → 33.50 ms. Compared with the previous noisy eight-run series, these are different absolute timings; the matched comparison is the relevant one, not an overall FPS guarantee. [Raw repeated runs](../benchmarks/results/cloud-tidefall-wetting-index-abba-2026-12-31.json).

A separate native gameplay capture uses the exact game controller, physics and draw path (headless, not AppKit/Metal): 240 samples with two 120 Hz simulation ticks per sample, mining, the 51,875 kg basin (3,320 active parcels), and a separate 250 kg metric wetting fixture. The latter retains 31.25 kg total across two soil hosts, with 15.625 kg reported for one selected host at the 84-tick proof. The silent 4-second H.264 MP4 was decoded successfully at 960×540 and 60 encoded frames/s; 152 of the 240 source frames differ byte-for-byte. The native scene viewport is 480×270 before scaling. This is an offline visual receipt, not real-time 60 FPS performance. Source: `examples/voxel-sandbox/desktop/headless/capture.blood`, select `TIDEFALL_CAPTURE=1` in `headless.sh`. Capture SHA-256 `0f428da7df99a404c82e410dd526697ee9d9eb088f24b98196b6f2d14cf4c7de` from the prior published candidate `59aef436`.

The explicit wet-host erase is staged: the original soil cell is removed only after all retained parcel IDs can be restored to valid positions in the freed volume. The original retained water is released at rest, not fabricated or lost. The native 125 kg test verifies complete water mass and all eight active parcels after excavation; the C SDK/MCP test restores an independent wet checkpoint, executes the same erase, and compares the complete continuation checkpoint byte-for-byte with the other interface. All 710 native tests passed, all five external C consumers passed, and the explicit SDK/MCP excavation test passed. [Native SDK/MCP log](../benchmarks/results/cloud-tidefall-wet-excavation-sdk-mcp-2026-12-31.log).

The 23 native gameplay/controller tests passed again after the excavation change, and all 14 replay framebuffer captures were byte-identical to the previous candidate. [Gameplay log](../benchmarks/results/cloud-tidefall-wet-excavation-game-2026-12-31.log).

### Organic support contact cost

The connected wood/foliage traversal still visits every member, recognizes real static support and unavailable frontiers, and retains its bounded deterministic order. It no longer asks every dynamic body or water parcel about a statically blocked component. For unsupported components only, the exact enclosing bounds of the actual liquid centers are prepared once. A lower-bound sphere/box separation test skips provably disjoint candidates; surviving candidates use the original contact check. The original path is retained when no liquid or fragments are present. No gravity, mass, motion or collision response changes.

A controlled fixture contains 64 trees (192 wood/foliage cells) and 4,096 water parcels, 64,000 kg. Two independent 24-pair interleaved comparisons of the final path preserve exact checkpoints and all physical results: anchored has zero moved cells; unsupported translates 192 cells; water mass is unchanged. Anchored median 8.337 → 0.036 ms and 8.423 → 0.029 ms (229×, 292×); moving median 8.427 → 0.441 ms and 9.974 → 0.624 ms (19×, 16×). Anchored p95 11.620 → 0.152 ms and 15.261 → 0.058 ms; moving p95 17.367 → 0.948 ms and 24.986 → 2.300 ms. The dry control takes the original algorithm: anchored median 0.027 → 0.024 and 0.024 → 0.023 ms; moving 0.283 → 0.305 and 0.272 → 0.268 ms. Small dry timings vary and there is no dry performance claim. The earlier deferred-only path had marginal moving regressions and is not the final path. These are **scoped support checks**, not whole-game FPS or proof of angular tree simulation. [Final pairs](../benchmarks/results/cloud-tidefall-organic-support-2026-12-31.jsonl), [repeat](../benchmarks/results/cloud-tidefall-organic-support-repeat-2026-12-31.jsonl), [deferred-only trial](../benchmarks/results/cloud-tidefall-organic-support-defer-trial-2026-12-31.jsonl), [bounds trial](../benchmarks/results/cloud-tidefall-organic-support-bounds-2026-12-31.jsonl).

Reproduce: `blood build vloodx.seeded_organic_support_benchmark.main --release --opt 3 -o build/organic-support-bench && build/organic-support-bench`. A separate unit case uses actual water, an obstructing player, and removal of static support; all three reference receipts and complete checkpoints are identical, with 0, 2 and 5 cells moved respectively.

After removing two needless benchmark setup string clones outside the timed function (as reported by lint), the final exact-source repeat passed all 711 native tests, lint with advice only, and all 23 actual gameplay/controller tests. All 14 native replay images are byte-identical to the previous candidate. The final matched wet anchored medians were 6.1642 → 0.0248 ms (248×) and 6.3206 → 0.0252 ms (251×). Wet moving medians were 7.0038 → 0.3321 ms (21×) and 7.4914 → 0.4070 ms (18×); moving p95 33.5353 → 7.5624 and 10.2943 → 0.7063 ms. The original dry path remains intact: dry moving median varies 0.2673 → 0.3178 and 0.3131 → 0.3117 ms, and tails are noisy, including a dry anchored tail regression. No dry gain or whole-game performance claim is warranted. All checkpoint hashes match the earlier trials. [Final exact source run](../benchmarks/results/cloud-tidefall-organic-support-final-2026-12-31.jsonl), [repeat](../benchmarks/results/cloud-tidefall-organic-support-final-repeat-2026-12-31.jsonl), [game](../benchmarks/results/cloud-tidefall-organic-support-game-2026-12-31.log).

### Bounded resident fluid seam admission

`seeded_liquid_patch_expand` extends an already resident continuous water patch in the positive chunk directions, with the same metric origin. Existing parcel IDs, positions, velocities, pressure history and physical tick are preserved bit-for-bit at admission. Adjacent coarse water is converted once into eight 0.25 m parcels per half-metre voxel; its existing coarse identity remains the provenance root. Extra source mass is not fabricated or counted as an external injection. The operation stages the sparse authoritative edit and validates the complete new checkpoint, including real static overlap and the save-size bound, before publication. Invalid/shrinking/unavailable regions, duplicate bounds, overlapping fragments, capacity failures and heated/moist coarse water are refused rather than silently creating or losing mass/heat. The additive C SDK operation `vloodx_seeded_liquid_expand` accepts six inclusive chunk bounds; local MCP operation `liquid_expand` requires `bounds` in the same shape as `liquid_open`.

A two-chunk native test opens eight parcels (125 kg) on one side, gives the existing parcels an explicit 1.5 m/s initial velocity toward the seam, then admits another actual coarse water cell on the other side. It verifies no old position/velocity/clock changed at admission, 16 parcels / 250 kg with two actual provenance roots, an unchanged checkpoint on rejected heated-water admission, and physical passage of original parcels across x=8 m over 40 solver ticks. Restored continuation matches byte-for-byte. This is a bounded resident expansion, **not** arbitrary region contraction/migration, continuously simulated off-screen oceans, or generalized thermal coupling. The new fixture uses the same native solver, not a visual effect.

The actual Tidefall gameplay/controller replay uses an elevated stone channel and a downward step that crosses a real x-chunk seam, with 192 original water parcels above the step and eight adjacent parcels. No artificial initial velocity or scripted splash is used in this game test. After admission and 120 native ticks (one simulated second), 66 of the original parcels are physically across x=32,768 m; total mass is 3,125 kg from 25 existing coarse roots, zero unresolved pixels. The 24 actual native game/controller tests passed, and all 14 prior replay screenshots remain byte-identical. The first actual admission in this trial took 80.4 ms; it is an explicit edit cost, not steady-state frame time. [Native gameplay trial](../benchmarks/results/cloud-tidefall-liquid-seam-game-trial-2026-12-31.log).

![Actual gameplay before adjacent chunk water is admitted](screenshots/tidefall/liquid-seam-before.png)
![Actual gameplay after one second of native water motion](screenshots/tidefall/liquid-seam-after.png)

The admission path now reuses the existing conservative checkpoint byte-size certificate to avoid encoding the unchanged original sparse payload when its worst-case size fits. Cases without a proof still use the exact encoder; the final expanded candidate always passes the usual full checkpoint save/validation. In two independent 12-pair native comparisons of 128 roots (16,000 kg), complete final checkpoint bytes matched for each pair. For two resident chunks median admission 6.47 → 4.87 ms, repeat 7.40 → 5.90 ms. For 16 resident chunks 68.42 → 48.74 ms, repeat 73.41 → 60.53 ms; maxima 79.31 → 58.99 and 96.13 → 73.84 ms. This does not make region expansion a 120 FPS per-frame operation, and nothing has been claimed for unrestricted streaming. [Raw admission comparison](../benchmarks/results/cloud-tidefall-liquid-expand-admission-2026-12-31.jsonl), [repeat](../benchmarks/results/cloud-tidefall-liquid-expand-admission-repeat-2026-12-31.jsonl). Reproduce with `blood build vloodx.seeded_liquid_expand_benchmark.main --release --opt 3 -o build/liquid-expand-bench && build/liquid-expand-bench`.

Final exact source: 712 native tests passed with advice-only lint, the five external C SDK consumers and explicit C/MCP expansion test passed (250 kg, matching continuation checkpoints after actual water advancement). All 24 game/controller tests passed again; all 17 replay framebuffer SHA-256 values match the trial exactly. The final game seam again records 66 original parcels across the boundary, 3,125 kg total, 19,486 water-owned pixels and zero unresolved pixels. Its measured one-time admission was 58.2 ms; use the matched admission benchmark above rather than treating a single noisy replay as a comparison. [Final gameplay](../benchmarks/results/cloud-tidefall-liquid-seam-game-final-2026-12-31.log), [frame parity](../benchmarks/results/cloud-tidefall-liquid-seam-frame-parity-2026-12-31.json), [SDK/MCP](../benchmarks/results/cloud-tidefall-liquid-expand-sdk-mcp-2026-12-31.log).

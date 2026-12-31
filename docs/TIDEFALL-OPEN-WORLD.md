# Tidefall: a seamless physical open world

Tidefall will be an original voxel sandbox built on Vloodx. The target is a 65.536 km square world, inspired by [MicroDuckventure's approach to procedural worlds](https://github.com/RemiFabre/microduckventure/blob/2777fb61b37fd4112e23a7f6bf95a5d9f32aa871/src/world/terrain.js), with continents, oceans, caves, settlements and materials that can change.

## World contract

At 0.5 m per cell and 256 m of vertical extent, the logical grid is 131,072 × 131,072 × 512 (8,796,093,022,208 positions). This is an addressable extent, not a count of live bodies. Unloaded terrain is not empty. Render distance, physical activation radius, camera zoom and physical cube size are separate controls.

Today Tidefall moves between 24 × 18 × 9 m districts. Each has isolated ticks and identities; visibility, contacts and water do not cross district borders. Do not advertise seamless play until those limitations are removed.

## Implementation

1. **Seeded terrain.** Implement a versioned deterministic integer recipe in Blood. Generate individual 16³ chunks on demand. Initial native materialization uses existing sparse matter insertion and the ordinary checkpoint contract. Test chunk order, finite edges, exact restoration and edits. A recipe is not a replacement for a physical checkpoint.
2. **Streaming and persistence.** Distinguish never-generated, resident, paged and explicitly edited empty cells. Reserve noncolliding stable identity domains through a reviewed checkpoint version, so load order cannot change IDs. Treat procedural regeneration as a cold-page optimization only. Preserve changed, moving, thermal and liquid matter with exact checkpoints. Validate memory quotas, atomic page transactions, rejected operations and restart.
3. **Seamless native physics.** Native cross-region contact, pressure, temperature and movement must share the correct physical clock and ledger. No jumps between districts, invisible collisions, deleted matter or paused fluid at seams. Begin with supported dry fixtures; add mixed materials only when conservation and seam tests pass.
4. **Continuous view.** Reuse derived terrain representation around the camera. Clipmaps, hierarchical visibility and mesh reuse are visual techniques; collision and exact picking use native physical geometry. No change to cube size, physical state or visual quality during camera movement.
5. **Multiscale assemblies and fracture.** Objects are made of physical cubes at explicit sizes, with bonded members and material strength. Reuse the existing independent-body, microcell, oriented-contact and constraint implementations where compatible. A large intact assembly can be represented compactly, but the first true fracture must materialize bounded children without duplicate matter or overlapping geometry. Preserve constituent IDs, mass, volume, linear/angular momentum and a documented energy ledger, including damage work and dissipative loss. Test a clay vessel dropped against a floor, a wooden beam under ordinary bending, and differently sized joined cubes. Verify cracks, fragments, fine debris, stable contacts and exact save/restore. Use separate visual levels only, never simulate fragments with cosmetic particles. No generic perfect real-world physics claim.
6. **Tidefall consumer.** Connect the game through public native SDK/MCP operations. Add smooth travel over original seeded terrain, mining/building, persistent modifications and material-specific breakage. Retain existing controls and save compatibility or version/migrate explicitly. No second engine in the client.
7. **Benchmark.** On fixed hardware and settings report native terrain-generation throughput, memory/resident limits, traversal and page-load latency, physics step time, actual render/presentation times p50/p95/p99, frame/owner parity, checkpoint bytes, and frame-time hitches. Run repeatable same-M2 comparisons with matched Minecraft workload. 120 FPS is a goal (8.33 ms), not a guarantee.

The first milestone is bounded, deterministic native terrain generation and an initial resident window. It does not yet implement live cross-region physics, persistent procedural overrides, fine fracture, or a new playable world. Keep this PR in draft until its claims match executable tests.

## First measurements (Linux Cloud, Blood 0.0.26)

The native generator creates a bounded 8,192-cell, two-chunk initial window of the 8.8 trillion-position logical world.

| Representation | Bytes |
| --- | ---: |
| Canonical initial native checkpoint | 849,326 |
| Versioned virgin terrain recipe plus window bounds | 164 |

In five runs, regenerating the initial window from the recipe reproduced the same checkpoint byte for byte (SHA-256 `7004ec4c825f5204369af320892a4b79e35d6da676fbda6590d407086143926c`). Median generation was 0.634 ms versus 6.314 ms for loading the raw checkpoint. The size ratio is 5,178.8× and the latency ratio is 9.96× **for this fresh, unmodified fixture only**, not a new compression ratio for edited or active worlds. Existing compressed checkpoints are not the baseline. Editing even one cell invalidates the virgin recipe as a substitute. The current module uses existing material insertion and does not permit seed-based eviction or regeneration of an edited page.

Run `blood build vloodx.seeded_terrain_benchmark.main --release -o build/seeded-terrain-benchmark` then `build/seeded-terrain-benchmark`.

## Initial fracture qualification

The native cuboid refinement splits one homogeneous parent into eight disjoint children with inherited orientation and rigid velocity field. Recursive refinement preserved mass, volume, linear and angular momentum, and kinetic energy within the test tolerances. A separate fixture entered the existing oriented contact solver, detected gravity-driven floor contacts and restored exactly. A read-only component report recognizes groups of different-sized bodies linked by native connectors; a normal hanging-load test retired an overloaded tensile link and preserved body identities and group mass across checkpoint restoration. These are five focused release tests including the two terrain tests. No automatic subdivision based on material stress has been added; parent retirement, stable lineage, coupled sediment and atomic world ownership are still required.

### Cold initialization follow-up

Construct each fresh dry chunk once instead of reinserting it in the map per occupied cell. Comparing the old and new native binaries A/B/B/A on the same machine, with five samples per process, median generation times were 0.703 / 0.196 / 0.292 / 0.785 ms. The pooled median improved 3.66×. All four runs had the same 8,192 occupied cells and identical 849,326-byte initial checkpoint hash. The bulk path also matched ordinary insertion on a partial-edge region and after edits. Upper seed bits now contribute to the hash; the small original benchmark seed preserves its recipe and output. Six focused native release tests passed. [Raw results](../benchmarks/results/cloud-tidefall-seeded-bulk-abba-2026-12-30.json).

### Seed-aware travel and persistence

The native seeded session now retains a bounded ledger of visited chunks, including chunks edited completely empty. On a region change it stages the existing sparse transaction and fills virgin chunks once from the recipe; known pages use the existing physical packet instead. It stages the full bounded native checkpoint before committing, so a bad token or missing/corrupt page cannot partially replace the live world. Tests travel to a newly generated region and back, preserving a deleted voxel, the remaining body identities, the global granular clock, ordinary checkpoint state, and an entirely erased former chunk across restart. Eight targeted native release tests passed together. The active window is limited to 16 chunks and the visited ledger to 65,536 chunk keys. This is a correctness-first native prototype; first-visit order still determines allocated IDs, checkpoint staging copies work, and the only admitted stepping mode is the existing sparse granular solver. It is not yet exposed through the SDK/MCP or Tidefall, and does not enable mixed-fluid seam or continuous rendering.

### Region revisit performance

For already visited regions, stage a native deep copy of resident cells, page reservations and ledger state rather than decoding the world's own checkpoint. New regions retain the original validated checkpoint path. The existing size admission and final session checkpoint validation remain. The copy rebuilds canonical active indexes and is tested against the checkpoint loader with active grains, a cold page containing heat and moisture, independent mutation, restore and continuation.

On the same Linux Cloud host, the A/C/C/A benchmark performed 13 region switches per process (one virgin, twelve revisits). Median revisit time fell from 17.582 to 13.912 ms (1.264×, 20.9% lower). All four runs produced the identical 770,418-byte final checkpoint, preserved the deleted cell and original identity, and passed exact restart. The first-visit path is unchanged. Nine focused native release tests passed. [Raw results](../benchmarks/results/cloud-tidefall-region-revisit-abba-2026-12-30.json). Run `blood build vloodx.seeded_session_benchmark.main --release -o build/seeded-session-benchmark` and `build/seeded-session-benchmark`.

### Atomic geometric refinement

A native bounded refinement world now retires a homogeneous dynamic parent only after all eight children have been accepted by the existing oriented contact solver. Each split allocates eight new IDs; a versioned checkpoint preserves the parent/child lineage and physical state. The caller can refine previously created children, and retired identities cannot be reused. A two-level test produced 15 live bodies, preserved linear and angular momentum and kinetic energy, reached the floor under gravity, and reproduced the same checkpoint after 90 native steps. Capacity and minimum-size refusal leave the original checkpoint unchanged, and even a correctly rehashed checkpoint with impossible lineage is rejected. The session permits one homogeneous dynamic root and at most 32 live bodies; it does not yet remap bonds, attach material-specific damage laws, or provide automatic fracture. Twelve focused native release tests passed together.

### Native surface extraction

The derived surface packet identifies each cell by its physical ID and classifies its six faces as exposed to known empty space, unresolved at an unloaded frontier, or on the finite world boundary. The extractor reads the authoritative resident chunks and does not change the physics, generate terrain, or present unloaded matter as air. Tests compare direct local indexing with a slower six-neighbor world lookup, including an edited cross-chunk cavity, unloaded frontier and partial world edge.

Three native processes, each with six A/B/B/A rounds, reproduced the exact packet for 65,488 occupied cells and 11,752 surface cells in a 16-chunk window. Median extraction time was 10.059 ms for world lookups and 4.581 ms for direct indexing (2.20× faster). All runs matched the same surface SHA-256 and unchanged canonical checkpoint. This is a surface data benchmark, not raster FPS or proof of seamless visual rendering. Thirteen focused native release tests passed. [Raw results](../benchmarks/results/cloud-tidefall-surface-abba-2026-12-30.json).

### Resident surface cache

The seeded session owns an optional native surface cache keyed by a resident chunk's version and the six face-neighbor versions or availability states. The cache never enters a checkpoint and restores cold. Reclaiming, restoring, moving grains and editing on a chunk seam invalidate the relevant derived surfaces; switching the region invalidates frontier changes. Unloaded cells are still unresolved, not air.

Three native runs with alternating uncached/cached order, 12 unchanged frames and 12 ordinary local edits per run, compared exact packets on every iteration. Warm extraction decreased from a median 6.312 ms to 0.112 ms (56.32×); with edits it fell from 6.749 ms to 2.743 ms (2.46×), rebuilding five of 16 chunks per edit. Cold cache builds took 5.859–14.610 ms; cache duplicates at most the resident surface records (64 bytes each, at most 65,536 records or 4 MiB payload, plus containers). Final checkpoints and surface hashes match across all runs and restart. This is native surface packet extraction, not draw/present rate or whole-engine speedup. Fifteen focused native release tests passed and native lint passed. [Raw results](../benchmarks/results/cloud-tidefall-surface-cache-2026-12-30.json).

### Native seeded host

The experimental ABI adds managed seeded children to the existing host session. `vloodx_session_seeded_create` accepts a version-1 seed, logical dimensions, resident quota (1–16), and initial inclusive chunk coordinate bounds. `vloodx_session_seeded_load` accepts a bounded checkpoint up to 48 MiB. Both reserve 262,144 context units before admission; these are resource policy units, not bytes. Release with `vloodx_session_release` or destroy the owning context. Legacy world handles and their APIs are unchanged.

Use `vloodx_seeded_inspect` and `vloodx_seeded_availability` for actual cell IDs and availability, and `vloodx_seeded_erase` with a matching ID for ordinary edits. `vloodx_seeded_step` advances one native granular tick. `vloodx_seeded_stats` uses the same twelve-word layout as the sparse API. `vloodx_seeded_checkpoint` returns caller-owned UTF-8 bytes. `vloodx_seeded_region_plan` returns the existing region preview schema; persist outgoing packets before `vloodx_seeded_region_switch`, with the version, tick, token and incoming packet array. Short output returns the required bounded length without committing a region change; invalid input returns zero. The caller must durably store the page packets and session manifest together.

`vloodx_seeded_surface` returns a caller-owned packed array of 64-bit integers: schema 1, tick, version, count, then eight words per cell (x, y, z, physical ID, material, exposed, unresolved, boundary). A short buffer returns the required word count without writing; it may warm only the derived cache. Face masks use bits 0–5 for −x, +x, −y, +y, −z, +z. This is geometry, not a framebuffer; unavailable space is not exposed air. The existing native sparse solver remains authoritative.

On Linux, the compiler-generated C header and actual shared library passed the external seeded consumer and all four legacy consumers. It creates a logical 8.8-trillion-position world, edits a cell, verifies stable neighboring IDs, visits a virgin region, preserves the outgoing packet, restores a second independently owned handle, compares exact geometry, rejects invalid page data, returns without losing the edit, and checks short output, stale IDs and managed resource release. The preceding source revision passed 597/597 native release tests and all three CI workflows. Package smoke now builds this C consumer from the installed release archive. [C example](../examples/sdk/seeded_consumer.c).

### Native seeded perspective

The first native renderer reuses Vloodx's camera basis, directional lattice entry and exact slab math at Tidefall's fixed 0.5 m cell pitch. It reports actual physical owner IDs, axial and radial depth, and separately classifies a miss, occupied cell, and unavailable frontier. The frontier is an explicit neutral color, not a fake cell or air. The frame and camera pick agree on physical geometry after an edit. The renderer currently supports simple native pigment and directional illumination, not detailed materials, shadows, or continuous mixed physics.

A fresh compact resident-window index (at most 65,536 entries, 9 bytes per entry plus containers) replaces repeated native sparse lookups without changing state, geometry or depth. Three matched A/B/B/A processes at 320×180 produced identical six-word frame hashes, 34,922 visible and 21,636 unresolved pixels, and unchanged checkpoint hashes. Median reference latency was 71.560 ms; indexed 47.323 ms (1.51×). This is still far from the desired real-time full-resolution performance. [Raw results](../benchmarks/results/cloud-tidefall-perspective-index-2026-12-30.json).

The additive `vloodx_seeded_perspective_render` uses the existing 12-double camera contract and fills six words per pixel: RGB, kind (0 miss, 1 matter, 2 unresolved), physical ID, material, axial and radial f64 bits. Metadata: width, height, tick, visible, unresolved. Short output returns required words without writing. `vloodx_seeded_perspective_pick` returns kind, x/y/z cell coordinates, ID, material, and axial/radial metres and normal. The existing C consumer verifies frame/pick/physical-cell identity, short output and an unavailable frontier. All five native C consumers, check/lint, and 16 focused release tests passed locally; prior SDK head passed all three CI workflows.

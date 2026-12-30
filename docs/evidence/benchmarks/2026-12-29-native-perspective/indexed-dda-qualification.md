# Native perspective indexed DDA — actual Cloud qualification

> Historical development evidence, not a measurement or capability advertisement of the independent current main-based integration. See [independent corrected qualification](independent-qualification.md) for the actual new scope, corrected oracle comparison and limitations.

Base main 917e35f2eed23521b8c5bc6ca4861720c125cddc plus qualified perspective patch SHA 3ff6686955fcc20c3f767747b7ce282101527d1f5e00d178267f6c7908aac306. The exact tested optimization patch SHA-256 is c25836871f34ed48e1b4dbd84c0f987f71668d6daed5fe275363c95f5d770422. No change to public geometry query or any physical model. The two benchmark src trees differ only in the perspective file.

Blood 0.0.26 native Linux x86_64 (#9278c48e, store vintage #33f2e756); release mode, actual 8 task workers, same compiler, no altered visual settings, no JS/GPU. Cloud Xeon Platinum 8573C, 9 visible vCPUs. Sequential ABBA, other project workers held compute; before/after load averages documented, not dedicated bare metal. Full native 513/513, focused native perspective 6/6, check PASS, configured lint exit0. The new original-query sample oracle tests exact binary64 depth/radial, RGB/material/IDs through eight orientations and three fresh edited/stepped grid states. Existing fine/carve/clip/identity/worker/authority tests also passed.

## Actual matched results (milliseconds)

All 480 timed moving-camera 640×360 samples have identical deterministic trace digests, including RGB24, material, full u64 owner, axial and radial f64 bits. Actual shadow rays and native surface detail enabled throughout. Candidate renders fresh exact image, no cached imagery. Entire render API time includes the new per-frame index allocation/build. Physics timing separate (2 fixed model ticks per active frame); digests and final checkpoint outside the render timer. p50=median, p95/p99 nearest rank.

| Fixture / sequence | render p50 | p95 | p99 | <=16.667 ms of60 |
|---|---:|---:|---:|---:|
| Spillway 17 A1 |28.152|36.304|57.424|0|
| Spillway 17 B1 |21.519|27.095|29.502|1|
| Spillway 17 B2 |22.230|32.488|57.512|0|
| Spillway 17 A2 |29.156|40.597|87.975|0|
| Coastal plaza 12 A1 |87.794|149.226|184.150|0|
| Coastal plaza 12 B1 |55.405|68.887|104.422|0|
| Coastal plaza 12 B2 |56.279|76.834|129.561|0|
| Coastal plaza 12 A2 |75.688|103.114|146.507|0|

None meet 8.333ms. Both candidate runs improve medians and p95 versus both baselines for both fixtures. Median reductions ~21–26% wet and ~26–37% coastal across paired runs; p95 reductions 20–26% wet paired and 25–54% coastal paired. This is a local 640p native-render improvement, not a display FPS, broad engine improvement, 100×, scientific claim, or Mac result. Full 1920×1080 is still slow (extended qualification below).

Actual scene17 model: 60 distinct frames, initial tick30, final150, fixed 30Hz, 25,499 real cell moves, 18,949 actual water transfers, 8,583,730 summed visible water pixels, 161,122 fixed-view pixels whose native water identity/material/depth changed; water residual0. Every run exact final native checkpoint SHA 9d2ea10f58186a36a4ecc0b8303c4c36c4304818b833e8d8b2666756f5c50179. Model unchanged, independent of camera/render. Trace SHA after removing only physics_ns/render_ns: 799860c029e3b69e9ecab8f0a96edb80cbbe60abd4896a76da033b4538550523.

Actual scene12 model: camera moved with same static state tick0, 60 distinct real images; trace SHA 13c6f8b3969d596f605f8212cf34f28b65413da7c6e95d6d3dc76067b1afb3ab. Its larger lattice provides longer rays.

FHD sanity: three 1920×1080 active scene17 frames per build, all channels exact, full state checkpoint exact 9fba56978d367db443b88dae9e7112819911893d6851f94b7f60651aeb950037, 1,737 moves, 1,272 transfers, 1,359,334 changed fixed-view water pixels, ledger0. Trace SHA fa3e537c232beb84fd7c623f1f407144ad055efb166c487efdb051b3269c82bd. Median 244.707→240.023ms, max352.664→426.918; too short and noisy to qualify FHD performance. This initial short check alone cannot qualify FHD performance; later sustained native evidence follows.

## Reproduction

Use separate isolated native builds with same original perspective source and identical benchmark templates (copy `.blood.txt` to temporary `src/*.blood` only when building this fixture; do not leave duplicate .blood sources in repository). Apply incremental patch only to candidate. `blood build vloodx.perspective_bench.main --release -o build/perspective-bench`; run with `BLOOD_THREADS=8 build/perspective-bench 17 640 360 60` or `12 640 360 60`. FHD small check `17 1920 1080 3`. The per-frame raw result receipts accompanying qualification are summarized here; stable parity normalization removes only named timer fields. The two benchmark templates in this directory reproduce the workload. No postprocessing of output colors or geometry.

Next measurable research candidate: exact conservative empty-brick skip after profiling actual cell visits/ray/shadow hotspots; separately benchmark cold frame index costs versus empty traversals. No additional timing or build initiated after qualified comparison.

## Integration gating

This measured result is from the isolated native perspective base and indexed renderer only, before the separate hydrostatic host/SDK integration. The exact combined source must pass its full native regression, host C/MCP/CLI parity, legacy hydrostatic compatibility, packaging and CI prior to release. No new combined timing or full-world 100× result is implied.


## Subsequent sustained Full-HD exact qualification

Separate same-host evaluation used original perspective / indexed A / experimental empty-brick B / B / A / original, six 60-frame repetitions of native scene17 at **1920×1080**, same material sampling, real shadows, actual moving camera, independent fixed native model ticks. B is an unmerged, rejected optimization: it retained exact output but regressed compared with A. The indexed A implementation is unchanged.

| 60 actual frames per run | render median ms | p95 ms | p99 ms |
|---|---:|---:|---:|
| Original 1 | 276.028 | 339.576 | 369.726 |
| Indexed A 1 | 218.821 | 279.343 | 311.399 |
| Indexed A 2 | 225.047 | 286.425 | 388.593 |
| Original 2 | 308.554 | 446.141 | 517.812 |

Actual indexed A paired median improvement 20.7% and 27.1%, p95 improvement 17.7% and 35.8% in this named Cloud workload. No frame meets either 16.667 or 8.333ms; this is not a 60/120FPS result. The separate B experiment had render medians 240.606 and 276.646ms and p95 292.149 and 315.378ms, slower than A, and is excluded.

All 360 FHD frame receipts equal exactly (RGB24, material, full stable owner, axial and radial f64 bits). A further 480 moving 640×360 receipts are exact across A/B. FHD active-water trace SHA-256 18d44a9f9861c4e14bc51064053d807eeff52f72ad5bbb105655ad8c47b70ee3; native state checkpoint unchanged across variants and resolutions. 25,499 actual cell moves, 18,949 transfers, 77,254,113 summed visible water pixels, 1,450,108 changed fixed-view water samples, zero water ledger, tick30→150. Native CPU model/render independent. Shared Cloud Xeon Platinum 8573C, 9 visible vCPUs, 8 actual native workers, pinned Blood0.0.26 release, sequential paired runs. These isolated measurements precede the combined SDK/PR41 integration; no combined release or global 100× result is implied.

## Corrected clipped entry and structural host validation

The original indexed qualification above tested the prior forward-epsilon traversal. A later exact minimal native reproduction demonstrated that a ray clipped 1 nm inside the forward face of a 0.25 m occupied voxel skipped that owner, and a real ~1.4e-10 m radial interval at a near-diagonal crossing was skipped by a fixed tie epsilon. These are correctness defects, not performance shortcuts. Ordinary coarse and edited linked queries and the indexed renderer now share directional entry at the exact clipped/domain time with no artificial advance. Distinct representable crossings are traversed individually; equal boundary quotients advance together. The native regression also tests exact far contact, just-short miss, opposite direction, outward domain contact, and parallel tangent.

The corrected native parent is `77424a8769c8a7ddcfa5d09b4203aafa0b8f78d4`; the original perspective source stack was applied without overriding the parent's hydro fix or generated WebAssembly. Actual pinned Blood 0.0.26 check, 526/526 native release tests and lint passed. C/MCP/CLI now agree on all 33×33 indexed samples including the clipped center owner 4294967312 at distance/depth 0.749999999 m, with zero entry normal. The paired two-process MCP control exercised 80 structural camera/pixel rejects (valid nested values and explicit null) before transfer or residency dispatch; transfer serials/offsets, exact checkpoint, receipt/residency and clock state remained equal. Exact parent four-case hydrostatic C/MCP/CLI 240-tick test passed. Historical performance numbers above are not a benchmark of the repaired traversal. No new FPS or distribution claim.

A bounded same-Cloud old/new ABBA recheck of both ordinary FHD moving-view fixtures (six distinct frames per run, 48 total) preserved exact full RGB/material/owner/axial/radial trace digests and physical state: active spillway scene17 `0b299bc22ebe136634c2415f0d94cbd01e5296e7a6f5597afba7552391145389` with 3,455 actual moves, 2,541 transfers, zero ledger and 1,363,700 changing fixed-view water samples; coast scene12 `b9cfa6ebc7efb8c8e1c8174b3eab1b5fad5822bccd0bf8e54a65715a93c43486`. The deliberately constructed near-boundary and thin-crossing tests are the intended owner corrections. Diagnostic render medians were wet old269.158/217.312 vs corrected219.155/233.567ms and coast old466.268/463.419 vs corrected626.221/531.355ms. The latter may reflect extra directional-entry work; six-frame timing is not a performance qualification. Correctness takes precedence, and no target FPS claim is made.

### Camera axial parameter correction

Independent review of exact head `af92313` reproduced a floating-point inconsistency: at a centered 33×33 camera, origin (0.25,0.25,0.875), direction (3,4,0), the (2,3,3) cell's Y entry plane was exactly at axial 0.625 m, but the rounded unit-vector self-dot made far=0.625 miss. Scaling direction to (9,12,0) hit; clipping near=0.625 selected the preceding row. The camera now directly traverses its canonical q = F + uR + vU in global axial metres, using the same lattice interval selector and exact ties. Its selected axial parameter is retained in the camera hit; only radial output converts by the actual direction length, with exact unit scale at the center. Pick, C and JSON/CLI do not reproject an independently rounded hit point. The ordinary physical radial geometry-query path is unchanged.

Native release 528/528, focused perspective11/11, check and lint exit0. The native test matrix covers exact central and off-center far, one-ULP just-short/just-long, central exact near with preceding owner, one-ULP near shifts, exact proportional basis inputs, actual linked edited fine occupancy and opposite-direction far. Actual generated C SDK consumers and C/MCP/CLI host integration passed all 15 numeric cases and the existing 80 paired structural rejects; C pick's eight floating outputs equal the exact JSON hit and five frame words. Valid state/clock and ordinary isometric framebuffer remain unchanged.

Six old/new actual ordinary 640×360 views (three moving camera frames each active spillway and static coast, 1,382,400 total pixels), all RGB/material/owner/visibility and physical-state evidence identical. Axial and radial bits intentionally change because clipping/depth no longer passes through rounded reprojection. Maximum same-owner differences in these actual frames: axial 1.244e-13 m, radial 1.564e-13 m. These are bounded correctness comparisons, not a speed estimate or a claim of all-world equality; previous benchmark depth hashes describe their earlier numerical contract. No performance or 60/120 FPS claim.

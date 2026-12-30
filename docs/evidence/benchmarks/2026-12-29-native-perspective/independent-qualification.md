# Independent corrected native perspective qualification

Source base: main 6eff0e539c7914252a9c4cf26974cd50af0b8ea7 (tree f714b0cadd4d2aee593c871f64ed7d49a5d7e869), including the prior native batch and sparse halo work. Only the corrected ordinary perspective feature was ported from the prior development branch. The base has no perspective API, so **there is no matched perspective-versus-base result**. This measurement compares the corrected native unindexed geometry-query oracle with the actual indexed native renderer in the same Blood executable. Earlier isolated evidence in this directory is historical, not a measurement of this exact integrated tree.

## Matched ordinary native rendering

Pinned Blood 0.0.26, Linux Cloud x86-64, eight actual native task workers. Same camera path, shadow rays, material recipes, deterministic ordinary native scene, physical model and frame resolution. Two ABBA blocks per scene, sixteen measured moving frames per run, two untimed warm frames per mode. Entire native render API time includes the per-frame allocation and index; physics/digest/presentation are separate. Both paths use corrected directional entry and exact crossing rules. No alternate physical world or renderer backend.

| 640×360 scene | unindexed median of run medians | indexed median of run medians | unindexed observed run p95 range | indexed observed run p95 range |
|---|---:|---:|---:|---:|
| 12 coastal plaza (static world, moving view) | 62.763 ms | 56.065 ms | 74.741–90.841 ms | 54.927–114.333 ms |
| 17 spillway (actual native water and moving view) | 22.281 ms | 21.837 ms | 27.130–57.637 ms | 24.707–30.765 ms |

All native trace digests match, including RGB, full stable owner, material, axial and radial IEEE-754 bits; active world checkpoint SHA256 5f35716d7b7b10b8e8ede54bd033450c2621ca4ed501da033c383eebefd64c5f (actual tick30→62, 8,243 moves, 6,042 transfers, zero water residual, 152,491 changed fixed-view water samples). Static world tick remains zero. Indexed median is modestly lower (~10.7% coast, ~2.0% spillway); coast tail is variable and some runs regress. No broad optimization qualification, end-to-end frame cadence, target 60/120 FPS or platform equivalence is asserted.

Three-frame 1920×1080 diagnostic sanity per mode/scene also preserves every trace and active checkpoint exactly (SHA 9fba56978d367db443b88dae9e7112819911893d6851f94b7f60651aeb950037). Observed medians are coast591→471 ms, spillway222→197 ms; no frame meets 16.667 ms. These short runs are correctness evidence, not Full-HD performance qualification.

Raw trace is [independent-corrected-abba.log](independent-corrected-abba.log). Reproducible native sources [independent-bench-source.blood.txt](independent-bench-source.blood.txt) and [independent-bench-main.blood.txt](independent-bench-main.blood.txt). In an isolated source checkout copy these to temporary src/*.blood, build `blood build vloodx.independent_perspective_bench.main --release -o build/perspective-independent-bench`; run `BLOOD_THREADS=8 build/perspective-independent-bench 12 640 360 16 oracle` or `indexed` and likewise scene17. Use paired ABBA; remove temporary source files after building. Compare all trace lines after stripping only the named physics_ns/render_ns fields and confirm full native state checkpoint, not screenshots.

## Public and browser integration

Global ABI1 bit39 is exposed; bit38 is reserved and absent (exact global mask824633720831). Per-world bit25 only on ordinary supported 3D lattice. Existing supported shallow, sparse and batch capabilities remain. The public native camera API is not a movement controller. C/MCP/CLI exact optical selection and frame tests use full owner4294967312, clipped distance0.749999999, unchanged physical tick/checkpoint and independent external host. Native ordinary 8 perspective, 3 metric boundary and 1 linked fine directional-entry regressions, 2 prior sparse halo tests, check and configured lint passed. Structural MCP guards cover both camera/pixel and grid batch value/null key presence before stateful dispatch.

Regenerated native WebAssembly from this combined source using Blood0.0.26 and matching official Debian LLD19.1.7; SHA256 778bc84f7dad65dea94ef0a4ad160d57b02a1790c9313f969635c66eea069d2b, 1,661,583 bytes. Actual WASM shallow UI/geometry and display transport Node tests pass; this is a Node DOM adapter, not a browser presentation-performance claim.

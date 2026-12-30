# Native high-zoom mask group traversal

The parallel high-zoom raster visits existing mesh mask groups, skipping only
groups already known to contain no visible face mask. It keeps the original
near-to-far row order in all directions, including the clipped last group.
Water descriptor order, face masks, culling, depth ties, material sampling,
scene geometry and physical state are unchanged. There is no change to camera
quality, liquid physics or frame dimensions.

Baseline: `7a0519654dc2986cd7b949ffb00f0543f3aaa708`.
Candidate source patch SHA-256:
`a78b3cfffd7fde2934079a8373bc275842058a1c2eee3e10a6c2dfb2cb815ec3`.
Pinned Blood 0.0.26, native release build, eight workers.

## Correctness

Full native suite: 477/477 passing. Focused 13/13 passing, including exact
scalar/parallel packed RGB, ownership and f64 depth in actual scene 15 at
1920×793, detail 16, high zoom; clipped 17×11 rows, four turns and real edits.
At scene 15 tick 30, old scan visits 768,000 masks. The candidate checks 96,000
groups and 72,576 masks in 9,072 active groups (168,576 total byte probes,
78.05% fewer). This is an exact work count, not a timing claim.

Actual moving-camera traces use the existing native
[fixture and reproduction procedure](M2-HIGH-ZOOM-CAMERA-BENCHMARK.md):
initial 30 ticks, warmup tick 31, 60 measured native solver and raster
transactions (ticks 32–91) per trace, detail 16 and SI materials enabled,
zoom 6882→8000, pan (1232,-734)→(1550,-912), turn 2.
ABBA order, independent source archives and caches. Both M2 and Linux
ABBA sequences have 240 exact per-frame RGB/owner/depth digests and physical
state, camera and work metadata; each trace has 60 distinct frames.
Full initial/final state and final framebuffer SHA-256 match. Zero water ledger.

## Native target M2

Apple M2 Mac14,7, 16 GiB RAM. Native transaction (solver + raster), not
browser presentation or external capture. A1 preflight observed transient
fseventsd at 71% CPU and Orca helper at 21.9%; A2/B1/B2 did not show heavy
indexing. Both candidate runs beat even the cleaner A2 baseline. No thermal
or performance warnings. Disk minimum 2.93 GiB and target user idle.

| Metric | Baseline A1 / A2 | Candidate B1 / B2 |
|---|---:|---:|
| Combined p50 (ms) | 8.313 / 8.350 | 7.304 / 7.342 |
| Combined p95 (ms) | 8.887 / 9.026 | 7.992 / 8.406 |
| Raster p95 (ms) | 8.748 / 8.893 | 7.857 / 8.277 |
| Within 8.333 ms (120 budget) | 32/60 / 29/60 | 59/60 / 56/60 |
| Within 16.667 ms (60 budget) | 60/60 / 60/60 | 60/60 / 60/60 |

Thus 115/120 candidate transactions meet the 8.333 ms budget versus 61/120
baseline. One candidate run remains above 8.333 ms at p95, and five candidate
frames miss that budget. **Sustained 120 FPS is not established.**

## Independent Linux native benchmark

Intel Xeon Platinum 8573C, nine available logical CPUs, eight native workers,
no competing visible compile or benchmark process during ABBA. Actual scene,
quality and physical state same as above.

| Metric | Baseline A1 / A2 | Candidate B1 / B2 |
|---|---:|---:|
| Raster p50 (ms) | 22.152 / 20.169 | 17.689 / 17.669 |
| Raster p95 (ms) | 28.344 / 24.331 | 20.936 / 21.477 |
| Combined p95 (ms) | 28.740 / 24.559 | 21.214 / 21.685 |

22/120 candidate transactions within 16.667 ms, baseline 0/120; neither
build meets 8.333 ms on these traces. This validates a directional native
improvement on two systems, not a universal throughput guarantee.

## Reproduce

Use the existing `benchmarks/fixtures/highzoom-camera` templates, which
were verified byte-identical to the measured harness. See the linked
benchmark procedure; substitute baseline commit above and this change.
The `.blood.txt` templates must be copied into isolated source trees only
to avoid duplicate compiler module discovery. Raw traces are in
`benchmarks/results/{m2,cloud}-group-{A1,B1,B2,A2}.jsonl`.
Run `python3 benchmarks/fixtures/highzoom-camera/compare-group.py benchmarks/results/m2-group`
and likewise for `cloud-group` to reproduce the exact digest/state and
timing comparison. The no-retained-strip standalone candidate is the only
source change; the separate retained-buffer experiment remains unqualified.

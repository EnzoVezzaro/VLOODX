# Vloodx final-main native acceptance and matched benchmark

**PASS: scoped native functional acceptance.** No production-complete, scientific universal-fluid, or 60/120 FPS claim. Restore tail latency remains an observed regression; it is not waived or hidden.

- Engine commit: `d22199d0f3d32694ba9b28222aee62ad7d3b7c40` (tree `dbae02ffc206fb9797247558bb08b371fbc3d020`).
- Pre-close comparison: `6eff0e539c7914252a9c4cf26974cd50af0b8ea7` (tree `f714b0cadd4d2aee593c871f64ed7d49a5d7e869`).
- Native build: Blood 0.0.26 (#9278c48e), Linux x86-64 Cloud, release compilation; 9 visible CPUs and BLOOD_THREADS=8. Same machine and source-qualified build tree, no user Mac performance claim. The compiled pending PR commit `6002c1addaee0079343cfc77830d43d41cc6c341` and final merged engine commit have identical Git tree and zero diff; the detached worktree was switched to merged main before tests.
- Actual CLI doctor version: **0.7.5**. This evidence predates the intended v0.8.0 pre-alpha version/package change; verify exact release artifacts separately.

## Native end-to-end results

- New independent C SDK/MCP/CLI pipeline: identical authored material lattice, stable sand ID66 falling z5→z1 and resting against floor ID46; actual 30 Hz native clock advances 8 ticks via MCP 266,666,667 ns with no backlog, C/CLI reproduce byte-identical state. Read-only camera and ordinary ray select stable wall ID65 at 0.5 m. All 33×33 native five-word samples, owner/depth/material and checkpoint equal across all three paths. Invalid edits and camera unchanged; valid erase produces true miss, changed framebuffer. Fresh SDK/MCP/CLI restart and continuation reach tick12 exact SHA `63f791d4adfc3c136505b1d662108eebc2dde2de63bcbeb838bb8b503ed53cb6`.
- Native lab: two independent clients, zero water balance, exact full/delta native words. 1,734 ordinary independent cubes, physical edge125mm, actual cross-resolution 320×180→1920×1080→320×180 leaves SI geometry/clock and stable IDs unchanged; matched continuation and frame equal after 20 native ticks at 60 Hz.
- Large actual dry checkpoint: 215,768 cube bodies, 10,972,926 bytes, bounded upload/export, atomic malformed transfer rejections and exact continuation.
- Native mixed freeze/thaw conserves stable identity and exact C/MCP checkpoint; migrated owning mixed World exact continuation. Native dry constraints 180 ticks, stable pin/link and framebuffer hashes.
- Native regional rank-v2: actual guarded C/MCP history admission, 250 stable IDs in tested positive-pressure source-ordered merge; finite native crossing, coupling and restart cases. No claim of arbitrary active cross-region thermal/fluid halos.
- Supported shallow edits and restart exact; distinct isolated hydrostatic four authored cases ×240 ticks, native body ID34, exact C/MCP/CLI, pressure residual zero and energy residual ≤2.78e−17 J; not arbitrary buoyancy.
- Native C/MCP/CLI perspective numerical/linked/optical guards retain full stable ID4294967312 and exact five words; caller-owned reusable output buffer parity; 80 paired structural guard rejections. Native ordinary-agent batch 1/64/512 exact state/frame/continuation and atomic invalid rejections.

All 10 existing scoped external gates and the independent unified E2E passed; see individual raw logs and `report.json`. The raw harness does not call weapon-specific operations. Distinct authorities are qualified separately, not a fictitious unified all-physics world.

## Common native C SDK benchmark, final vs pre-close

Fixed 16×16×16 ordinary lattice, canonical quarter-metre axis queries, 64 actual native ray calls, 20 real fixed model ticks, one native checkpoint load. Fresh native processes in ABBA order, warm-up not measured, same hardware and exact workload; caller/FFI timing includes actual public calls. First 4 ABBA blocks×4 samples/leg =32 per mode; predeclared repeat 8 ABBA×4=64 per mode; pooled96 per mode. Each actual initial/query/final/continued hash identical (checkpoint642,660 bytes, 30Hz, continuation tick21).

Milliseconds p50 / p95 / p99 (nearest rank for p95/p99; p99 is max for ≤96 samples):

| Work | Comparison | Pre-close | Final |
|---|---|---:|---:|
| 64 queries | First 32 | 0.3585 / 0.5096 / 0.5898 | 0.3473 / 0.4626 / 0.5174 |
| 20 native ticks | First 32 | 0.0504 / 0.1297 / 0.1361 | 0.0492 / 0.0717 / 0.1229 |
| restore one checkpoint | First 32 | 3.1475 / 3.9176 / 4.9800 | 3.1085 / 24.3490 / 28.4543 |
| 64 queries | Repeat 64 | 0.3605 / 0.5350 / 3.4230 | 0.3613 / 0.6428 / 2.4733 |
| 20 native ticks | Repeat 64 | 0.0511 / 0.1532 / 1.1923 | 0.0501 / 0.0825 / 0.6838 |
| restore one checkpoint | Repeat 64 | 3.0842 / 3.6552 / 6.8373 | 3.1091 / 4.3008 / 5.0630 |
| 64 queries | Pooled 96 | 0.3605 / 0.5350 / 3.4230 | 0.3536 / 0.5672 / 2.4733 |
| 20 native ticks | Pooled 96 | 0.0510 / 0.1361 / 1.1923 | 0.0498 / 0.0825 / 0.6838 |
| restore one checkpoint | Pooled 96 | 3.1147 / 3.8906 / 6.8373 | 3.1091 / 4.9314 / 28.4543 |

**Interpretation:** exact functionality was retained. Pooled query/physics medians are essentially similar; physics tail is lower for this workload. Restore median remains near 3.11 ms, pooled p95 is 26.75% higher and p99 includes a 28.454 ms observation (baseline6.837 ms). The 24.349/28.454 ms final outliers were not repeated in the 64-sample repeat, but its p95 still rose from 3.655 to4.301 ms. No outliers removed and neither run superseded. No broad performance improvement established.

## Native Full HD perspective, one exact final SDK

Two actual ordinary native scenes, 1920×1080, same Blood CPU renderer, camera path, shadows/material recipes, same model clock and states. ABBA oversized/direct/direct/oversized; 60 actual moving-camera frames/leg, 120 per mode per scene (480 measured). Exact every native RGB24/full owner64/material/axial/radial word digest, tick, worker count, visible-count and state receipt. Only the required buffer length differs: direct N words versus oversized N+3 compatibility copy; untouched sentinel tail. Timing measures the public native render API, not browser display/capture or physics step.

| Scene | Buffer | n | p50 / p95 / p99 ms |
|---|---|---:|---:|
| 12 | oversized | 120 | 416.2274 / 492.4945 / 693.8667 |
| 12 | direct | 120 | 360.3648 / 406.4865 / 420.2854 |
| 17 | oversized | 120 | 202.3853 / 237.8756 / 420.8602 |
| 17 | direct | 120 | 147.4443 / 176.8390 / 193.6291 |

- Static coastal scene12: exact144,820 occupied stable IDs plus full material/owner receipt, no changes at tick0; full world checkpoint is unsupported for this large native grid, reported explicitly (not called a checkpoint). Direct buffer median 13.4% lower.
- Active spillway17: actual tick30→150, 18,949 transfers, zero ledger, 1,450,108 changed fixed-view water samples, exact final SHA `9d2ea10f58186a36a4ecc0b8303c4c36c4304818b833e8d8b2666756f5c50179`. Direct median 27.1% lower.
- These CPU Full HD perspective times are still well above 16.667 ms/60 FPS or8.333 ms/120 FPS. Older baseline has no perspective API; no cross-version FHD claim. No hidden quality/resolution reduction, no real hardware GPU claim.

## Native visible result

- `native-spillway-1920x1080.png`: literal Blood RGB extraction at actual tick62, native eight workers, stable checkpoint SHA `5f35716d7b7b10b8e8ede54bd033450c2621ca4ed501da033c383eebefd64c5f`, full five-word native SHA `6bdf73274715a5a0f7c5f3942279248abcbcf54e32c4b889117aaab1f4387503`. A close-up of the actual occupied-cube water, not photorealistic fluid shading or a generated mockup. PNG capture is outside benchmarking.

## Reproduction

Use pinned Blood to build the exact native release SDK, CLI/MCP/Lab, and constrained C consumer in the final engine checkout; build the C SDK alone in the pre-close baseline. Run the attached Python harness with `--root <exact final checkout> --main-sha d22199d0f3d32694ba9b28222aee62ad7d3b7c40 --baseline-root <exact pre-close checkout> --output <new evidence directory> --fhd-frames 60 --preview`. Reproduce the predeclared repeat with `repeat-common.py`, retaining first and repeat logs. Use the exact version/package smoke after the version bump.

Binary SHA256 identities and all raw run records are in `report.json`, `common-repeat/report.json`, `pooled-common.json`, and `manifest.json`. No native release status is inferred from a benchmark alone.

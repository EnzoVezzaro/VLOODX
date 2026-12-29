# v0.7.0 integrated world verification

Native baseline 97b2edf (integrates PRs #3–#5 and PR #6 starting point), followed by the release candidate's UI/scene library and schema evidence. Tested on Apple Silicon, Blood 0.0.26, local native CPU and actual Chrome. No display FPS claim.

## Same-world simulation

The coastal world starts at 192 × 128 × 40 coarse cells (48 × 32 × 10 m), with 146,353 occupied cells. One additional ordinary cube is painted before the run. The world is never reset during the sequence.

- Native hand release: the same cell ID 146410 is released at z20, falls under gravity, and rests at z10 with zero vertical velocity.
- Runtime fine resolution changes to eight subdivisions per edge (31.25 mm), preserving tick, coarse state and ID. At fit the renderer selects 4×; when zoomed it resolves 8×, submitting 1,197,593 faces (1,195,801 fine). Native raster duration was 38.69–40.55 ms for the tested viewport (640 × 360), not full game FPS.
- Water ripple changes the surface; water ID 32913 transitions from liquid to ice and back into liquid. During a frozen tick 27 thermal contacts are measured; cumulative thermal contacts reach 4,474 during the combined run.
- Scene rain and breeze cover all four quadrants. The native water accounting residual is zero at each checked step. The rainfall dose is accelerated for the lab, not a real weather forecast.
- Exactly one fine subcell is erased in the edited cube; logical occupancy decreases by one and the native renderer resolves the edited block. The coarse occupied count stays at 146,354. Fine edits are not a fully coupled physical subdivision of the entire world.
- Two executions reached tick 120 with identical state digest `479b54a57a5d03a3e05daedb56397732bf1482ea0b86fd2fa1c0340216d724d2`. The digest covers the supplied runs, water surface, phase markers, environment, tick and occupancy; it is not a save format or full-state replay guarantee.

## Actual browser

Chrome ran the same class of interaction through the native process and ended at tick 112, no page errors. The full native frame SHA-256 matches the displayed canvas exactly. The screenshot is 1218 × 572 native raster inside Matter Lab. A separate mobile check verified touch-sized tool slots, actual scene raster and resizing. Scene filters show five worlds, thirteen labs and eighteen total scenes; all seventeen native thumbnail routes returned HTTP 200.

- [Desktop](desktop.jpg)
- [Mobile](mobile.jpg)
- [Native run 1](native-run-1.json), [native run 2](native-run-2.json), [Chrome measurements](chrome.json)

The renderer, sparse halo, benchmark and material foundations are real; the authoritative voxel world remains bounded dense storage with linked sparse fine edits. General persistence, streaming, cross-chunk full-state authority, complete coupled pressure/phase/reaction/rigid solvers, and the stable public SDK are not yet implemented. Follow [the native runtime gates](../../NATIVE-WORLD-RUNTIME.md).

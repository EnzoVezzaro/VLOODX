# Native reactive soil capture

Same scratch terrain and camera, before and after 224 native contact stamps (14 passes, two parallel lines of eight contacts). Rendered using the native Blood RGB path, PNG converted losslessly from PPM. This is a close, deliberately low camera on coarse voxel geometry, not a claim of photoreal terrain.

| Before | After |
|---|---|
| ![Before](reactive-soil-before.png) | ![After](reactive-soil-after.png) |

Measured lane depression 0.020 m; adjacent depression 0.0014 m. 224 contact commits took 144147 ns in one isolated Cloud native run; this is not a comparative benchmark or FPS measurement.

To reproduce in a scratch checkout of this exact source, copy `capture.blood.txt` into `src/seeded_reactive_ground_capture.blood` and temporarily add `.Fs` to the scratch package capability list solely for writing two PPMs. Build `blood build vloodx.seeded_reactive_ground_capture.main --release --opt 3` with pinned Blood 0.0.30 and run in an empty output directory. Restore package and remove the scratch entry afterward. Neither the engine package nor the player save needs a filesystem capability change.

Tests: 808/808 native engine release tests; 71/71 native Tidefall/controller tests, complete headless gameplay replay (including water conservation and shore ascent). These results are from the terrain branch before merging the separately tested shared-inventory changes.

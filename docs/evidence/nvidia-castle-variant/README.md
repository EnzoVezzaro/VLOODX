# NVIDIA-designed castle variant (private native QA replay)

OpenCode 2.7.0 connected to NVIDIA's separate development endpoint, model `nvidia/nvidia/nemotron-3.5-lightning-30b-a3b`. A real native `companion_inspect` request returned the companion's limited nine-ray view and the explicitly pre-stocked QA bag; the model did not return a final design before that request's timeout. A subsequent text-only request to the same model used precisely that returned observation and the prepared-site constraints. It returned the following layout at 2027-01-02 00:13:53 UTC, exit 0:

```json
{"gate":6,"stairs":"north","crenels":"even","materials":["STONE","BRICK","CONCRETE","WOOD","TILE"]}
```

The [model receipt](model-design.json) records the observed input and exact JSON. Applied the [QA-only layout patch](qa-layout.patch) to the already verified native castle fixture on source `c96f90b0e8ccb0beeb81bfe7a4ff5d276b83542c`; it moves the gate from offset 8 to 6, changes the crenellation parity to even, preserves the north stairs and requested material priority, and updates the traversal coordinates. Run `TIDEFALL_COMPANION_CASTLE=1 bash examples/voxel-sandbox/desktop/headless.sh` on that private patched tree. The actual controller's movement, aiming, placement and collision rules build the resulting layout; no construction cells are directly inserted by the fixture. The initial flat site and 495-block bag are explicitly fixture state.

69/69 native gameplay/controller tests passed and the capture replay exited 0: 451 built blocks, occupied delta 451, wall stops at x=32762.28 with zero velocity, entry/exit verified, upper terrace reached +2.0000000018 m, inventory and save/reload exact. See [raw replay](replay.log). The screenshot is a losslessly converted native 960×540 capture; it is not generated art.

This is **model-selected layout, deterministic physical QA execution**. It does not claim autonomous long-horizon model execution of every block, or represent the player's save. The paced live companion in PR #113 has separately verified actual NVIDIA-driven gameplay actions.

![Native overview of NVIDIA-designed QA castle](nvidia-castle-native.png)

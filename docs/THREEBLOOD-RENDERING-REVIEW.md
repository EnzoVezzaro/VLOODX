# ThreeBlood reference for Vloodx rendering

Reference reviewed: [ThreeBlood](https://github.com/ThreeNativeHQ/threeblood/tree/3f8382e8c1b3491f0c766363daf594515c72621a), MIT, Blood 0.0.23 browser setup. Vloodx/Tidefall's current desktop build is pinned to Blood 0.0.28. Do not add a runtime dependency or assume compiler/API compatibility.

The repository's Jan 1 rendering stress results are useful as directional evidence, not a Vloodx physics comparison. Its 1280×720 tests use an RTX 2080, 4× MSAA and a hidden display on Linux/Chromium. ThreeBlood reuses static shadows; its comparison engines redraw them. The reported FPS does not include Vloodx's physical world step, material updates or independent capture.

## Next isolated experiments

1. Retained draw records for immutable visible chunks. Key by authoritative region/world and camera revisions; validate mutation, missing/evicted and restored regions. Keep exact ownership/material/depth in Vloodx.
2. GPU instance culling and shared mesh/material selection. Compare a real Tidefall region traversal with sparse and dense terrain, including near-plane cases and edits. Use CPU oracle occupancy/visibility receipts to reject missing or duplicated voxels.
3. Dirty-range upload batching with retained buffers. Preserve the previous buffer through host submission, invalidate on eviction or geometry changes. Measure transfer bytes, CPU frame collection and p95 separately. Instrument just one warmed frame for upload calls/bytes, indexed draws, passes and submissions, then restore the native methods before timing. Do not introduce per-voxel bridge calls.
4. Cache static shadow work only when all light and caster geometry revisions match. Verify moving objects, disocclusion and region reload.

Use identical scene, camera, output dimensions, quality and hardware. Count only frames that produce a newly presented texture; ThreeBlood found a redundant callback that doubled the reported Three.js rate without drawing. Collect native state and checkpoint hashes, owner/material/depth parity, frame time and memory. Test on M2 Metal and browser WebGPU separately, and keep CPU path as reference. No speed claim until the candidate passes exact parity and reproduces a win.

Sources: [Benchmark methodology](https://github.com/ThreeNativeHQ/threeblood/blob/3f8382e8c1b3491f0c766363daf594515c72621a/docs/performance/README.md), [warmed-frame counters](https://github.com/ThreeNativeHQ/threeblood/blob/3f8382e8c1b3491f0c766363daf594515c72621a/test/instances.mjs), [Performance probes](https://github.com/ThreeNativeHQ/threeblood/blob/3f8382e8c1b3491f0c766363daf594515c72621a/PERFORMANCE-LEARNINGS.md), [charter](https://github.com/ThreeNativeHQ/threeblood/blob/3f8382e8c1b3491f0c766363daf594515c72621a/CHARTER.md), [instance-culling design](https://github.com/ThreeNativeHQ/threeblood/blob/3f8382e8c1b3491f0c766363daf594515c72621a/docs/PRDs/done/PRD-036-instance-culling.md).

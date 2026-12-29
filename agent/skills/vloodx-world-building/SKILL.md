---
name: vloodx-world-building
description: Create and test physically editable voxel worlds using the native Vloodx Matter Lab.
---

Read [Matter Lab](../../../docs/VOXEL-LAB.md). Use the native voxel scenario
and stable cell/matter API; every structure must consist of physical voxels,
not just a rendered mask. Run `scripts/validate.sh` and then
`python3 studio/serve.py --port 4193`.

In the UI, verify the six scenarios, single-cell erase/inspect, paint, support
collapse and material conservation. Compare dense and active-cell solver
results before making optimization claims. The lab's connectivity solver
is not a real structural stress model and its water is cell-based.

# Native high-zoom fine detail: strict occlusion and cache bypass

The fixed-camera 1920×1080 LOD8 benchmark does not reproduce the reported near-camera River Highlands lag. On exact main `f9ad0df`, scene 13 at 1920×793, zoom 3053 produces scale 11.949215 (23.898 displayed buffer pixels per coarse cell) and actual LOD16, about 27,500–27,900 surface candidates and 5.17–5.54 million submitted faces. In this path, recording all tiny fragments and then potentially overflowing the bounded cache before drawing them again is excessive.

For actual detail ≥16 and projected scale ≥8, unlinked grid and normal shading only, the native renderer draws near-to-far using the existing deterministic maximum-depth / packed-owner tie comparator. A parent is skipped only if *every* pixel in a conservative projected rectangle already has strictly greater depth than the upper bound of any of its real relief, planar or glass trim faces. Equal depths are not culled. No change to geometry, shading, sample density, view or physics. Water is still rendered by the original native path. The existing solid layer is reused for genuinely unchanged cameras; other scene authorities, linked fine edits, debug grids and lower actual detail use the prior cache path. Face statistics reflect actual submitted (non-occluded) primitives, while the surface candidate count is unchanged.

Actual independent native Cloud ordinary Highlands A/B, all four turns including pan, fixed resolution/LOD and original renderer baseline. Whole packed RGB/owner and entire f64 depth buffers exact; all candidate counts identical. The first isolated run took about 0.80–1.08s before → 258–432ms after; final actual integrated path on a shared/contended host took about 0.99–1.17s → 359–731ms. These are cold native calls, not actual Mac performance or displayed FPS; timing varies and the high-zoom scene is still not close to 60/120 FPS. Raw final run in [actual Cloud result](../benchmarks/results/cloud-native-highzoom-f9ad0df.json).

```sh
blood build vloodx.native_highzoom_benchmark.main --release -o build/highzoom
build/highzoom
blood test --engine native --release --exact -k 'high zoom exact native detail preserves depth owners and color with material variety turns and pans'
```

Further work should partition exact row strips over actual disjoint pixel buffers and preserve the same world-space projection operation order, or avoid shading provably hidden samples before microtile enumeration. Do not substitute a lower LOD or change physics/camera to hide this bottleneck.

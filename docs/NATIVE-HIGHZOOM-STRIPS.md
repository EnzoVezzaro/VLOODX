# Exact native high-zoom row strips

The [high-zoom culling](NATIVE-HIGHZOOM-DETAIL.md) improvement avoids a pathological cold fragment cache. This second native stage partitions actual high-detail grid solids over disjoint framebuffer rows with the existing Blood task provider. Each worker owns only that strip's packed RGB/owner and f64 depth. A conservative per-parent projected bound assigns the original near-to-far ordered candidate to overlapping strips. Global projection, pixel coordinates, material detail, quality and physical state remain unchanged. Native original water supersampling/overlays execute after the joined solid stripes. The serial fallback and ordinary low-LOD framebuffer paths remain intact. Face counts represent submitted primitives (cross-stripe faces may be counted in multiple strips); physical/visible-cell counts are unchanged.

Actual Cloud 1920×793 Highlands scene, zoom3053, actual LOD16, eight Blood workers, compare against exact existing highzoom cull scalar. Entire packed framebuffer and every f64 depth value match in all four turns, including pan:

| Turn | Scalar cull ms | Pooled stripes ms | Workers |
|---|---:|---:|---:|
|0|339.422|150.277|8|
|1|347.606|121.810|8|
|2|492.017|121.517|8|
|3|376.972|120.004|8|

This is a one-pass cold benchmark under shared Cloud CPU load, not a Mac or displayed FPS result. The screenshot's high-zoom work is still above a 16.67ms deadline on the measured host; repeat on actual target and keep further optimization open. No quality/resolution reduction.

```sh
blood build vloodx.native_highzoom_parallel_benchmark.main --release -o build/highzoom-parallel
BLOOD_THREADS=8 build/highzoom-parallel
blood test --engine native --release --exact -k 'high zoom native pooled rows match scalar exact f64 depth owners and color including odd height and dry material quality'
```

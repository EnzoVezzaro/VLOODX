# Native dry-column exact local scratch

Only the pre-existing **large**, unconstrained, non-overlapping separated-column admission uses the gathered local-column solver. Small or off-lattice validated columns keep the scalar reference, and all general 3D contact paths remain unchanged. The candidate is not a new contact model, a particle approximation, or cross-column parallelism.

The native body array is still authoritative, with untouched ordering and stable IDs. The validated column order is a derived traversal. Each column gathers actual center Z, vertical velocity, mass (same reciprocal of inverse mass), metric offset, and starting Z into reusable bounded scratch of size tallest column. Both 1/120s substeps operate in that scratch, then scatter Z and Vz once. Each contact group uses the reference addition order, same weighted mass, position and velocity, and same floating divide. The computed weighted-q/mass mean is reused where the reference would repeat the exact same division. No reassociation, new FMA, changed tolerance, skipped body, or altered time. Moved count uses precisely the original threshold and starting Z.

## Exact actual-scene evidence

Baseline source `19eeca0826c9578d64014e207d990f180e33b504`, Cloud Linux x86_64, Blood 0.0.26. Two runs of actual dry Highlands scene 18 (215,448 bodies), three physical cube edges 250,125,50 mm. The benchmark executes both actual native column solver phases in alternating order after a discarded warmup, 20 measured paired ticks at each edge. At every tick, Z and Vz bit patterns, material, ID, scanned and moved counts match for every body. Final whole native checkpoints and 960×540 packed RGB/owner buffers are exact. Raw reports in `benchmarks/results/cloud-native-dry-columns-19eeca0-run{1,2}.json`. Final checkpoint SHA256 matches across both repetitions for each edge.

| Physical edge | Run 1 p50 ref→gathered | Run 2 p50 ref→gathered | Run 1 p95 ref→gathered | Run 2 p95 ref→gathered |
|---|---:|---:|---:|---:|
|250 mm|8.790→7.758 ms|6.421→6.028 ms|11.413→9.598 ms|7.703→7.922 ms|
|125 mm|7.598→5.792 ms|5.768→4.348 ms|8.837→7.402 ms|7.000→6.299 ms|
|50 mm|8.240→6.858 ms|5.483→4.047 ms|13.327→9.279 ms|10.334→18.918 ms|

Cloud timings are shared-CPU observations, not a target-device throughput guarantee. Medians improve in all six paired cases, but p95 is noisy and regressed in two repeat cases; no universal tail improvement or end-to-end 120 FPS claim. The measurement covers the real dry native solver phase, excluding first layout construction, raster, transport, and browser presentation. The diagnostic render and exact checkpoint checks are outside timed loops.

To reproduce:

```sh
blood build vloodx.native_column_scratch_benchmark.main --release -o build/native-column-scratch
build/native-column-scratch
blood test --engine native --release --exact -k 'cached aligned columns exactly match original contact ordering across edits and resize'
blood test --engine native --release --exact -k 'public dry Highlands scene independently resizes all solid terrain without erasing matter'
```

A matched actual M2 public-step and capture benchmark is still required. Keep the physical step clock independent of screen sampling. Do not substitute a different contact solver or lower quality to achieve a presentation claim.

The final public-path candidate build also ran both exact native tests (2/2 passed), then a third alternating benchmark. All hashes/bitwise state matched again. Third run p50 reference→gathered: 250mm 5.977→5.802ms; 125mm 5.246→5.691ms; 50mm 6.168→6.217ms. Its p95: 10.322→9.758, 7.593→7.756, 26.412→9.847ms respectively. Across all 60 pairs per edge, pooled medians were 7.121→6.520, 5.692→5.315 and 6.450→5.918ms; median within-pair ratios 1.120×, 1.134× and 1.221× (41/60, 46/60 and 45/60 wins). The third sample's mixed median reinforces the need to verify matched target hardware before claiming a reliable production latency win.

Target M2 three matching fixed 215,448-body native physical-size runs: solver p50/p95 at 250 mm 3.116/3.301→2.871/3.105 ms, 125 mm 2.602/3.111→2.474/3.060, 50 mm 2.458/2.836→2.388/2.682. Combined model+raster p95 12.348→11.520, 9.957→9.939 and 6.698→6.473 ms respectively. Small sizes also improve or remain flat. Native independent dry exact state/frame tests required; no sustained 120 claim. The simultaneous independent wet-cache candidate was rejected (archipelago p95 14.961→15.455, other wet tails generally worse) and is not shipped. [All target observations](../benchmarks/results/m2-native-dry-column-and-dirty-cache-2026-12-29.json).

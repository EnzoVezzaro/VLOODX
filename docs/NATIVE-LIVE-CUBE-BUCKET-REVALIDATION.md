# Native live cube bucket revalidation across contact passes

The bounded mixed scheduler continues to execute every original gravity, liquid/solid contact and support sweep. It now owns a transient candidate index for the duration of an invocation, shared by ordinary support and liquid/cube coupling. Before **each** original pass the index recomputes exact current pitch, current bounding extents and body count. It then compares every current authoritative cube center's exact integer bucket pair/triple with the previously indexed bucket at the same body array index. Only equal pitch, count and all bucket keys permit reuse of the cached ordered candidate spans. Exact current AABB query extents are always updated even if all buckets match. Otherwise the index is wholly rebuilt from current centers before the pass. This is exactly the original bucket-neighborhood function with current geometry, not a tolerance-based stale neighbor list. Actual narrow phase still reads the live body positions and velocities in original traversal order. No contact, iteration, clock, material exchange or physics model is removed; cache is transient and never serialized. Thermal phase-change support and external callers use the original function signatures through wrappers which create their own validated scratch index.

Native Blood 0.0.26 Linux x86_64, CPU affinity 3, exact base `ca7647db66853eb785e015a735653402deb56247`. Six alternating same ordinary dense coupled 5,120-body, 60-tick native benchmark runs:

| Variant | p50 ns | p95 ns |
|---|---:|---:|
| base | 20040957 | 49860684 |
| validated reuse | 17016400 | 24329140 |
| validated reuse | 17552104 | 36091383 |
| base | 21407115 | 32691303 |
| base | 19845407 | 37441366 |
| validated reuse | 18418044 | 30444806 |

Median per-run p50 20.041 → 17.552 ms (12.4% lower); median p95 37.441 → 30.445 ms (18.7% lower). All candidate p50 readings beat every base p50; cloud tails are variable and overlap, so target M2 tail qualification remains separate.

All six runs preserved byte-identical legacy snapshot SHA256 `203b29010962cf1c7f67850b5734cc12a85a6fc8a525481b584b614717479890`, complete checkpoint SHA256 `9f97129b3b592bed234425ef78736eef77acdb77fded316d925b668d0be13eda`, zero mass residual, energy residual 5.233287811279297e-5 J, 215440 thermal contacts and 449308 fluid contacts. Ten ordinary native targeted cases passed: direct comparison to fresh candidate lists for compact and sparse domains after within-bucket drift, exact bounding extent movement, actual bucket crossing, radius/pitch and body-count changes; existing span/direct index cases; native water-cube contacts; stable mixed IDs, thermal, wet soil drainage and water/ice/vapor phase continuation. No M2 timed, 120 Hz wall-clock throughput or render frame rate claim.

Target M2: six alternating runs, native 5,120-element dense 60-tick fixture, same Fourier-calibrated source on both sides. Median p50 11.989 → 10.347 ms; median p95 18.583 → 14.721 ms, all three candidate p95 below 16.67 ms. All six exact state/checkpoint SHA, mass, energy and contact ledgers match unchanged. This satisfies the sampled p95 60 Hz physics-only budget, not the 8.33 ms model's 120 Hz or combined raster/display target. [Raw M2 results](../benchmarks/results/m2-mixed-live-bucket-refresh-2026-12-29.json).

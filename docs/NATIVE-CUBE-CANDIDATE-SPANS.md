# Native immutable cube/contact candidate spans

The native direct cube index now caches exact ascending indices into a contiguous append-only array, returning integer offset spans instead of allocating and copying a candidate vector per lookup. Offset spans remain valid while other cache cells append. Dense candidate rows use reusable membership bits, extracted in ascending original index order; sparse fallback retains its original sorted list semantics. Existing vector-returning API remains compatible, with candidate arrays identical to direct independent bucket scan. Ordinary water/cube coupling, dry solid support and the existing water/solid thermal contact caller loops consume span indices in exactly the previous order; no contact, iteration, material or model change. Newer vapor/moisture callers retain compatibility behavior unless separately measured.

Exact base `821edb3a832a2c3ca467ff71cdd63f2d059f3d32`, pinned native Blood 0.0.26, Linux x86_64, CPU affinity 3. Six alternating 60-tick matched ordinary 5,120-element coupled fixture runs:

| Variant | p50 ns | p95 ns |
|---|---:|---:|
| baseline | 24211564 | 57629117 |
| spans | 23475988 | 43885623 |
| spans | 21875076 | 35056039 |
| baseline | 23141533 | 36826669 |
| baseline | 21324488 | 49162472 |
| spans | 21125053 | 41670696 |

Median per-run p50 23.142 → 21.875 ms (5.5% lower); median p95 49.162 → 41.671 ms (15.2% lower). Shared cloud tails vary and p50 ranges overlap; this is only scoped candidate evidence, not proof of target Mac or wall-clock 120 Hz.

All six runs preserved snapshot SHA256 `203b29010962cf1c7f67850b5734cc12a85a6fc8a525481b584b614717479890` and complete checkpoint SHA256 `9f97129b3b592bed234425ef78736eef77acdb77fded316d925b668d0be13eda`, zero mass residual, energy residual 5.233287811279297e-5 J, 215440 thermal contacts and 449308 fluid contacts. Seven native regression tests passed including stable span offsets and repeated cache reads against independent exact ascending reference in compact and widely separated ordinary worlds, padded edge cases, existing mixed contact/thermal and fluid candidate-row cases.

Clean rebase onto current integrated `5d9aefe96adf0ecc2612d02477d079fb157054dd`: 12 additional targeted native cases passed (span cache, rain into porous soil, wet-soil checkpoint, saturated elevated/floor behavior, four drainage cases, water/ice/vapor identity, deferred vapor condensation, phase migration). The integrated ordinary legacy 60-tick fixture preserved both exact SHA256 hashes and all listed ledgers. This run was functional verification, not a matched performance timing.

Matched M2 verification (three alternating runs on 2026-12-29, same 5120-body, 60-tick workload): median p50 13.096 → 11.912 ms; median p95 19.601 → 18.516 ms. All six runs retained identical complete snapshot/checkpoint SHA and exact contact/thermal/energy ledgers. This improves the dense physical workload, but still misses the 16.67 ms combined budget and the 8.33 ms 120 Hz budget.

[Raw target M2 measurements](../benchmarks/results/m2-mixed-candidate-spans-2026-12-29.json).

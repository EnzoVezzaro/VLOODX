# Exact buffered native liquid pressure neighbors

For 512+ ordinary liquid parcels, the pressure tick builds a sorted reference-position candidate graph at radius h+skin (skin=0.25h), where h is the original pressure support radius. Between Jacobi passes it validates that every current position moved no farther than 0.499 skin from its reference pose. Pair-relative motion is consequently bounded below one full skin, with a conservative 0.002 skin margin for floating-point boundaries. Before each original projection, and again before final velocity smoothing, it re-filters the expanded candidates from **current** positions using exactly the original squared-support predicate r²<h². Any displacement outside the guard rebuilds the expanded candidates first. No approximate/stale actual neighbor, neighbor-count cap, kernel substitution or altered sum order is used; ordered rows remain ascending. For lower counts the existing exact per-pass neighborhood build remains. The reference cache exists only inside one native pressure tick, not in any serialized or authoritative state; final thermal/phase/contact diagnostics still use the original current exact neighbor computation.

Base `0d0e769e3046b5c43feb99ae53803986918c0c70` (ca7647d plus exact cube bucket revalidation). Blood 0.0.26 native Linux x86_64, CPU affinity 3, six alternating matched runs of the unchanged 5,120-element ordinary dense coupled 60-tick fixture:

| Variant | p50 ns | p95 ns |
|---|---:|---:|
| base | 22190669 | 33079686 |
| buffered | 17234414 | 22656871 |
| buffered | 17859509 | 26808288 |
| base | 18356629 | 32459596 |
| base | 19001484 | 27150722 |
| buffered | 15449772 | 22543497 |

Median per-run p50 19.001 → 17.234 ms (9.3% lower); median p95 32.460 → 22.657 ms (30.2% lower). Every candidate p50 and p95 is below every base reading, despite visible shared cloud jitter. Mac target qualification remains separate; no 120 Hz wall-clock or render FPS claim.

All six runs preserved byte-identical snapshot SHA256 `203b29010962cf1c7f67850b5734cc12a85a6fc8a525481b584b614717479890` and complete checkpoint SHA256 `9f97129b3b592bed234425ef78736eef77acdb77fded316d925b668d0be13eda`, zero mass residual, energy residual 5.233287811279297e-5 J, 215440 thermal contacts and 449308 fluid contacts. Eleven native targeted tests passed, including an initially buffered but noninteracting parcel entering support without invalidating the reference, a formerly absent parcel crossing the guard and forcing rebuild, exact dense ordered rows after each consecutive projection, existing all-pairs reference, 4096 capacity, dispersed sparse, water/solid, porous-soil and water/ice/vapor continuation. Final exact benchmark re-run passed after avoiding unused buffer allocation in the below-threshold path.

M2 three matched pairs: median p50 10.060→8.828 ms and median p95 14.532→13.329 ms, all exact checksum/contact/energy/mass ledgers. The 120Hz model budget remains open. [Raw measurements](../benchmarks/results/m2-native-pressure-neighbor-buffer-2026-12-29.json).

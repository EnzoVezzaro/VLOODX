# Experimental bounded pressure graph scratch retention

Not qualified for default deployment on Cloud latency; candidate for matched target-hardware gate only. In native Fluid, reuse pressure neighbor/output and expanded candidate graph capacity, previous-position storage and a second velocity buffer. Every original graph is rebuilt/refiltered from current geometry, and the reference buffer is cleared and its current h/safety guard reset every tick. Every velocity entry is recomputed from the same fixed native state and the buffers are exchanged by ownership. Scratch is never persisted in checkpoints or exposed as physical authority.

To avoid retaining pathological dense AABB neighbor memory, track actual peak adjacency entries per scratch graph across every rebuild. Retain only if this high-water count is at most max(4096,128*current parcel count), ≤524288 indices at the 4096 quota; pressure expanded scratch additionally requires the original ≥512 activation. This is a row-count retention gate, not an exact allocator byte cap (vector spare capacity may exceed logical length). Oversized transient graphs are still fully evaluated with all physical neighbors but not retained after the tick. Position/velocity arrays retain at most the bounded parcel quota. A 256-parcel compressed ordinary liquid test measured adjacent count above retention ceiling, verified actual physical step succeeded, and observed discarded graph scratch; separate test verifies retained exact rows after native remove/reinsert plus spacing edit.

Base b5baebe (b132c38 + exact pressure buffer + official allocation-driven Jacobi and sparse-index scratch). Blood 0.0.26 native Linux x86_64, CPU affinity 3. Six alternating ordinary dense 5120-element 60-tick matched runs, true std.perf counters around physics interval:

| Variant | p50 ns | p95 ns |
|---|---:|---:|
| base | 17716537 | 23185692 |
| graph | 16848369 | 23054717 |
| graph | 17452464 | 27419634 |
| base | 17671399 | 25255042 |
| base | 17736647 | 27776213 |
| graph | 17553686 | 30422189 |

Base 8188 allocations / 290080682 B /0 copies; graph 5812 /188239690 B /0 copies, stable in all three measured runs (35.1% lower allocated bytes, 29.0% lower allocations). Median p50 17.717→17.452 ms (1.5% better); median p95 25.255→27.420 ms (8.6% **worse**). Cloud latency is variable, and this candidate is **not** a timing-qualified improvement. Retain only after target M2 matched comparison and assessment of retained scratch memory.

All six runs preserved exact state SHA256 `203b29010962cf1c7f67850b5734cc12a85a6fc8a525481b584b614717479890` and complete checkpoint SHA256 `9f97129b3b592bed234425ef78736eef77acdb77fded316d925b668d0be13eda`, zero mass residual, energy residual 5.233287811279297e-5 J, 215440 thermal contacts, 449308 fluid contacts. Nine native tests passed, including actual bounded disposal, fresh-row parity after parcel reorder/resize, Jacobi, sparse/direct, water/solid, porous soil and phase continuation.

Target M2 accepted bounded memory improvement: exact 600-tick physical snapshot/checkpoint for all six runs; native allocation volume 6.636→5.614 GB accumulated over 600 steps (15.4% lower; not process peak RSS), allocations523,072→498,556; median p95 23.606→23.216 ms (essentially flat), individual baseline p95 36.903/23.270/23.606, candidate 23.156/23.216/23.403. Retain for reduced churn with no material sustained regression, not a claim of 120Hz. [Raw actual 60/600-tick pairs](../benchmarks/results/m2-native-graph-scratch-2026-12-29.json).

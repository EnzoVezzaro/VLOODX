# Native dense cube-contact direct index

At exact base `0f4aab45e1162657b229a0f879a51cb407002da9`, native Linux profiling of the ordinary 60-tick dense mixed fixture (1,024 solids and 4,096 liquid) identified 906.43 ms of particle neighbor construction, 247.17 ms of pressure projection, 16.84 ms of pre-coupling density diagnostics, 30.44 ms of velocity reconstruction/smoothing, and 732.37 ms of repeated cube/liquid coupling. These are component totals from temporary native instrumentation, not a mutually exclusive breakdown of all world work; the instrumented run preserved the exact state/checkpoint hashes below. No instrumentation is shipped.

The new bounded direct cube index replaces the per-pass bucket hash-vector insertion and repeated candidate-cache hash lookups for compact local cube geometry. It maintains original stable indices and exact sorted candidate order, not a new collider or physics authority. Two empty padding cells on every axis permit queries one bucket beyond the occupied range. It activates only at 48+ bodies when the padded occupied domain is no greater than 32,768 cells and 12 cells per body; the original map remains the fallback for dispersed worlds. The pitch, inclusive search, broadphase AABB bounds, caller traversal, actual narrow phase, contact solver, material exchanges and all native time/iteration budgets remain unchanged. Both indexes are rebuilt from the same authoritative centers when callers request a pass.

Pinned Blood 0.0.26 native Linux x86_64, CPU affinity 3. Six alternating matched ordinary 5,120-element, 60-tick runs, original/candidate/candidate/original/original/candidate:

| Variant | p50 ns | p95 ns |
|---|---:|---:|
| original | 38949518 | 55790274 |
| candidate | 30744075 | 41198506 |
| candidate | 25530211 | 42954510 |
| original | 30240060 | 49814094 |
| original | 33629169 | 47358561 |
| candidate | 28088650 | 55437403 |

Median of per-run p50 33.629 → 28.089 ms (16.5% lower), median p95 49.814 → 42.955 ms (13.8% lower). Cloud variance is visible; one candidate tail overlaps baseline. No M2 timing claim, 120 Hz wall-clock throughput or display FPS claim.

All six runs preserved snapshot SHA256 `203b29010962cf1c7f67850b5734cc12a85a6fc8a525481b584b614717479890` and complete checkpoint SHA256 `9f97129b3b592bed234425ef78736eef77acdb77fded316d925b668d0be13eda`, zero mass residual, energy residual 5.233287811279297e-5 J, 215440 thermal contacts and 449308 fluid contacts. Six native targeted tests passed, including exact sorted candidate arrays against an independent original bucket scan in dense and widely separated domains, padded edges/out-of-range queries, repeat cache retrieval and original ordinary mixed/thermal cases.

Run `blood build vloodx.mixed_dense_benchmark.main --release -o /tmp/mixed-dense`; `/tmp/mixed-dense` on the same hardware before promotion. No physical iteration, participant or render-quality reduction is used.

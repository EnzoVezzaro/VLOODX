# Native Blood optimization research: pinned 0.0.26

Source: official [Blood performance guide](https://github.com/anomalyco/blood/blob/dev/docs/guide/perf.md), [ownership guide](https://github.com/anomalyco/blood/blob/dev/docs/guide/ownership.md), [native concurrency guide](https://github.com/anomalyco/blood/blob/dev/docs/guide/concurrency.md). The exact 0.0.26 compiler shipped `blood guide perf` and supports the build flags used here. Upstream dev features are not assumed to exist in this pinned version.

## Compiler experiments on actual M2

All variants ran the same 5,120-element ordinary mixed 60-tick scenario, with all exact snapshot/checkpoint SHA and contact/conservation ledgers unchanged. Median of three interleaved runs per variant:

| Blood compiler settings | p50 physics | p95 physics |
|---|---:|---:|
| Portable default `--release` | 10.260 ms | 14.662 ms |
| `BLOOD_CPU=apple-m2 --opt 3` | 10.185 ms | 14.649 ms |
| Plus `--lto thin` | 10.346 ms | 14.258 ms |
| Matched LTO repeat | 10.478 ms | 14.299 ms |
| PGO trained only on same scenario | 9.338 ms | 13.470 ms |

The native PGO compiler warned of 248 live unprofiled functions across 25 of 94 units. This is directional evidence for a separate representative, multi-scenario PGO qualification, not a justification to ship machine-specific single-scenario code or change the portable package baseline. The 120 Hz physical budget remains 8.333 ms. Reproduce the controlled build with `blood build vloodx.mixed_dense_benchmark.main --release`, then Apple-M2 specific `--opt 3 --lto thin`, PGO generation in a temporary directory and the matching `xcrun llvm-profdata merge`, then `--pgo use=...`. Compare exact state and checkpoints before accepting any speedup. [Raw measurements](../benchmarks/results/m2-blood-native-compiler-flags-2026-12-29.json).

## Next evidence-driven Blood techniques

- Native sampling, line/assembly, allocation and hidden-copy checks with `blood profile`; use exact workload and compare release builds. Track per-worker allocations, bytes and buffer copies.
- Reuse hot capacity with `Vec.clear`/truncate; prefer borrowed candidate spans and ownership move over hidden Vec.get cloning. Preserve all current physical iterations and floating-point accumulation order.
- Native structure-of-arrays and SIMD are candidates where actual measured memory layout benefits. Do not trade IEEE behavior for speed or claim vectorization before checking emitted code and native parity.
- Existing native scoped tasks already write disjoint final frame slices. Compare work distribution, cache traffic and independent shape/geometry descriptors, never lower quality invisibly.
- Official first-party GPU/shader/material packages require separate pinned API and hardware verification. Any future GPU backend must consume the actual native authoritative geometry/state, keep CPU reference and depth/owner parity, and never add a separate simulation. No external renderer or desktop application is required for the core product. The current product renderer remains native Blood CPU raster; no GPU backend claimed.

Actual native M2 `blood profile --lines --alloc --heap-live` on pressure-buffer implementation: 209,100 allocations, 375.4 MiB allocated, 6 buffer copies including setup/checkpoints, zero live heap at exit in the instrumented process. Sampled hotspots (281 mapped samples): dense_neighbors_at 16.7%, pressure_rebuild 14.6%, project_from 14.6%. The hot-loop allocation reports drove exact reused scratch and sparse bucket candidate optimization. Sampling percentages are directional, not production timing.

### Latest pressure/allocated-scratch candidate experiment

Exact 2c5edfe target M2 repeated PGO experiment under the same physical workload: LTO p50 8.826 / p95 12.927 ms, PGO p50 7.844 / p95 11.754 ms. All six complete snapshots/checkpoints and conservation/contact ledgers remain identical. The median physics time is now within 8.33 ms, but p95 is not; no 120 Hz guarantee. Compiler warns of 249 live unprofiled functions across 26/94 units. [Raw latest figures](../benchmarks/results/m2-blood-native-pgo-pressure-latest-2026-12-29.json).

### Astra independent thermal-cache experiment (rejected on target timing)

The Orca Astra agent produced a 16-entry per-pass material property cache in native `mixed_thermal.blood`, reused constant liquid mass/reach, and preserved every physical interaction. VM regressions passed, and all six actual M2 600-tick runs reproduced exact state/checkpoint/ledger. Matched median baseline p50 20.904 / p95 22.408 ms, candidate 21.410 / 22.834 ms, same allocations and bytes. No convincing sustained performance benefit, so the code is **not shipped**; preserve the evidence and use phase-specific profiling before another candidate. [Raw M2 experiment](../benchmarks/results/m2-astra-thermal-cache-experiment-2026-12-29.json).

Astra next delivered the explicit native mixed phase profile, actual M2 sustained 600-tick state exact. Late median pressure/liquid 7.526 ms, coupling 7.082 ms, gravity/support 3.726 ms, thermal 2.975 ms. These measured costs prioritize exact liquid/contact and support optimizations over speculative tiny thermal cache changes. [Phase trace](NATIVE-MIXED-PHASE-TRACE.md).

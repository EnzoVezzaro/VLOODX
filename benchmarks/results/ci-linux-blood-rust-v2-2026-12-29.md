# Blood vs Rust — sparse storage and granular simulation, v2

- Date: 2026-12-29
- Workflow: [Vloodx language comparison run](https://github.com/EnzoVezzaro/VLOODX/actions/runs/52523133796)
- Host: GitHub-hosted Ubuntu 24.04.5, Azure, Linux 7.0.0-1020, x86_64
- Blood: 0.0.26
- Rust: 1.101.0, `-C opt-level=3`
- Samples: five fresh-world repetitions per implementation.
- All parity assertions passed.

## A. Sparse storage/query/edit workload

128×128×64 logical world; 16³ chunks; 512-chunk cap; deterministic 18% material fill; 500,000 random reads; 50,000 edit attempts; final full-volume checksum.

**Deterministic final state:** 188,799 occupied cells; 256 allocated and active chunks; full checksum 765,032,258; query checksum 8,316,626,614.

| Phase | Blood median | Rust median | Relative result |
|---|---:|---:|---|
| Build/fill | 11.177 ms | 17.000 ms | Blood 1.52× faster |
| 500k random reads | 5.785 ms | 3.568 ms | Rust 1.62× faster |
| 50k edits | 8.801 ms | 4.727 ms | Rust 1.88× faster |
| Full-volume checksum | 8.080 ms | 5.288 ms | Rust 1.53× faster |

Peak process RSS (includes runtime/allocator overhead): Blood 27,596 KiB; Rust 26,676 KiB.

## B. Sparse granular solver workload

32×32×128 sparse world; fixed 32×32 floor; 16×16×8 sand pile starting high above the floor; one unmeasured warm-up tick; then 100 measured fixed ticks, five fresh-world samples. Both implementations use the same active-cell scheduling, downward/diagonal movement order, settled-cell deactivation and neighbor wake policy.

**Deterministic final state:** 3,072 occupied cells; 8 allocated chunks; 2,048 active grains; 206,848 moves and active-cell scans; checksum 1,262,345,195.

| Metric | Blood median across samples | Rust median across samples | Relative result |
|---|---:|---:|---|
| Median step time | 1.022 ms | 1.042 ms | Blood 1.02× faster |
| p95 step time | 1.062 ms | 1.078 ms | Blood 1.02× faster |
| p99 step time | 1.077 ms | 1.156 ms | Blood 1.07× faster |
| Total 100-step time | 102.564 ms | 104.518 ms | Blood 1.02× faster |

Peak process RSS: Blood 3,096 KiB; Rust 3,544 KiB.

## Interpretation

The granular solver result is close: Blood is about 2% faster at median and total time in this one CI run, with a larger p99 advantage. The storage workload is mixed: Blood builds/fills faster, while Rust reads, edits and scans faster. RSS differs by only about 3.4% for the storage test and favors Blood for the small granular fixture.

This does **not** establish that Blood is generally faster than Rust. The benchmarks compare two implementations with matched operation sequences, not the whole Rust or C++ game-engine ecosystems. Container/runtime design, compiler optimization, memory layout and workload shape are all relevant. These figures are a baseline for optimization, not a final language decision.

## Caveats

- One shared GitHub-hosted x86_64 runner; not dedicated hardware or an Apple Silicon measurement.
- Five repetitions; no statistical confidence interval.
- RSS is process peak RSS, not isolated cell payload, allocator fragmentation or GPU memory.
- The granular model is a small cellular sand solver, not a validated DEM, rigid-body, frictional granular, fluid, structural or multiphase solver.
- The storage checksum scans the full logical volume; it is not a rendering or physics throughput metric.
- No SIMD, parallel jobs, GPU compute or production renderer was measured.

## Next measurement gates

1. Repeat on a dedicated Apple Silicon machine and dedicated Linux hardware.
2. Add per-allocation and per-chunk memory instrumentation, cache misses and bandwidth counters.
3. Add rigid-fragment collapse, fluid breach and heat/reaction workloads with identical invariants.
4. Compare a complete Godot + Voxel Tools + Jolt fixture and Luanti end-to-end; do not infer full-engine performance from this Rust kernel.
5. Profile Blood map/active-index costs, then benchmark alternate SoA layouts and packed material/identity channels.

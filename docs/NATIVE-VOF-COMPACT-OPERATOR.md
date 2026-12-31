# Compact cut-cell pressure operator

The coupled cut-cell reference repeatedly applies the same pressure operator during conjugate gradient. Most rigid-boundary rows are zero, and face areas never change during a solve. For grids with at least 32 horizontal cells and a nontrivial finite initial residual, the solver now builds a compact array of face endpoints, squared area and mass, plus an ascending list of nonzero rigid-boundary rows. Smaller grids and zero-iteration solves keep the original path.

The full reciprocal operator C M⁻¹ Cᵀ, face traversal order, rigid-row summation order for nonzero rows, divisions, convergence target, final pressure diagnostics and updates are unchanged. The final energy and adjoint checks still use the original operator. The compact records require 32 bytes per open face (at most 15.2 MiB of face payload under the existing 48 × 48 × 72 grid cap), plus sparse indices and ordinary vector allocation overhead. This scratch lasts only for the projection.

## Native results

Cloud Linux, Blood 0.0.26. Three processes, six interleaved reference/default pairs per case. The measured duration includes the complete projection and scratch construction but excludes model construction and result encoding. Every pair returned identical serialized pressure, face velocities, body velocities, forces, torques, residuals and iteration count.

| Grid width | Case | Reference median | Compact median | Reference p95 | Compact p95 |
|---:|---|---:|---:|---:|---:|
| 32 | gravity | 465.83 ms | 402.02 ms | 998.30 ms | 712.03 ms |
| 32 | moving cube | 530.81 ms | 350.10 ms | 1029.24 ms | 533.62 ms |
| 48 | gravity | 4034.33 ms | 2919.91 ms | 4938.40 ms | 3855.80 ms |
| 48 | moving cube | 3426.23 ms | 2915.31 ms | 4907.34 ms | 3605.41 ms |

All twelve enabled per-process medians improved. A forced-compact trial also measured 16 and 24 cells, but the 24-cell moving case regressed in the tail; neither smaller grid enables the new path by default. Their final timings are unchanged-code controls, not speedup claims. Raw trials and final samples: [cloud-vof-compact-operator-2026-12-31.json](../benchmarks/results/cloud-vof-compact-operator-2026-12-31.json).

```sh
blood test --release -k 'compact cut-cell' --show-output
blood build vloodx.vof_sparse_row_benchmark.main --release -o build/vof-compact
./build/vof-compact
```

This speeds the fixed-geometry coupled reference, not production mixed PBF fluid simulation or real-time world rendering. It does not qualify moving-interface physics or change the pressure equation. The larger reference grids still take seconds per solve.

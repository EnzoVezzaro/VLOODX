# Modified incomplete Cholesky pressure reference

The coupled fluid/rigid reference uses Jacobi-preconditioned conjugate gradient by default. An explicit Blood API, `project_mic_reference`, tests a stronger preconditioner on the same pressure equation. It retains the default compact operator where enabled and the full reciprocal solid/fluid operator C M⁻¹ Cᵀ.

The factor uses the fluid graph's nearest-neighbor off-diagonals and the full diagonal (including rigid contribution). Modified incomplete Cholesky compensates for dropped upper-neighbor fill with coefficient 0.97. If a pivot falls below 0.25 of its original positive diagonal, that original diagonal is used instead. Storing inverse square-root pivots enables symmetric forward and backward substitution. The resulting positive triangular factor is used only as a preconditioner; the actual pressure operator, convergence target, momentum correction and final dense energy/adjoint checks are unchanged. See [Bridson and Müller-Fischer, SIGGRAPH fluid simulation notes](https://www.cs.ubc.ca/~rbridson/fluidsimulation/fluids_notes.pdf), chapter 4.

The default Jacobi loops retain their original arithmetic. The hash of each default projection at widths 16, 24, 32 and 48 matches the corresponding PR85 receipt, including pressure and velocities. No default world, MCP or SDK path selects MIC.

## Native measurements

Cloud Linux, Blood 0.0.26. Three separate processes, four alternating Jacobi/MIC pairs per case; timer includes factor construction and the entire pressure projection, excluding model construction and result encoding. Nearest-rank p95 across 12 samples is the maximum. Same tank, cube, initial velocities and tolerance.

| Width | Case | Jacobi → MIC iterations | Median ms (Jacobi → MIC) | p95 ms (Jacobi → MIC) |
|---:|---|---:|---:|---:|
| 8 | gravity | 80 → 31 | 2.09 → 1.36 | 5.09 → 4.12 |
| 8 | moving cube | 87 → 28 | 2.54 → 0.83 | 7.86 → 4.10 |
| 16 | gravity | 165 → 38 | 25.24 → 11.68 | 31.66 → 17.08 |
| 16 | moving cube | 173 → 36 | 19.90 → 8.03 | 26.85 → 16.39 |
| 24 | gravity | 268 → 50 | 105.71 → 45.99 | 145.51 → 193.68 |
| 24 | moving cube | 266 → 48 | 104.97 → 42.53 | 348.30 → 85.09 |
| 32 | gravity | 358 → 64 | 288.41 → 128.49 | 464.54 → 264.74 |
| 32 | moving cube | 358 → 60 | 237.16 → 119.40 | 330.64 → 163.62 |
| 48 | gravity | 543 → 89 | 2596.16 → 777.86 | 3826.28 → 1021.42 |
| 48 | moving cube | 542 → 87 | 2893.46 → 858.71 | 3837.88 → 1024.06 |

All per-process medians improved; the 24-cell gravity tail regressed, so this remains an explicit reference method. The 48-cell cases converge in approximately six times fewer iterations and solve 3.34–3.37× faster by median. Unlike an exact arithmetic optimization, the changed iteration path gives small numerical differences: maximum pressure difference 1.08e-9 Pa, face speed difference 5.28e-12 m/s, body translation difference 1.67e-14 m/s, angular velocity difference 1.89e-13 rad/s, force difference 7.83e-13 N, torque difference 1.48e-14 N·m. Maximum actual MIC divergence 5.67e-10 /s, energy projection residual 2.37e-13 J, body impulse residual 6.94e-18 kg·m/s. Tests also cover a different cube size and position, light/neutral/heavy densities, two liquid heights, and exact zero-iteration rest. An ordinary IC(0) trial is included for comparison: it reduced iterations but lost time in some cases.

Raw: [cloud-vof-mic-reference-2026-12-31.json](../benchmarks/results/cloud-vof-mic-reference-2026-12-31.json).

```sh
blood test --release -k 'modified incomplete Cholesky' --show-output
blood build vloodx.vof_mic_benchmark.main --release -o build/vof-mic
./build/vof-mic
```

This validates an alternate solver for the fixed-geometry reference, not ongoing fluid/solid transport, production PBF or real-time rendering. Large-grid projection remains far too slow for real-time use. No claim of general physical convergence or universal speedup.

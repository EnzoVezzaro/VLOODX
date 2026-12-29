# Blood vs Rust sparse storage — first CI measurement

- Date: 2026-12-29
- Workflow: [Vloodx language comparison run #8](https://github.com/EnzoVezzaro/VLOODX/actions/runs/52521897748)
- Host: GitHub-hosted Ubuntu 24.04.5, Azure, Linux 7.0.0-1020, x86_64
- Blood: 0.0.26
- Rust: rustc 1.101.0, release optimization level 3
- Workload: 128×128×64; 16³ sparse chunks; 256 allocated chunks; 188,799 occupied voxels; five fresh-world samples per implementation.

## Deterministic correctness

<badge>Passed</badge>

All five paired samples matched:
- occupied cells: 188,799
- allocated chunks: 256
- active chunks: 256
- final world checksum: 765,032,258
- random-query checksum: 8,316,626,614

The comparison workflow fails on any mismatch before it accepts timing output.

## Median timings

| Phase | Blood | Rust | Faster in this run |
|---|---:|---:|---|
| Build/fill | 5.877 ms | 8.419 ms | Blood, 1.43× |
| 500k random reads | 2.935 ms | 1.159 ms | Rust, 2.53× |
| 50k edit attempts | 1.975 ms | 2.094 ms | Blood, 1.06× |
| Full-volume checksum | 6.471 ms | 3.768 ms | Rust, 1.72× |

The initial result is mixed. Blood is faster in this build/fill and edit workload; Rust is faster in random reads and full-volume traversal. This is exactly why we need representative workload benchmarks rather than declaring a language winner.

## Important limitations

- One GitHub-hosted x86_64 runner, five repetitions, no dedicated hardware pinning.
- This is a storage/query/edit microbenchmark, not the full physical simulation.
- It does not measure memory RSS, allocation counts, cache misses, multithreading, GPU, renderer, physics fidelity, compile time or integration effort.
- The Rust kernel uses a fixed indexed chunk table while Blood uses a map; the storage design is similar but the runtime/container implementations are not identical.
- Do not extrapolate these numbers to macOS/Apple Silicon, desktop game performance or 1M/10M active moving voxels.

## Next benchmark gates

1. Repeat on Apple Silicon and a dedicated Linux workstation.
2. Add peak RSS and bytes per allocated/occupied voxel.
3. Add active-cell movement, granular collapse, fluid breach and mixed-material reaction workloads.
4. Compare scalar vs parallel and GPU backends only after scalar correctness parity.
5. Run an end-to-end Godot + Voxel Tools + Jolt fixture against Vloodx when the same scenarios can be represented fairly.

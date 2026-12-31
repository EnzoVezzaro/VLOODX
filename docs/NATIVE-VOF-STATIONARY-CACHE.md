# Exact fixed-geometry fluid trajectory reuse

The stationary two-phase reference has an immovable cube and fixed
rectangular tank. Its primal, fine and three staggered dual geometries
do not change between accepted ticks. Reuse the existing primal/fine geometry and construct each dual
geometry once per tick rather than twice, without memoizing or
approximating the fluid state.

The optimized reference still computes a fresh lifted flux, water/air
transport, component mass and momentum flux, and pressure projection
every step. Its private aggregation helpers consume the freshly
validated opaque phase created by the native transport constructor.
Public aggregators continue to validate the full input and every
private aggregate still checks dimensions, finite values, local mass
balance, closed-face flux and global residuals.

The compact phase upwind graph counts incoming nonzero face fluxes,
prefix-sums row offsets and fills the flat entries in original face
order. This replaces many small per-cell allocations, not the solver
equations, tolerance, clamping or iteration order. Both the update and
residual sweeps visit incoming donors in the same order. The generic
moving-geometry phase path retains its existing nested graph.
This path retains no extra dual geometry between ticks. A locally
constructed dual view is shared by mass aggregation and momentum transport,
then released. The reused primal/fine geometry already belongs to the
opaque fixed-world state; external callers cannot inject arbitrary geometry
into the private prepared helpers.

The public stationary reference uses this path. The native benchmark
can run fresh or optimized modes in the same executable; none is a production water renderer.

```sh
blood build vloodx.vof_octant_stationary_trajectory_benchmark.main --release -o /tmp/octant-stationary
/tmp/octant-stationary fresh 120
/tmp/octant-stationary optimized 120
/tmp/octant-stationary fresh 30 large
/tmp/octant-stationary optimized 30 large
blood test --release -k stationary --show-output
```

The local exact trajectory test compares phase and velocity arrays, and
the step receipt, at every one of three steps for n=8 and n=12. Existing
stationary tests still check the opaque old state and rejection behavior.

## Measured results

Blood 0.0.26, Cloud Linux x86-64, release build; one executable,
separate child process per run. The original 360-row SHA-256
`8b316134f564226b7694c8e5a042dfc21165c61325dc658a23460367a35104b4`
is unchanged and the n=24 trajectory also matches byte-for-byte.

| Workload | Fresh (s) | Optimized (s) | Conservative speedup | Peak RSS fresh → optimized |
|---|---:|---:|---:|---:|
| n=8/12/16, 120 steps each | 11.682 / 11.618 | 8.017 / 8.753 | 1.32× | 39,728–39,816 → 34,352–34,488 KiB |
| n=24, 30 steps | 9.939 / 10.770 | 7.789 / 7.432 | 1.27× | 103,732–103,820 → 100,492–100,536 KiB |

The conservative speed ratio compares the fastest fresh run with the
slowest optimized run. Peak RSS was measured per child using
`getrusage(RUSAGE_CHILDREN)`. Persistent dual geometry caching was
rejected: it raised the larger-case peak RSS by roughly 9.6%. The
selected path stores no extra dual geometry between ticks and reduces
peak RSS in both tested workloads. Simulated time is not frame rate;
these are reference-trajectory timings, not production-world FPS.

[Raw timing receipts](../benchmarks/results/cloud-vof-stationary-cache-2026-12-31.json)

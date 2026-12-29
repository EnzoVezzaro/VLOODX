# Scalar CPU and cross-language benchmarks

## Existing Vloodx benchmarks

Run `blood build vloodx.benchmark.main --release -o build/vloodx-bench`
then `build/vloodx-bench`. Output is native JSON; construction and serialization
are outside the timed region. Each of five repetitions builds a fresh identical
basin, warms one tick, then scans the grid for 100 or 20 ticks. Results measure
the discrete simulation kernel only, not rendering, active-pixel throughput,
or continuous physics.

Observed on Apple M2, 16 GiB, macOS 26.6.2 arm64, Blood 0.0.26, release build:

| Grid | Occupied cells | Scanned cells/tick | Median ms/tick | Range ms/tick |
| --- | ---: | ---: | ---: | ---: |
| 320×320 | 17,147 | 102,400 | 0.135 | 0.135–0.289 |
| 1000×1000 | 167,083 | 1,000,000 | 1.329 | 1.326–1.849 |

[Raw samples](results/m2-scalar-2026-12-29.json).
This is one local run, not a comparative or GPU benchmark. No live FPS claim.

## Matched Blood vs Rust sparse storage kernel

[Latest optimized report](results/ci-linux-blood-rust-v2-2026-12-29.md) records the current storage and granular solver comparison. The [initial pre-solver baseline](results/ci-linux-blood-rust-2026-12-29.md) is retained for historical context. Raw JSON and RSS measurements are retained in the [latest workflow artifact](https://github.com/EnzoVezzaro/VLOODX/actions/runs/52523133796).

The first cross-language benchmark is deliberately narrower than a full-engine
shootout. It compares the same 16³ sparse-chunk storage design and the same
deterministic operation sequence in native Blood and standalone Rust:

- 128×128×64 logical voxel world, 16³ chunks, bounded at 512 allocated chunks.
- Deterministic 18% material fill with stable monotonically assigned cell IDs.
- 500,000 deterministic random reads.
- 50,000 deterministic insert/erase attempts.
- Full logical-volume checksum after edits.
- Five independent fresh-world repetitions per implementation.
- Separate construction, query, edit and checksum timings.

Run locally:

```sh
blood test --show-output
blood build vloodx.chunks_benchmark.main --release -o build/vloodx-chunks-bench
./build/vloodx-chunks-bench > build/blood-sparse.json
rustc --edition=2021 -C opt-level=3 benchmarks/reference/rust_sparse_voxels.rs -o build/rust-sparse-voxels
./build/rust-sparse-voxels > build/rust-sparse.json
python3 scripts/compare_sparse_benchmarks.py build/blood-sparse.json build/rust-sparse.json
```

CI runs this comparison on the same Ubuntu runner and uploads raw JSON plus
the parity/timing summary as an artifact. The script fails if final occupied
counts, allocated/active chunks, query checksums or full-world checksums differ.

**Interpretation limits:** this isolates a storage/query/edit workload, not
whole-engine game performance. It does not compare the existing dense Vloodx
voxel solver, GPU rendering, physics fidelity, multithreaded execution, memory
RSS, compile times or developer productivity. Blood and Rust use distinct
runtime/allocator implementations; the measured ratio is a host-specific
observation, not a universal language ranking. The Rust implementation is a
small matched reference kernel, not a full substitute game engine. Add
simulation workloads and peak-memory measurements before selecting a platform.

## Matched granular solver benchmark

The second matched benchmark executes a sparse 32×32×128 world with a fixed floor and a 16×16×8 sand pile starting high above it. It warms one tick, then records 100 granular solver steps over five fresh worlds. Both Blood and Rust compare moves, scanned active cells, occupied cells, active-cell count, chunk count and final checksum before timing is accepted. The summary reports median/p95/p99 step times. This is a deliberately simple cellular-granular model, not a full DEM/contact solver.

Run the complete language comparison workflow or build the native workload with:

```sh
blood build vloodx.granular_benchmark.main --release -o build/vloodx-granular-bench
./build/vloodx-granular-bench
```

## Interactive voxel lab

Native release build, same M2, 21 one-step requests per solver/scenario; first
step omitted as warm-up, 20 actual samples per mode. Exact RLE state and movement
counts match between modes on every tick. [Raw samples](results/m2-lab-2026-12-29.json).

| Scenario | Grid capacity | Occupied | Dense median step | Active median step | Dense / active motion visits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Granular | 2,880 | 516 | 0.023 ms | 0.020 ms | 2,880 / 420 |
| Fluid barrier | 4,608 | 1,147 | 0.039 ms | 0.043 ms | 4,608 / 976 |
| Structures | 26,624 | 1,919 | 0.149 ms | below timer resolution | 26,624 / 0 |
| Bridge | 32,448 | 3,052 | 0.159 ms | below timer resolution | 32,448 / 0 |
| City | 131,072 | 14,323 | 0.473 ms | 0.00054 ms | 131,072 / 8 |
| City stress | 368,640 | 32,064 | 1.046 ms | 0.00104 ms | 368,640 / 20 |

The active solver does not guarantee a speedup: sorting adds overhead in the
small fluid scenario, and unsupported structure movement falls back to a full
sweep. City measurements concern a grounded city with only small active water
pools, not all 32,064 voxels falling. Native timing excludes the support-cache
warm-up and browser work. Rendering remains a bottleneck when the larger city
changes significantly.

Real browser (Ego Lite Chromium, same stress scene, repeated Fit with no state
change): Canvas CPU draw submission [124,117.4,125.6,105.7,115,133.3] ms;
WebGL2 CPU mesh build/submission [64.6,57.6,38.7,33.3,71.7,80.8] ms.
These are isolated interactive observations, not GPU execution measurements,
frame-pacing measurements, or a cross-browser FPS claim.

## Animated effects and micro-pixel objects (Matter Lab 0.2)

[Raw native measurements](results/m2-effects-2026-12-29.json), Apple M2, Blood
0.0.26 release build, every effect tick recorded independently (not render FPS).
The 24/72/56-tick effects preserve each material count. The two micro assemblies
release 1,034 and 4,499 independently moving original pixels at contact,
respectively; no cell deletion or duplication. All 744 compared effect/assembly
steps match exactly across dense and active solvers. The additional 16 native
throw-marker steps exercise the contact-triggered fictional visual event.

## Matter Lab 0.3 contact/support regression

[Native regression results](results/m2-physics-regression-2026-12-29.json).
Three side-contact pixels all settle with no lost material, and dense/active
results agree. Prism: 7,982 material cells, 2,655 released, zero airborne loose
cells at 300 ticks. Fictional city: 14,323 material cells, actual contact voxel
ID 4315, 945 released, zero airborne loose cells after settlement. These are
observed game-cell counts, not calibrated damage or stress predictions.

## Matter Lab 0.4 fine landscapes

`blood build vloodx.landscape_benchmark.main --release -o build/vloodx-landscapes`
then `./build/vloodx-landscapes` runs the two landscapes directly in Blood,
without a browser, Python or network transport. Each performs 60 native
steps; surface extraction is separately timed. Both conserve every occupied
cell with zero unexpected released or airborne loose voxels. These are
stable-terrain workloads, not all voxels actively moving at once.
[Raw native samples](results/m2-native-landscapes-2026-12-29.json).

## Matter Lab 0.5 microscopic storage and surface waves

Native Blood 0.0.26 on Apple M2. The native microcell benchmark imports the
actual revised landscape snapshots into sparse storage, then removes 10,000
individual fine cells in one slice and exports the slice as native RLE.
A uniform block represents one million 2.5 mm cells without allocating or
simulating them independently.

[Native microcell measurements](results/m2-microcells-2026-12-29.json).
[Native landscape/wave measurements](results/m2-landscapes-water-2026-12-29.json).
Do not interpret logical cell counts as active particles per frame or display FPS.

### Linked refinement, planar rigid contacts, spillway and mesh cache

Validation includes the release-mode 1,024-grain drop and idle windows
(120 ticks each), four-disk rolling impact (2,400 ticks at 240 Hz), and
60-tick landscape runs including a spillway with erosion. Each landscape
warms a native 8³ tile cache, runs the simulation, compares its surface
packet to full extraction and immediately encodes an unchanged packet.
The timings include RLE encoding, which still visits the entire lattice.
Cache payload counts one byte per address and per tile, excluding allocation
overhead. The browser receives full snapshots. Wall-clock single samples
are diagnostic only and should be repeated before drawing conclusions.

With Playwright and Chrome installed, start a separate disposable studio
and run `node scripts/browser-lab.cjs PORT`. This resets the local world.
It writes real Chrome captures in build/browser and reports intervals
between displayed tick counter updates, including transport and scheduling.
These intervals do not establish monitor FPS. Compare coast.png with
full-redraw.png inside the viewport for cached versus full redraw parity.

[Apple M2 release sample](results/m2-tile-cache-2026-12-29.json) from
`/usr/bin/time -l build/vloodx-landscapes` peaked at 84,246,528 bytes RSS
for the four sequential worlds combined in one process. Chrome at 1600×1000
on this host showed 54,277 submitted plaza faces, a 33.8 ms median and
49.6 ms p95 across 19 tick-display intervals with 5-tick catch-up enabled.
A sampled CPU draw took 24.8 ms and a GPU timer sample took 1.22 ms. The
asynchronous samples need not be from the same frame. Neither is total
frame latency. The cached and full coast screenshot crops (1230×525 at
300,255) differed by zero pixels in this run.

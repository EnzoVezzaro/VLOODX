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
The current benchmark repeats both scenes at 100 and 1000 divisions per
edge. A uniform 25 cm block represents one million 2.5 mm cells or one
billion 0.25 mm cells. Compare occupied cells, allocated blocks and exact
overrides separately. The historical measurements below cover 100×.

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

The validation script also runs vloodx.environment_benchmark.main. The
32 × 16 × 16 fixture times 40 native ticks including local hydro and CFD,
a storm, bank failure, heat exchange and linked 1000× material detail.
Construction, snapshots, drawing and transport are outside the timer.

The environment benchmark also measures 48 native ticks on a 32 × 32 × 24
grid after a hand move, four drops and four concurrent fields at 0.01 m.
It checks four contacts, 1,600 occupied cells and zero net wave displacement.
The 2500 subdivisions per edge describe logical capacity, not work per tick.

### Resting grid and water contact

Apple M2, macOS, Blood 0.0.26 release. Ten paired runs alternating executable
order against b270452. Each value is the median elapsed microseconds per
native step over 60 steps from the landscape fixture, including first-step
support, excluding snapshots, rendering and transport.

| Scene | b270452 | Resting grid and wet index |
| --- | ---: | ---: |
| Coastal plaza | 758.07 | 163.62 |
| River highlands | 247.14 | 127.25 |
| Archipelago | 1149.54 | 177.15 |
| Spillway | 337.97 | 352.95 |

The spillway has continuous topology changes and overlapping measurement
ranges. The environment fixture also drops 64 bricks into 12,288 parcels,
checks each final material, zero net surface displacement and 16,448
occupied voxels, and times 60 entry steps followed by 60 resting steps.

### Encoded terrain reuse and hydraulic traversal

Second paired run on the same M2 and compiler against b270452. Ten pairs
of fresh executables in alternating order, same 60-step landscape fixture.
Optimized traversal now avoids building a wet index for the continuously
changing hydraulic solver. Times are medians in microseconds per native
step. The spillway is still slightly slower on this run.

| Scene | b270452 | With hydraulic traversal change | Encoded cache bytes |
| --- | ---: | ---: | ---: |
| Coastal plaza | 732.84 | 158.12 | 892704 |
| River highlands | 240.45 | 117.32 | 974320 |
| Archipelago | 1099.42 | 166.83 | 891232 |
| Spillway | 329.64 | 333.68 | 0 |

The landscape fixture reports unchanged_packet_ns for packing a second
snapshot without stepping. encoded_cache_bytes counts the retained material,
mesh and phase vectors separately from mask and tile bytes. At most 524288
u64 elements are retained per world, excluding allocation overhead.

For transport, two persistent native processes ran 45 single-step requests
on each scene through studio.serve.NativeLab, switching request order on
each tick. Compared to 0250b55, median roundtrip_ms after five warm-up steps
changed from 11.14 to 8.55 on the plaza, 11.13 to 8.41 on the highlands,
10.55 to 8.50 on the archipelago and 1.13 to 1.14 on the spillway.
All 180 snapshot pairs matched after removing step_ns and surface_ns.
These timings include stdio and JSON decoding, excluding HTTP and drawing.

### Blood CPU rasterizer and UI transport

The release fixture in src/raster_benchmark.blood measures a first draw
and nine further frames with one optimized step before each draw. The
step is outside the raster timer. On Apple M2, macOS, Blood 0.0.26,
1258 × 572, shadows on, coastal plaza at fit, the first frame used
180,373 visible pixels at 1× and 180,434 at 4×. Eight subsequent frames
reused solid color and depth. Columns show submitted geometry, first
raster time, median subsequent raster and packing times, and mean bytes
of printable pixel runs before JSON escaping.

| Surface and stream | Faces | Cold ms | Raster ms | Pack ms | Run bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1× full | 54,252 | 16.81 | 1.21 | 0.81 | 753,326 |
| 2× full | 200,763 | 18.78 | 0.98 | 0.93 | 1,122,029 |
| 4× full | 854,301 | 36.14 | 1.08 | 1.01 | 1,447,838 |
| 4× incremental | 854,301 | 37.13 | 1.05 | 0.54 | 76,550 |

A separate 64 × 64 × 32 fixture measured release and 80 steps in 1.92 ms
and 40 combined rain and breeze steps in 2.29 ms. These single samples
are regression fixtures, not performance thresholds.

The Chrome stream check ran for 4.5 seconds per mode at 1560 × 990 with a
30 Hz playback target. After excluding four warm-up frames the 4× view
averaged 30.12 canvas writes/s with a 38.3 ms p95 gap, 130 incremental
frames and 80,874 mean run bytes. Canvas writes are not display FPS.
An earlier 4× full-packet run observed 21.96 HTTP frame responses/s with
1,449,771 mean run bytes. The same response counter with incremental
updates observed 29.92/s and 81,034 bytes. Moving the camera, editing or
changing scene invalidates this steady-state comparison.

The independent triangle oracle checks the calibrated workshop at base
LOD with shadows disabled. Four rotations showed zero face-owner or RGB
differences. Chrome canvas bytes matched the unpacked native buffer in
each rotation. Twelve consecutive wave updates matched an independent
full frame in both owner and RGBA buffers. These checks do not imply
pixel parity between different shading models, detail levels or scenes.

For the fractional fountain, the same native fixture at 2× zoom and 4×
detail with the pump active measured 0.019 ms median step, 3.05 ms
median raster, 0.55 ms median packing and 2,954 mean incremental run
bytes on M2. The cold draw took 11.11 ms. The earlier plaza table
predates the refracted water rays and explicit wet step faces.

### Live material resolution and revised landscapes

M2 release fixture on Blood 0.0.26, 1258 × 572. One plaza run used
146,353 occupied parent records. Linking at 4× took 10.38 ms. Changing
4× → 16× took 9.93 ms for 599,461,888 logical material cells and
16× → 8× took 5.27 ms. No independent grains were active in this fixture.
At 5.3× zoom, 16× detail with a painted exception submitted 2,735,916
faces for 719,576 foreground pixels. The first draw was 119.75 ms.
Eight of nine subsequent frames reused the solid layer. Median raster
time was 0.81 ms. The static crop encoded as five bytes on average, so
this result does not represent a moving camera or a water-heavy view.

The revised 4× fit plaza submitted 903,643 faces and 180,396 foreground
pixels. Median raster time was 2.06 ms for incremental frames, with
54,414 mean run bytes. Chrome at 1560 × 990 measured 30.09 canvas
writes/s, 35.6 ms p95 interval and 83,584 mean run bytes. Movement and
edits can incur the cold cost. The fountain at 2× zoom measured 0.020 ms
per native step and 2.95 ms median raster. The previous tables describe
earlier geometry and shaders.

### Independent CI artifact review

The [artifact verification report](../docs/evidence/benchmarks/2026-12-29-ci-artifact-verification.md)
checks 40 sample records across two runs, including final-state parity,
medians and peak RSS. The following figures apply only to the AWS runner
at `62752b3`. The report keeps the earlier Azure results separate.

| Kernel | Blood | Rust |
| --- | ---: | ---: |
| Fill, ms | 8.611 | 14.570 |
| Reads, ms | 3.043 | 1.529 |
| Edits, ms | 5.805 | 3.467 |
| Scan, ms | 6.230 | 5.128 |
| Granular median, ms | 0.598 | 0.703 |
| Granular p95, ms | 0.620 | 0.724 |
| Granular p99, ms | 0.644 | 0.785 |
| Granular 100 ticks, ms | 59.935 | 70.680 |
| Granular peak RSS, KiB | 3,144 | 3,740 |

## Native ordinary-grid perspective

[Indexed exact DDA qualification](../docs/evidence/benchmarks/2026-12-29-native-perspective/indexed-dda-qualification.md): actual moving 640×360 camera, active spillway versus static coastal geometry with native shadows, matched ABBA on Cloud, all 480 frame digests exact. Extended six-run Full-HD moving-camera evaluation shows indexed A paired median render gains 21–27% in actual active water, still far from 60/120FPS. All 360 Full-HD receipts exact; separate empty-brick experiment rejected. No global 100× performance claim.

[Native reusable perspective output](../docs/evidence/benchmarks/2026-12-29-native-perspective/reusable-output-qualification.md): matched Full-HD active-water 60-frame ABBA, exact sample and final ABI five-word layouts, local owner-thread allocation bytes reduced about 99.94%, median native sample time 21–24% lower and direct word time 31–34% lower vs equivalent allocated-and-copy native output. The isolated native kernel/API comparisons are separate from the subsequently measured actual public C FHD60 ABBA (exact-length direct versus oversized legacy route): paired median render reductions 22–30%, all 240 full packed frame SHA-256 receipts exact; native state and output guards verified. No display FPS, JSON throughput, 60/120FPS or global engine speed claim.

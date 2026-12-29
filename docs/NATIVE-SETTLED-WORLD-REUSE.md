# Exact settled-world reuse: sleeping columns, frame reuse, retained mixed indexes

Three exact changes that stop redoing work for matter that has not changed. None alters a physical law, iteration count, contact order, render quality or output bit. Every measured run below reproduces the baseline's final state digests.

## What changed

1. **Sleeping aligned columns** (`voxel_cube_column_scratch.blood`). One gathered column tick is a pure function of that column's own Z/Vz bits plus gravity, cube edge and masses. When a tick reproduces its input bit for bit, every later tick does too, so the column is marked asleep and skipped. The sleep state lives in the cached `CubeColumnLayout`, which resize, configure, hand edits and checkpoint restores already discard; a gravity or edge change (for example zero-gravity weather) wakes every column. `last_moves` and `scanned` are unchanged.
2. **Exact independent-body frame reuse** (`voxel_raster.blood`, `reused_body_strips`). The large dry-cube raster is a pure function of the body array, world extent/pitch and view. The cached layout now carries a revision that advances whenever the solver changes any bit; `raster_buffer_parallel` and `next_frame_parallel` return the previously drawn RGB/owner words when view and revision are unchanged. The depth-retaining path is untouched.
3. **Retained mixed indexes** (`mixed_world.blood`, `particle_fluid.blood`). The cube contact index now lives in the mixed `World` between scheduler calls (every pass already revalidates it with `refresh`), the fluid pressure superset is no longer discarded at the start of each tick (it is cleared if the support radius changes, and `pressure_reuse` still checks every parcel's displacement before each use), and `thermal_neighbors` reuses it instead of building another full graph.

## Measurements

Cloud Linux x86_64, 4 vCPU Intel Xeon @ 2.30 GHz, Blood 0.0.26 release builds. Baseline `1faec46` and candidate built from the same benchmark sources, three interleaved runs each. Medians of the three runs; raw lines in [cloud-native-settled-reuse-2026-12-29.txt](../benchmarks/results/cloud-native-settled-reuse-2026-12-29.txt). This is not the M2 target machine.

`vloodx.native_cube_settled_benchmark.main`, 215,768-body dry terrain (scenario 18), 600 ticks after a resize, `voxel.step` only:

| Edge | Baseline settled p50 (ticks 121–600) | Candidate | Ratio | Final digest |
|---:|---:|---:|---:|---|
| 250 mm | 3.374 ms | 0.0055 ms | ~610× | identical |
| 125 mm | 3.466 ms | 0.0055 ms | ~630× | identical |
| 50 mm | 4.748 ms | 0.0055 ms | ~870× | identical |
| 2.5 mm | 5.725 ms | 0.0055 ms | ~1,040× | identical |

While bodies are still falling (ticks 2–61) the gain is smaller: 250 mm 3.39 → 1.46 ms; 125/50/2.5 mm within noise of baseline.

Same benchmark, settled fixed-camera FHD transaction (1920×1080, LOD 8, step + `raster_buffer_parallel`, 60 measured ticks after 120 settling ticks):

| Edge | Baseline p50 / p95 | Candidate p50 / p95 | Frame digests |
|---:|---:|---:|---|
| 250 mm | 23.03 / 24.49 ms | 1.19 / 2.15 ms | identical (all 61 frames) |
| 125 mm | 21.03 / 22.58 ms | 1.18 / 1.82 ms | identical |
| 50 mm | 18.15 / 24.31 ms | 1.31 / 2.05 ms | identical |

The remaining ~1.2 ms is the copy of the 15.8 MiB packed RGB/owner result into the caller's owned buffer; removing it needs an API that lends the frame instead of returning an owned `Vec`.

`vloodx.mixed_dense_trace.main` (5,120-element sustained mixed world, 600 ticks): p50 18.68 → 17.15 ms (−8%), p95 23.42 → 20.51 ms (noisy on this host), per-run thread allocations 41,937 → 23,217. Final state `9555a382…` and checkpoint `a88e57d7…` SHA-256 unchanged. The 8.333 ms 120 Hz target is still missed; this is an incremental exact improvement, not a qualification.

## Scope and limits

- Reuse applies when the world is settled and, for frames, the view is unchanged. A moving camera or an active pile still pays the full raster and solver cost.
- Sleeping applies only to the cached large (>4096 body) aligned column authority. Small, off-lattice, constrained and general AABB paths are unchanged.
- The cached frame keeps one extra FHD buffer (about 16 MiB) per world while valid.

## Verification

- New tests: `sleeping aligned columns stay bit-identical to an uncached solve across settling, zero gravity and edits`; `reused settled body frames equal a fresh exact raster across views, ticks, gravity and edits`.
- Existing `bench_column_scratch` reference/candidate parity passes, `blood test` 457/457 and the complete `scripts/validate.sh` passed on the host above.

Reproduce:

```sh
blood build vloodx.native_cube_settled_benchmark.main --release -o build/vloodx-settled
./build/vloodx-settled
blood build vloodx.mixed_dense_trace.main --release -o build/vloodx-mixed-trace
./build/vloodx-mixed-trace
```

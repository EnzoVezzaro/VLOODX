# Exact sparse native liquid neighborhoods

The pressure projection, density evaluation and velocity smoothing now gather only support-radius neighbors from a transient sparse native bucket index. Bucket width equals the compact-support radius; each potential neighbor lies in the 27 adjacent buckets. Distance filtering and canonical ascending particle index order retain the original floating-point accumulation order. Neighbor lists are shared between density and the first projection, and between the final density and velocity smoothing, without using stale positions. The small-particle reference path builds the same ordered lists directly.

The existing fixed ordinary-water tank now admits 2,048 particles rather than 512. The [wide-domain sparse import](NATIVE-WIDE-MIXED-TERRAIN.md) extends coordinate bounds without increasing parcel capacity, widens bucket keys to avoid aliasing, and uses a separate transient insertion lookup. This is a bounded continuous component, not a full-world CFD or large terrain claim. Worst-case clustering and rigid coupling remain explicit limits.

## Matched native evidence

On Apple Silicon, release Blood 0.0.26, identical ordinary 0.1 m particle lattice and 60 native ticks. The all-pairs comparison temporarily raised only the insertion quota for the 2,048-particle case. Construction, serialization and rendering excluded from step timings.

| Particles | Original all-pairs p50 / p95 ms | Sparse p50 / p95 ms | Snapshot SHA-256 parity |
| ---: | ---: | ---: | --- |
| 512 | 3.086 / 3.924 | 2.435 / 3.225 | exact |
| 2,048 | 37.948 / 41.852 | 9.490 / 14.201 | exact |

Hashes of the full native serialized snapshot (positions, velocities, diagnostics): 512 `2c922e96f73fb6766695f1246685d599a6c73bf765b61d829e39646dca792c50`; 2,048 `395ab638e9267e39dba1e95aca937a101efcbf3c9270ef053966240baf79af95`. Both old and indexed runs match exactly. This is approximately 4× median speedup at 2,048 parcels; it still does not meet the 8.33 ms budget for all 120 Hz steps and is not proof of 60 FPS display.

Reproduce on the indexed build with `blood build vloodx.particle_fluid_benchmark.main --release -o build/particle-fluid` and `build/particle-fluid`.

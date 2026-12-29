# Native incremental sparse cube membership

The 600-tick ordinary dense mixed fixture has continuing actual cube bucket drift long past initial setup. Native sparse broadphase now maintains doubly linked per-bucket body membership using original body indices. Every contact pass still derives exact current pitch and bounding extents. At unchanged pitch/count, every current key is checked; up to max(1,body_count/16) changed memberships are relocated in the sparse index. Removal handles head, interior and tail members, insertion changes only the exact old/new linked buckets. A larger drift, changed pitch/count or newly compact dense geometry follows the original fresh rebuild. If all keys are unchanged, the original reuse semantics remain.

For a changed sparse member, only cached queries in the 27-cell neighborhood of its old or new bucket can have a different candidate set. Those rows are invalidated; unaffected cached spans remain valid. Rebuilt rows still emit exact ascending original indices using the same bitset and 27-cell search. The exact current floating bounding guards and narrow phase still run on all original contact passes and current live poses. No force, contact, material, iteration, timestep or quality change. To bound dead append-only span storage, clear row cache and indices whenever retained index entries exceed twice 27 entries per body, or cache rows exceed 32 per body, before a membership update. One further contact pass can add at most the original 27 body contributions per body to nonempty candidate rows; this is a logical reset threshold, not an exact allocator byte bound. The index remains transient within the existing mixed invocation; it is not physical or serialized authority.

Exact integrated base e4e71e0b532e5d66c25949b887176e2ee28151a7; Blood0.0.26 Linux x86_64, CPU affinity3, shared Cloud. Three adjacent ordinary 5,120-element 600-tick candidate/base/candidate traces, using actual native `vloodx.mixed_dense_trace.main`:

| Variant | p50 ms | p95 ms | late 540 p50 ms | late 540 p95 ms | physical allocations | allocated bytes |
|---|---:|---:|---:|---:|---:|---:|
| incremental | 27.989 | 41.287 | 28.80 | 41.90 | 41937 | 1539515338 |
| base | 33.958 | 48.616 | 34.49 | 48.62 | 39735 | 1527087250 |
| incremental | 27.455 | 45.380 | 27.69 | 46.70 | 41937 | 1539515338 |

Both candidate p50s improved 17.6–19.2%, p95 improved 6.7–15.1%; improvement persists in late 540 ticks, not only startup. Shared-host p99 spikes and one base run limit timing confidence; target M2 sustained qualification remains required. Allocation count increases 5.5% and allocated bytes 0.8%; zero buffer copies in all runs. Full 600 per-tick samples and exact ledgers are in [raw trace](../benchmarks/results/cloud-native-incremental-sparse-600.json).

All runs preserve snapshot SHA256 `9555a382748bdc733ec321d6f264c92d360e038eebc2e213f59a1daad1882e06`, complete checkpoint SHA256 `a88e57d7107b4f02b75c5d491d4c8e0949a4de26e2cbb5e138c4dbb1ad3a4a0c`, exact 1025 final solids/4095 liquid, zero mass residual, energy residual 7.331371307373047e-5 J, 6177421 thermal contacts and 10726705 liquid/solid contacts. Twelve native targeted tests pass: shared-bucket head/interior relocation, preserved unaffected span offsets, fresh independent ordered candidate parity, bounded larger-drift rebuild, prior warm zero-alloc rebuilt/query test, direct and sparse bounds, ordinary mixed water/cubes, wet soil drainage, water/ice/vapor and phase migration. No 60/120 Hz wall-clock or display FPS claim.

## Target M2 qualification

Three 600-tick native runs per variant on the target M2, same fixed physical workload, after warmup. Baseline p95 24.694/23.197/24.502 ms; incremental p95 18.675/19.358/19.454 ms. Median p95 **24.502 → 19.358 ms (21.0% lower)**; median p50 21.721 → 17.766 ms. All six exact final checkpoints match the hash above. Raw [target measurements](../benchmarks/results/m2-native-incremental-sparse-600.json). The sustained target remains unmet; no change to quality or physics.

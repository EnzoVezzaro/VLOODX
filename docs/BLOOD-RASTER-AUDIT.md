# Blood 0.0.26 audit and mixed raster measurement

## Verdict

The measured M2 path uses the pinned release compiler correctly. The largest demonstrated opportunity in these trials was engine work in the inner column loop and full-film buffer lifetime. No compiler defect was established. The old serial mixed dispatch also skipped the existing view bounds check, which could allow an oversized request to reach allocation. The serial path now enforces the same view contract as the parallel path before touching history.

### Toolchain and generated code

- The [v0.0.26 release](https://github.com/anomalyco/blood/releases/tag/v0.0.26) identifies commit `5e39bf1df33b6f948a10ad29dc8060682bf0233d`. The local macOS arm64 archive matched the published SHA-256 `d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028`. Its extracted executable and the installed compiler both hashed to `24396022cdd65d8bbf61c8f4d4e3e091847107a4add767a15f679929cf5aef7b`. The compiler reported `blood 0.0.26 (#26b18274, store vintage #33f2e756)`.
- With the [frame probe](../benchmarks/results/m2-mixed-frame-probe.patch) applied to baseline, `blood build vloodx.mixed_dense_profile.main --release --emit ir -o build/frame-ir` produced 75 shards. MANIFEST.txt lines 3–6 show `aarch64-apple-darwin`, Clang `-O3 -mcpu=apple-m1 -ffp-contract=off --target=arm64-apple-macosx15.0` among the flags. The [target selector](https://github.com/anomalyco/blood/blob/v0.0.26/compiler/codegen/target_profile.blood#L687-L699) and [performance guide](https://github.com/anomalyco/blood/blob/v0.0.26/docs/guide/perf.md#L36-L56) confirm the Apple silicon default, CPU override, checked arithmetic and inline semantics. The SDK uses release cdylib ([build](../scripts/build-sdk.sh#L11)), while [hosted WASM](../scripts/build-web-engine.sh#L9) targets wasm32. Neither is the native CPU probe.
- `blood profile vloodx.mixed_dense_profile.main --release --static --limit 12` disassembled 75/75 objects. In emitted baseline IR, `0058-shard_8.ll:7015` (independent_cube) contained three bounds and eight overflow trap sites. `0060-shard_92.ll:10442` (pack_film) contained two and four, and six memcpy calls of just 8–32 bytes. These are static sites before final optimization. They do not imply traps ran or that entire pixel arrays were copied. Checks remain enabled.

### Engine choices

- [Packing](../src/voxel_raster.blood#L601-L631) borrows the prior pixels, writes a byte stream and creates owner strings. [Mixed rendering](../src/voxel_raster.blood#L1037-L1095) still builds a snapshot, sorted IDs and an index, with borrowed lookups. Plain arguments borrow and explicit moves transfer ownership per the [ownership guide](https://github.com/anomalyco/blood/blob/v0.0.26/docs/guide/ownership.md#L3-L17). The [thread counters](https://github.com/anomalyco/blood/blob/v0.0.26/std/perf.blood#L9-L16) showed zero buffer copies despite substantial allocation traffic. Snapshot construction, per-frame output capacity and string creation remain possible costs.
- Previously [film allocation](../src/voxel_raster.blood#L124-L127) created two full vectors per mixed draw. At 1080p that is 33,177,600 bytes per draw. [Frame history](../src/voxel_raster.blood#L634-L647) now retains depth and one spare pixel vector, using [the pinned buffer fill idiom](https://github.com/anomalyco/blood/blob/v0.0.26/std/vec.blood#L48-L56). [Rotation](../src/voxel_raster.blood#L1390-L1401) occurs only after the previous pixels were consumed. The extra two buffers can retain 31.64 MiB per live full-HD history between calls. Resetting history releases them. This is a tradeoff for callers holding many idle histories. On a mode change, the old scratch is dropped when the nonmixed frame finishes.
- [Cube columns](../src/voxel_raster.blood#L743-L795) now split at the first sample center on or below the seam, preserving exact roof/side arithmetic and owner ties. Native buffers remain row-major for packing, so the inner vertical walk is strided. [Mixed dispatch](../src/voxel_raster.blood#L1108-L1114) remains serial even through [the parallel entry](../src/voxel_raster.blood#L1417-L1426). The [grid](../src/voxel_raster.blood#L1142-L1145) and [body](../src/voxel_raster.blood#L1335-L1338) strip implementations have different eligibility rules. This is an engine choice, not evidence that Blood cannot parallelize raster work.
- [Dense grid storage](../src/particle_fluid.blood#L272-L348) already reuses bounded vectors. [Jacobi](../src/particle_fluid.blood#L526-L596) preserves ordered accumulation and computes corrections only after completing multipliers. The [coupling helper](../src/particle_fluid.blood#L776-L826), [candidate lookup](../src/cube_broadphase.blood#L257-L265) and [sphere–cube contact](../src/contact3d.blood#L285-L294) already force inlining. The steady simulation cost remains material. See the [matched coupling results](NATIVE-MIXED-COUPLING.md). This change leaves simulation untouched.

### Alternative probes

Each single-run screen used the same frame probe and preserved its hashes. Default release measured 30.358 ms combined median. `BLOOD_CPU=native` measured 29.787 ms. `--lto thin` measured 29.741 ms, lowering simulation to 11.894 ms but raising frame time from 16.804 to 17.841 ms. No flag change was adopted on these single runs. Buffer reuse alone measured 29.777 ms. Adding split columns measured 28.335 ms. Passing explicit mutable slices through another helper measured 28.319 ms, insufficient to justify the extra interface.

[Blood 0.0.27](https://github.com/anomalyco/blood/releases/tag/v0.0.27) describes changes to release sharding, large constant vectors, ownership analysis and release call-site handling. [0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28) reports test-selection and store work plus a float power fast path. These are upstream leads only. Neither was installed or measured. No upstream changes.

### Matched release runs

[Raw samples and exact invariants](../benchmarks/results/m2-blood-raster-600.json) follow the [1080p protocol](NATIVE-MIXED-FRAME.md#matched-measurement), using main `bdd606ae6c93fa004dbbc03830f078004b742560` and the recorded candidate source blob, A B B A A B. Each process simulated 600 ticks, seeded a full frame at 120 and rendered 480 consecutive deltas. Values are medians of three nearest-rank percentiles in milliseconds. Hits are pooled at ≤8,333,333 ns.

| Stage | A p50 / p95 | B p50 / p95 | A / B hits |
|---|---:|---:|---:|
| Simulation 1–120 | 10.598 / 12.745 | 10.611 / 12.878 | 72 / 71 of 360 |
| Simulation 1–600 | 13.238 / 14.401 | 13.082 / 14.157 | 72 / 71 of 1,800 |
| Simulation 121–600 | 13.438 / 14.506 | 13.284 / 14.223 | 0 / 0 of 1,440 |
| Raster 121–600 | 15.189 / 16.623 | 12.664 / 14.350 | 0 / 0 of 1,440 |
| Packing 121–600 | 1.892 / 2.207 | 1.872 / 2.226 | 1,440 / 1,440 of 1,440 |
| Frame call 121–600 | 17.135 / 18.581 | 14.471 / 16.317 | 0 / 0 of 1,440 |
| Simulation plus frame 121–600 | 30.489 / 32.990 | 28.077 / 30.347 | 0 / 0 of 1,440 |

All three paired combined medians and p95s improved. Median combined compute fell 7.9%, still 19.744 ms over budget before host decoding and presentation. No display timings were collected. Simulation alone exceeds the budget and is now the largest individual stage. Its small variation here cannot be attributed to a solver change.

Cumulative thread allocation fell from 19,627,847,330 to 3,719,180,458–3,719,180,722 bytes (71,000 to 70,041–70,042 allocations). Median peak footprint was 63,144,368 vs 63,046,040 bytes. Worst footprint rose from 64,111,024 to 65,847,728 bytes and worst RSS from 65,404,928 to 67,141,632 bytes. Peak memory varied across processes and did not reliably improve.

All six matched the previous 481-frame digest `e38251b62b46844058057a2ece75c85b6ec4b369d1df107df160e5b124e28f21` with exact packet and owner hashes, sizes, visible counts, state, checkpoint, body counts, water and thermal contact counts, mass and energy residuals. The new test compares each history result against a fresh film through movement, clipping, reshape and resize, checks invalid views and verifies scratch release after changing mode.

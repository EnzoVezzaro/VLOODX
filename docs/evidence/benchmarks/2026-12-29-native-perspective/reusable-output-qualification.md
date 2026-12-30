# Native reusable perspective output C1 — qualified isolated native benchmark

Base exact 917e35f + independently qualified native perspective + indexed A (perspective source SHA21b8c4…). C1 adds one source file, no changes to legacy renderer; the measured isolated candidate did not change SDK/MCP/CLI. Native caller owns reusable exact-length sample or existing five-word-per-pixel buffer; all writes shape/authority/camera validated, disjoint native row tasks, one count atomic per strip, receipt after scoped join, no second count pass, no retained world/geometry/pixels between frames except caller's overwritten storage. Scalar native entry also available. Legacy allocation API unchanged. Invalid input returns None before any write. The subsequent public C integration routes validated exact-length buffers through this native word path, preserving the oversized legacy route. These initial measurements prove native APIs only; the separate actual public SDK matched qualification below measures the integrated path.

Blood0.0.26 release Cloud Linux Xeon 8573C, 9 visible CPUs, 8 observed native workers. Check PASS, native focused8/8, full515/515, configured lint0. Exact tests compare sample/word scalar+parallel with legacy after camera/edits/model steps and read-only checkpoint, reject invalid shape, invalid camera, shallow authority retaining sentinels. All 4-mode smoke and actual 480 timed FHD frame/state receipts exact; only timers and allocation diagnostics removed. No external renderer or lower quality.

Actual scenario17, 1920×1080, native surface/shadow enabled, 60 distinct images/run, ticks30→150 at30Hz (2 actual model steps/frame),25,499 actual moves,18,949 transfers,77,254,113 total wet pixels,1,450,108 changing fixed-camera water pixels,ledger0. Trace SHA18d44a9f9861c4e14bc51064053d807eeff52f72ad5bbb105655ad8c47b70ee3, same native checkpoint SHA9d2ea10f58186a36a4ecc0b8303c4c36c4304818b833e8d8b2666756f5c50179. Same as previous A and original FHD parity. All RGB24/material/full u64 owner/axial+radial binary64 bits exact.

## Timings (ms): equivalent final native outputs, sequential ABBA, one binary

| mode / output | p50 | p95 | p99 | combined p95 |
|---|---:|---:|---:|---:|
|0 legacy allocated samples A1|157.200|227.963|390.161|229.050|
|1 reused sample buffer B1|124.321|152.918|160.694|153.936|
|1 reused sample buffer B2|125.527|149.572|166.414|154.042|
|0 legacy allocated samples A2|164.647|200.893|251.825|202.028|
|3 legacy allocation + existing word copy A1|179.307|234.463|462.117|237.294|
|2 direct reused ABI words B1|117.743|158.646|187.591|159.738|
|2 direct reused ABI words B2|130.772|159.410|178.428|160.514|
|3 legacy allocation + existing word copy A2|189.633|260.608|297.311|262.356|

Median pair improvement 20.9%/23.8% (samples),34.3%/31.0% (direct words). p95 pair improvement32.9%/25.5% (samples),32.3%/38.8% (words). All counts below8.333 or16.667ms zero: this is a meaningful local improvement, not FHD60/120FPS or global 100x. Physical step separate, actual 30Hz ledger and state unchanged. Same binary ABBA minimizes build variants, host load recorded. This Cloud timing has different baseline from earlier runs; never multiply independent speedups or infer Mac performance.

## Allocation evidence

Per-render owner-thread Blood allocator median bytes 82,994,704 legacy →51,232 reused (same in both output representations), 99.938% fewer per-frame allocated bytes on this fixture. Allocation count2→5 (small fresh index and strip counters), allocator buffer_copies=0 in all modes; explicit native word loop copy measured in legacy timing, not allocator counter. Actual reusable persistent workspace allocated once, ~82.94MB; samples mode1 one-time init103–130ms, direct word buffer lazy init observed19–89µs before actual writes (not comparable to eager sample initialization). Timers include real per-frame mask build, scoped native rendering/count, and legacy word copy where applicable; only persistent output initialization and hash/checkpoint outside. Memory is reused, not eliminated. Worker-local heap allocations are not reported by owner-thread counter; no process-wide allocation claim.

Reproduce with accompanying templates temporarily named .blood in isolated checkout, pinned compiler: blood build vloodx.perspective_reuse_bench.main --release -o build/reuse-bench. Run BLOOD_THREADS=8 build/reuse-bench 17 1920 1080 60 MODE using modes0/1/1/0 and3/2/2/3. Raw full logs and exact normalization script retained with the measured experiment. The accompanying templates reproduce the identical workload; this isolated C1 qualification does not include the later public SDK routing or a future packet candidate.


## Public C integration boundary

The existing ABI 1 perspective render signature is unchanged. A valid, exact-length native caller-owned five-word buffer uses the reusable direct path and one count per native strip; an oversized buffer retains the allocation/copy path and untouched tail. Short output returns required size without writing, invalid camera/authority/metadata/foreign thread returns zero before writing. Every owning World is a thread-pinned std.hot slot (not a shared handle); scoped native row tasks join before returning its original lease and publishing metadata. No foreign callback/reentrance or persistent borrowed pointer exists. The caller guarantees valid disjoint buffers for the full synchronous call and correct owning thread. Native runtime traps are not valid caller rejection, and must be checked per standard SDK runtime trap contract.

The new external C integration regression runs repeated exact-length and oversized calls over the same actual owning world and native camera, checked words/metadata/tail, changed camera with paused model, actual fixed model step, wrong-thread/short/invalid requests and unsupported physical resize migration preserving sentinel buffers. Run scripts/verify-perspective-host.py with generated SDK, product CLI and MCP. The combined exact PR44-based source passed native Cloud full/host qualification below; independent exact review and CI remain a release gate. The bounded MCP/CLI JSON diagnostic path is unchanged and does not receive a measured speed claim.

## Actual public C ABI qualification (exact PR44 source)

Base exact PR44 head b79286d0cba394a41f22d6c097f483509c2702a9 with the independent C1 integration; pinned Blood0.0.26 native SDK shared library and generated C header, product CLI/MCP. Native check passed, 9/9 focused perspective, 522/522 full native release tests, configured lint exit0. All external SDK C consumers, scripts/verify-perspective-host.py, and scripts/verify-shallow-hydrostatic-host.py passed. Native C/MCP/CLI read-only camera words, full stable IDs and selection agree; the new exact-length direct route and independent oversized old route match metadata and every word across repeated caller buffer address, paused/moving camera, actual fixed model step, short/invalid/wrong-thread sentinels and physical resize migration rejection. The older isometric and hydrostatic host contracts remain exact; the native test suite includes independent-body raster parity. No C API version change, no extra capability bit, no alternate solver. This is Cloud evidence, not an independent CI/merge claim.

Separate actual public ABI benchmark uses the SAME generated SDK binary and public C function, exact-size caller buffer versus oversized caller buffer selecting the preserved allocated-frame-and-copy route. Native actual scene17, 1920×1080, 60 distinct frames/run, native materials and shadows both on, moving camera, 2 actual independent fixed model ticks/frame, observed 8 workers. Sequential oversized/direct/direct/oversized, same Cloud Xeon Platinum 8573C (9 visible vCPUs), exclusive project compute. Timed region is actual public C call including lease and return, excludes external frame hashing and one-time caller allocation. All full five-word output bytes SHA-256 compared per frame, not screenshots or sampling.

| Public C path | Median ms | p95 ms | p99 ms | render+physical (p95 ms) |
|---|---:|---:|---:|---:|
| Oversized existing path 1 | 217.454 | 261.848 | 471.672 | 262.936 |
| Exact-length direct 1 | 151.709 | 177.385 | 204.196 | 178.446 |
| Exact-length direct 2 | 155.538 | 188.356 | 221.336 | 189.434 |
| Oversized existing path 2 | 200.435 | 259.752 | 587.665 | 260.917 |

Paired median improvement 30.2%/22.4%, p95 32.3%/27.5% in this exact active-water public C workload. No frames within 16.667 or 8.333ms; no 60/120FPS, universal or 100× engine claim. Actual physical ticks30→150, 18,949 conserved water transfers, live17,334, zero water ledger, 1,450,108 changing water samples from an independent fixed camera, final native checkpoint SHA-256 9d2ea10f58186a36a4ecc0b8303c4c36c4304818b833e8d8b2666756f5c50179. All 240 full returned 82,944,000-byte frame digests and native state exact; normalized trace SHA-256 1ecf7caa2427572b265d9e4ab315939d88bf2de45ad3a03be1ee384e16c757dd (excludes only timers, workspace/peak RSS). Every C call trap check zero; reserved tail and metadata sentinels preserved. Peak process RSS ~352,000KiB reported across both modes, dominated by benchmark inspection/copy arrays and checkpoint parsing; do not claim a public allocator-byte reduction from RSS. Earlier isolated native per-frame owner-thread allocator82,994,704→51,232 bytes measurement remains scoped separately.

Reproduce external native host checks using generated SDK plus product MCP/CLI; public benchmark template [public-abi-benchmark.py](public-abi-benchmark.py) runs the actual shared library, e.g. BLOOD_THREADS=8 python3 docs/evidence/benchmarks/2026-12-29-native-perspective/public-abi-benchmark.py build/libvloodx.so oversized --frames 60, then direct/direct/oversized, with exact matching inputs. Use the installed library path as appropriate on macOS. No local Mac performance result has been measured here.

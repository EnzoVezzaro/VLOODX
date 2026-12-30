# Corrected native public caller-owned perspective output

Historical first direct-buffer comparison (before the subsequent camera axial-parameter correction). Exact independent perspective base `d4af2b81d3c20a210ce97790b0ecdd558915bf6e`, tree `ac12d948e066e74914d56c697c1e75e280fcb3a4`. Blood 0.0.26 native Linux x86-64 Cloud, actual 8 task workers. This is the corrected original-global-radial-interval, canonical lattice, tiny nonzero direction and selected live-phase oracle, not the earlier pre-correction benchmark or hydro stack.

The existing C ABI exact-length caller-owned five-word slice is now filled by disjoint native row jobs while the owning thread holds its exclusive world lease. All jobs join before returning that lease and metadata. No second full `PerspectiveFrame`, packed-word copy or second visible-count scan is required on this route. The native reusable sample and word APIs validate exact shape, authority and camera before writes. Oversized C buffers deliberately retain the established allocating/copying path and preserve their tail; this is also the independent public oracle. No world pointer is retained, no alternate renderer/physics, no ABI/capability bit change (bit 38 remains reserved), no MCP/CLI JSON speed claim.

## Historical matched public C ABI result

The same generated native shared library was used for all A/B/B/A runs: oversized legacy A vs exact-sized direct B. Actual C output contained 10,368,000 u64 words at 1920×1080 (82,944,000 bytes), all five channels hashed outside the timed call. Same camera trajectory, same native material/shadow quality, same actual world, same caller buffer addresses reused per run. 60 distinct full-HD frames/run, then 30 distinct 640×360 frames/run. Times below are native public call wall milliseconds; p95/p99 use nearest rank.

| Scene / resolution | Run | p50 | p95 | p99 |
|---|---|---:|---:|---:|
| active spillway 17 FHD | A1 | 200.142 | 251.646 | 462.976 |
| | B1 | 139.990 | 154.978 | 159.083 |
| | B2 | 150.361 | 173.718 | 191.789 |
| | A2 | 208.004 | 247.371 | 370.684 |
| coast 12 FHD | A1 | 405.967 | 481.932 | 600.988 |
| | B1 | 352.938 | 415.125 | 429.901 |
| | B2 | 340.414 | 375.307 | 410.322 |
| | A2 | 410.660 | 492.138 | 612.480 |
| active spillway 17 640×360 | A1 | 17.417 | 22.794 | 24.675 |
| | B1 | 15.849 | 22.833 | 24.986 |
| | B2 | 16.074 | 19.712 | 20.968 |
| | A2 | 16.924 | 22.833 | 23.626 |
| coast 12 640×360 | A1 | 46.240 | 53.867 | 63.681 |
| | B1 | 43.882 | 53.888 | 67.549 |
| | B2 | 43.516 | 54.877 | 55.677 |
| | A2 | 45.603 | 58.639 | 124.428 |

Full-HD median reductions: wet 30.1%/27.7% and coast 13.1%/17.1%; both paired FHD p95 and p99 also improve. Low resolution medians improve, but first pair tails are mixed (wet p95 +0.039ms/p99 +0.311ms; coast p95 +0.021ms/p99 +3.868ms); the second pair improves both. Thirty-frame p99 is the maximum and not a robust general tail guarantee. No FHD frame met 16.667ms or 8.333ms. No overall engine speed, presented FPS or 100× claim.

Process peak RSS is not host allocation accounting: FHD wet 351,952–352,192 KiB and coast ~285,216–285,280 KiB, both routes essentially flat. The benchmark holds fixed-view before/after arrays in Python; no process-wide memory reduction claim.

## Historical exact output and state

All 720 matched timed frames preserve complete packed RGB24/owner64/material/axial f64 bits/radial f64 bits, metadata and physical state receipts. Normalized public trace SHA-256 (strip only timing and process RSS receipts):

- wet FHD: `94602904939689e3b83ce441fc5e05e35e9de2ec3477e56bbd3aa77fbaf437fc`
- coast FHD: `fd939fb9d15c09ed16ffa01ad75f41043ebda9cf03d11c4448e033846c1a2faf`
- wet 640×360: `4f3f88f0ae60200ea6679709a60c6e580f38c38f5e660b42cf403c9378277e52`
- coast 640×360: `8a26013315d42210875e3e9d9d64e2c2e1709decbb6e707ea6a2a2dd163f1e98`

Wet actual native ticks 30→150, 18,949 transfers, live 17,334 unchanged, zero water ledger, 1,450,108 changing same-camera water samples; native checkpoint SHA `9d2ea10f58186a36a4ecc0b8303c4c36c4304818b833e8d8b2666756f5c50179` both routes. Coast is intentionally static tick 0; its 983,040-cell owning checkpoint is unsupported, so the actual public full material plane (SHA `ca3bf88bcd548a700a40ad639c22a323ba731ac38bf7218d57010f7f1b7b74ce`) and all 144,820 occupied stable owner IDs (SHA `8fe2bb957105f03e9398d6db2569aaa526f5c5bf142917a4cb7bc472ed2ec903`), exact world contract and fixed-view words are read before/after and equal. This is not a full coastal checkpoint claim.

Reproduction: build the generated native SDK; run `BLOOD_THREADS=8 python3 docs/evidence/benchmarks/2026-12-29-native-perspective/public-abi-benchmark.py build/libvloodx.so oversized --scene 17 --width 1920 --height 1080 --frames 60` then direct/direct/oversized; repeat for scene12 and low resolution. The actual public script includes shape/metadata/tail/registered native trap checks and state evidence.


## Historical native and real public host qualification

Pinned native check, 12/12 focused perspective, full release 529/529 and lint passed. Actual external C SDK consumer, native CLI and MCP passed. Existing 80 paired structural field rejects and all six corrected global interval/canonical plane/tiny direction/ice phase host fixtures passed exact direct-size vs oversized words and metadata, C/MCP/CLI, unchanged checkpoint/tick. Native reusable linked nonbinary fine-grid fallback matched every five-word sample and inclusive far/miss. Caller address reuse survived unchanged paused frame, camera move and actual model step; invalid short shape/stride, metadata, flags, wrong registered thread, destroyed/unsupported handle and actual authority resize preserved sentinels, oversized tail and metadata tail. This is scoped to normal validated host lease usage; no caller memory is retained.


## Requalification on exact axial-parameter camera parent

Independent corrected perspective source parent `32737e4cf53cd4b671ffdc623051e7fa4d6bb735`, tree `289b57bfb029758ecf54628579234c7eb5ee8cc4`. The C1 delta does not change the axial ray traversal, selected phase/owner, or exact camera pick. Its only change in the exported C renderer is the caller-owned direct path; the oversized route remains the allocating oracle. Blood 0.0.26 native Linux x86-64 Cloud, same generated library, same eight native workers and fixed material/shadow quality. Same ABBA procedure: 60 actual FHD frames/run and 30 actual 640×360 frames/run. Public C call wall milliseconds, p95/p99 nearest rank.

| Scene / resolution | Run | p50 | p95 | p99 |
|---|---|---:|---:|---:|
| active spillway 17 FHD | A1 | 208.792 | 248.216 | 469.150 |
| | B1 | 156.954 | 185.263 | 232.935 |
| | B2 | 154.005 | 177.745 | 199.609 |
| | A2 | 208.384 | 280.801 | 467.485 |
| coast 12 FHD | A1 | 418.254 | 497.999 | 614.838 |
| | B1 | 359.689 | 402.440 | 436.655 |
| | B2 | 363.345 | 391.861 | 411.133 |
| | A2 | 444.496 | 517.065 | 600.435 |
| active spillway 17 640×360 | A1 | 18.748 | 27.571 | 116.247 |
| | B1 | 16.769 | 26.301 | 28.898 |
| | B2 | 16.051 | 19.131 | 19.535 |
| | A2 | 18.075 | 21.695 | 23.129 |
| coast 12 640×360 | A1 | 45.545 | 55.773 | 120.275 |
| | B1 | 43.769 | 63.666 | 70.886 |
| | B2 | 45.143 | 56.046 | 60.447 |
| | A2 | 46.569 | 72.411 | 134.940 |

Both FHD B runs beat both A runs at p50/p95/p99. Paired median reductions wet 24.8%/26.1%, coast 14.0%/18.3%. Low-resolution wet improves all paired metrics; coast improves medians and p99, but first-pair p95 rises 14.2% (second pair improves). Shared host load varied 0.72 to 5.92 and 30-frame p99 is a maximum: no general low-resolution tail guarantee. No FHD frame met 16.667 or 8.333ms. The scoped result is direct public FHD call improvement, not global engine speed, 60/120 presented FPS or 100×.

All 720 complete five-word public frames, worker/tick/visible metadata and physical-state receipts exactly match the corrected axial oracle. Normalized trace hashes (only timing removed; STATE lines retained):

- wet FHD `99b7cc7de0fa6edbc5301c15fa0a67ee846adfd80cf6619b2e55d5c73a695bf1`
- coast FHD `9fbceb5af0a5dee6e68f3dca6ea87c63a9dfa9d9159aba491f882ed92e23b892`
- wet 640×360 `48de7f76c950cf964d85f44c4ffb30ac19763b6f06c1ecce1196cc98684ebdef`
- coast 640×360 `a7e8371df9f60dd6aae8c09e3881d8c4f52420bbea413f332bbe3643cfb9271a`

Wet actual native ticks30→150,18,949 transfers,17,334 live unchanged,zero water ledger,1,450,108 changing same-view water samples and exact checkpoint SHA unchanged from historical result. Coast static tick0 exact public material/occupied IDs/contract and fixed view; no full checkpoint claim. Native check,14/14 focused,531/531 full,lint0. Actual generated SDK external C, native MCP/CLI host PASS,80 paired structural rejects and15 numeric cases exact direct vs oversized including central oblique and off-center axial nextafter, exact C pick outputs, native edited fine fallback, stable ownership, invalid caller shape/metadata/flags/lease/thread/resize sentinel preservation. Same address actual reusable workspace and unused tail preserved. D2 projected candidate excluded.

# Bounded native resource-lifecycle qualification

Exact candidate source `3eeeb585f4ce5f3d1a7e7dc222b6bd9d8e866211`; Linux x86-64 Cloud, kernel 6.18.64/glibc 2.41, native Blood 0.0.26. This measures actual process RSS, not a reservation-unit estimate or simulated memory allocation. No Mac timing, no claim that the entire engine is leak-free, and no global process hard memory cap.

## Reproduce

```sh
blood build vloodx.sdk.main --release --emit cdylib --emit-header build/vloodx-sdk.h -o build/libvloodx.so
blood build vloodx.mcp_server.main --release -o build/vloodx-mcp
python3 scripts/verify-resource-lifecycle.py --cycles 64 --mcp-cycles 32
```

The Python harness makes only actual native SDK calls and product stdio MCP requests; it does not implement any simulation. It reads Linux `/proc/<pid>/status` for VmRSS and VmHWM. The SDK measurements include the Python host, caller-owned packed frame buffers, Blood runtime, native engine and allocator retention. The MCP measurement is the actual native child process, not its Python client. Budgets are explicit and predeclared for this fixture: SDK peak ≤768 MiB, MCP peak ≤512 MiB, and warm-to-tail post-close median growth ≤64 MiB per measured process. They are acceptance thresholds for this bounded workload, not allocation enforcement. The harness refuses cycles outside 12–64 and bounds its overall runtime.

Each SDK cycle uses one exact-capacity managed context with a 65,536-cell native grid, an eight-resident-chunk trillion-logical-cell sparse world, and native mixed water. It tests over-quota rejection without changing reservations, legacy destruction/reconciliation, retired handles, and independent second context ownership. Every fourth cycle opens a further bounded context holding **two actual large terrain worlds**, reserves its entire 2,097,152-unit budget, rejects additional allocations, resizes physical matter in one world, advances its native ticks, and produces real native 1920×1080 pooled pixels while the other world remains at tick zero. A registered foreign thread attempts four wrong-thread operations per group during the timed native C render call (destroy/query/release/close), all rejected. Retired child handles and other independent contexts are checked after teardown.

The separate MCP process repeats ordinary grid create/edit/step/frame/checkpoint and reset while a second native process retains an independent byte-identical checkpoint. Invalid oversized create and outside-grid edits leave the active checkpoint unchanged. Closing the first subprocess via stdin EOF and reaping its PID does not close the second; it continues and is also explicitly reaped.

## Actual result

| Measure | Linked SDK host | Native MCP child |
|---|---:|---:|
| Cycles | 64 | 32 |
| Initial resident memory | 15.44 MiB | see raw result |
| High-water RSS | 166.05 MiB | 41.97 MiB |
| Warm post-close/reset median (cycles 5–8) | 68.96 MiB | 41.97 MiB |
| Final four post-close/reset median | 79.60 MiB | 41.97 MiB |
| Measured tail growth | +10.64 MiB | 0.00 MiB |
| Bounded fixture budget | PASS | PASS |

All 16 dual-large-world rounds passed. In total, 1,024 foreign-thread call groups overlapped actual C render invocation time; each group made four invalid wrong-thread operations, all rejected. The result confirms handle lifecycle and scoped resource behavior, **not** that native allocations plateau or return to baseline: the SDK host retains additional RSS gradually across heavy rounds. Runtime/pool caches, allocator arenas and caller memory can contribute; this observation alone cannot distinguish retained allocations from a leak. MCP reset behavior remained stable over the measured interval.

Raw per-cycle live RSS, teardown RSS, high-water mark, predeclared thresholds, source and native binary SHA-256: [Linux resource lifecycle result](../benchmarks/results/linux-native-resource-lifecycle-3eeeb58-2026-12-29.json). Final native SDK SHA256 `6f20f9a15f08174f23a36555eea06facb8b1bb82a8f4a58226dff3ce70ae97f7`; MCP SHA256 `c1e47ddc748e73778cf47878647c9ca45f6b07ff9eaffbe5e3dc4989224b19bd`.

Remaining production gates: independent long-duration steady workload and allocation profiling to explain retention; enforce actual process-level memory/host budgets where promised; exercise bounded allocation-failure recovery under deliberately constrained memory; cover worst simultaneously active mixed region/renderer workloads, other supported platform(s), full game runtime and crash/restart persistence. The managed context reservation weights are still not bytes; unmanaged and multiple independent contexts require caller admission. This test is native engine evidence and does not qualify the full production release.

The same functional harness also supports macOS process sampling. SDK host high-water uses Darwin `getrusage` lifetime peak bytes; external MCP subprocess high-water is the maximum sampled RSS via BSD `ps`, not a guaranteed process-lifetime peak. Do not compare these measurement methods as identical.

MacBook Pro M2 target extended run, exact b132c38 native binaries: 64 SDK and 32 MCP cycles passed, 1,024 foreign call groups overlapped actual native frame creation and all were rejected. SDK exact host peak 272.48 MiB, post-close median 268.06→257.42 MiB; MCP observed sampled RSS peak 56.75 MiB, post-reset median 56.74→49.25 MiB. The sustained bounded case meets the stated limits, not universal OOM safety. [Raw M2 report](../benchmarks/results/m2-native-resource-lifecycle-b132c38-2026-12-29.json). Routine 12+12 case runs in validation; extended 64+32 on release candidate.

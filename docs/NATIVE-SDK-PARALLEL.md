# Native C SDK pooled framebuffer

The pinned Blood 0.0.26 shared library can use the official task runtime from
a registered foreign thread. The opt-in C entry point
`vloodx_world_render_pixels_parallel` leases the same authoritative native
World from its typed handle, supplies `std.tasks.PoolTasks`, joins the native
strip workers, restores the lease, then copies packed RGB/owner into the
caller's buffer. The original scalar entry point remains ABI-compatible.
See [integration guide](INTEGRATE.md) for the exact call contract.

## Measured native M2 readback

Actual same-process C ABI calls from a dynamically linked independent host
(`scripts/verify-sdk-parallel.py --benchmark`), on Apple M2, Blood 0.0.26.
Ordinary fixture 18 at 1920×1080, physical cube edge 1000 deci-mm, two native
ticks, immutable camera turn 1, detail 1 and zoom 1000. Thirty readbacks per
entry point, alternating order, including the native caller-buffer copy.
No browser, network, image compression, or simulation step is timed.

| Path | Median | p95 |
| --- | ---: | ---: |
| Scalar C ABI | 18.359 ms | 18.642 ms |
| Pooled C ABI (8 workers) | 7.321 ms | 7.779 ms |

The p95 pooled time is equivalent to approximately 128.6 readbacks/s on this
fixed workload, not 128.6 independent physical updates or presented frames/s.
Results are workload/hardware dependent. Unsupported native representations
and smaller views explicitly return one worker; no fake GPU or JS engine.

Packed native color/owner hashes on two camera turns were exact versus scalar
and across independently registered foreign threads:

- Turn 0: `3d05c88e854c600189b3be5ca939eaffc2065e3d9962e9d3b713cd151498109b`
- Turn 1: `eeeb5a557787a3f0604692ef98aa82ac604fca64a32cc4d076edab83e3dedf4e`

A separate OS thread created and rasterized its own native world, and the
original handle remained usable after that thread's retirement. It could not
borrow the original thread's world. No caller-owned pointer crosses the
native strip-task boundary. The test proves native pixel parity, bounded
fallback and lifecycle, not general concurrent simulation or GPU rendering.

Integrated source d35106f repeated on the same M2 with exact packed RGB/owner hashes: scalar median 18.829ms / p95 19.555ms, eight-worker readback median 7.577ms / p95 8.182ms (122.2 equivalent fixed-state readbacks/s). Both separate native registered-thread tests and the scalar fallbacks passed on M2 and independent Linux x86_64 (nine actual pooled workers on its hardware). See [integrated external benchmark record](../benchmarks/results/m2-native-external-contract-d351-2026-12-29.json). The latest strict external hardware capture separately verified 420 frames in seven seconds, zero late deadlines, 181 actual native RGB state changes at model 30Hz; no resize/upscale.

# M2 native presentation validation

**Experimental.** Strict Metal display can intermittently fail on launch.
A rejected frame ends its process. CPU fallback stayed disabled throughout.

## Build and workload

The reference was built locally with Blood 0.0.26 (#26b18274) from a git
archive of 787729ece8b82d22cd97db427cf5e318bfc821dd on Apple M2 arm64,
macOS 26.6.2. The official macOS arm64 compiler archive had SHA-256
`d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028`.
See the [SDK manifest](../benchmarks/gpu/m2-787729e/SHA256SUMS).
Each JSONL header identifies the consumer binary and linked SDK.
These are local measurements on an interactive desktop.

The standalone SDK consumer advances one native tick per sample in scene
13 with rain mode 3, 1920 × 1080, zoom 1250, detail 8 and shadows.
It retains owner bits in CPU memory. Only resolved color goes to Metal.
A full readback compares all 2,073,600 pixels against the source in verified
display mode. Direct display omits readback. Both require the drawable
callback with positive presented time, a visible window and increasing
timestamps within each process. This measures compositor confirmation.
There was no independent physical screen capture.

## Completed CPU and verified display diagnostic

[Raw ABBA](../benchmarks/gpu/m2-787729e/abba6.jsonl.gz) at 0c73a8e and
[nearest-rank statistics](../benchmarks/gpu/m2-787729e/summary.json).
Ten cold cycles contain 20 fresh processes per mode. One warm cycle has
two processes per mode with 60 warmup and 240 measured frames each.

| Milliseconds, p50 / p95 | Cold | Warm |
|---|---|---|
| CPU through native output | 106.293 / 133.808 | 11.719 / 18.381 |
| Native step through verified display | 150.415 / 178.082 | 43.087 / 43.376 |
| Metal transfer wall including readback | 1.788 / 2.485 | 0.843 / 0.932 |
| GPU blit | 0.422 / 0.448 | 0.407 / 0.509 |

The CPU endpoint is headless. These timings cannot establish a speedup.
Cold operation time begins at the first tick. Cold process p95 including
startup and teardown was 176.635 ms CPU and 454.868 ms verified display.
The warm display interval p95 was 50.0001 ms including diagnostic overhead.
All 300 distinct native packed frames matched across warm traces.
The separate small grid passed six ticks and a fresh restore from tick one
through tick two with matching checkpoint bytes by SHA-256, packed owners,
RGB and floor ID. Rain exceeds the dense checkpoint capacity. Raw depth
is internal to Blood. Full landscape state and depth parity remain open.

Earlier exploratory abba1–5 failed on first-drawable confirmation. They
include uncommitted window experiments, so their candidate field identifies
the parent only. Pair1–3 also failed. The brief display-link experiment was
reverted. Preserve these failures separately from the completed series.

## Matched display endpoints

[Raw paired trace at 12f7a98](../benchmarks/gpu/m2-787729e/pair4.jsonl.gz)
failed the cold gate. Verified display completed 19/20 launches and direct
display completed 18/20. Two failures had zero presented time and one
timed out. All three processes stopped on the first frame.

All four warm processes confirmed 300 frames each including warmup. Each
packed SHA matched the CPU trace at its corresponding tick. The direct
path verifies input bytes and presentation only. Pixel readback is confined
to the verified path. The following warm statistics are diagnostic.

| Warm milliseconds, 480 measured per mode | Verified p50 / p95 / p99 | Direct p50 / p95 / p99 |
|---|---|---|
| Tick through presentation | 43.124 / 72.617 / 127.729 | 43.036 / 50.919 / 77.544 |
| Presentation wall | 30.900 / 39.104 / 57.320 | 29.355 / 34.952 / 48.381 |
| GPU blit | 0.418 / 0.556 / 1.390 | 0.203 / 0.244 / 1.598 |
| Presentation interval | 50.000 / 83.333 / 133.334 | 50.000 / 66.667 / 83.334 |

Per-process end-to-end p95 in ABBA order was 78.996, 43.343, 59.878
and 43.443 ms. The second pair regressed. Neither a repeatable throughput
gain nor a 60 Hz display budget is established. The source of intermittent
first-frame skips remains unresolved. Keep strict failure handling.

## Reproduction

Use the build steps in [host discovery](GPU-HOST-DISCOVERY.md), then run

```sh
python3 benchmarks/gpu/audit_sequence.py benchmarks/gpu/m2-787729e/abba6.jsonl.gz
python3 benchmarks/gpu/run_sequence.py /tmp/reference-787729e paired.jsonl --target display --abba --paired-display --record-failures
```

The second command records independent process failures without retry and
returns a failure status if any occurred. A rejected trace must fail audit.
No measured run qualifies for the full GPU promotion gate.

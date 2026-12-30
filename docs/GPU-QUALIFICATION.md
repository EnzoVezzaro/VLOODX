# Vloodx GPU qualification gate (plan, no GPU result)

Baseline: exact current native Blood source
`787729ece8b82d22cd97db427cf5e318bfc821dd`, pinned Blood 0.0.26.
This document and validator are an independent evidence gate, not a new GPU
implementation, GPU measurement, or proof of improved performance. No GPU
candidate or Mac workload was run while preparing this deliverable.

## Separate the architectural decision

- **Presentation-only:** preserve Blood authority, native Blood CPU physical
  step and exact native raster. Candidate uploads the already-resolved
  native RGB/owner/depth packet for GPU display; no GPU solver or GPU raster
  claim. Compare only presentation/timing/transfer improvement. Keep the
  complete native step-and-raster time visible and unchanged by display.
- **GPU raster:** only after the user authorizes a different implementation
  boundary. Native Blood model remains authoritative; GPU produces identical
  RGB/owner/depth at matching camera, visibility and quality. It must not
  simulate the scene or introduce a replacement native/global authority.
- **GPU model compute:** only after explicit authorization of WGSL/Metal or
  other GPU code. Compare against the exact Blood native physical step with
  the identical accepted model, time step and operations. Demonstrate actual
  native state/ledger and fresh-process restart parity; approximate different
  numerics require separate documented tolerances and explicit scope review
  and do not pass this exact parity gate.

Do not combine these into one "GPU engine FPS" number. If user requires every
runtime/render/physics computation in Blood only, stop at presentation I/O
or native compiler-supported GPU operations verified to actually execute;
do not hide shader or JavaScript simulation in the renderer.

## Provenance of GPU work

On the target MacBook Pro M2 16 GiB, record exact machine/OS, active power
mode, browser or native host version, Blood compiler, executable/module and
shader SHA-256s, source revisions, physical display mode/refresh, target
framebuffer dimensions/quality, cold/warm status, memory pressure and whether
the device throttles. Use matched power and idle setup. Report Linux CPU or
software/browser-cloud evidence separately; it does not qualify this M2.

For WebGPU, record actual adapter request result/info, vendor/device,
architecture/description (if privacy restrictions hide them, corroborate
using actual browser GPU diagnostics), `isFallbackAdapter`, backend, adapter
and enabled device features/limits, timestamp-query support, and host OS GPU
identity. Do not trust `isFallbackAdapter=false` alone: verify actual
hardware acceleration and backend (for example browser GPU diagnostics).
Reject SwiftShader, llvmpipe, WARP, software or ambiguous hardware identity.
Use supported features/limits; never turn off browser security or privacy
features simply to claim performance. For Metal record real
MTLDevice identity/GPU families, supported counter sampling sets/limits, and
the actual completed command buffer timestamps, not submission CPU time.

Register device-loss, validation-error and uncaught-error monitoring before
the first operation. Wait for completions and read back verification data.
A lost device, fallback frame, error, unfinished work, unsupported timestamp
query or mismatched hardware identity disqualifies the GPU timing claim.
A graceful fallback can be tested separately as behavior; it is not a GPU
score. No feature probe substitutes for a measured completed GPU workload.

Official reference basis:
- [W3C GPU for the Web, adapter info/features/limits, device loss,
  queues and timestamp queries](https://www.w3.org/TR/webgpu/).
- [Chrome timestamp query timing and privacy quantization](https://developer.chrome.com/docs/web-platform/webgpu/developer-features).
- [Apple Metal completed GPU command buffer start time](https://developer.apple.com/documentation/metal/mtlcommandbuffer/gpustarttime)
  and [end time](https://developer.apple.com/documentation/metal/mtlcommandbuffer/gpuendtime).
- [Apple Metal counter sampling](https://developer.apple.com/documentation/metal/sampling-gpu-data-into-counter-sample-buffers).

## Matched workload matrix

Read existing exact native source, never substitute a simpler workload for
the baseline. The historical files are not a new measurement of main.

| Workload | Existing baseline harness/fixture | Required comparison |
|---|---|---|
| Natural rain over river highlands 13 | `src/native_fhd_benchmark.blood`, `scripts/benchmark-native-fhd.py` | Native fixed 1920×1080, exact camera, LOD8 (also separate LOD1 and LOD16 if supported), actual rain and native tick every sample. No reduced render resolution, quality or skipped tick. |
| Archipelago 15 interactive high zoom | `benchmarks/fixtures/highzoom-camera/voxel_moving_trace.blood.txt` | Exact 1920×793 view, fit 1920×1080, turn2, zoom6864→8000, deterministic pan, detail16, surface materials enabled, identical active-water ledger and camera trace. Preserve exact packed RGB+owner and native depth. |
| Natural FHD landscape sweep | Existing scene 12 coastal, 13 river, 15 archipelago, 17 spillway and scene19 ordinary mixed native | Same resolution and visual flags, same model time; static/settled and active separately. Do not count logically allocated slots as actively simulated matter. |
| Actual moving native mixed | `src/mixed_dense_benchmark.blood`, `src/mixed_terraces_benchmark.blood` | Dense 1024 solid +4096 fluid (5,120 actual entities); terraces 320 solid +1280 fluid. Use exact same initial native checkpoint or deterministic source + migration; same bounded thermal phase event and 120Hz model, positive active contacts, full native state hashes and ledger; sustained 600 measured native ticks (not single warm frame), exact final continuation. |
| Independent ordinary supported pool (only after its source lands) | Future public bounded shallow fixture, not present at baseline 787729e | Compare on the new exact common baseline separately; two modes supported water removal/obstacle relocation, true fractional volume/fragment IDs/native ray/depth, and same 120Hz native continuation. Never count as current main evidence. |

All fixtures are ordinary natural motion/material/contact; no weapon or
destructive-impact scenarios. The highzoom native fixture currently measures
60 samples and uses per-frame compact digests + final SHA. Upgrade to SHA-256
of full raw packed, owner, depth and canonical physical state for parity
qualification, retain raw data separately, and repeat the exact deterministic
camera trace over matched blocks. Hashing/canonical serialization/readback
verification may be instrumented after timed useful work; if readback is
required by the product path, also count it in end-to-end latency. Run a
separate identical validation pass when evidence capture changes pacing;
record that fact and do not claim its debug overhead as production cost.

## Timing design — hardware measurements only

1. Pin A/B binary/wasm/module hashes and identical initial checkpoints/fixture
   manifest, deterministic camera + inputs, native Hz, actual framebuffer
   size, quality flags/LOD, shadows, materials, and actual physical identities.
   No dynamic resolution, auto quality, hidden frame reuse, queue inflation,
   reduced solver iterations or different collision/thermal update cadence.
2. For each workload and mode run A→B→B→A. Warm sessions: ≥60 untimed stable
   frames/ticks, ≥240 measured operations per run (600 for sustained mixed).
   Repeat ABBA independently if device temperature drifts. Cold sessions:
   separate fresh process/device/pipeline allocation per single sample,
   10 ABBA cycles for ≥20 samples per variant; report startup/device/shader
   compilation/allocation and first actually completed/presented frame.
   Avoid mixing startup with warm pass. Tail quantiles are descriptive at
   small n; retain sample counts.
3. Trace ordered physical ticks, committed tick count and backlog, active
   identities and contact/flux/conservation diagnostics, not allocation
   count. Native model time is wall time from requested physical operation
   to committed authoritative state (includes necessary GPU transfers/
   completion/readback if compute authorized), not queue dispatch latency.
   Fixed 120Hz physical target =8.333ms budget, no dropped native ticks.
4. Record distinct monotonic wall spans: complete operation, model, host
   native raster, complete raster including necessary transfers/fences,
   upload CPU wall + bytes, GPU compute/render/present measured timestamp
   durations, readback wall + bytes, presentation wall latency, actual
   presentation interval, memory peak and queue/backlog. GPU timestamps
   come from actual resolved WebGPU queries or completed Metal command
   buffer/counter, not performance.now around queue.submit. Commands may
   overlap; do not sum overlapping stages as elapsed time. Report host
   queue drain separately. Profiling timestamps may quantify GPU duration,
   but end-to-end host latency includes necessary synchronization.
5. Compare exact RGB24 bytes, actual owner IDs and native depth for every
   matched frame; hash canonical physical state at every corresponding tick,
   including actual active matter, conservation ledger and native clock
   backlog. Run independent save→fresh restore→same fixed continuation,
   requiring exact authoritative checkpoint/state bytes. Compare same
   physical tick at two display resolutions to confirm read-only raster.
6. Measure actual displayed/decoded unique frames and source physical ticks,
   dropped/repeated frames and presentation interval; use a real capture
   where available. rAF callbacks or submitted command buffers alone do
   not prove displayed FPS. A 60 Hz physical display cannot establish 120
   displayed FPS; distinguish offscreen native transactions and physical
   tick performance from real presentation on a 120 Hz-capable target.
7. Report nearest-rank p50/p95/p99/max and raw samples, per-stage, per-scene,
   cold/warm separately. Require ≥5% primary wall p95 improvement in both
   adjacent A/B pairs of every ABBA cycle, non-regressing primary p99 and
   complete operation p95/p99, exact matched parity and no missing frames.
   Separately show whether full actual physical ≤8.333ms at120Hz and
   presentation ≤16.667ms at60Hz are met; even a valid speedup can fail the
   target. No broad engine improvement claim from isolated chips or one
   scene; include all workloads and failures.

Primary latency: presentation-only = completed presentation wall
(with actual presentation evidence); raster = complete raster wall including
necessary transfers/fences; compute = committed model wall including necessary
transfers/fences. Always report complete operation wall too.

## Reusable read-only evidence validator

`qualify.py` accepts a bounded JSON evidence document and checks matched
hardware metadata, baseline/candidate hashes, ABBA, cold fresh startup and
warm sample count, no fallback/device loss, strict GPU stage timestamp
presence, complete per-sample state/RGB/owner/depth/camera/clock parity, true
presentation status and fresh checkpoint continuation. It calculates
nearest-rank p50/p95/p99/max and paired improvement gates, and **does not**
authenticate caller-provided evidence or create timings. The gate fails closed
on missing fields, software GPU strings, dropped frame, mismatched checkpoint,
unmatched trace, unsupported timestamp claim or incomplete ABBA. A stage can
be zero when genuinely inapplicable; GPU stage under test cannot be zero.
Store actual artifact files alongside evidence and independently verify their
hashes/real adapter provenance. Do not edit/paraphrase raw evidence into
fabricated timestamps.

Run:
```sh
python3 qualify.py hardware-evidence.json
python3 -m unittest -v test_qualify.py
```

Input field schema and synthetic fixture construction are in the small
standard-library code and `test_qualify.py`; synthetic self-tests are
explicitly segregated with `--fixture-test`/SYNTHETIC_FIXTURE_ONLY. They
validate the validator logic, not a GPU. The implementation includes no
GPU kernel, rendering code or benchmarks. A producer should emit this schema
from the exact native and authorized candidate host instrumentation.

**Current status:** an M2/Metal device-presence probe is recorded in
[`GPU-HOST-DISCOVERY.md`](GPU-HOST-DISCOVERY.md). No Vloodx GPU workload,
presentation-adapter run, GPU timing, or qualified GPU speedup has been
measured. Device presence is not an adapter or acceleration result.

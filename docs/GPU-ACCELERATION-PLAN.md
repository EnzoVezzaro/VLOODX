# Vloodx: product architecture and hardware acceleration plan

## Product decision

Vloodx is an open-source, AI-agent-first native world simulation/game engine.
Its product surface is the Blood core, SDK, local MCP, CLI, integration
documentation and independently usable distributions. **Matter Lab is only a
showcase and test client**. It must be possible to install, create, step,
inspect, edit, render and save a Vloodx world without Matter Lab or a browser.

The purpose of hardware acceleration is to increase real world complexity and
frame throughput without degrading physics, material fidelity, native identity,
recoverability, or the public integration contract. The project is not a
showcase for a particular programming language, nor a second game framework
inside a web UI. The recommended architecture retains Blood as the canonical
world model, scheduler, material/geometry authority, host API and exact CPU
reference; optional hardware accelerators are isolated adapters. Keep the
existing native Blood implementation as the supported reference and fallback.
Do not make a GPU a prerequisite for running the SDK or MCP.

## What we know at the starting revision

- Native baseline `787729ece8b82d22cd97db427cf5e318bfc821dd`, Blood 0.0.26.
  PR #35 measured the paired M2 camera workload at p95
  8.887/9.026 → 7.992/8.406 ms in native step+raster, exact packed RGB, owner,
  depth and state. 115 of 120 candidate operations fit 8.333 ms. This is not
  sustained 120 displayed FPS or a universal performance claim.
  See [raw native results](NATIVE-HIGHZOOM-MASK-GROUPS.md).
- The pinned Blood [GPU service](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/gpu/README.md)
  has ownership/lease contracts and Gpu.Sim, not a verified hardware
  compute/raster adapter. The official
  [shader package](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/shader/README.md)
  accepts a constrained WGSL fragment subset and can emit MSL/WGSL for an
  external host; it is not an arbitrary Blood-to-GPU compiler.
- Official [window host](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/ui/window/shell.blood)
  can present completed external textures/pixels (including native Mac
  texture surfaces). This is presentation, not GPU execution of world physics.
  Current published WASM uses no host GPU imports.
- The earlier exploratory GPU prototype was not found in repository branches,
  and its reported GPU was emulated. Eight of ten scene parity cases were
  reported matched, not ten of ten. Allocating 33.5 million slots or reaching a
  browser buffer limit is not measured active simulated matter, throughput or
  physical fidelity. Do not integrate an unreviewed or inaccessible prototype.
- WGSL numeric representation is not equivalent to native Blood f64/u64 in
  all operations. Deterministic metadata, RGB/owner/depth and checkpoint
  correctness have to be tested, not assumed.

## Architecture and ownership boundaries

1. **Core**: a single authoritative world state in Blood. Deterministic
   physical time, metric cell size, stable object/piece/voxel IDs, contact and
   material ledgers, absolute camera-independent geometry, checkpoint format.
   All current independent native APIs remain valid, and no JavaScript
   physics or alternate external engine becomes a fallback.
2. **Render/compute adapters**: explicit capability/version, selected device,
   independently measured execution backend, no silent substitution of
   software GPU. CPU reference remains default until equivalent results are
   qualified. A hardware presentation adapter may consume already-computed
   native pixels. Any external shader that performs geometry or physical
   computation is a separately selected experimental backend, not a claim
   of pure Blood execution. Begin with presentation and a verified renderer
   slice; do not replace native renderer or transfer physics to GPU until
   implementation-language boundary is explicitly approved and parity is
   established. GPU compute is a further gate, not an implied feature.
3. **Host API**: stable native SDK/MCP/CLI contract. Device selection, capability
   discovery, buffer formats, sequence/generation and fence semantics must
   be explicit. A caller can drive the same world without a display. Render
   or presentation cadence cannot change the clock, material volume, IDs,
   geometry, or checkpoint. On device loss, retire GPU lease and transparently
   return to the qualified native fallback without changing committed state.
4. **Matter Lab**: optional test client using exactly those interfaces.
   Expose backend and actual device, native time and stable physical size
   separately from zoom and presentation. No local renderer/physics substitute.
   Existing supported scenarios and exact checkpoint behavior remain.

## Implementation tasks and dependencies

| Stage | Required implementation | Evidence before advancing |
|---|---|---|
| A. Hardware discovery and reference | Inspect official pinned Blood source, actual M2 adapter/device and backend. Create capability query and matched CPU/GPU diagnostic interface. Record real feature/limit sets and version/hardware provenance. The initial host inventory is recorded in [GPU-HOST-DISCOVERY.md](GPU-HOST-DISCOVERY.md); it confirms a Metal device, but does not yet confirm a Vloodx/Blood presentation adapter. | Actual M2 hardware identification, no simulation or fallback, exact source/module hashes. No GPU speed claim on emulation. A supported Vloodx adapter must be operational before claiming the host path works. |
| B. Lossless presentation/transport | Finish native-frame binary/dirty-delta transport, bounded buffer lifetimes, optional GPU texture presentation of completed native color. Preserve picking metadata/depth separately, exact CPU native frame and optional host bypass. Support independent SDK/CLI consumer without Lab. | Full/delta/malformed/restart and device-loss fallback; identical pixels/owners/camera/state; actual transfer/copy/timing distinction; measure end-to-end on target M2. |
| C. Optional GPU raster | Isolated ordinary voxel geometry/mesh adapter: source actual resident native cells/objects; cache dirty chunks, conservative culling and exact depth/owner tie contract. Never substitute arbitrary appearance or skip material. If language decision remains pending, do not turn this into product default or hardware claim. | Equivalent dimensions, LOD, quality, real moving camera and active water; RGB, owner, depth parity vs native; explicit nonqualifying fixtures and no fallback counted as GPU. |
| D. Active native world and optimization | Reconcile both performance reviews: per-row snapshot revisions, retained indexes, chunk/region authority and conservative active halos, compact storage, deterministic task scheduling, actual composite body ownership, wet-solid volume and material coupling. Keep these improvements independent of any GPU. | Current canonical 600-step dense, active-water and exact native checkpoint/clock tests; separate active/settled workloads, same model and terms. |
| E. Optional physical GPU kernels | Only after approved shader/compute boundary and proven hardware raster. Select one ordinary pure kernel with stable data layout (e.g. local cell/neighbor operations), explicit ownership/fences and deterministic commit. Prohibit a second concurrent authoritative simulation. Start with mirrored, read-only validation of candidate state before atomically adopting accepted state. | Verify conserved mass/momentum/energy, stable ID, contact correctness, native ledger and fresh restart at every fixture. Exact native parity for promoted scope; any approximate numerical model must have separately reviewed tolerances and must not be marketed as exact. No weapon-specific modeling. |
| F. Product distribution and final benchmark | Headless native build, public C SDK, CLI and local MCP, optional hardware capability surfaced; native installation docs/release artifacts; Lab test client independently verifies ordinary scenarios. Build the original voxel sandbox in a separate example folder only once release gates permit. | Full repository validation on Linux/macOS, actual M2 hardware same workloads, matched Minecraft-style comparison, CI, browser smoke and independent Astra QA. |

Stages are capability gated, not dependent on the presence of a GPU. A GPU
device probe, compiled shader, or completed upload is not a validated
physics or raster benchmark. The ordinary CPU product must remain usable.

## Performance contract

Use [GPU-QUALIFICATION.md](GPU-QUALIFICATION.md) and the read-only evidence
gate in `benchmarks/gpu/`. Retake the native baseline on the same M2 with
identical state, clock, actual physical size, camera path, visual quality,
native frames and workload. Distinguish active and settled worlds.

- Render: highzoom scene 15 exact moving camera, full 1920×1080 active natural
  water/rain and ordinary landscapes; compare actual RGB, owner and depth.
- Model: fixed physical 120 Hz, sustained 600 actual active mixed ticks,
  bounded supported shallow pool and ordinary rigid/solid interactions,
  conservation and checkpoint state. No weapon scenarios.
- External display/capture: actual completed/presented unique frames,
  resolution and physical display refresh; do not count repeated frames,
  rAF callbacks or submitted commands as 120 FPS.
- Collect exact artifact hashes, active entity count (not allocated slots),
  native/GPU timing/queue/transfer/readback, p50/p95/p99/max, memory, cold and
  warm ABBA, actual device, errors and fallback. Hardware, not CPU emulation.
- At least 5% reproducible target-stage p95 gain without full-operation p95/p99
  regression is the minimum incremental acceptance criterion, not the
  ambitious end target. Sustained 120 native transaction budget and actual
  1080p60 display/capture are separately assessed.

## Merge and release gates

Implement and verify stages in a draft PR (subsequent independently scoped
PRs if necessary). A code review or synthetic validation alone is not an
acceptance result. Every changed stage must have reproducible ordinary
fixtures, exact source and binary hashes, raw hardware evidence where claimed,
and independent Astra review of the exact final head against current main.
All required Linux/macOS native tests, SDK/MCP/CLI/package, WASM and
distribution checks must pass; validate the real browser showcase if affected.
No merge with a known parity, resource, or performance regression.

After the verified merge, confirm main CI, exact shipped artifact and Pages.
Tag and publish a release only when its declared scope has qualified, with
clear warnings and release notes. Do not call Vloodx production-ready or
superior to Minecraft until the actual complete independent runtime and
matched sandbox evidence satisfy the existing [production gate](PRODUCTION-READINESS.md)
and [release gate](RELEASE-GATE.md).

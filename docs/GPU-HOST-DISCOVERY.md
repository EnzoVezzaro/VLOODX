# GPU host discovery — initial M2 probe

Date: 2026-12-29. This is a device-presence record, not a performance result.

## Initial host result

On the development MacBook Pro (Mac14,7), macOS 26.6.2 reported an Apple M2
with a 10-core integrated GPU and Metal support. A direct, lightweight query
through Apple's Metal framework returned:

```text
metal_default_device=present
name=Apple M2
supports_mac2=true
```

The query used `MTLCreateSystemDefaultDevice()`, `MTLDevice.name`, and
`MTLDevice.supportsFamily(.mac2)`. It did not create a command queue or command
buffer, allocate a render target, submit work, or measure execution. The
device's registry identifier and machine serial are intentionally omitted.

## Scope of the initial probe

- The host operating system exposes a real Apple M2 Metal device.
- The device reports support for Metal's Mac 2 GPU family.
- Blood 0.0.26 and Vloodx have **not** yet been shown to enumerate or use this
  device through a Vloodx adapter.

The pinned Blood `pkg/gpu` package provides pure-Blood resource, layout,
lease, ring, cache, and service contracts. Its `Gpu.Sim` is an in-memory
simulation/test service. Hardware drivers such as Metal are outside that
package. Blood's native window host can present externally owned textures or
pixels, but this source/API capability alone does not prove Vloodx has a
working native presenter for completed Vloodx frames.

## Optional macOS SDK consumer

[metal_present.m](../examples/sdk/metal_present.m) consumes a completed native
Blood SDK frame. The host uses AppKit and Metal blits without shaders.
The SDK exports RGB24 and face owner in a packed word. Depth stays internal.
The optional [Objective-C adapter](../sdk/macos/VloodxPresenter.h) uses ARC
on the main thread. Pass a dedicated attached view with matching backing size
for display, or nil for an offscreen copy. Keep the packed SDK buffer for
picking. Supply a fresh serial starting at one and recreate the adapter on
restart or resize. Supply a mutable report dictionary per call.

**Metal fails closed by default.** Zero options selects VloodxMetalStrict.
An unavailable device, failed copy, pixel mismatch, occlusion or missing
presentation confirmation rejects submission. Inspect error_stage and
discard the retired presenter. No CPU redraw runs in this mode. Select
VloodxCPUOnly to deliberately bypass Metal. VloodxAllowCPUFallback is a
separate opt-in option. The example accepts --allow-cpu-fallback after the
selected mode and retains the original error in its report. A fallback
frame is never GPU evidence. The nil-device regression covers both policies,
without simulating a hardware removal during execution.

Run from the repository root on macOS with a matching SDK build directory
containing vloodx-sdk.h and libvloodx.dylib. Only the consumer is compiled.

```sh
python3 benchmarks/gpu/metal_smoke.py build
python3 benchmarks/gpu/metal_smoke.py build --present
```

## Native integration and timing

Use the pristine reference artifact from the Metal SDK reference workflow,
or run the local build in a quiet window with Blood 0.0.26 on PATH.
The build exports the exact source from Git into a temporary directory.

```sh
bash benchmarks/gpu/build_reference.sh /tmp/reference-787729e
python3 benchmarks/gpu/run_sequence.py /tmp/reference-787729e cpu.jsonl
python3 benchmarks/gpu/run_sequence.py /tmp/reference-787729e gpu.jsonl --target display
python3 benchmarks/gpu/run_sequence.py /tmp/reference-787729e rain.jsonl --target display --abba
```

The driver checks the manifest, replays six ticks and restores the first
checkpoint in a fresh process for tick two. The optional rain diagnostic
runs scene 13, 1920×1080, detail 8, zoom 1250 and shadows, with one step
per frame. It records ten cold ABBA cycles and one warm cycle of 60+240
frames per process. CPU measures native output availability. Metal includes
packing, transfer, verification readback and display confirmation. These
different endpoints cannot establish a presentation speedup. Cold process
time includes teardown. The display interval includes diagnostic overhead.
Scene 13 exceeds the ordinary grid checkpoint limit. The complete benchmark
still needs an equivalent reference display sink and native depth and state
instrumentation. Neither mode opts into fallback.

See [exact SDK M2 validation](GPU-M2-VALIDATION.md) for the subsequent cold and warm measurements.

## Historical evidence at 7330a4f

[Recorded functional run](../benchmarks/gpu/m2-functional.json) used an
existing arm64 SDK with the recorded binary and header hashes. Its source
revision is unconfirmed. The fixture creates an 8³ world with a floor and
a falling cell, advances one tick and captures 322 × 240 with padded GPU rows.
Two fresh offscreen processes verified all 77,280 pixels. Packed words and
checkpoint bytes were unchanged within each process and hashes matched the
CPU process. The display run failed with exit 3 despite successful readback.
AppKit reported a visible window but the drawable callback returned zero
presented time. The runner exits 1 for that combined result.

Keep display experimental. Repeat with the exact baseline SDK, resolve
display confirmation, and verify depth through native instrumentation
before the coordinated matched performance study. This small check measures
neither throughput nor physical display rate.

## Provenance

- Host inventory: macOS `system_profiler SPHardwareDataType
  SPDisplaysDataType` and a direct Metal device query on the local M2.
- Official pinned Blood 0.0.26 sources: [`pkg/gpu README`](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/gpu/README.md),
  [`pkg/ui window shell`](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/ui/window/shell.blood).
- Apple's device discovery API: [`MTLCreateSystemDefaultDevice`](https://developer.apple.com/documentation/metal/mtlcreatesystemdefaultdevice()),
  [`MTLDevice.supportsFamily`](https://developer.apple.com/documentation/metal/mtldevice/supportsfamily(_:)).

## Asynchronous SDK stream (experimental)

[metal_stream.m](../examples/sdk/metal_stream.m) is an independent SDK host.
See the [M2 audit](GPU-M2-120-AUDIT.md) for the synchronous reference.
The Blood ABI stays at version 1. The additive macOS enqueue method requires
a dedicated VloodxMetalStrict instance, a running main loop and an immutable
packed snapshot. Keep the presenter alive until completion. NO rejects the
request with no callback. Busy permits a retry. GPU errors retire the stream.
Keep the callback frame with its serial for picking until superseded.

A registered thread owns one world in live mode. The model rate comes from
vloodx_world_model_hz. Integer deadlines count elapsed ticks from an epoch.
Batches of at most four carry all debt forward. More than one second of
outstanding debt after a batch aborts this diagnostic. Rendering still
occupies the owner thread, so a slow raster can delay physics. Camera requests
run at 120 Hz with a scripted horizontal pan. A missed request increments
missed_camera. It never causes a physical tick to be discarded. An accepted
render holds one of two credits until receipt. The main thread packs BGRA,
acquires a drawable and commits a single blit with optional readback and
presentation. Acquisition can block. There is no synchronous GPU wait in
enqueue. Receipts retire in order after command completion and, for display,
a positive increasing presentation timestamp and a visible window. A one
second watchdog on the main queue rejects missing callbacks. With FHD allow
two 15.82 MiB packed inputs, one retained display snapshot, two 7.91 MiB
uploads, plus optional readbacks, textures, driver and native world storage.

Run with a verified SDK artifact and fresh output names.

```sh
python3 benchmarks/gpu/run_stream.py build grid.jsonl
python3 benchmarks/gpu/run_stream.py build pond.jsonl --fixture pond --target verify --path required --frames 2
python3 benchmarks/gpu/run_stream.py build checked.jsonl --fixture wet --target checked --path required --frames 2
python3 benchmarks/gpu/run_stream.py build live.jsonl --fixture rain --target display --path parallel --frames 300 --live
```

Default parity mode advances an independent scalar reference on the same ticks
and compares every packed RGB/owner word. Grid and pond also require exact
post-render checkpoint bytes and floor ID. The first grid render refreshes
the serialized water stale flag in both paths. FHD wet and rain omit checkpoint
comparison. No public depth plane is available. Live omits the reference and
hashing. Use scalar for matched controls. Parallel requests the Blood pool
and records SDK-reported raster width, which may be one. Required rejects
width below two. Width is not a trace of OS thread utilization.

Verify exercises the two-slot contract and offscreen readback. Checked also
requires display. Display skips readback. Only actual presented_time_s deltas
measure display cadence. sample_to_present_ns starts at camera sampling,
excluding earlier model work. Queue duration and receipt use monotonic raw
nanoseconds. Presentation and callback seconds use the Core Animation time
base. Keep parity, live, camera misses and tick debt separate. Neither a
successful run nor a requested frequency establishes 120 FPS.

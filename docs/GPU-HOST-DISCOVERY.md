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
The default CPU mode leaves Metal unqueried. The SDK exports RGB24 and face
owner in a packed word. Depth stays internal and cannot be checked through
this API. The host transfers color only and retains the original owner data.
It permits one synchronous frame, checks the exact element count before
allocation, waits for command completion, and verifies every BGRA byte before
requesting display. Exit 3 retains the CPU frame on failure. This example
does not redraw a fallback window. The test-loss case injects a nil device
before submission. Physical device removal during flight remains untested.

Run from the repository root on macOS with a matching SDK build directory
containing vloodx-sdk.h and libvloodx.dylib. Only the consumer is compiled.

```sh
python3 benchmarks/gpu/metal_smoke.py build
python3 benchmarks/gpu/metal_smoke.py build --present
```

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

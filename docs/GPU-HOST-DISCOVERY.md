# GPU host discovery — initial M2 probe

Date: 2026-12-29. This is a device-presence record, not a performance result.

## Host result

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

## What this establishes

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

## Current Vloodx boundary

PR37 at its starting revision changes only the qualification plan and the
read-only evidence validator; it contains no Metal adapter, no GPU renderer,
and no GPU compute kernel. The actual native frame can remain authoritative
and can be presented through a future opt-in host adapter, but that adapter
must first demonstrate a supported path from a completed Blood frame to the
window host. It must retain owner/depth/picking data and keep rendering,
presentation, and physical simulation clocks separate.

The first implementation gate is therefore a capability report with distinct
states for `system_device_available`, `vloodx_presenter_available`, and
`active_presentation_backend`. A host-level Metal result must never silently
be reported as a Vloodx Metal presentation result. Native CPU output remains
the default; unavailable or lost optional presentation must preserve that
output and the committed simulation state.

## Next safe check

On the exact pinned Blood 0.0.26 APIs, trace whether a native Vloodx host can
wrap/present an already-completed native pixel frame without running any
shader or changing its bytes. If supported, implement this as an explicit
optional presentation adapter and test native-frame, owner, depth, pick,
clock, restart, and device-loss parity. If the host binding or pixel/texture
ownership contract is absent, report that concrete blocker and keep the
capability as unavailable. Do not add a custom FFI bridge, choose a shader
language, or claim GPU raster/compute from this discovery probe.

## Provenance

- Host inventory: macOS `system_profiler SPHardwareDataType
  SPDisplaysDataType` and a direct Metal device query on the local M2.
- Official pinned Blood 0.0.26 sources: [`pkg/gpu README`](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/gpu/README.md),
  [`pkg/ui window shell`](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/ui/window/shell.blood).
- Apple's device discovery API: [`MTLCreateSystemDefaultDevice`](https://developer.apple.com/documentation/metal/mtlcreatesystemdefaultdevice()),
  [`MTLDevice.supportsFamily`](https://developer.apple.com/documentation/metal/mtldevice/supportsfamily(_:)).

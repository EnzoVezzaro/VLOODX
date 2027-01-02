# District Metal first-hit qualification (experimental, not an engine backend)

The benchmark constructs the exact prebuilt fictional district in Blood, as
PR 124 at `9b3df36285c82edde0a236b55de4a31e05422a0f`. The 768 × 320 × 352
0.5 m lattice and 4 m occupied-brick counts remain authoritative Blood data.
A read-only export copies their exact bytes into shared Metal buffers;
the host checks the buffer contents byte for byte. The material lookup table
comes from Blood's existing optics function, not from an alternate mapping.

The host, fixture, ray preparation, CPU oracle and receipt are Blood.
The `.metal` file is the platform GPU kernel data. It mirrors the bounded
first-hit DDA, uses no third-party engine, and writes only a hit buffer.
It does not change gameplay, saves, district geometry, or shading. Metal
does not support the CPU oracle's f64 arithmetic here. The host therefore
rounds the actual CPU pinhole ray directions once to f32, passes the same
wire rays to both backends, and disables Metal fast math.

Run on the M2 with pinned Blood 0.0.30:

```sh
BLOOD=/path/to/blood BLOOD_JOBS=1 bash addons/showcase-metal-qualification/verify-m2.sh
```

The fixed 12 rays require identical code, material, cell, face axis and
f32 depth bits (miss and inside-solid conventions are matched). A failed
fixed qualification blocks the full benchmark. The real 1920 × 1080
district hero camera then compares every first-hit record: exact
code/material/cell/axis and at most 0.001 ray-parameter units of depth
difference. Metal marks candidate ambiguity at the slab and earliest
crossing decisions and near relevant integer floors during brick skips.
The error margins cover the f32 subtraction, division, multiply and add
decision arithmetic, with exact zero and identical exit-plane expressions
excluded. It retains the raw first-hit result and flags; the original native
Blood DDA independently re-traces **only flagged rays** in parallel. Every
hybrid record is checked against the independently traced full CPU frame.
Any unflagged required mismatch or hybrid mismatch fails qualification;
fixed rays must be bit-exact on the GPU alone. Report raw hit/miss, code,
material, axis, cell, candidate ties, ambiguity classes, count and repair
time. The combined dispatch + readback + flagged CPU scan is reported
separately from GPU-only time; no comparison-time oracle work is included.
This is empirical qualification of this bounded wire data, not a formal
floating-point equivalence claim for other worlds. Near ties never waive the strict acceptance.
Float-bit differences are reported separately; any geometry
or depth-tolerance mismatch fails qualification. The geometry, pipeline,
ray buffers and result buffer are reused for the measured dispatches.
GPU command time, encode-submit-wait wall time, one final readback,
camera packing, exact upload check, cold compile and CPU first-hit packing
are reported separately. No speedup or FPS claim is valid until measured
on actual hardware. This is not equivalent to the earlier CPU RGB renderer:
AO, illumination, reflections, final raster output, GPU display and
dynamic update paths are deliberately excluded.

Metal API reference: Apple
[shader library](https://developer.apple.com/documentation/metal/mtldevice/makelibrary(source:options:)?language=objc),
[compute dispatch](https://developer.apple.com/documentation/metal/mtlcomputecommandencoder/dispatchthreadgroups(_:threadsperthreadgroup:)?language=objc),
[fast math](https://developer.apple.com/documentation/metal/mtlcompileoptions/fastmathenabled?language=objc).
No Apple sample code copied.

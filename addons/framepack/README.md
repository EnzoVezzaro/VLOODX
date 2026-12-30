# Blood frame-pack target

Optional development tool for the ordinary perspective SDK. The Blood program
emits a fixed WebGPU compute entry for presentation only. It has no world
handle or simulation capability. One read-only buffer contains complete
five-word native pixels in little-endian order. Only the low RGB24 word of
each 40-byte record is loaded. The other binding holds exactly one RGBA8
word per pixel. Bind disjoint buffers, at most 1920 × 1080 samples, and
dispatch ceil(N / 64) workgroups on X. Invalid lengths leave output unchanged.

From this package, using Blood 0.0.26

```sh
blood check
blood test --engine vm
blood lint
blood run > /tmp/pack.wgsl
node verify.cjs /tmp/pack.wgsl /tmp/frame.bin /tmp/frame.rgb
```

The verifier needs local Playwright and Chrome with a non-fallback WebGPU
adapter. Supply the SDK frame and matching RGB24 reference from the same view.
The verifier transports bytes and checks every channel. It never derives
geometry. This experiment performs a readback and ships no default runtime
path. A full 1080p transfer would send 82,944,000 bytes to generate 8,294,400
bytes. Use the native packer for CPU frames until an end-to-end test including
transfer and display demonstrates a gain.

On 2026-12-30 the Apple M2 local check used a 97 × 99 Tidefall frame from the
macOS v0.8.0 SDK, including a partial final workgroup. All 9,603 pixels
matched on the adapter reporting apple / metal-3. This tests presentation
conversion only. It measures neither GPU raster nor GPU physics.

## Upstream

Blood [gpu](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/gpu/README.md)
provides contracts, while [shader](https://github.com/anomalyco/blood/blob/v0.0.26/pkg/shader/README.md)
handles fragment shaders. Neither is a general Blood-to-WGSL compiler.
Track the proposed [contracts](https://github.com/anomalyco/blood/pull/11929),
[reflection](https://github.com/anomalyco/blood/pull/11930) and
[hardware providers](https://github.com/anomalyco/blood/pull/11931).
The providers would still need a suitable kernel format. The proposed
[NVPTX compiler](https://github.com/anomalyco/blood/pull/11844) targets a
different architecture. Keep the toolchain pinned until support ships.
Require full native audit equality, unchanged checkpoints, failure tests
and matched cost including transfer before selecting an accelerated path.

After building Tidefall, generate the input pair from its directory with
`./sdk.sh python3 export_frame.py /tmp/frame`. The script refuses to
overwrite existing files.

# GPU world (WebGPU, slice 1)

Status: experimental. A new page, `gpu.html` in the hosted Matter Lab, runs
the world on the GPU. The main Matter Lab still runs the Blood WebAssembly
engine on the CPU until the GPU covers its remaining laws (listed below).

## Goal

Every voxel stays individually addressable while worlds grow to millions of
cells. The world therefore lives in GPU memory: the matter kernels and the
raster read and write the same buffers, and no cell or frame is copied back
to the CPU between ticks.

## Who does what

| Part | Where | Notes |
| --- | --- | --- |
| World layout, palette, camera, dispatch plan, edits, picking, vehicle builder, readback check | Blood (`src/voxel_gpu.blood`, `src/lab_gpu.blood`) | Compiled into `vloodx-lab.wasm`; 9 Blood tests |
| Matter transport, rigid parts, brick occupancy, edits, terrain fill | WGSL (`studio/gpu/matter.wgsl`) | Executes Blood's plan block by block |
| Raster (pixel + owner, same encoding as the CPU raster) | WGSL (`studio/gpu/raster.wgsl`) | Reads the same `state` buffer |
| Binding | `studio/gpu/binding.mjs` | Copies Blood's bytes into GPU buffers and records the dispatches Blood lists. Computes nothing. |

Blood cannot emit WGSL today (that would be a Blood compiler change, outside
this repository), so the kernels are WGSL. Blood stays the reference: every
kernel is measured against the native engine (see Parity).

There is no CPU fallback in the GPU world. A missing WebGPU adapter, a WGSL
compile error, a validation error, a lost device, a buffer over the GPU's
limit, or a world law without a kernel stops the page with the message.

## Buffers

One u32 per cell in each of three buffers, linear index `(z*depth+y)*width+x`:

- `state`: bits 0..7 material, 8..10 mode, 11 wet, 12..15 bonds, 16 moved
  this tick, 17 loose (broken off an object).
- `slot`: identity. 0 is empty. An uploaded native cell keeps `index+1`, so a
  readback (`gpu_apply`) maps every GPU cell back to its full native `Voxel`
  record (heat, moisture, velocity, id). Blood refuses a readback that loses
  or duplicates an identity.
- `body`: composite objects. 0 is free matter; otherwise bits 0..15 are the
  global part handle and 16..31 the object id.

Plus `bricks` (cell count per 8×8×8 brick, kept exact by every move and edit;
the raster skips empty bricks), `parts` (two words per part: free flag and
group, blocked flag), and small `want`/`claim` scratch buffers (3 layers).

12 bytes per cell in total. 33.5 M cells use 384 MB.

## Matter tick

Blood writes the plan: for each tick, clear the moved marks, then (if any
object exists) rigid parts, then for each layer bottom-up, two rounds of
want / claim / apply:

- want: each loose cell picks its first open move in the native
  `dynamic_move` order (down, four diagonals in the tick's scan sign, then
  sideways for a loaded liquid column; vapour modes straight up or down).
- claim: each empty target in layers z-1, z, z+1 grants itself to the
  wanting source that comes first in the native scan order.
- apply: winners move with their state, identity and body; bricks update.

Running layers bottom-up keeps the native behaviour that a column falls
together in one tick.

## Composite objects

A vehicle (`gpu_vehicle`, 744 voxels) is one object with six rigid parts:
chassis and cabin, four tyres (asphalt stands in for rubber, which the grid
has no material for yet, with steel hubs) and windows. Attached parts hold
their place. Edits:

- break off one voxel: it leaves its part and becomes loose matter;
- detach a part: it falls as its own rigid group, keeping its shape;
- release the object: all its parts fall together as one rigid group.

A rigid group moves one cell down per tick when no voxel below it belongs to
something else. Rotation, sliding, impacts between parts and wheel rolling
are not in this slice.

## Running it

- Page: `docs/lab/gpu.html` (Pages: `/lab/gpu.html`), linked from the Matter
  Lab header. It needs a browser with WebGPU.
- Harness: build the engine (`scripts/build-web-engine.sh`), install a Node
  WebGPU (for example `npm i webgpu`, which needs a Vulkan driver), then
  `VLOODX_WEBGPU=<path to webgpu/index.js> node scripts/gpu-bench.mjs all`
  (modes: `parity`, `cpu`, `gpu`, `stress`, `vehicle`).

## Parity with the native engine

`scripts/gpu-bench.mjs parity` loads each scene in two engines, runs 30 ticks
on the GPU and 30 native CPU ticks, reads the GPU world back into Blood and
compares every cell, then compares the first 960×540 frame pixel by pixel
(detail 1, shadows on). Results (after merging main at 9910d36) are in
`benchmarks/results/gpu-world-2026-12-29.txt`:

- Matter: 8 of 10 scenes identical in every cell's material and identity; the
  storm vortex differs in 6 of 207,360 cells and the river highlands in 2 of
  995,328 (scan-order ties inside one layer). Loose mass is conserved
  exactly in all scenes.
- Raster: dry scenes match 99.99% of pixels and owners. Scenes with water
  match 91–99% of pixel colours and 97.8–99.6% of owners, because the GPU
  draws water as plain cells: the native water surface optics are not ported.

## Measurements

The cloud machine that built this has no GPU. WebGPU there runs on Mesa's
llvmpipe, which emulates the GPU on 4 CPU cores. Those numbers show that the
GPU path works and where the cost is, not how fast a real GPU is. Real
numbers come from the page's "Find this browser's breaking point" button,
run on a machine with a GPU.

Caribbean coastal plaza, 192×128×40, 1600×900, medians:

| Engine | step / tick | frame / raster | step + frame |
| --- | --- | --- | --- |
| Blood WebAssembly on CPU (Node, 4 vCPU) | 5.8 ms | 20.8 ms | 46.0 ms |
| WebGPU on llvmpipe (GPU emulated on 4 CPU cores) | 48.4 ms | 100.8 ms | 140.6 ms |

Breaking point on llvmpipe (GPU terrain, 1600×900):

| Cells | tick | raster | GPU memory |
| --- | --- | --- | --- |
| 4.2 M | 137 ms | 108 ms | 59 MB |
| 8.4 M | 257 ms | 119 ms | 107 MB |
| 16.8 M | 445 ms | 144 ms | 203 MB |
| 33.6 M | 791 ms | 157 ms | 395 MB |
| 67.1 M | Blood refuses: one cell buffer would be 256 MB, over this GPU's 128 MB storage binding limit | | |

The raster grows slowly with world size thanks to brick skipping. The tick
grows linearly because it visits every cell of every layer, settled or not.

## Not in this slice

- Active regions: skip layers and chunks with no loose matter (the native
  engine's sleeping); needed before tick cost stops scaling with world size.
- Water surface waves and optics, thermal exchange, weather and runoff,
  structural support release, released loose bodies (modes 2 and 5),
  hydraulic resistance, welded assemblies, cube, mixed and oriented bodies,
  rigid workshop, fine microcell detail, 2D worlds. A world that needs any of
  these is refused by name.
- Splitting cell buffers past the storage binding limit (worlds over 33.5 M
  cells on a 128 MB-binding GPU).
- Rigid parts: rotation, sliding, part-part impacts, joints between parts.
- Event physics on the GPU: explosions and bombs, rain, wind, tornadoes,
  each with its own law acting on every voxel.
- Real-GPU measurements.

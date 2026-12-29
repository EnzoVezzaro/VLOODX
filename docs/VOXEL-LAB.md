# Vloodx Matter Lab

A working browser front end for the **native Blood** voxel solver. It is not a
JavaScript simulation or a pre-rendered sequence. Every edit and step passes
to a persistent native executable through the official MCP stdio package.
The browser only decodes authoritative snapshots, projects visible faces,
renders, and picks a voxel under the pointer.

## Start

From the root with Blood 0.0.26 on PATH:

```sh
./scripts/validate.sh
python3 studio/serve.py --port 4193
```

Visit http://127.0.0.1:4193/. The server binds loopback, checks host, origin
and an ephemeral session token on POST, and accepts bounded JSON commands.
There are no filesystem, shell or arbitrary-code tools. It has one ephemeral
lab world per server; closing it discards that state. It is a local development
tool, not an authenticated hosted service.

## Controls

- Six scenarios, increasing grid volume: granular sandbox (2D), fluid barrier
  (2D), hollow voxel structures, support bridge, isometric city, city stress.
- Play/pause, single-step, reset, 1/2/5 steps per request.
- Dense reference solver or active-cell optimized solver.
- WebGL2 batched visible faces or Canvas reference; the optional voxel grid
  uses Canvas for individual edge overlays. Rotate, fit, zoom, pan.
- Erase exactly one cell by default, or select a bounded spherical brush.
  Paint adjacent cells of any supported material. Inspect stable identity.

Every occupied voxel, including roads, ground, walls, windows, roofs, leaves
and internal floors, is individually stored, removable and replaceable.
Occluded cells become selectable once exposed. Removing support can detach
structures and trigger actual cell movement; the boundary at z=0 is the floor.
No building is a rigid sprite or a baked image.

## Physical contract

Grid coordinates are x/y horizontal, z up, integer positions.
Materials: 0 empty, 1 stone, 2 sand, 3 water-like material, 4 brick, 5 stucco,
6 glass, 7 asphalt, 8 grass, 9 roof, 10 trim, 11 leaves, 12 wood.

The dense reference solver visits every grid cell, with deterministic
bottom-up z order and alternating x/y scan direction. A voxel can transfer
at most once per tick; free sand/water attempt empty neighbors. Solids are
supported by six-neighbor connectivity to z=0; disconnected cells fall one
cell at a time when space exists. This is a connectivity-based collapse model,
not a stress/bending/fracture or full fluid solver.

The optimized solver caches connected support until a structural edit or
solid movement. When no unsupported solids remain, it traverses an indexed
list of granular/liquid cells ranked in **exactly** the same order as the
dense sweep. When unsupported solids exist, it falls back to full sweep.
Tests compare material rasters and stable identity across the two modes.

Native snapshots contain dimensions, tick, occupied count, removed count,
motion transfers, motion visits, native step time in ns and material RLE
pairs (count, material). Rendering is derived from state; snapshots are
not persistence files. CPU step time excludes native snapshot encoding,
IPC, browser mesh building, and GPU work. UI shows round-trip and CPU draw
submission separately; neither is display FPS. WebGL2 renders the actual
exposed faces in a batch; the solver remains native CPU. No GPU physics claim.

## Native MCP lab

`blood build vloodx.lab.main --release -o build/vloodx-lab`
runs the native MCP server standalone. It exposes one tool
`vloodx_lab` with op reset/step/erase/paint/inspect/snapshot. Reset requires
scenario 0..5; step 1..5; erase radius 0..3; coords bounded by world; material
1..12. Changes affect only the ephemeral world, never project files.
The original read-only `vloodx-mcp` server remains available for isolated
2D scenario calls.

## Evidence

`scripts/verify-lab.py` tests all six scenarios with real native MCP calls:
252 steps, dense/optimized exact raster parity, matter conservation, edit
and new stable ID, removing support from a voxel bridge, and input rejection.
The bridge fixture records 1,734 voxel transfers on its first unsupported
step after 70 individual editable cells are removed, with no spontaneous
loss of remaining material.

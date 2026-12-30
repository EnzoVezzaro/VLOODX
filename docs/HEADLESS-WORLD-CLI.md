# Headless native 3D world CLI

`vloodx world` runs one isolated batch of ordinary native `voxel.World`
operations, including grid matter, independent physical cube bodies and bounded
mixed solid/water authority. It does not start a web server, use Matter Lab,
instantiate a second solver or advance physics from wall-clock time.

From the versioned native distribution:

```sh
bin/vloodx world < examples/cli/world-request.json > result.json
```

The input is a single JSON object, read from stdin through EOF. The caller
owns input/output files and portable checkpoint storage. There are no path,
script or shell execution arguments. On success, stdout contains exactly one
JSON object; on rejected input, stderr contains a compact JSON error and
command index, exit status 2. There is no partial stdout result or persistent
world after failure. Output I/O failure returns 3. Legacy `doctor` and
`simulate WIDTH HEIGHT STEPS` output remain unchanged.

## Request schema 1

Exactly one initial authority is required: `new_world` (dimensions and
optional metric configuration) **or** `checkpoint` (a native checkpoint
string previously returned by this CLI, MCP or SDK).

```json
{
  "schema_version": 1,
  "new_world": {
    "width": 8, "depth": 8, "height": 8,
    "edge_dmm": 2000, "gravity_mm": 9810
  },
  "commands": [
    {"op": "put", "x": 3, "y": 3, "z": 3, "material": 4},
    {"op": "resize_blocks", "edge_dmm": 1000},
    {"op": "step", "steps": 5},
    {"op": "cube_inspect", "index": 0}
  ],
  "save_checkpoint": true
}
```

The ordered batch uses the same native validation and operations as the
product MCP. Supported operations and relevant arguments:

| Operation | Native arguments |
| --- | --- |
| `put`, `erase`, `inspect` | Grid x, y, z; put also material ID |
| `move` | Grid x, y, z and tx, ty, tz plus nonzero stable id |
| `step` | Explicit number of fixed native ticks |
| `resize_blocks`, `migrate_mixed` | Physical edge_dmm (tenths of mm) |
| `cube_inspect` | Native zero-based body index |
| `cube_move` | Index, stable id and x_mm, y_mm, z_mm |
| `temperature` | Ordinary compatible grid x, y, z and native mode 1–4 |
| `water_ripple`, `weather_start`, `weather_stop` | Wet grid x, y or ordinary weather mode 1–3 |
| `mixed_add_solid`, `mixed_add_water` | Native position x_mm, y_mm, z_mm; solid additionally material and edge_dmm |
| `mixed_heat` | Nonzero stable mixed ID and delta_j (joules) |
| `material` | Read-only native catalogue material ID, returns name, phase, density and specific heat |

Unknown fields and operations are rejected. Grid operations are rejected once
that grid is no longer the active authority. Native coordinates are independent
of camera or display resolution. New worlds use native metric pitch and
gravity; defaults are 2500 deci-mm and 9810 mm/s².

## Output and continuation

The returned `contract` is the actual per-World capability report (native
representation kind, tick, physics Hz, matter count and supported operations).
`observations` records command-indexed native inspections, material catalogue
data, cube center/shape/momentum properties and new mixed stable IDs.
`grid_runs` is count/material RLE in native x-fastest order; set
`include_grid:false` to omit it. Mixed worlds return their actual typed
`mixed`, `moisture`, and `vapor` snapshots where supported; these describe
material/phase state and native ledgers, not a visual approximation.

When `save_checkpoint:true`, `checkpoint` contains the direct native validated
checkpoint text. This checkpoint is caller-owned and portable across supported
native CLI, MCP and SDK versions/representations; it is not a promise of a
stable ABI or arbitrary-state interchange. Restore the exact string rather
than recreating the state by replaying the request.

For example, build a new request using a JSON-aware host:

```sh
python3 -c 'import json; x=json.load(open("result.json")); print(json.dumps({"checkpoint":x["checkpoint"],"commands":[{"op":"step","steps":5}],"save_checkpoint":True}))' |
  bin/vloodx world > next.json
```

Batch limits: 32 MiB stdin, 512 commands, 240 committed ticks, native world
matter/grid storage count at most 65,536, and aggregate work admission at most
8,388,608 matter-or-grid-cell × tick units. New grids additionally have at
most 64 cells per dimension. Core native checkpoint bounds apply (up to 16 MiB
checkpoint text); JSON string escaping must also fit the outer input limit.
This is conservative work admission, not a latency or real-time frame-rate
guarantee. Unsupported worlds, invalid material/edit, invalid checkpoint and
uncommitted native ticks fail closed.

Source verification: `python3 scripts/verify-cli-world.py` after building the
CLI and product MCP checks exact native checkpoints and data parity, real
dry cube resize and mixed water/soil phase transition, and bounded error paths.
The installed-package smoke also invokes the actual distributed CLI and
restores its native checkpoint. No browser dependency.

For a final native ordinary 3D grid camera observation, supply the bounded nested `perspective` object and optional `perspective_pixel` after the batch commands. Discovery and exact sample semantics are described in [native perspective integration](INTEGRATE.md#native-perspective-view-ordinary-3d-grid). No model time advances during rendering/picking; diagnostic JSON is not a real-time transport.

# Native world command replay (schema 1)

`vloodx.replay` is a bounded native library API for restoring an authoritative
`vloodx.voxel.World` from a deterministic command history. It does not create
a separate simulation, require the web lab, or derive physics from a raster.
The host writes the returned JSON bytes to its own storage if it wants a save
file. There are no filesystem capabilities in the replay module.

## Example

```blood
let .Some(s)=vloodx.replay.new(vloodx.replay.Config{
    width:12,depth:12,height:12,edge_dmm:2500,gravity_mm:9810
}) else {return}
assert vloodx.replay.record(mut s,vloodx.replay.Command{op:1,x:4,y:4,z:6,value:2})
assert vloodx.replay.record(mut s,vloodx.replay.Command{op:4,value:20})
let json=vloodx.replay.save(s)
let .Some(restored)=vloodx.replay.restore(json) else {return}
assert vloodx.replay.snapshot(restored).tick==20
let world=vloodx.replay.into_world(move restored)
// Pass world to the existing native rendering/engine API; journaling ends.
```

## Command contract

| Opcode | Operation | Fields |
| --- | --- | --- |
| 1 | Insert material | x, y, z, value = native material ID (1..12) |
| 2 | Erase material | x, y, z |
| 3 | Move ordinary voxel by stable ID | x, y, z, tx, ty, tz, id |
| 4 | Advance native fixed-step batches | value = 1..600 |
| 5 | Thermal edit | x, y, z, value = freeze (1), melt (2), vaporize (3), condense (4) |
| 6 | Start natural weather | value = rain (1), wind (2), rainstorm (3) |
| 7 | Stop natural weather | none |

Every accepted action is recorded in order. Invalid actions fail without
being added. No screen coordinates or presentation timing participate.
Physical edge is an initial configuration parameter expressed in tenths of
a millimeter; gravity is millimeters per second squared.

## Persistence and limits

The outer JSON envelope contains a SHA-256 digest of the canonical journal
JSON plus the journal string itself. This detects accidental corruption,
not a malicious party capable of recalculating the digest. The payload stores
its schema version, starting dimensions, physical parameters and commands.
Unknown fields, unsupported versions, invalid actions and malformed JSON
are rejected. A restore creates a completely new world or returns `.None`;
it never mutates an existing session. Hosts should authenticate save
provenance separately.

The library limits worlds to 65,536 cells, journals to 4,096 commands, input
JSON to 2 MiB and cumulative steps multiplied by cell capacity to 20 million.
The limits bound replay work, not a wall-clock latency guarantee. Restoration
requires re-executing the history on the same compatible native engine; the
schema does not guarantee deterministic results across engine revisions or
platforms. This is deliberately not a direct memory checkpoint, sparse chunk
paging format, C ABI operation, or support for arbitrary previously mutated
worlds. Future integration must cover fine-cell edits, continuous cube-body
poses and all approved scene lifecycle operations.

## Evidence

With the pinned Blood 0.0.26 compiler on Apple Silicon:

```sh
blood test -k "voxel journal" --show-output
```

Two tests passed. They exercise ordinary voxel insertion and stable-ID hand
movement, gravity, freezing, natural precipitation, byte-identical save
round-trips, full per-cell payload equality, continued simulation after
restore, matching environment state and water accounting, invalid versions,
malformed and corrupt saves, rejected mutations, and work-budget rejection.

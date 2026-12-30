# Bounded shallow-water lab command contract

The ordinary 7 × 5 × 5, 100 mm, flat-bed pool supports physical 120 Hz
steps, actual fractional free-surface geometry, water removal and static
obstacle lift to a supported dry destination. This is not a general 3D
liquid or wet rigid-body solver. The same owning Blood World is used by
the local lab and its zero-import hosted WASM module.

- `reset`, scenario 20: full 3 × 3 water pool. Scenario 21: center stone.
  Fixed pitch 100 mm, gravity 9810 mm/s². Neither scenario is an automatic
  conversion of any existing landscape.
- `world_contract`: authoritative representation and operation bitset;
  kind 6, native_hz 120, operations 6291728 for the supported pool.
- `shallow_snapshot`: full actual fractional state and physical ledger.
- `shallow_inspect`: x/y/z cell with material, solid ID, volume_q,
  actual bottom/top metres and all surviving root/fragment identities.
- `shallow_pick`: origin_x/y/z and dir_x/y/z in SI, limit_m > 0 and ≤1000.
  A valid miss returns an optional hit; malformed queries reject.
- `shallow_remove`: x/y/z; removes actual water volume and accounts for
  mass/momentum/energy. `shallow_lift`: x/y, tx/ty and actual solid id;
  movement limited to a supported dry destination.
- `shallow_checkpoint`: native validated packet as a checkpoint string.
  `shallow_restore`: validate the complete packet in native Blood and
  replace state only on success. This resets presentation history.
- Standard step, step_frame and step_live_frame invoke actual native ticks;
  the bounded live frame batch limit is 30, 5 for standard step.
  A failed tick does not advance; successful earlier ticks of a batch
  remain committed. Standard frame returns native RGB + owner geometry.
  For shallow mode, live frames currently use full material RLE snapshots
  rather than legacy grid material deltas; native raster deltas still work.

Unsupported modes (legacy single-owner inspect, physical resize, arbitrary
painting, weather and micro editing) reject without mutating the pool.
The common snapshot's material runs are only occupancy summaries, not
fractional volume or singular identity. Use the dedicated shallow commands.

Run `node scripts/verify-hosted-shallow-pool.cjs build/vloodx-lab.wasm`
after building the native target. It drives the actual worker transport
under Node V8, verifies 0 WASM imports, moves/removes actual matter after
24 native ticks, checks 40Q on the next tick and 228Q at tick144 in the
center, preserves 2048Q / 8 kg and eight root lineages, compares native
full/delta framebuffer owners and RGB byte-for-byte, and verifies exact
same-binary checkpoint restore and continuation. Browser DOM/canvas and
performance qualification are separate gates.

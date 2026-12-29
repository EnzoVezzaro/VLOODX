# Native sparse region transactions

The native sparse world's resident chunks, material and thermal ledgers,
active cells and existing page reservations are now controlled by a single
bounded region window. This adds a transaction to the actual existing
`vloodx.chunks.World`, not a second world or a visual proxy.

## Prepare, persist, commit

An inclusive chunk-coordinate box describes the desired active region.

```blood
let bounds=vloodx.chunks.RegionBounds{x0:0,y0:0,z0:0,x1:1,y1:0,z1:0}
let .Some(plan)=vloodx.chunks.prepare_region(world,bounds) else {return}
// The host can write plan.outgoing packet bytes to durable storage now.
// Obtain incoming packets in the exact plan.incoming coordinate order.
let packets:Vec<str>=[]
let .Some(result)=vloodx.chunks.switch_region(
    mut world,bounds,plan.world_version,plan.tick,plan.token,packets
) else {return}
```

The empty `packets` example applies only if the plan has no required incoming
pages.

- `prepare_region` is read only. It reports native tick and dirty version,
  exact sorted incoming chunk coordinates, complete outgoing page packets,
  and a SHA-256 plan token binding target geometry, tick, version, thermal
  clock, incoming reservations and outgoing packet digests.
- `switch_region` validates the plan, all incoming packet hashes, identities,
  moisture and thermal inventory, exact incoming coordinate order, and
  capacity before the first eviction. It stages incoming chunks in a
  bounded temporary working set and outgoing bytes; it does not clone
  the whole world. Commit uses the same native single-page operation
  internals without re-decoding or accepting new inputs mid-transaction.
- If a packet is missing, corrupt, stale, out of order, or exceeds quota,
  the existing world is not partially mutated. The old plan is rejected
  when an outgoing chunk's sleep state changes even if its cell epoch did
  not change. The caller must prepare again.
- The caller should durably persist outgoing preview packets before
  committing, and retain old packets until the new checkpoint and page
  transaction are durably recorded. Native Vloodx returns packet bytes;
  it does not claim atomic filesystem or distributed database IO.
- `current_region` returns the enforced window. `available` tests world
  cell coordinates; it is false for a paged cell or any cell outside the
  active window. `in_logical_bounds` and `is_paged` distinguish why a
  cell is unavailable. Halo samples likewise distinguish a closed window,
  unallocated known-empty space inside the window and outside coordinates.

## Physical and storage behavior

Once a region is committed, reads, inserts, moves, erasures and native
granular/thermal seam interactions use that same window. Known-empty
space outside the active window is **closed**, not a new allocation.
An unallocated known-empty block *inside* the window may allocate normally;
the window's geometric chunk volume must fit both the resident quota and
the bounded transaction limit.

Restoring pages reopens their seams, and opening a region also reactivates
resident boundary grains adjacent to newly available known-empty space.
Unloaded matter is frozen; energy does not cross unavailable faces.
Existing sensible heat and moisture ledgers follow the same cell identities.

The region is persisted in sparse checkpoint schema 4. Schema 1–3
checkpoints restore with no active region constraint; old page packet
formats remain unchanged. Region checkpoint restoration rejects any
resident chunk outside the saved window. The manifest plus outstanding
page packets remain necessary to restore all logical matter.

Resource gates: at most 32 incoming-plus-outgoing page transactions, 256
resident/region chunk slots, the initial resident allocation quota,
existing page byte limit of 1 MiB and maximum page reservations.
No asynchronous IO, compression, cross-boundary evolution of paged cells
or automatic camera-to-region scheduling is claimed. The current
coupled large `voxel.World` and independent continuous-body solver remain
separate from this sparse material authority.

## Native certification

Using Blood 0.0.26 on Apple Silicon:

```sh
blood test -k "native region" --show-output
blood test -k "chunk" --show-output
blood test -k "halo" --show-output
```

Three region behavior tests pass. The first verifies exact prewritten
packet equality, rollback for invalid requests, coherent fresh checkpoint
restoration, stable resident/paged matter and zero heat/moisture residual.
The second opens a previously closed **known-empty** chunk boundary: a
settled native grain resumes falling after region switch, retaining its ID.
The third prepares two incoming and two outgoing pages, rejects a
partially valid batch and wrong packet order with unchanged checkpoint,
rejects a stale token after a metadata-only sleep edit, and applies the
new plan with byte-identical outgoing packets and exact conserved ledger.
All 26 chunk-selected tests and three halo tests pass.

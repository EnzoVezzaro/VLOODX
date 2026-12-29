# Native sparse chunk streaming

The standalone native `vloodx.chunks.World` stores resident material in
16³ blocks. Streaming releases a resident block's cell vector rather than
keeping a second in-memory simulation. An unloaded chunk retains only its
coordinate, SHA-256 packet digest and reserved matter count.

## Native API (no web or filesystem dependency)

```blood
let .Some(w)=vloodx.chunks.new(1000000,16,32,2) else {return}
assert vloodx.chunks.put(mut w,1,1,1,4)
let .Some(packet)=vloodx.chunks.evict_chunk(mut w,
    vloodx.chunks.ChunkCoord{x:0,y:0,z:0}) else {return}
// The host must retain packet bytes in durable storage.
assert vloodx.chunks.is_paged(w,1,1,1)
assert vloodx.chunks.get(w,1,1,1).is_none()
assert vloodx.chunks.restore_chunk(mut w,packet)
```

- `evict_chunk`: serializes an occupied resident block before removing it.
  The packet preserves every occupied cell, identity, movement stamp, active
  sand worklist, chunk sleep state and invalidation version.
- `restore_chunk`: validates the exact outstanding packet reservation before
  allocating a block. It rejects stale/replayed packets, mismatched world
  dimensions, invalid hashes/records, duplicate resident IDs and resident
  quota violations without removing the reservation.
- `paged_chunks`: returns sorted outstanding page coordinates.
- `is_paged`: accepts **world cell coordinates** and distinguishes unloaded
  storage from in-bounds unallocated storage.
- `stream_stats`: reconciles resident/paged/logical cell counts and resident
  quota. Existing `stats.occupied` continues to describe resident matter.
- Halo samples have both `inside_world` and `available`: an unloaded
  in-bounds sample is unavailable, never an empty cell. An unallocated but
  known in-bounds sample remains available and empty.

## Boundary and persistence semantics

The unloaded chunk is a temporarily closed boundary. Read, write, erase and
transfer into it cannot proceed until restored. Resident grains may traverse
another open resident or unallocated destination. Restoring a block
reopens its seam and reactivates actual resident boundary grains so a
previously settled grain can fall through a newly available destination.
Unloaded material does not simulate; this is deterministic closed-boundary
streaming, not hidden cross-boundary evolution.

A page packet is caller-owned JSON (schema 2, maximum 1 MiB; compatible schema-1 pages supported) protected by a
SHA-256 digest. The world reserves the packet digest only after serialization
succeeds. Each eviction and restoration advances the world dirty version.
A restored block gets a new dirty version, preventing stale mesh/cache reuse.
The host must persist the packet before discarding its returned bytes; a
missing packet is intentionally not silently replaced with empty space.
There is no filesystem permission or implicit IO in this engine API.

The existing sparse checkpoint advances to schema 3 and stores thermal/moisture ledgers and outstanding page
reservations along with resident state. Previous schema-1 checkpoints (without
reservations) and schema-2 checkpoints still load, and their next save uses schema 3. To persist a
partly unloaded world, store the checkpoint **and all outstanding page
packets**. The checkpoint alone is not a full copy of unloaded material.
SHA-256 detects accidental corruption and binds a page to its saved
reservation; it does not authenticate an adversarial host capable of
recomputing a manifest. Host authentication and transactional durable IO
remain application responsibilities.

Bounds: up to 65,536 outstanding page reservations, 4,096 cells per packet,
1 MiB per page packet, and the initial world resident-block allocation
quota. Existing full sparse checkpoints retain their 256 resident chunk,
65,536 resident cell and 16 MiB encoded input limits. Restoring a page
validates its stable IDs against existing resident matter; this correctness
path currently scans resident blocks, not a perpetual per-cell ID index.

## Executable evidence

The pinned Blood 0.0.26 tests verify explicit unavailable halo samples,
resident quota rejection, stable-ID transfer across a different available
chunk seam while a page is unloaded, that a previously closed downward seam
opens after restoration, stale and corrupt packet rejection, and exact
fresh-process manifest restoration. A logical 1,000,000 × 16 × 32 world
continues 20 native granular steps after paired restores with byte-identical
checkpoints and identical next IDs. Old schema-1 checkpoint migration is
also tested.

This is genuine streaming of the **standalone native sparse storage and
granular solver**, not complete production streaming of the distinct
coupled `voxel.World` landscape. Its fluid, thermal, bonds and continuous
body authority remain on their current backends; the sparse payload has
not yet been generalized to those channels. There is no claim of open
seam physical exchange while a neighbor is unloaded, asynchronous IO or
a renderer FPS improvement.

### Native in-process streaming performance

```sh
blood build vloodx.chunk_stream_benchmark.main --release -o build/chunk-stream
./build/chunk-stream
```

Three local Apple Silicon runs (Blood 0.0.26, release build) each used 64
resident chunks with 128 occupied solid cells per block. Evicting 32 blocks
released 131,072 resident cell slots, retained 8,192 logical cells, and
returned 295,730 bytes of page packets. Rehydrating restored exactly 64
resident chunks and all material. Per-page measurement ranges:

| Operation | p50 | p95 |
|---|---:|---:|
| Evict: serialize and hash, then release resident block | 0.040–0.053 ms | 0.052–0.088 ms |
| Restore: checksum validation, decode, identity validation, seam update | 0.155–0.166 ms | 0.195–0.289 ms |

The host retained packet strings in this benchmark; the slot count is
structural allocation evidence, **not measured process RSS savings**. The
timing excludes disk/network IO, and this fixture is not representative of
a fully occupied chunk or a million simultaneously resident blocks.

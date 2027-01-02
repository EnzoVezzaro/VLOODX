# District import in the real Earth chart

Status: native Blood 0.0.30 local preview verified through CI. At commit
87a55b2, ordinary Game replay passed 95 gameplay tests, six Earth tall and
nine native genesis tests. It walked 99.75 m from untouched measured ground,
mined/collected/placed ordinary paving, evicted the changed page, saved and
reloaded exactly, then found both edits. The local city is prebuilt, not
player-built, not a shared-world claim, and not yet real-time 60 FPS.

The fictional district now has a path into the ordinary Tidefall Earth game:
same `EarthChart`, `SeededSession`, paging, collision, mining, collecting,
placing, renderer and save code. It is opt-in and prebuilt. No player or agent
mined or placed it, and no stock is granted.

## Contract

- `EarthChart.height` is optional. Absent means the original 64 cells, and the
  field is omitted, so legacy bytes stay the same. The only other value is 512.
- Tall charts use session save version 16. Version 15 remains the legacy form.
- Natural IDs keep `(z*depth+y)*width+x+1`. Local allocation starts after the
  whole lattice, so it differs between heights. Saves are never converted.
- `EarthChart.district` holds version, seed, cell position, street level and a
  probe digest. Each 16-cell chunk is authored alone from that record. Nothing
  dense is stored or copied with the chart.
- The probe hashes 64 fixed chunks. A changed recipe refuses creation and load.
  It is a drift check, not proof of every cell. **Recipe version 1 must not be
  edited after any save is kept; add a new version.**
- Ground outside the footprint is graded for 32 m, one 0.5 m step per 2 m.
- The measured grid and grid hash do not change. The import is an overlay on
  the same base pack at the same coordinates.
- The local file is `.tidefall-earth-midtown-district-qa-v1.save`. The ordinary
  Midtown save is neither read nor written by this import.

## Run

```sh
TIDEFALL_EARTH_IMPORT=1 examples/voxel-sandbox/desktop/headless.sh /tmp/import
```

In the desktop title menu select **MIDTOWN CITY** (LOCAL badge). No
environment flag is required. **EARTH MIDTOWN** remains the untouched
measured chart and opens its original independent save. The city has its own
existing slot 4 and refuses automatic sharing or legacy pairing until the
tall signed gameplay journal is ready. The replay uses the same title route
and load-or-create function. It walks from measured ground into the district, mines and collects one
paving cell, places it, walks until that page is evicted, saves, loads, walks
back, and checks both edits. CI runs it as the `IMPORT` matrix mode.

## Shared world: not solved here

Requirement: everyone who reaches these coordinates online must automatically
see the same construction. This local import does not provide that. It is not
signed or sent. `seeded_earth_region_offset` therefore refuses regions touching
the footprint or graded ground; other regions keep the same pack and offsets.

The network worker can build on these parts:

1. An owner-signed manifest binding grid hash, chart height, the exact
   `EarthDistrict` record, and either a full chunk digest list or a Merkle root.
   It is an overlay for the existing pack, never a second pack hash.
2. Deterministic genesis lets a peer generate a chunk and check its digest
   before admission. Full chunk data is needed only if the recipe is absent.
3. Chunk identity is grid hash plus global chunk coordinate. Natural material
   tokens are the coordinate IDs. Placed matter must keep the signed source
   token; a local allocation ID is not a shared identity.
4. Actual edits replay in the existing signed journals over that genesis.
   Those journals and `earth_region_new` cover only z < 64 and measured ground,
   so they need a versioned tall, import-aware region first.
5. Existing owner presence rules apply, including keeping active construction
   while its owner is online in another region. Then remove the offset refusal
   only for regions whose manifest and chunk proofs verify.

## Also remaining

- Ordinary native rendering uses the authored finish only on exact natural
  identities, verified virgin/cold cells, never material replacements. The
  opt-in local city uses a night palette and a sparse 128 m display frustum.
  Physical picks retain the prior 53 m query and ordinary 6 m reach.
- At 87a55b2 the 53 m sparse and ordinary paths matched all 777,600 receipt
  words. At 128 m all 92,031 old first hits stayed exact and 20,449 farther
  hits appeared. Draws took 76–217 ms at native 480×270 rays / 960×540 HUD,
  whole replay peak 97,588 KiB RSS. Full skyline, reflected lighting and
  interactive frame-rate are still open; no 60 FPS claim.
- Each new full page adds to the save. The existing 64 MiB game payload limit
  bounds long tours through solid buildings; compact genesis-plus-delta pages
  are the likely fix. Record `save_bytes` from CI before choosing.
- The optional tiled renderer declines charts with an import near the camera.

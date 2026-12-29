# Native landscape authoring occupancy

The original native Highlands authoring had an actual ordering error,
not a raster or depth error: forest cells were inserted before the
village. Native `put` correctly refuses an occupied cell, but the
later masonry constructor silently skipped those cells; branches could
remain in supposed walls or empty interior space. Coastal palms were
also created before the last set of shops, furniture and quay geometry.

A baseline native fixture on scenario 13 (wet Highlands) found 355
pre-existing owner-zero timber/foliage voxels inside the three original
building envelopes (foundation through roof), including 12 timber
bridge elements at the conflicting third building location. This is
ordinary native material occupancy, not an image inspection result.

The corrected landscape pipeline:
1. Build terrain, complete native architecture, bridge, foundations,
   quay and props first. Move the third Highlands village house off
   the bridge approach (y=62 rather than y=50).
2. Derive conservative integer 3D envelopes from actual nonzero owner
   IDs on occupied native cells. An envelope reserves the interior
   air as well as the occupied walls/roof. Physically separate portico
   shades have separate authored identities to avoid reserving an
   unrelated large vacant region.
3. Before constructing a tree, test its full conservative trunk/crown
   envelope against actual reserved owner envelopes. Also require
   empty native trunk cells and a grounded root on actual terrain.
   Nearby placement candidates use a bounded deterministic offset
   order; never write part of a tree at a rejected site.
4. Plant each actual tree with a distinct owner ID, original timber
   and foliage materials, native reciprocal root/support bonds, and
   remove only disconnected author-time fronds through the existing
   root-isolation pass. The native `put` overlap rejection remains
   unchanged. No render clipping, hidden mask, or image layer.

The author-time reservation is intentionally conservative and not a
runtime continuous collision shape. Rectangular envelopes can reject
a tree that would otherwise fit in a concavity. They apply to the
substantial native coastal, Highlands and archipelago vegetation;
dynamic objects still follow their existing actual physics path.
This is not a claim of generic dynamic OBB CCD or exact arbitrary
mesh collisions.

Native regression: wet/dry Highlands building interiors, walls and
complete actual foundations have no tree voxels; actual final
per-owner tree and architectural envelopes are disjoint in scenarios
12, 13, 15 and 18. Highlands retain at least 30 separate trees and
5,000 real leaf cells each; other tested landscapes at least 5 and 200.
All retain native support without unsupported releases. Scene occupancy,
IDs and render/checkpoint hashes legitimately change for these authored
landscapes; previously frozen benchmark scene hashes must not be
treated as the new physical result without rerunning the fixture.

## Corrected native inventory

Measured from the actual native scenario constructors after the geometry
correction (continuation base 02314d7 plus tree fix), before stepping:

| Scene | Slots | Matter | Solid | Liquid | Leaves | Timber |
|---|---:|---:|---:|---:|---:|---:|
| 12 Coastal | 983040 | 144820 | 134818 | 10002 | 1445 | 1831 |
| 13 Wet Highlands | 995328 | 217010 | 215768 | 1242 | 11825 | 2405 |
| 15 Archipelago | 768000 | 179926 | 163277 | 16649 | 1740 | 360 |
| 18 Dry Highlands | 995328 | 215768 | 215768 | 0 | 11825 | 2405 |

These are measured fixture facts, not enforced as immutable art counts.
The live dry resize and checkpoint acceptance now checks the actual
initial inventory (at least 200,000 matter elements) against every
resized and continued state, with all existing size, tick, rate, raster
and deterministic checkpoint gates. The coastal segmented checkpoint
acceptance retains its exact slot dimensions and meaningful >100,000
solid/>=10,000 liquid scale, and compares the restored actual per-material
inventory and exact native continuation. Historical release evidence
and thumbnail manifests are intentionally not rewritten.

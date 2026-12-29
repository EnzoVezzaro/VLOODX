# Actual large wet landscape size-edit blockers and segmented native authority

This is a native Blood audit and exact segmented checkpoint foundation. It
**does not** claim that large wet scenes can yet be resized into independent
continuous physical matter. It never pretends camera zoom or global grid-pitch
rescaling is physical edge editing. No wet parcel is reinterpreted as dry
matter and no scenario is regenerated on a resize request.

## Measured source inventory

Native release `vloodx.wet_resize_audit.main` constructs actual ordinary
fixtures and counts their authoritative lattice records, not rendered pixels
or estimated particles. `wet_resize_inventory(world)` exposes dimensions,
actual solid/liquid/phase/owner/bond counts, native limits and live column /
boundary admission flags. Result bytes are recorded in
`benchmarks/results/native-wet-resize-inventory-2026-12-29.json`.

| Native scene | Lattice slots | Occupied | Solids | Liquid | Specific live blockers |
| --- | ---: | ---: | ---: | ---: | --- |
| 8 Fountain | 100,352 | 5,227 | 4,080 | 1,147 | Authored topology, basin and 697 surface displacement columns |
| 12 Coastal plaza | 983,040 | 146,353 | 136,351 | 10,002 | Authored topology, open sea, active hydro focus, 4,831 displacement and 4,798 east-momentum columns |
| 13 River highlands | 995,328 | 216,689 | 215,447 | 1,242 | Authored topology, active hydro focus |
| 15 Tidal archipelago | 768,000 | 182,387 | 165,738 | 16,649 | Open sea, topology, 1,970 displacement and 1,883 east-momentum columns |
| 17 Spillway | 50,688 | 17,334 | 12,918 | 4,416 | Authored topology and hydraulic resistance |

The existing continuous mixed authority admits at most **1,536 solids and
4,096 liquid parcels**, far below actual scene counts (coast has 88.8× solid
capacity and 2.44× liquid capacity). The widest river has 140.3× solid
capacity. Raising these caps is not a resize solution: the native dense
water-field stores signed per-column surface displacement and edge momentum;
flow focus, basin connectivity, resistance and the open-sea reservoir have
actual boundary behavior. The current mixed solver has different closed-domain
pressure/body semantics. Current lattice also contains authored bonds and
structural topology that current independent continuous bodies cannot preserve.
The ordinary mixed conversion deliberately rejects those fields. A logically
smaller cube edge must affect actual collider support and void/pressure
exchange while leaving SI centers initially unchanged; changing grid pitch
would instead move centers/domain and silently alter hydrology geometry.

## Real supporting primitive: segmented native grid checkpoint

The monolithic ordinary native checkpoint caps **65,536 lattice slots / 16 MiB
JSON**. Large scenes cannot be captured through it before a consuming
representation change. `prepare_segmented_grid(world)` provides an explicit
bounded packet manifest for the actual ordinary grid authority, up to
1,048,576 existing native lattice slots, with:

- 2,048 raw lattice records and current support bytes per cell segment, with
  exact global offset. Each `Voxel` carries stable identity, material, owner,
  bonds, phase, enthalpy, moisture, exact Q8 fractions and velocities, etc.
  A future native importer derives SI centers from `(coordinate + .5 +
  fraction/256) * source_pitch`, SI velocities from `grid_velocity *
  source_pitch * source_native_hz / 256` without inventing a position.
- 16,384 ordered native dynamic indices per separate segment; this order is
  actual simulation state and is never sorted or re-created by approximation.
- Separate exact native water and environment sidecars including all admitted
  column momenta, displacement, bed/surface, hydrology flags and supported
  active environment state. Raw domain/tick/native pitch/gravity/owner and
  simulation counters remain in the manifest.
- Independent exact SHA-256/byte/offset/count for every packet and a checksum
  on the manifest. Maximum 1 MiB cells/dynamic segment, 16 MiB per sidecar,
  578 segments and 256 MiB aggregate caller-owned packet data. Source reads
  allocate one bounded packet at a time, not one giant JSON document.

`read_segmented_grid(world, plan, index)` returns an exact bounded packet
only if native source header and selected packet digest still match. Hosts
must call `verify_segmented_grid(world, plan)` after all reads before treating
the packet set as current. That recomputes the complete source manifest,
including same-tick changes in any other page or sidecar. No authority is
consumed here and no filesystem path is accepted. Durable packet bytes,
fsync, atomic manifest updates and exclusive cross-process ownership remain
host responsibilities. Hashes detect corruption, not malicious provenance.

`load_segmented_grid(manifest, ordered_packets)` reconstructs the actual
ordinary grid World with exactly those records and native water state. It
uses the **same** full native global ID/topology/phase/dynamic/thermal/water
validator and reconstruction as the old monolithic checkpoint, increasing
only the admitted lattice size to the real allocation cap. Duplicate IDs,
malformed offsets, unsupported native modes, corrupt or mismatched packets
reject before returning a World. Native render caches are still derived.
This is checkpoint recovery, not a simultaneous second live simulation;
host must enforce single-owner lease when using copied external bytes.
The existing monolithic checkpoint schema and size limits remain unchanged.
No public SDK/MCP transfer or ABI change in this source primitive.

## Required next actual scalable mixed authority

1. Make a consuming region import from validated segmented source records and
   exact stable native IDs into one owning regionized mixed World. Preserve
   original metric domain and center/velocity for every physical cell.
2. Implement actual retained topology / constraints or explicitly qualified
   separated solid islands; never silently discard authored bonds. Region
   chunks must preserve IDs, material mass/density, shape and shared clock.
3. Preserve existing open sea/basin hydraulic volume, boundary reservoir and
   column momentum via a conservative active mixed fluid coupling. Explicitly
   model any solver transition and verify mass/momentum/energy residuals; no
   pretending a water column is a fixed dry body.
4. Qualify cross-region solid/liquid contacts and pressure support/thermal
   halos with one exact global ledger and conservative unavailable boundaries.
   Existing isolated sleeping-page residency is not active coupled streaming.
5. Only then qualify on-the-fly physical edge edits on these real large worlds,
   with stable IDs/centers and actual volume-derived mass/energy edits, unchanged
   camera, native continuation and measured performance. Until that gate passes,
   size editing remains honestly unavailable for those large wet authorities.

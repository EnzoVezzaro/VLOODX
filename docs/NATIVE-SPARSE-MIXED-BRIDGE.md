# Native consuming sparse-to-mixed authority bridge

This is the first bounded **one-way ownership conversion** between the native
sparse resident cell authority and the same owning `vloodx.voxel.World` that
already advances the native mixed solid/water simulation. It is not arbitrary
streamed fluid coupling, a copy of an active world, a renderer trick, or a
second solver.

Source API:

```text
vloodx.chunks.prepare_mixed_bridge(source, clock, pitch_dmm)
    -> Option<MixedBridgeRegion>  // read-only extraction/admission, no live model
vloodx.voxel.consume_sparse_mixed(move source, clock, pitch_dmm)
    -> Result<SparseMixedImported, vloodx.chunks.World>
```

`SparseMixedImported` contains the single owning `World` and explicit
`SparseMixedBridgeReport`. On success, the sparse source is consumed; the
destination uses native mixed bodies/parcels and **no allocated dense cell
lattice**. On rejection the original sparse World is returned unchanged as
`.Err`. The candidate and an internal checkpoint validation are never exposed
as another active authority. The native World remains compatible with its
existing `step`, `mixed_snapshot`, `mixed_heat`, `resize_blocks`,
`save_world`, and `load_world` operations.

## Strict admitted subset

- Entire finite zero-origin logical domain, fully available. No paged cells or
  reservations. The current sparse region is either unrestricted or exactly the
  complete domain; a smaller region with unavailable empty space is rejected.
  No nonzero-region origin is silently translated. At most 256 resident
  chunks, domain dimensions 3–192 × 3–128 × 3–96, at most 1,048,576 logical
  cells, 80 m per axis and native mixed solid/liquid quotas.
- Explicit physical pitch in 200–4000 deci-mm (0.02–0.4 m). One sparse cell
  represents one native physical cube or liquid parcel of that nominal edge,
  centered at `(x+0.5,y+0.5,z+0.5)*pitch_m` in the same coordinate frame.
  No implicit resize, zoom or origin change.
- The first bridge admits only ordinary stone (1), liquid water (3) and soil
  (8), at least one water cell. Other sparse materials, unsupported shape,
  future phase or bonded metadata require an explicit subsequent bridge.
  Sparse cells do not contain physical momentum, shape metadata or bonds.
  Active granular cells or a last step with movement are rejected; admitted
  stationary parcels seed zero velocity rather than fabricate momentum.
- Caller supplies the **actual** native `vloodx.scheduler.Fixed` source clock:
  its tick must equal the sparse tick, rate must equal the native physical
  pitch rate (`vloodx.microcells.rate`), and accumulated fractional time and
  dropped time must both be zero. Native sparse fixed scheduling is nominal
  integer-nanosecond timing. The owning mixed checkpoint preserves that
  original tick/rate, starting its own 120 Hz continuous ticks at zero.
- No moisture, paged heat, independent sparse thermal-step time, or prior
  retained-moisture history. Sensible heat edits in the native 0–80 °C source
  range are admitted. Any inconsistent heat/moisture ledger, duplicate/invalid
  ID, quota, geometry, source clock or failed destination checkpoint causes
  atomic rejection with the unchanged original source.

## Physical interpretation (no false conservation claim)

The existing sparse cell type has no actual SI mass, density, physical pitch,
velocity or enthalpy in joules. Its thermal model deliberately represents each
parcel as one **reference gram** with `heat_mj` relative to 20 °C and catalogue
specific heat. Therefore the bridge explicitly interprets physical volume
using the supplied pitch and actual continuous-model bulk density (e.g. native
stone 2200 kg/m³, soil 1300 kg/m³, water solver 1000 kg/m³). This is the first
physical mass assignment, not conservation of a pre-existing physical mass.

The source temperature is preserved exactly to floating-point tolerance
(`20 + heat_mj / representative_cp_mj_k`). For dry matter, seed the actual
native sensible specific enthalpy at that temperature; for liquid water,
seed the native liquid enthalpy convention (`334000 + 4184*T` J/kg). The
sparse water catalogue uses 4182 J/(kg·K), so matching temperature is the
explicit intensive-state conversion, not silently equating incompatible
absolute energy references. Actual target energy is seeded consistently
into the native placed-energy ledger. No synthetic thermal phase conversion
is performed at import.

The conversion report includes original committed native tick/rate, pitch,
preserved-ID count, representative sensible/input/removed mJ, target
physical mass and sensible offset from 20 °C in joules, actual target
enthalpy, maximum temperature mismatch, and actual native residuals.
Caller should retain this conversion report if historical provenance matters.
The existing native mixed checkpoint contains the physical destination
state, stable IDs, original tick/rate and native continuous state. The old
sparse wake lists, representative-energy audit history and moved-tick
markers are retired with the source; they are not continuous dynamical
state.

## Verification

```sh
blood test -k 'sparse owning mixed bridge' --release
```

Tests transfer a fully resident two-chunk region with stone, soil and
liquid water, retired-ID gap, signed heat edits, and a real native fixed
clock at tick 3. They verify unchanged positions, physical pitch, stable
IDs and next-ID cursor, exact temperatures and target mass/energy interpretation,
no stale lattice, checkpoint validation, native mixed tick continuation and
byte-identical restored checkpoint after additional steps. Additional tests
verify rejected paged/unavailable regions, moisture, independent thermal
clock, wrong rate and clock remainder, unsupported matter and mismatched committed source tick all return an exact unchanged source checkpoint. The successful test additionally verifies the next inserted mixed ID remains 5 after restoration, retaining the retired-ID gap.

This source-level gate deliberately does not yet add an SDK/MCP conversion
operation or claim simultaneous sparse streamed and continuous region
authority.

Foreign parity test: `./scripts/build-sdk.sh`, `blood build vloodx.mcp_server.main -o build/vloodx-mcp`, then `python3 scripts/verify-sparse-mixed-bridge.py`. The C session and independent MCP process produce identical conversion reports and world checkpoints, reject invalid pitch/short buffers without losing the sparse source, retire the old handle and allocate the next preserved identity.

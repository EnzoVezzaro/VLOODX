# Experimental showcase district: scaffold and worker handoff

Status: **source scaffold only. Not compiled, tested, rendered or measured.**
It was written on a machine without the pinned Blood 0.0.30 toolchain.

The playable path is the [Earth chart import](EARTH-DISTRICT-IMPORT.md). This page covers
only the standalone visual fixture that shares its authoring recipe.

## What it is

A fictional, prebuilt night district of real 0.5 m cells: 768 x 320 x 352 cells
(384 x 160 x 176 m). It has a level avenue and plaza, three cross streets,
setback buildings, recessed windows and original abstract screens. It contains
no real footprints, interiors, structural details, logos or text.

- `src/showcase_district.blood`: one dense authoritative byte lattice, authoring
  recipe, 4 m brick skips, derived light spill, exact DDA trace, and a moving
  16 x 16 x 32 m `SeededSession` window for the ordinary 120 Hz player controller.
- `src/showcase_view.blood`: RGB24 native view. Sky is a gradient; every other
  pixel is a lattice hit. Wet-road reflections trace the same lattice.
- `headless/showcase_district_replay.blood`: five 1920 x 1080 frames and a
  continuous 292 m walk, without teleporting.

The Midtown chart is read-only. It supplies the anchor and one street elevation;
measured relief across the area is flattened and reported in the log. Earth
recipes, save versions, paging, networking and construction code are unchanged.
The district has no serializer, and its internal session is private because its
recipe metadata would be wrong in a checkpoint. Removing the three files above,
the `DISTRICT` branch in `headless.sh` and the CI matrix entry removes the mode.

## Run

```sh
blood check
blood test --engine native -k "Showcase" --timeout 120
TIDEFALL_EARTH_DISTRICT=1 examples/voxel-sandbox/desktop/headless.sh /tmp/district
```

CI: the `earth-original-plaza` job has a `DISTRICT` mode and uploads the PPMs and
log. The workflow's pull-request path filter does not list `src/showcase_*`.

## Acceptance for the worker

1. All three Showcase tests pass, and the existing suites still pass.
2. The replay exits 0. Its gates: hero view reaches at least 300 m, has at least
   1,200,000 hit pixels and 100,000 emissive pixels; walk reaches x=300 m, never
   falls through or meets an unavailable cell, and crosses at least 30 windows.
3. Record `build_ns`, each `draw_ns`, peak RSS and the runner. No frame-rate
   target is set or claimed until these exist.
4. Compare the actual frames with the reference for depth, exposure, screen
   variety and crosswalk legibility. Passing the numeric gates is not visual
   approval. Tune `sc_author`, `sc_ink`, and the exposure terms in `sv_shade`.

## Construction proof, next

Use `showcase_player_place` and `showcase_player_erase`. They raycast from the
body's eye with a 6 m limit, and placement uses `seeded_player_put` for body
overlap. Exact changed cells survive window moves. The caller must debit or
credit the shared inventory after success. Sand, water and ice are refused
because the district does not step granular, liquid or phase physics. Call
`showcase_relight` after edits that change emissive cells. Log player-built cells
separately from `prebuilt_cells`.

## Known limits

- Headless only; the desktop window does not open this mode yet.
- No supersampling, so distant windows and screens may alias.
- Picking can hit a cell up to 2 m outside the collision window; edits there fail.
- Edits are lost at exit. Persistence needs a separate versioned format.
- No MCP, SDK or multiplayer exposure.

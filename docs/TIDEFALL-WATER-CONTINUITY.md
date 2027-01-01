# Water continuity and shore exit — issue #109

## Reproduction on 0.8.5

Two native regression fixtures failed before the changes: a single coarse water cell above an excavated cavity outside an unrelated continuous patch moved zero cells; a swimmer holding forward and ascent against a half-metre bank stopped at x=3.22 m rather than passing x=4 m. The user also reported inconsistent drainage from connected sectors. These are real physical state/controller failures, not rendering artifacts.

## Behavior

- Coarse water outside the continuous owner continues to flow at the existing granular cadence. Water transport preserves the original coarse ID; direct coarse shifts into the parcel-owned domain are rejected. An open downhill route may be found through up to eight resident half-metre cells (96 visited cells maximum). No flat equal-level wandering without a certified lower opening. This is still a quantized coarse approximation, not a fractional free-surface solver.
- A continuous parcel near an open resident face can request one adjacent slab through `seeded_liquid_patch_follow_flow`. Real excavation calls this native function while mining; the existing streaming transaction continues to admit incoming regions. An incoming coarse cell must be converted through the same transactional reframe, not copied into parcel-owned space. Refused admission keeps the prior owner intact. This bounded mechanism cannot guarantee flow across an arbitrary unloaded or over-capacity region, or a patch with unsupported coarse enthalpy/retention. It does not pretend a quota boundary is physical water behavior.
- Tidefall's native swimmer controller adds a bounded upward velocity when the player holds ascent while pushing toward a nearby reachable real bank. It checks the vertical corridor and actual support before applying the jump-like impulse, and the existing swept collision resolves all motion. No teleport, no global collision disable, no climbing a high wall or unavailable region. The controller still approximates immersion and does not claim full human biomechanics.

## Verification

Native Blood 0.0.30 release-mode focused regressions:

```sh
blood test --release -k 'coarse water over an open parcel seam' \
  -k 'continuous water follows an open resident seam' \
  -k 'coarse water outside a continuous patch' \
  -k 'shallow coarse water follows' \
  -k 'swimmer can leave a half metre shore' \
  -k 'shore ascent cannot' --show-output
```

All six passed on the candidate: retained source IDs, exact 125 kg multiples at admission, actual parcels crossing an open boundary and falling below the original seam, raw shift rejected with byte-identical checkpoint, no overlap against the bank or high wall. Existing water tests cover native thermal, phase, buoyancy, streaming, edits, and save/load. The full Tidefall headless replay runs the actual Blood controller and renderer; the water-fix replay records before/after PPM frames and a mass/tick receipt. The intent is to validate both new and existing behavior before merge; a fixture is not proof of every real-world water scenario.

Reference issue: [#109](https://github.com/EnzoVezzaro/vloodx/issues/109).

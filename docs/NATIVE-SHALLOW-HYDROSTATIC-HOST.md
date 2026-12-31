# Bounded isolated hydrostatic prism — native C, MCP, CLI

Experimental global ABI1 bit38 and owning World kind7 are narrowly admitted:
four explicitly authored supported isolated-column physical fixtures only.
No arbitrary external attachment, body mutation, lateral movement, rotation,
connected-water or general wet rigid-body dynamics is exposed. Native
pressure applies to the same fractional water owner at one 120 Hz native
clock, not an independent visual or hydraulic solver. See [native owner
geometry and physical ledger](NATIVE-SHALLOW-HYDROSTATIC-OWNER.md).

Case IDs: 0 light vertical release, 1 exact light hydrostatic rest,
2 neutrally buoyant immersed rest, 3 dense release to supported floor.
The pool is 5×5×5 at 100 mm pitch, two actual isolated q128 water shares
from one native root, one actual stable body ID. Native body view contains
pressure/force/impulse, displacement, water volume, energy and vertical
momentum residuals. Existing shallow report is the fluid ledger; use the
body view for combined vertical hydrostatic energy/pressure, not a
fabricated aggregate from the ordinary heightfield potential.

## Local MCP and native C

Use existing `vloodx_world` (no additional tool) and capability discovery.
`shallow_create_hydrostatic_pool` requires explicit integer
`hydrostatic_case_id` 0..3 and an empty zero-tick destination with no active
checkpoint transfer or pending host clock credit. Existing create/restore
are explicit ownership replacement operations. `shallow_hydrostatic_body`
queries the native body view with exact stable physical ID and
`frame_owner_index`; the existing shallow_snapshot/cell/pick/report reads
actual fractional water and native geometry. Kind7 flags are bit21
fractional read, bit24 body view, bit4 checkpoint and bit8 native frame.
No bit22 edit or bit23 migration. Water erase, static lift, generic grid
edits, resize, weather, native attach and arbitrary relabel are rejected.
The unified native MCP route performs one structural JSON key-presence
check before dispatch: hydrostatic_case_id is exclusive to the explicit
hydrostatic create operation, obstacle to ordinary shallow create, and
all four batch fields to grid_put_batch, and camera/pixel fields to their matching perspective operations. An irrelevant value or explicit
null rejects before authority, checkpoint-transfer or ordinary mutation.
The current development tool roster has 17 tools and the union world operation enum has 94 entries. The added owning oriented bond-component query does not change hydrostatic, ordinary batch or schema bounds.

Managed same-thread C:
- `vloodx_session_shallow_hydrostatic_pool_create(context, case_id)`
  returns the existing typed owning World handle; reserves 136,001
  weighted units (the shallow 136,000 budget + one actual body). Quota,
  invalid case, wrong-thread/retired/context rejection are atomic.
- `vloodx_world_shallow_hydrostatic_body(handle, out, len)` uses ordinary
  read-only JSON size query/copy; invalid/unsupported returns0. Short
  output returns required size without modifying caller buffer.
- Existing World step, frame, shallow read functions and public
  checkpoint/load use actual native World. Managed checkpoint loading
  reserves the already documented 1,048,576 units; no independent owner.

## Frame, pick and restart

Native packed pixel owner retains existing face encoding. The reserved
one-based `frame_owner_index` is lattice-cell-count + 1, **not** actual
physical body ID. Pair the explicit body view and frame at the same native
tick; owner bits shifted by26 equal this reserved index. Do not interpret
it as a lattice address or stable ID. Native shallow pick returns the
actual body ID when the exposed body is nearest, or actual water fragment
when opaque water covers an immersed body. No fake through-water selection.
Existing native solid/fluid geometry and ordinary read-only frame are used.

The owning checkpoint explicitly validates version2 and authority
`supported_shallow_hydrostatic_v1`, with dedicated embedded owned version4
binding stable body ID34 and center cell12, and body checkpoint bound to
exact solver state. Native host restore accepts this validated public schema,
not the private inner packet, reconstructed legacy wrappers even when both
checksums are recomputed (including the forged positive transport counter
on the disconnected split), the previous unshipped draft inner version2,
a body reassigned to the second equal-volume pocket, an equal-energy
non-authored neutral pose at tick zero or later, fictitious impacts in free
flight, an algebraic but physically impossible dense pressure ledger,
nonzero isolated horizontal projection counters, or fabricated historical
lift histories that violate weighted distance, first-step incoming
capacity or the two-heavy-fragment family invariant. For ordinary
kind6 restore these are conservative necessary checks; they do not
claim replay or authenticity of arbitrary supplied histories.
The fixed authored body is replayed exactly from its known genesis only
on external restore; live stepping shares that scalar helper and does
not replay its past. Normal legacy kind6 removal and static lift checkpoint
continuation remain supported. Generic host clock accumulator
follows existing restore semantics; physical tick and body identity remain
exact. Caller owns storage and exclusive publication.

## CLI

`vloodx world` accepts exactly one initial source; add
`new_shallow_hydrostatic_pool: 0..3` to existing grid, shallow-pool or
validated checkpoint choices. Existing bounded fixed step,
`shallow_hydrostatic_body`, `shallow_pick`, `shallow_cell`, and
`shallow_report` expose actual observations. Response also includes
the final body view; optional `include_shallow_frame:true` produces
one actual native 320×240 frame. Unsupported commands reject the whole
batch without partial stdout; no arbitrary attach or edit.

`scripts/verify-shallow-hydrostatic-host.py` is the external acceptance
gate: all four physical cases, 240 actual ticks, four camera turns,
visible/occluded real ray, mass/energy/momentum ledger, exact C/MCP/CLI
checkpoint/frame, 12+28 direct/fresh restoration, rejection and quota.
The source is not a claim that general fluid buoyancy or all authored
landscapes work; it is a bounded native owning proof and host capability.


## Actual high-tick restore cost

The native C SDK acceptance benchmark constructs genuine supported worlds
and advances the normal native world to each checkpoint (no synthetic
tick fields). Five fresh-session loads must preserve actual tick and
checkpoint bytes. Restore cost includes the exact scalar replay, not
live simulation, and grows with actual tick. See
[systemic admission and restore measurements](../benchmarks/results/cloud-shallow-systemic-restore-2026-12-30.json).
These Linux Cloud numbers are not a hardware, FPS, or engine-wide speed
claim. No new arbitrary restore limit is introduced.

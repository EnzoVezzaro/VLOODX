# Supported shallow native World — C, local MCP, headless CLI

This experimental ABI1 capability is one actual native owning World, not
a renderer trick, separate duplicate fluid scene, or general 3D liquid
solver. It admits an unstepped metric ordinary lattice of width/depth
2–16, height 2–16, pitch 20–400 mm, gravity 9.81 m/s², complete supported
structural floor and eligible static nonmoving matter, with cold liquid
on one layer z=1. Native checks reject linked/fine, authored, moving,
thermal/weather, retained phase/moisture and unsupported water fields.
The separate 7×5×5 supported pool fixture has 100 mm cells and dry
exterior. See [native design and limits](NATIVE-FRACTIONAL-DRY-WATER-DESIGN.md).

Global bit37 signals this experimental host surface. `world_contract`
kind6 exposes per-world bits21 (fractional cells/ray/report) and22 (native
water removal or supported static obstacle lift); an eligible source grid
exposes bit23 (explicit migration). Existing bits4/8 cover exact public
checkpoint and native frame. The normal 120 Hz physical step advances the
same owning native model, independent of screen size/camera. Water volume
is in 1/256 cell units; each actual fragment has id/root/q/cell. The generic
material snapshot is only occupancy summary; use the dedicated query rather
than assuming one whole-cell water block or fabricated singular water ID.

## Local MCP
Use existing `vloodx_world` and `vloodx_capabilities`, no additional tool.
- `shallow_create_pool` with explicit obstacle boolean creates the supported
  fixture in an empty zero-tick owning grid. If obstacle=false the wet center
  can be removed; if true the center is a supported static stone.
- On eligible configured ordinary grid, `migrate_shallow_supported` transfers
  the one owning world (native rate transition, pending exact wall-time
  credit must permit rebase). No hidden second solver.
- `shallow_snapshot`, `shallow_cell` (x,y,z), `shallow_report` and
  `shallow_pick` (origin_x_m/y_m/z_m, direction_x/y/z, limit_m) read exact
  native fragment/volume/geometry/ledger. Valid ray miss has hit=null;
  malformed ray rejects.
- `shallow_remove_water` (x,y,z) removes actual water and records its
  mass/volume/momentum/energy; `shallow_lift_static` (x,y,tx,ty,id) moves an
  admitted supported obstacle, preserving the actual stable solid ID.
  Both return native snapshot, not arbitrary physics or unrestricted edits.
- Use existing `step`, `advance_time`, `clock_inspect`, `frame`/`frame_full`,
  `checkpoint_supported`, `checkpoint`, `restore_checkpoint` and bounded
  chunk checkpoint transfer. Generic restore admits only the validated
  public supported_shallow_v1 schema (private research packets rejected).
  Physical ticks and exact native state restart; generic MCP checkpoint
  loads reset the host wall-clock accumulator, as other owning modes do.
  Caller owns storage/readback and single-world publication.

## C SDK
Use registered Blood thread and managed context. The one shallow native
world is the usual World handle, with conservative 136,000 reservation
units (not bytes) covering grid, roots, active and retired fragments;
managed generic checkpoint loads already reserve 1,048,576 units.
`vloodx_session_shallow_pool_create(context,obstacle)` returns handle;
`vloodx_session_shallow_migrate(context,world)` reserves before mutation,
retains existing handle, and returns success 1. No unmanaged migration
export bypasses context admission. Destroy/release remain standard.
Read-only JSON size-query/copy:
`vloodx_world_shallow_snapshot`, `vloodx_world_shallow_cell`,
`vloodx_world_shallow_pick`, `vloodx_world_shallow_report`.
Explicit edit functions `vloodx_world_shallow_remove_water` and
`vloodx_world_shallow_lift_static` return 1 on success; invalid requests
leave state untouched. Generic World step, raster pixels, checkpoint,
load, contract and managed lifecycle remain valid. Frame ownership encodes
the actual cell surface (query separately for all current fragment IDs).

## CLI
`vloodx world` accepts exactly one of `new_world`, `new_shallow_pool`
(boolean obstacle), or validated checkpoint. Existing schema1 ordinary
bounded commands plus explicit `migrate_shallow_supported`, `shallow_cell`,
`shallow_pick`, `shallow_report`, `shallow_remove_water`,
`shallow_lift_static`. The response has a native shallow snapshot and
explicit observation fields. Set `include_shallow_frame:true` to include
one actual fixed 320×240 native frame from the final physical state.
Generic old grid runs are not fabricated from fractional occupancy.
Unsupported edits and queries fail the whole process with no partial
stdout. Use `save_checkpoint:true` for exact native state and a fresh CLI
process to continue.

This gate does not admit arbitrary height stacks, dynamic free buoyancy,
mixed thermodynamics/VOF or unrestricted large authored wet landscapes.

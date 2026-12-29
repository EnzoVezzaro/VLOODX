# Native owning mixed spatial availability frontier

This is the first scoped spatial residency contract for the continuous owning
mixed World. It does **not** claim occupied region eviction, out-of-core fluid
pressure, per-region integration or production performance. The existing
native mixed solver remains the sole physical authority. No web code or
separate shadow solver is involved.

`consume_mixed_stream(move world, exact_clock, span_cells)` consumes the actual
owning `voxel.World` on success and returns it unchanged on rejection. A native
`StreamedMixedWorld` owns the one physical world, an exact 120 Hz clock, and a
small Boolean availability table. Metric region extent is `span_cells *
original_grid_pitch_dmm / 10000` metres; layout dimensions are the ceiling of
each logical dimension divided by that span. There are at most 4,096 regions;
region coordinates and IDs are immutable for this wrapper. IDs are one-based
`x + nx*(y + ny*z) + 1`. Every actual matter identity has exactly one owner
region (its center; retained liquid uses its host's center). Region geometry
and halo counts are derived observations, not extra copies of matter.
A fixed rotated baffle has no matter ownership; its conservative enclosing
sphere contributes geometry/halo occupancy to all affected regions.

`mixed_stream_manifest` exposes stable ascending owner IDs, availability,
geometry/halo counts, native tick and exact clock, aggregate mass and energy
and actual native residuals. Solid mass includes retained water; retained
mass is not double-counted. The conservative halo extends the actual geometry
by two nominal parcel spacings plus 1 mm. Display resolution never enters
these calculations.

## Empty region availability transaction

- `prepare_mixed_stream_region(stream, region_id, available)` creates a token
  bound to the exact stream checkpoint (native physical payload, all current
  availability bits, exact pending clock) and requested change. To mark a
  page unavailable it must be free of all current physical envelopes and
  their conservative interaction halo, including fixed boundaries.
- `switch_mixed_stream_region` recomputes and verifies the token before any
  mutation. Stale tokens, unavailable IDs, same-state changes and occupied
  halo pages reject without mutation. A region made unavailable has **no
  hidden physical payload**: this initial contract only marks empty space.
- An unavailable page is not a physical wall. No artificial bounce, force,
  clipping or geometry is introduced. The simulation refuses unsafe time
  advancement until the host makes the relevant pages available again.
- `exit_mixed_stream(move stream)` consumes the wrapper and returns its actual
  owning world and clock only when every region is available. Otherwise it
  returns the original wrapper unchanged.

## Conservative guarded tick

All-resident worlds use the same native 120 Hz `voxel.step` implementation.
When any page is unavailable, the admitted subset is deliberately narrow:
no thermally active state, vapor or retained moisture, at most 64 solids and
512 liquid parcels; no possible coupling contact with solids or fixed
geometry during the tick. Native liquid pressure and its ordinary outer
world wall interactions remain active. For one native tick the liquid
prediction is clamped to 48 spacings/sec (0.4 spacing at 120 Hz), with four
position corrections each limited to 0.2 spacing; a conservative swept
liquid envelope therefore uses `1.2 * spacing + 0.35 * spacing` radius plus
1 µm numerical margin. Solid swept boxes enclose the actual initial and
predicted gravity-integrated centers plus the actual cube extent. The
wrapper rejects if those boxes may contact any other solid or liquid swept
box or the conservative fixed baffle envelope (with an additional 1 mm
contact tolerance). This establishes that neither solid contact corrections
nor soil absorption/redistribution can cause an unbounded excursion in the
admitted subset. The real solver still performs all ordinary contacts and
pressure work; the wrapper does not replace the equations.

Every swept envelope plus the interaction halo must avoid each unavailable
page. This deliberately conservative test may stop before actual crossing;
no unavailable space is silently assumed to be a pressure boundary. If
preflight succeeds, a single transaction candidate is reconstructed from
an exact native checkpoint and advanced through one real native tick. It is
never published as another live authority; a successful candidate replaces
the old world only after actual committed tick and final halo verification.
Rejection preserves original native physical bytes. This rollback mechanism
is intentionally expensive and is not the production hot path.

`advance_mixed_stream(stream, elapsed_ns)` uses the actual native exact clock.
Only actual successful ticks are committed; every rejected planned tick is
returned to pending credit, including all fractional nanosecond remainder.
Zero elapsed time can drain that backlog after regions are made available.
This prevents simulation time loss while an empty page is unavailable. There
is no automatic real wall-clock advancement.

## Exact restart and limits

`save_mixed_stream` returns a checksum-bound JSON manifest containing the
native owning World checkpoint, immutable metric layout, exact availability
bitmap and native rational clock. `load_mixed_stream` validates schema, digest,
physical checkpoint, matching layout and clock, and rejects any unavailable
region intersecting current matter or halo. Maximum outer serialized size is
64 MiB, independently of the existing native checkpoint cap. No filesystem
path is accepted or touched; storage durability and exclusive owner lease
remain host obligations. Checksums detect corruption, not authenticity.
`mixed_stream_world_checkpoint` is a read-only physical checkpoint for
comparison/debugging; restoring it independently is caller-controlled and
must not bypass the availability/ownership contract.

Native regression selectors `blood test -k 'native streamed mixed' --release`
exercise ordinary water/stone crossing and blocked/recovered native time,
fixed rotated baffle overlap, thermal-contact rejection, exact stable IDs,
world checkpoint equality against unwrapped native reference, stale tokens,
and exact restart.

Next gates: actual per-region payload format and durable page ownership;
conservative motion and contact proofs supporting dense multi-material
frontiers; per-region stable entity migration and shared pressure/thermal
halo exchanges, active-set scheduling and deterministic cross-page ledger.
Occupied eviction, hosted endpoints and performance claims remain absent.

A subsequent bounded occupied sleeping-stone page gate is described in [NATIVE-MIXED-SLEEPING-PAGE.md](NATIVE-MIXED-SLEEPING-PAGE.md).

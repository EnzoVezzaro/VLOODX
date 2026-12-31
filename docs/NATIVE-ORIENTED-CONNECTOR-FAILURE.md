# Native bounded tensile connector failure

The ordinary oriented rigid-body authority supports caller-declared
tensile failure of a **soft distance connector**, at either body centers
or the existing body-local anchor points. This is a bounded connector law,
not a constitutive or predictive bulk material fracture model.

Native Blood APIs:
- `vloodx.cuboid.oriented_link_limit_set(world, link_id, tensile_strain_limit, tensile_force_limit_n)`
- `oriented_link_limit_clear(world, link_id)`
- `oriented_failure_report(world)`
- `vloodx.voxel.owned_oriented_link_limit_set`,
  `owned_oriented_link_limit_clear`, `owned_oriented_failure_report`
  use the same sole owning oriented authority.

First create a compliant existing distance link (center or local-anchor).
Supply positive finite tensile strain (dimensionless, 1e-6 to 10)
and tensile force (newtons, 1e-6 to 1e12) maxima. No material-name or
visual color implies a calibrated limit. Hard zero-compliance links
are not eligible. Limits are unique per active link; clear before
replacing. A removed unbroken link also removes its limit.

After a successfully calculated 120 Hz tick, the existing actual native
XPBD endpoint separation and signed tension are evaluated. If strain
is positive and either declared tensile threshold is exceeded, the
connector is retired for the next tick. It is not deleted before solving
the triggering tick. The actual rigid-body poses, velocities, masses,
material identities and surrounding contact geometry are retained.
No extra force, kinetic impulse or synthetic break animation is injected.
Compression does not trigger this rule. Fixed supports remain fixed.

Each irreversible failure event stores stable link/body IDs, physical
tick, rest length, compliance, solved length, tensile strain, signed
constraint-force estimate, thresholds and removed elastic energy
`(length-rest)^2/(2*compliance)` in joules. This stored spring energy
is explicitly dissipated by the declared connector-failure model (not
added to rigid-body velocity); the reported cumulative energy is the
sum of event terms. It is not a claim of complete world energy closure
or fracture toughness. Event accounting and any retirement occur only
on the detached valid tick candidate. A rejected tick leaves rules and
failure history untouched.

The combined active limits plus retained failure events are bounded to
64. Failed connector IDs are reserved for this world's lifetime, and
unbroken link IDs may still be reused following normal removal. Body
IDs are unaffected. Optional nested oriented checkpoint schema 5 wraps
the exact existing schema 1–4 payload and stores active limits and
failure records. Worlds without rules/history retain their previous
canonical byte format exactly. Restore checks identity, order,
limits, positive compliance, threshold crossing and energy arithmetic.
No claim of cryptographic authenticity: a re-signed coherent history
is input data.

Qualified ordinary examples: analytical first hanging step with a
soft connector, actual offset-anchor torque and failure, no failure
under compression, incompatible hard-topology rollback with pending
soft limit, stable owning body registry, and exact restart of active
and already-failed connectors. No general fracture, fragment generation,
plastic deformation, or calibrated laboratory failure prediction.

## C SDK and local MCP

Global SDK capability bit 33 exposes the six native C calls below.
Per-world operation bit 18 is advertised only by the actual owning
oriented world authority.

- `vloodx_oriented_link_limit_set(handle,id,strain,force_n)` and
  `vloodx_world_owned_oriented_link_limit_set`.
- `vloodx_oriented_link_limit_clear(handle,id)` and
  `vloodx_world_owned_oriented_link_limit_clear`.
- `vloodx_oriented_failure_report(handle,output,capacity)` and
  `vloodx_world_owned_oriented_failure_report`: UTF-8 JSON; null/zero
  queries required byte count, short buffers are untouched, invalid
  handles or owning authority return zero.

Call local MCP tool `vloodx_world` with operation
`owned_oriented_link_limit_set`, requiring explicit `id`,
`tensile_strain_limit`, `tensile_force_limit_n`. Read
`owned_oriented_failure_report` and clear an unfailed rule using
`owned_oriented_link_limit_clear`. Standalone `vloodx_oriented`
uses `link_limit_set`, `failure_report`, `link_limit_clear`.
Existing distance and anchor creation/removal still apply. Failed
connector IDs cannot be reused. The native checkpoint operations
persist the exact failure history.

Run `scripts/verify-oriented-connector-failure.py` against the native
release SDK and local MCP binaries. It compares triggering-tick rigid-body
state against the same unbroken control (no duplicate impulse/deletion),
checks free-body gravity on the following tick, and verifies exact
cross-host state and fresh-process checkpoint continuation.


## Observe the actual components after a connector fails

The native center/local-anchor distance-link graph now has a read-only component ledger. Each component is keyed by the smallest live body ID and contains ordered member IDs, fixed count, total mass and geometric volume, center of mass, linear momentum, angular momentum about the world origin, and kinetic energy. The ledger is derived from the current authoritative rigid bodies and surviving distance links. It does not weld, split, step or move any matter. A component is a connectivity group, not necessarily a rigid assembly; the native connector law still governs separation. Active angular-only constraints make this graph incomplete, so the query refuses while any angular limit exists.

C SDK exports `vloodx_oriented_bond_components_v1(handle,output,capacity)` and `vloodx_world_owned_oriented_bond_components_v1` provide the same read-only byte-count/JSON convention as the failure report. A missing or wrong authority, including a non-oriented owning world, returns zero. Short output remains untouched. Local MCP operations are `vloodx_oriented bond_components` and `vloodx_world owned_oriented_bond_components`, advertised in the respective operation schemas. IDs and physical tick are decimal strings, not approximate floating-point numbers. Quantities use SI units. No new checkpoint schema or solver state is created.

The native mixed-size fixture demonstrates actual separation of a three-body group after tensile failure, retaining the body IDs and total mass. A second native test audits the public ledger with IDs beyond 2^53, center of mass, linear and angular momentum and energy against the authoritative solver; angular limits refuse without changing its checkpoint.

The extended connector C/MCP test observes the same actual failure in standalone and owning worlds: a 2 kg group becomes two 1 kg components; a 3.8 kg owning group becomes two 1.9 kg components. The unbroken control retains one group. At the trigger tick, summed post-failure linear/angular momenta and kinetic energy match the control. Both SDK and MCP preserve state byte-for-byte after observation, short buffer and angular refusal. A fresh process preserves exact component receipts after restart and 61 further steps. Checkpoints SHA-256: standalone `a2101380804632c9d029a7ea027d5fc9a8819c9aabd29d05eb760e51085478b4`, owning `5e1d9d5b38b8a9e17e176f36af2e9bdd737a35465c84079d699eef6513e65745`. This exposes a tested bounded connector failure, not a calibrated geological fracture model or a performance gain.

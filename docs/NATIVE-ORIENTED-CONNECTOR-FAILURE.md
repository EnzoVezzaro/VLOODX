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

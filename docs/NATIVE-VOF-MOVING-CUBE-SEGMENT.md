# Native conservative moving cube: one unchanged-topology segment

This isolated local moving candidate advances the actual body center, body velocity and fluid phase-volume authority through consecutive coupled pressure steps. It connects the [monolithic fixed-geometry pressure projection](NATIVE-VOF-COUPLED-PROJECTION.md) with exact finite geometric conservation, but does **not** cross a grid topology seam, solve moving dual momentum advection, or establish complete floating/sinking equilibrium. The production mixed solver and its hydrostatic blocker are unchanged.

## Native state and local step

One axis-aligned ordinary cube constrained to a vertical frictionless guide: lateral translation and all rotation locked, no artificial vertical force. A caller-provided nonzero fixture body ID remains the same throughout. Actual water volume per Cartesian cell is the authority (Eulerian identity by cell index, no separate particle IDs yet), with stable open face key (low cell, high cell, axis) throughout accepted segment. Pressure model admits the **transported** water array, never re-seeds each frame from a flat height. Guide constraint restricts the exact same pressure incidence J to z translation; full free-body path remains available and unchanged. Lateral/rotational pressure traction is supported by the ideal guide, not applied to permitted motion.

For each local step, use actual previous face/body velocity plus gravity predictor; one shared monolithic pressure projection gives projected normal face velocities and body z velocity. Advance body center by `qz*dt`, rebuild exact geometry and use old open areas to integrate volume flux `A_old*u*dt`. As long as vertical movement crosses no grid plane at either cube z face, the tangential overlap areas remain constant and the exact available-volume change is `J_z*qz*dt` for each cell, so the same pressure continuity constraint is the finite-time geometric conservation law. Update water and air through each actual face flux once with opposite signs; donor fraction comes from old water/available volume. Check actual available-volume change vs net fluid flux for every cell, check actual transported water+air against newly available volume, reject if outgoing Courant >.5, phase/geometry residual exceeds 1e−9*cell-volume, or actual geometry/phase/topology not admissible. Floating-point fraction clip is bounded and signed volume recorded. No invented water in vacated cells, no second pressure solve or extra force inside an accepted step. New state committed only after all validations; rejection leaves exactly unchanged pressure geometry, water and velocity. Limited adaptive local step attempts up to seven halvings (minimum 1/15360s from 120Hz request), then explicitly stops if still rejected; no progress promise through seam.

**Momentum limitation:** after phase flux and exact geometry update, matching face-key velocity is retained; actual new face masses change. Fully consistent moving-dual volume momentum advection is not implemented. Signed transport kinetic change measured explicitly, distinct from pressure projection energy identity; no claim of closed total energy conservation or complete nonlinear fluid-solid momentum accuracy. No viscosity in this local candidate, no rigid contact, no finite rotation, no terrain. Phase volume is actually conserved over accepted interval, but real fluid trajectories and long-time neutral equilibrium are not qualified.

## Native results

Initial cube center (.197,.183,.311)m, edge .1m, tank .4×.4×.6m, water height .3m. Exact initial available water .04761m³. Body densities 100/390.732/1800kg/m³. Fixed dt1/120s up to 60 requested steps; adaptive up to 30 accepted attempts, max dt1/120s. Every case propagates actual physical state and geometry. All light move up and all heavy move down; neutral exhibits spurious resolution-dependent drift, not equilibrium.

| n | fixed accepted steps light/neutral/heavy | Adaptive accepted steps | Adaptive final center z m (light / neutral / heavy) |
|---|---:|---:|---:|
| 4 | 6 / 21 / 15 | 10 / 28 / 18 | .349990 / .349979 / .250043 |
| 8 | 13 / 10 / 5 | 25 / 22 / 16 | .349935 / .300023 / .300043 |
| 12 | 2 / 8 / 9 | 14 / 17 / 23 | .316638 / .316651 / .283391 |
| 24 | 3 / 19 / 5 | 13 / 30 / 14 | .316648 / .316662 / .300038 |

24 runs total: max actual water drift 9.83e−15m³; max local GCL residual 3.56e−16m³ and local water+air volume residual 3.56e−16m³; pressure projection energy identity residual 5.38e−14J, combined pressure work 1.92e−13W. **Transport kinetic change is not negligible:** maximum accumulated magnitude .01181J, measured rather than hidden. Actual neutral center drifts up or down; these very short local intervals (max .183s) cannot qualify float/sink equilibrium or physical acceleration/resolution convergence. Coarsest light final velocity can exceed 1.2m/s, another reason not to advertise dynamics as qualified. All stopped cases have an explicit seam or true cut-cell outgoing Courant rejection (except one adaptive neutral completed 30 requested steps); finer adaptive advances to within tens of micrometers of seam but no topology bypass.

Native moving-segment tests 2/2, unconstrained projection regression3/3, lint0. Exact replay of actual Eulerian phase arrays, face velocities, body pose/velocity and stable body ID; invalid dt rejects atomically, invented zero flux with translated occupancy rejects, explicit topology seam rejects. Prior unconstrained twenty-case benchmark remains byte-identical SHA256 `29f10b0a547e357a25debcc8716ee94de8e757ca44cb0c365a489b1787c2d605`. New data `benchmarks/results/cloud-vof-moving-segment-2026-12-29.json`.

```
blood test -k 'moving cube segment' --show-output
blood test -k 'coupled cube projection' --show-output
blood build vloodx.vof_moving_segment_benchmark.main --release -o build/vof-moving-segment
./build/vof-moving-segment
```

## Next actual topology/momentum gate

To cross grid planes, exact finite swept geometry difference must enter the same *space-time* pressure constraint, not add a pressure kick or arbitrary water redistribution. For vertical translation use exact secant Δavailable_volume/Δz and time-integrated open aperture over the swept segment (split at each cube face/grid plane event); solve nonlinear coupled pressure/body displacement consistently. Include appearing/disappearing fluid cells with physical phase transfer, nonnegative donor budget and small-volume CFL stabilization; a zero-volume new cell needs actual incoming flux, never a default phase. Moving dual momentum control volumes must use same phase mass flux with actual swept mass/velocity and wall/body traction, then validate energy and full changing-topology free-body trajectories. Physical pressure reconstruction near cut interfaces, finite rotation, material thermal state and stable World IDs/checkpoint migration remain open. No new production release claim.

# Scientific acceptance: ordinary cubes (SI units)

This test is independent of renderer and UI. It uses only native Vloodx/Blood arithmetic, actual `World.step` calls, material density, and ordinary cube fixtures. It does not establish full continuum mechanics or general rigid-body fidelity.

Run:

```sh
blood test -k 'SI science' --release --show-output
blood build vloodx.native_cube_science_benchmark.main --release -o build/vloodx_cube_science
./build/vloodx_cube_science
```

The standalone benchmark returns **1** if the declared stack gate fails. Test and benchmark scope:

- 60 Hz world clock, two 120 Hz physics substeps. Compare 30 pre-contact ticks from rest to the continuous equation (z=z_0-gt^2/2) and its known semi-implicit Euler discretization. Maximum expected position truncation at 0.5 s is 20.4375 mm, so matching discrete arithmetic does **not** mean exact continuous-time motion.
- Compare a gravity-adjusted isolated inelastic normal contact between unequal masses to momentum conservation and expected kinetic energy loss.
- Check exact free-body floor contact and zero resting vertical velocity.
- Resize 250 mm → 125 mm at fixed center, density and velocities. Mass decreases 8×, inertia decreases 32×. The editor is an external source/sink, not a closed material system. Report the mechanical energy discontinuity, not a claimed measurement of physical thermodynamic work.
- Drop an eight-cube alternating-material stack, each 125 mm, then measure after 180 native ticks (3 s). The declared engineering gate is ≤1.25 mm (1% of cube edge) maximum overlap **and** cumulative center error, and ≤1 mm/s residual speed. Compare small aligned, small off-grid (25 mm XY offset deliberately forcing the ordinary broadphase) and large aligned (4,096 additional isolated floor bodies) modes.

## Baseline evidence (Apple Silicon, Blood 0.0.26, release native)

| Measurement | Small off-grid AABB | Small aligned (old dispatch) | Large aligned |
|---|---:|---:|---:|
| Analytic free-fall position error, 0.5 s | 20.438 mm | 20.438 mm | 20.438 mm |
| Maximum discrete trajectory residual | <2e-15 m | <2e-15 m | <2e-15 m |
| Velocity error | <6e-15 m/s | <6e-15 m/s | <6e-15 m/s |
| Isolated floor position / velocity error | 0 / 0 | 0 / 0 | 0 / 0 |
| Unequal-mass momentum error | <2e-15 kg·m/s | <2e-15 kg·m/s | <4e-15 kg·m/s |
| Inelastic energy-loss error | <1e-15 J | <1e-15 J | <1e-15 J |
| Eight-cube stack maximum overlap | **57.008 mm** | **57.008 mm** | 0 |
| Stack maximum center error | **132.900 mm** | **132.900 mm** | 0 |
| Stack residual velocity | **1.155 m/s** | **1.155 m/s** | 0 |
| Stack gate | **FAIL** | **FAIL** | PASS |

The resize mass was 29.6875 kg → 3.7109375 kg, with zero mass, inertia, center and linear-velocity residuals against the stated model. Its editor mechanical energy discontinuity was −1,314.159 J; the modeled delta residual was 2.27e-13 J.

The failing ordinary AABB stack is a real known limitation, not acceptable general stack fidelity. A single contact test alone would not reveal this. Angular dynamics, contact force accuracy for arbitrary arrangements, continuous collision detection, full structural constitutive laws and coupled fluids require separate evidence.

## Aligned dispatch correction

The native dispatcher now selects the exact separated-column projection at **any** eligible body count. The small aligned stack re-run measured zero overlap, zero center error and zero residual velocity; it now passes identically to the large aligned case. All eight selected scientific, resize, terrain and hand-release tests passed. This does not bypass genuine general motion: the explicitly off-grid fixture still reaches the AABB fallback and measured the same failing result above. The standalone engineering benchmark still returns **1**, intentionally.

## General off-grid contact iteration sensitivity

Identical off-grid eight-body fixture, 60 Hz clock and 120 Hz substeps, changing only the number of AABB contact sweeps per substep in isolated release builds:

| Sweeps | Maximum overlap | Maximum center error | Residual vertical speed | Stack gate |
|---:|---:|---:|---:|---|
| 2 (shipped baseline) | 57.008 mm | 132.900 mm | 1.15519 m/s | FAIL |
| 8 | 3.525 mm | 8.251 mm | 0.25842 m/s | FAIL |
| 32 | 0.196 mm | 0.461 mm | 0.03884 m/s | FAIL |
| 128 | 0.002586 mm | 0.006084 mm | 0.000724 m/s | PASS |

These experiments show convergence for this particular isolated stack; they are not evidence of general arbitrary-scene contact stability. Raising sweeps unconditionally would rebuild the spatial broadphase excessively over large moving scenes. The temporary iterations were restored. A production remedy needs contact-island constraints, residual-driven iterations and a measured time budget, with contact quality explicitly reported when it cannot converge.

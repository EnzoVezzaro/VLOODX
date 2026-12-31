# Conservative lift onto moving MAC dual volumes

The [swept dual geometry](NATIVE-VOF-DUAL-SPACE-TIME.md) gives the old and new fluid volume of every internal velocity control volume. To transport mass and momentum consistently, flux through those volumes must agree with the solved primal continuity equation.

The native `lift_dual_volume_flux(n, cube, dz, axis, fluxes)` takes the actual signed primal volume flux in the deterministic face order of `space_time_geometry`. It rebuilds the geometry and returns signed low-to-high fluxes in the corresponding `dual_space_time_geometry` face order, plus inward-positive boundary fluxes at the trimmed dual-lattice walls. It does not solve a velocity field or apply force.

Split each primal cell into its two halves along the chosen velocity axis. Primal normal flux connects the adjacent halves. Split tangential flux in proportion to their independently integrated open half-face areas, preserving the original sign and sum. The unknown normal midplane flux then follows the lower half-cell balance:

`F_mid = net_in_lower_half - (V_new_lower - V_old_lower)`.

The upper half follows the original primal balance. Join the upper half of a low primal cell with the lower half of its high neighbor to form the dual volume. Summing their external fluxes cancels their shared internal normal flux. The midpoint flux at each trimmed external dual boundary remains an explicit boundary term, not a tank-wall source.

The reference independently recomputes primal, half-cell and dual balances. It rejects incompatible input, nonfinite flux, non-negligible flux through closed midplanes or missing dual faces, and a failed aperture split. A numerically positive primal aperture can be geometrically closed on both half rectangles; only roundoff-sized flux may be omitted, with its absolute amount recorded and bounded by the same volume tolerance (1e-10 × cell volume).

## Native evidence

Eighteen cases: actual accepted pressure-driven single-water topology sweeps at horizontal widths 8, 12 and 24, upward and downward, lifted to all three dual axes. The measured flux comes from the original accepted pressure projection's face velocity, time-averaged aperture and time step. All eighteen lifts passed.

| Check | Maximum absolute error |
|---|---:|
| Primal continuity residual | 3.51e-17 m³ |
| Half-cell continuity residual | 3.51e-17 m³ |
| Dual continuity residual | 3.51e-17 m³ |
| Tangential aperture split | 3.47e-18 m² |
| Closed midplane flux | 7.09e-18 m³ |
| Closed or missing dual face flux | 7.09e-18 m³ |
| Omitted geometric roundoff flux | 6.75e-21 m³ |
| Net trimmed boundary influx | 1.08e-16 m³ |

The focused test repeats actual lifts byte-for-byte, checks local and global volume balance and rejects fabricated zero flux during a moving-solid sweep and an incorrectly sized face array.

Raw: [cloud-vof-dual-volume-flux-2026-12-31.json](../benchmarks/results/cloud-vof-dual-volume-flux-2026-12-31.json).

```sh
blood test --release -k 'dual flux lift' --show-output
blood build vloodx.vof_dual_flux_benchmark.main --release -o build/vof-dual-flux
./build/vof-dual-flux
```

This is a conservative single-phase volume-flux reconstruction, not a unique high-resolution velocity reconstruction. The aperture split assumes a uniform normal flux over each open primal face. Transported water/air fractions, moving dual momentum, wall traction, and ongoing two-phase solid dynamics still require separate conservative updates and validation. No default production-world behavior changes.

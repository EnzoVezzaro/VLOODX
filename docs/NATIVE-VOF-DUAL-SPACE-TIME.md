# Swept geometry on staggered dual lattices

Moving solid boundaries change the fluid volume of the staggered velocity control volumes as well as the primal pressure cells. The [flat dual mass reference](NATIVE-VOF-FLAT-DUAL-MASS.md) establishes the starting volumes. This step extends the existing exact Cartesian space-time geometry to each of the three internal MAC velocity lattices.

For component axis a, the lattice begins half a cell inward along a and has one fewer cell in that direction. The other dimensions and spacing are unchanged. Each dual cell therefore spans the half-cell on either side of its associated internal primal face. The cube is expressed relative to that lattice origin before applying the original geometric routine. The returned origin restores world coordinates; all cube coordinates in the returned local geometry are lattice-local. The cube must remain strictly inside the trimmed dual lattice, with an axis-aligned vertical displacement no larger than one cell.

Time averages are integrated over the exact topology-event intervals for that lattice. Within each interval, solid overlap volume and lateral blocked areas are affine and the normal blocked area is constant. Midpoint quadrature is exact for these quantities. Old/new available volumes, shared aperture averages, and swept volume incidence are explicitly returned, including newly opened and closed dual cells. The independent wall-rate diagnostic integrates the signed upper and lower cube patches over the same event intervals; it is compared to the finite volume secant rather than deriving both from the same subtraction. Static aligned planes use the original face-ownership convention.

## Native evidence

Twenty-four cases: horizontal widths 8, 12, 24 and 48, all three dual axes, vertical travel ±0.7 cell pitch. Across these cases, 749 dual cells appear and 749 disappear. The maximum observed residuals were:

| Check | Maximum absolute error |
|---|---:|
| Global available-volume change | 4.77e-19 m³ |
| Time-averaged global volume | 1.36e-17 m³ |
| Secant versus independently integrated wall rate | 7.38e-18 m² |
| Initial dual box volume versus geometric MAC mass model | 2.44e-19 m³ |
| Reverse-sweep average volume | 1.50e-19 m³ |

The focused test also covers a stationary aligned interface. A separate regression benchmark records the full primal geometry JSON SHA-256 for nine cases at widths 8, 12 and 24 with negative, zero and positive travel. All nine hashes match the original implementation exactly after extracting the common rectangular geometry routine.

Raw results: [cloud-vof-dual-space-time-2026-12-31.json](../benchmarks/results/cloud-vof-dual-space-time-2026-12-31.json).

```sh
blood test --release -k 'dual swept geometry' --show-output
blood build vloodx.vof_dual_sweep_benchmark.main --release -o build/vof-dual-sweep
./build/vof-dual-sweep
blood build vloodx.vof_primal_sweep_hash_benchmark.main --release -o build/vof-primal-sweep-hash
./build/vof-primal-sweep-hash
```

This is geometry, not an additional pressure or momentum solver. Actual transported phase must assign fluxes to these dual volumes consistently with the primal phase update, conserve moving-dual momentum, and handle wall/contact/rotated geometry before qualifying general moving fluid-solid dynamics. No production-world behavior or performance claim changes here.

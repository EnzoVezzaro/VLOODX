# Adaptive small-world contact validation

This supersedes the old off-grid stack failure in the historical [scientific cube baseline](SCIENTIFIC-CUBE-ACCEPTANCE.md). It is a bounded improvement for ordinary independent cube contacts, not a general rigid-body or continuum-physics qualification.

For off-grid or moving worlds with at most 128 bodies, the native solver checks actual post-sweep maximum AABB penetration and closing normal contact-point velocity. It stops below 1 µm / 10 µm/s or after a hard 128-sweep limit per 120 Hz substep. The measurable engineering stack gate is looser: 1.25 mm overlap and cumulative center error, and 1 mm/s residual body speed and closing contact velocity. The residual may remain nonzero when the cap is reached. The native benchmark reports that remaining residual rather than hiding it. Separated bodies take zero contact sweeps. Small-world pair enumeration is deterministic; angular body dynamics are still a separate limitation.

Large aligned worlds retain exact separated-column projection. The larger off-grid spatial solver retains at most two sweeps; only a provably redundant sweep is skipped when the previous sweep found no contact and did not mutate the world.

## Native measurements (Apple Silicon, Blood 0.0.26, release)

| Off-grid 8-cube stack, 3 s | Before | After |
|---|---:|---:|
| Maximum overlap | 57.008 mm | 0.002586 mm |
| Maximum center error | 132.900 mm | 0.006084 mm |
| Residual vertical speed | 1.155190 m/s | 0.000724 m/s |
| Actual closing normal velocity | Not measured | 0.000308 m/s |
| Floor error | 0 | 0 |
| Declared engineering gate | FAIL | PASS |

Ten targeted scientific, resize, dry landscape and ordinary hand-release unit tests passed. The benchmark now returns 0. Aligned small and large stacks remain exact to reported floating-point precision. The small off-grid stack native step ranged approximately 0.18–0.33 ms median / 0.18–0.66 ms p95 across repeated runs, versus approximately 0.005 ms median for the failing two-sweep baseline.

Same calibrated workshop (1,734 bodies), 250→125 mm then 61 native ticks, warmup discarded: paired runs remained around 0.74–0.88 ms median and below 1.45 ms p95. A direct complete ordered body-state fingerprint comparison over IDs, material, density, positions, velocities, angular velocities, mass/inertia and collider radius was bit-identical in the serialized digest:

```
before: median 0.767791 ms; p95 0.828334 ms
after:  median 0.817375 ms; p95 0.872375 ms
SHA-256 1fd6e93a25652d99dab272a420853a94c341a7dc57e374a6b912e6e59f16a0fc
```

That is a 0.050 ms median cost difference (~6.5%) in this paired build; larger-case contact iterations and state are unchanged. These are solver times, not rendering or actual displayed frame rates. No 128-body worst-case or arbitrary stacking convergence guarantee is claimed.

Reproduce with:

```
blood test -k 'SI science' --release --show-output
blood build vloodx.native_cube_science_benchmark.main --release -o build/vloodx_cube_science
./build/vloodx_cube_science
```

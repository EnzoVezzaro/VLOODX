# Bounded general dry cube contact convergence

Native Blood 0.0.26, Linux x86_64, exact base 8bc808f. The 129–4096 independent dry body general path uses buffered sparse neighbors and up to 128 deterministic sequential contact sweeps per 120 Hz substep. The buffer searches across adjacent buckets of width 1.25 times the cube edge. Rebuild before a post-sweep residual if any center has traveled more than half the skin on any coordinate. Thus no actual contact can be outside the candidates used for the convergence decision. The exact aligned-column path and small all-pairs solver are unchanged. Actual pair contact retains the same mass, friction, restitution and angular contact-point velocity calculation.

Fixture: 161 dry 125 mm cubes of two densities in 25 separate off-lattice columns of varied heights (5–8), gravity 9.81 m/s², 180 native 60 Hz ticks. Same fixture and full O(N²) independent residual measurement in both builds. IDs and materials preserved, mass error zero. Gate for settled example: <=1.25 mm overlap and cumulative stack-center error, <=1 mm/s maximum velocity and normal closing. Strict adaptive solver target is 1 µm penetration and 10 µm/s normal closing; reaching the 128 cap is not declared convergence. `medium_cube_contact_report` exposes actual final pair residual, targets, tick, count, strict convergence and iteration ceiling for this general dry domain.

| Actual metric | Original two-pass | Adaptive buffered |
|---|---:|---:|
| Maximum overlap | 53.833 mm | 0.002183 mm |
| Maximum stack-center error | 122.819 mm | 0.005025 mm |
| Maximum closing velocity | 511.484 mm/s | 0.260 mm/s |
| Maximum center speed | 1107.086 mm/s | 0.599 mm/s |
| Mass error | 0 kg | 0 kg |
| Median step on cloud | 0.152 ms | 6.222 ms |
| p95 step on cloud | 0.309 ms | 10.559 ms |

The original is much faster on this fixture but fails the settled engineering gate. Timing is not matched-quality and cloud is not M2. Candidate meets engineering gate but not strict solver convergence. The 1734-body ordinary workshop (mostly separated bodies; 61 ticks) measured 3.221/4.246 ms original median/p95 versus 0.755/2.390 ms candidate. Its full ordered body hash changed (original `1fd6e93a25652d99dab272a420853a94c341a7dc57e374a6b912e6e59f16a0fc`, candidate `cd866ec193ca1475ddcdf6ebf40bc2962919635fca0ff0f8a8df8b6c74023e8f`); corrected contact is not identical state. Free-fall and inelastic momentum gates and small/large aligned stack gates still pass. Timings not proof of arbitrary 4096 active contacts or displayed FPS, no guarantee all arbitrary contact configurations converge. This is AABB contact, not general oriented cuboid constraints.

Run the native ordinary fixture explicitly:
```sh
blood test -k 'medium ordinary off-lattice' --release --show-output
blood test -k 'sparse cube residual includes new neighbors' --release --show-output
blood build vloodx.native_medium_cube_benchmark.main --release -o /tmp/vloodx-medium-cubes
/tmp/vloodx-medium-cubes
```

## Native integration

Read-only C export `vloodx_world_medium_cube_contact_report(handle, metadata, metadata_len, values, values_len)`: returns 1 for an eligible world and adequate buffers. Metadata[4] = tick, body count, strict convergence (0/1), pass cap; values[4] = actual penetration (m), closing speed (m/s), respective strict targets. Failure returns 0 without changing buffers. Local MCP `vloodx_world` operation `medium_cube_contacts` returns the exact named fields; unsupported worlds produce explicit error. On the fixture at tick 180, both native external hosts returned **identical** (2.183004107009223e-6 m, 0.0002602530212941108 m/s, strict_converged=false), preserving actual data rather than implying tolerance achieved. External parity checked using compiler-generated C header on Linux.

Integrated M2 MacBook Pro run: 180 ticks, median 3.914625 ms, p95 4.265083 ms; overlap 2.183004 µm, closing velocity 0.260253 mm/s, center error 5.024639 µm, speed 0.599027 mm/s, mass error zero. No render workload included. Exact C/MCP diagnostic equality verified; strict convergence remains false.

## Exact off-lattice coaxial subspace (Dec 29)

The earlier 161-body fixture contains 25 separate **coaxial** columns, although every column is shifted away from lattice coordinates. Native admission now proves actual identical horizontal centers within each column, zero lateral and angular speed, valid wall bounds and non-overlapping horizontal footprints between all occupied adjacent bins. Only that special inelastic gravity subspace uses the existing mass-weighted vertical projection. General offset/noncoaxial contact remains on the adaptive sparse solver. Existing large aligned-column path is unchanged.

On M2 the exact same coaxial fixture now produced zero penetration, closing speed, center error, final speed and mass error at tick 180; native median 0.014959 ms and p95 0.0175 ms. C and MCP independently report strict convergence true and max_passes_per_substep=0 to identify the currently eligible noniterative subspace. The prior 4.265 ms p95 was the old general solver on the same geometry, and its small residual was not strict convergence.

A separate 161-body fixture perturbs neighboring horizontal centers by 0.5 mm to actually exercise noncoaxial contacts, not the projection. It retained all IDs/mass, finite bounded poses, mechanical energy within 1% of the initial gravity/kinetic budget, penetration 1.126 nm and closing 9.952 µm/s at tick180, M2 p95 4.214 ms. Several bodies were still moving (3.126 m/s maximum); no rest or arbitrary stack-convergence claim is made. The two fixtures test distinct contact subspaces. Full oriented angular geometry, not the axis-aligned solver, is required for general rotating stacks.

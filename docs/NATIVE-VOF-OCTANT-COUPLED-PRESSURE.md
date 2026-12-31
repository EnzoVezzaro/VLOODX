# One guided two-phase impulse with coupled phase weights

This is a native Blood scientific reference, not a new default water solver.
It advances an initially resting water/air tank and a vertically guided
0.1 m cube (600 kg/m³, initially ±0.3 m/s) for a single 1/120 s step.
The initial free surface is at 0.35 m. No separate pressure kick,
artificial buoyancy force, or imposed displacement enters the accepted result.

## Coupling

1. Seed trial weights from a single-water pressure sweep, then transport the
   original flat water/air interface on the refined octants.
2. Sum actual old/new refined phase and available volume onto the coarse
   primal and three dual views. Compute endpoint-averaged dual density
   from their actual masses and volumes, not a separately rounded geometry.
3. Rebuild the face mass from that density and the exact trial
   time-averaged dual geometry. Rebuild the reciprocal pressure operator
   and diagonal. Solve the displacement equation against the projected
   guided-body velocity, preserving the sign bracket.
4. Transport the **same initial** refined phase with the newly accepted
   swept flux. Repeat the weight update from that result; this is an
   iteration within one step, not multiple advances of simulation time.
5. Return the opaque accepted phase, projection, original face-order
   fluxes and the projection-to-original-face index map. The measurement
   is a receipt, not a substitute for the state.

A provisional density is allowed only when a trial encounters a previously
unweighted dual cell. Acceptance requires zero such fallbacks, relative
density residual below 1e-6, displacement change below 1e-10 m,
displacement equation residual below 1e-14 m, divergence below 1e-7 /s,
independent pressure-energy and body-impulse residuals below 1e-10,
and both phase-volume drifts below 1e-11 m³. A face with exactly zero
dual volume and numerical aperture ≤1e-10 × cell-face area gets zero flux;
the omitted count and maximum area are reported. Nonzero physical apertures
without a positive dual mass reject.

This uses endpoint-averaged density, not exact time integration of the
phase-dependent inertia. The initial fluid predictor is zero; the
transported component-momentum predictor from the separate reference
is not yet inside this nonlinear displacement iteration. It does not
qualify arbitrary motion, surface tension, fully coupled repeated steps,
or production-scale fluid dynamics. The existing default engine is unchanged.

## Reproduce

```sh
blood build vloodx.vof_octant_coupled_benchmark.main --release -o /tmp/octant-coupled
/tmp/octant-coupled secant all
/tmp/octant-coupled bisection all
blood test --release -k 'coupled octant pressure advances' --show-output
```

Both root methods use the same refined phase weights, same pressure
operator, same physical tolerances, and a bounded iteration budget.
Secant interpolation is bracketed and every fourth iteration falls back
to bisection; no unconverged candidate is accepted.

## Cloud measurements (Blood 0.0.26, Linux x86-64)

The four n=8/12 directional cases used 949 pressure solves in the coupled root iterations with plain
bisection and 247 with safeguarded secant (3.84× fewer root solves).
Same-binary ABBA wall times were 4.769 / 1.711 / 1.885 / 7.453 seconds;
the conservative best-bisection versus worst-secant ratio is 2.53×.
These include all coupling work, not just the root solver; host timing varies.

The eight secant cases at n=8/12/16/24 all converged. Maximum displacement
equation residual was 4.75e-15 m, density relative residual 6.16e-7,
divergence 8.29e-9 /s, pressure energy residual 1.98e-16 J, body impulse
residual 1.39e-17 kg·m/s, water drift 3.68e-14 m³ and air drift 1.53e-15 m³.
The largest omitted numerical aperture was 1.74e-18 m².
This is a scoped improvement to the scientific reference, not an FPS
or production-world speedup.

The same full eight-case workload also passed with bisection. It required
1,663 root pressure solves versus 422 for secant (3.94× fewer); full wall
time was 69.887 s versus 28.325 s (2.47× faster, one paired run).
The maximum displacement difference was 8.09e-15 m and the maximum
final body-velocity difference was 9.89e-15 m/s. Divergence differed by
at most 1.46e-11 /s. This is numerical equivalence within the stated
tolerances, not bit-identical output.

Raw measurements: [Cloud benchmark](../benchmarks/results/cloud-vof-octant-coupled-pressure-2026-12-31.json).

# Finite native spillway: supported shallow reach

The authored native scene 17 is a finite elevated lake, not an infinite
source or powered pump. Its 4,416 initial water parcels flow over a notch
onto lower stepped bedrock. The finite system should settle when no
gravity-accessible downhill route remains.

The baseline grid route considers the adjacent cell's immediately open
drop and overlying whole-parcel head. A supported crest therefore trapped
surface parcels despite a short, straight, face-connected open downhill
path. The candidate checks at most six cells of contiguous open space at
the same height, scoring a downhill continuation by travel distance.
It still moves only one adjacent cell, after existing viscosity credit.
A solid wall terminates that search. No extra water is inserted, no
pump drives flow, and stopped parcels clear expired lateral momentum.

Actual downward arrival on a supporting surface may excite the existing
balanced native free-surface field (bounded to at most 64 unique arrival
columns per tick). This is tied to physical parcel movement, not elapsed
wall-clock time or scripted water animation. The independent PR29
supported-column Q8 pressure behavior remains separate: the new downhill
route applies only to the existing nonzero-resistance whole-parcel
hydraulic route.

## Matched 600-tick native qualification

Actual Linux x86_64, pinned Blood 0.0.26, source baseline
`5e5fe2a` (PR30 native source before hosted WASM regeneration). Both
runs use the same authored scene 17 and initial stable cell identities.
The raw audit checks all 4,416 unique water IDs, original terrain IDs,
occupied count, and zero signed surface-volume residual every tick.

| Native tick | Baseline upper | Candidate upper | Baseline floodplain | Candidate floodplain | Candidate downhill falls / prior 100 ticks | Candidate amplitude Q8 |
|---:|---:|---:|---:|---:|---:|---:|
|100|3954|3768|22|102|6715|72|
|200|3876|3410|32|313|4134|57|
|300|3876|3128|32|525|3121|72|
|400|3876|2881|32|727|2656|71|
|500|3876|2664|32|921|2329|71|
|600|3876|2464|32|1101|2080|79|

The floodplain is x >= 38. Baseline motion ceased at tick 300 and remained
zero through tick 600. During candidate ticks 501–600, 11,646 physical
face moves (2,080 downward) were observed. Candidate total water-cell
elevation index fell from 55,200 to 34,165 (baseline final 49,980).
These are measurements of native state, not FPS or claimed CFD accuracy.

Reproduce:

```sh
blood build vloodx.native_spillway_audit.main --release -o build/spillway-audit
build/spillway-audit
blood test -k 'hydraulic shallow spill' -k 'native finite spillway sustains' --engine native --release
```

Raw matched traces are in `benchmarks/results/cloud-spillway-pr30-*.txt`.
Ordinary tests cover an open supported crest, a sealed wall, viscosity,
actual scene discharge, intervening obstruction and six-cell reach limit,
and exact native cached/dense cell/height/edge-momentum state at 600 ticks.
The actual saved native world also restores exactly and remains byte-identical
through a further 16 ordinary physics ticks. The selected ordinary native
regression group passed 28/28, plus the separate reach/obstruction test.

Limits: this is a finite bounded lattice hydraulic improvement, not
arbitrary free-surface Navier–Stokes or a general routing algorithm for
winding channels. The straight reach is limited to six cells and a
whole parcel is moved at most one face per step. Arbitrarily thin dry
wetting, long winding routes, physically calibrated hydraulic
convergence, and frame-time performance remain unqualified.

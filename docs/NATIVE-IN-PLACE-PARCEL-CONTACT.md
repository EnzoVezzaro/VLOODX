# In-place water parcel contact

Blood 0.0.30, M2. Base `ea668ae3`. Line profiling of the 600-tick dense mixed
trace put 37% of samples in water/solid coupling, 26% inside `couple_pair`.
Most of that was narrow phase: building and copying bodies per contact and
revalidating constants shared by every parcel.

`contact3d.frictionless_parcel_cube` updates the cube in place for a parcel
with no spin, friction or restitution. It keeps the generic operation order,
including signed zeros. Interior contacts and inputs outside the proven domain
call `sphere_cube` before either body changes. Contact order, sweeps,
tolerances and materials are unchanged, as is the checkpoint schema.

## Evidence

Eight runs per variant, interleaved ABBAABBA in two sessions on a shared
desktop ([raw data](../benchmarks/results/m2-native-inplace-parcel-contact-2027-01-02.json)):

| Pooled median | Base | Change | Delta |
|---|---:|---:|---:|
| p50 | 12.10 ms | 11.35 ms | -6.2% |
| instructions per run | 65.59 G | 62.58 G | -4.6% |

The change had the lower p50 in all eight adjacent pairs. Pooled p95
(17.19 to 14.31 ms) and p99 (26.05 to 23.94 ms) moved with background load
and are not claimed. Allocations (405), bytes (27,705,324) and buffer copies
(0) are equal. State and checkpoint hashes, 10,726,705 water and 6,177,421
thermal contacts, and mass and energy residuals are identical.

A unit test compares 40,000 contact states bit for bit with the generic
resolver, including interior, static, resting and signed-zero cases.

The Tidefall headless replay produced the same 49 frames and 76 physics
receipt lines. Its timing did not improve: draw p50 was 22.64 ms on base and
23.19 ms with this change, within run variation.

## Limits

The dense tick still misses the 8.33 ms budget for 120 Hz.

Rejected trial: packed cube poses plus a direct-mapped cache in front of the
sparse row map changed p50 by -1.3% with 1.0% more instructions. Broadphase
lookup is not the limiting cost in this workload.

`Body` fields are public, so a caller can pass values the `sphere` constructor
would reject. A radius above 100 m, a non-finite radius or any nonzero spin
takes the generic path. Regression cases compare both paths for forged units.
The guard adds 0.1% instructions to the dense trace, with identical hashes.

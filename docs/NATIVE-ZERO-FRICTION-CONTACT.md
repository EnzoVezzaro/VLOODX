# Exact zero-friction contact shortcut

The ordinary mixed tank resolves liquid/cube and rigid support contacts
using the native contact kernel. The Coulomb friction impulse is zero
when friction is zero, but the old resolver still computed a normalized
tangent and its effective mass.

The selected path inlines the existing sphere and contact entrypoints and
uses the shortcut only when the friction bound is zero and the validated
finite speed, impulse, positive total inverse mass, bounded nonnegative
inertias and lever arms guarantee a positive finite tangent denominator.
The negative raw impulse then clamps to signed zero. Multiplying the
unnormalized tangent vector by that same signed zero preserves every
component's sign, and the original two impulse writes still execute.
Nonzero friction or inputs outside those bounds take the original
normalization, denominator and Coulomb clamp. Normal impulse,
depenetration, ordered contacts and solver iteration counts are unchanged.

Two focused native tests compare all floating-point bits of bodies and both
impulses, including signed zeros, positive restitution, a fixed body and
out-of-domain inertia that must use the generic path.

## Actual mixed-world benchmark

Blood 0.0.26, Cloud Linux x86-64 release builds. Twelve matched
baseline/inline/shortcut/shortcut/inline/baseline runs; each configuration
has uninstrumented and phase-instrumented executions of the existing
600-tick mixed tank (5,120 entities, one freeze). All produced the same
complete state and checkpoint hashes, contacts and mass/energy receipts.

| Uninstrumented metric | Baseline runs | Selected runs |
|---|---:|---:|
| p50 physical tick | 27.600 / 29.424 ms | 24.018 / 25.653 ms |
| p95 physical tick | 40.108 / 45.554 ms | 39.334 / 37.376 ms |
| p99 physical tick | 56.780 / 62.799 ms | 48.615 / 48.236 ms |
| Complete run | 17.290 / 18.284 s | 15.325 / 16.165 s |
| Peak RSS | 11,960 / 12,200 KiB | 12,176 / 12,212 KiB |

The conservative fastest-baseline/worst-selected ratio is 1.07× for
p50 and 1.06× for complete elapsed time. Instrumented coupling medians
were 10.975 / 10.495 ms versus 8.721 / 8.340 ms (at least 1.20×
faster); instrumentation itself has overhead, and one instrumented
p95 exceeded the faster baseline. The heap counters match exactly
(11,837 allocations and 673,500,124 allocated bytes; no buffer copies).
Peak RSS ranges overlap; this is not a memory-reduction claim.
The native physical tick is not a rendered frame, and this is a
single-machine ordinary-scene benchmark, not an M2 or global FPS claim.

[Raw receipts](../benchmarks/results/cloud-native-zero-friction-contact-2026-12-31.json)

Reproduce the scoped production trace with:

```sh
blood build vloodx.mixed_dense_trace.main --release -o /tmp/mixed-dense-trace
/tmp/mixed-dense-trace
blood build vloodx.mixed_dense_profile.main --release -o /tmp/mixed-dense-profile
/tmp/mixed-dense-profile
blood test --release -k contact --show-output
```

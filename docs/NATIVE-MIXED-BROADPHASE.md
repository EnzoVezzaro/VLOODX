# Native mixed-contact sparse broadphase

The live independent solid and liquid authorities are unchanged. One transient sparse center-bucket index now accelerates actual cube support contacts, liquid/solid contact candidates, and thermal solid/parcel contact candidates in the bounded native mixed world.

The bucket edge covers the maximum relevant contact reach, including solid extent or liquid radius and thermal tolerance. Every exact touching pair in a fixed configuration is therefore in the same bucket or an immediate neighboring bucket. Per-bucket candidate lists are canonical ascending body indices, cached only within that pass. Empty space beyond the body's padded bounds is rejected cheaply. The index is rebuilt from live body centers on every physical projection pass; contact projections update the authoritative body arrays, not the index. New contacts introduced by correction are discovered in subsequent passes. The small-number path retains direct all-pairs contacts.

Liquid pressure diagnostics are refreshed on the final coupled physical state once per shared tick, rather than recomputed redundantly after each intermediate contact pass. No forces, integration rate, contact law, material properties, or visible quality are changed.

## Matched native M2 measurements

Blood 0.0.26 release, same Apple Silicon MacBook, same actual native voxel World fixture, 496 loose solid cubes and 2,048 liquid parcels. All-pairs baseline raised only its original 128-solid admission quota. Both migrate to 100 mm native mixed authority, cool an actual parcel to ice, and take 60 shared 120 Hz steps. Timed solver steps exclude renderer, transport, construction and snapshot serialization. Quiet final runs:

| Native solver | p50 | p95 |
| --- | ---: | ---: |
| Original all-pairs contact traversal | 17.086 ms | 18.752 ms |
| Sparse mixed broadphase + final-state diagnostics | 6.275 ms | 7.443 ms |

The full serialized final mixed-world state SHA-256 is **identical** on both runs: `31d28e2999fb435b2196da3b923babaf8ffdb68a5727f3d76153d12eff8b5ea1`. Both preserve 2,544 unique physical identities; 2,047 liquid parcels and 497 solid bodies after freezing; exactly 66,270 thermal contacts and 95,900 liquid-solid contacts; mass residual 0 kg, energy residual −1.24e−5 J. This representative bounded fixture reaches the 8.33 ms 120 Hz solver p95 budget, approximately 2.7× median improvement. Other configurations can exceed it; no display 60 FPS or landscape-scale physics claim.

The native solid quota is now 512 in the mixed solver, phase migration, liquid-solid adapter, and grid-to-mixed admission. Liquid quota remains 2,048. Adversarial dense clustering, heterogeneous extreme shapes, high-speed continuous collision detection and production-scale mixed terrain remain open. Large-body dry native terrain is an independent backend and is not silently substituted for fluid.

Reproduce: `blood build vloodx.mixed_broadphase_benchmark.main --release -o build/mixed-broadphase`, then `build/mixed-broadphase`. The static broadphase regression verifies no omitted touching candidates across bucket boundaries and exact sorted order; the actual 64 solid +64 liquid replay test verifies deterministic thermal/contact state under batched and split scheduling.

Target M2 validation: six matched pairs, alternating order reversed for the final three. The median step p50 improved 21.329 → 17.343 ms (18.69%), but median p95 23.103 → 23.042 ms is effectively unchanged (0.26%). All 12 snapshot and checkpoint hashes and complete physical ledgers match. Retain the exact average-work reduction, not a tail-latency or realtime claim. [Raw target runs](../benchmarks/results/m2-native-direct-cube-index-2026-12-29.json).

# Reuse native contact scratch

A compact cube broadphase used to create five new vectors whenever live
membership changed. The rebuild now resets and reuses the existing bounded
bin heads, links, cached spans and membership bits. Each body is inserted at
the head of its current bin; row emission still extracts the canonical
ascending indices from the bitset. The exact narrow phase, ordering, reach,
tolerance and number of solver passes are unchanged. Dense storage is
discarded when the geometry no longer qualifies for the compact path.

Final liquid-contact density also borrows the disposable CSR already owned
by the pressure solver. Every use rebuilds exact ordered rows from current
positions. If a thermal phase changes parcel membership, return the previous
graph before the new density query. The existing high-water cap still
applies. No cached physical state, second authority, public ABI change or
checkpoint change is introduced.

## Benchmarks

Blood 0.0.26, Linux x86-64 Cloud release builds, main
`a9a7f0aa3529afd9274aae00f522628acd168433` (PR #100) versus this change.
Two 5,120-element scenes, each measured over 600 native 120 Hz steps:

- Direct ordinary contact: 1,024 stone cubes in a stepped bed and four
  layers of water (4,096 parcels). No thermal exchange is active.
- Existing dense thermal world: same initial counts, one water parcel
  freezes, real coupled mechanical and thermal exchanges continue.

The first set alternated ABBA and BAAB (four runs per implementation per
scene); its thermal runs were phase-instrumented. The second set repeated
unprofiled thermal in both orders and the direct benchmark once in ABBA
order. All 28 runs completed with exact corresponding physical state,
checkpoint, contact counts, mass and energy. No quality or physics was
removed. The direct producer's final post-timing guard now pins its own
state rather than the unrelated thermal fixture; the timed loop is unchanged.
Both producer blob hashes are identified in the receipts. A rebuilt final
producer also returned exactly the same counters and physical state.

| 600-tick counter | Direct baseline | Direct candidate | Thermal baseline | Thermal candidate |
|---|---:|---:|---:|---:|
| Thread allocations | 57,017 | 90 | 666 | 405 |
| Cumulative bytes allocated | 3,465,122,672 | 3,293,600 | 46,816,684 | 27,705,324 |
| Buffer copies | 0 | 0 | 0 | 0 |

Direct cumulative allocation traffic fell by 99.905% (1,052.08× less);
allocation count fell by 99.842% (633.52× fewer). Thermal allocation
traffic fell by 40.8%. These are cumulative allocator counters for the
timed thread, not peak memory or overall engine speed.

Medians of the per-run percentiles (milliseconds; elapsed in seconds):

| Scene / run set | p50 before / after | p95 before / after | p99 before / after | elapsed before / after |
|---|---:|---:|---:|---:|
| Direct, initial (4+4) | 26.723 / 25.235 | 40.356 / 36.888 | 51.870 / 45.400 | 16.460 / 15.588 |
| Direct, repeat (2+2) | 30.551 / 26.865 | 50.002 / 42.987 | 66.551 / 53.067 | 19.381 / 17.022 |
| Thermal, unprofiled (4+4) | 29.792 / 28.130 | 50.344 / 45.899 | 72.451 / 68.349 | 18.872 / 18.033 |
| Thermal, profiled (4+4) | 25.743 / 27.369 | 37.636 / 43.314 | 47.053 / 52.767 | 16.081 / 17.222 |

Unprofiled measurements improved in both scenes; the instrumented thermal
set instead regressed, including unaffected solver phases. Host timing
variation remains significant. This does not establish a universal latency
gain, a 1,052× speedup or a 60/120 FPS claim. The reproducible result is
allocation traffic at identical physical state.

Peak RSS (KiB) ranges: direct initial 9,388–9,504 vs 9,384–9,516;
repeat 9,388 vs 9,452. Unprofiled thermal 11,328–11,452 vs
11,652–11,708 (higher on the candidate); profiled thermal 12,840–13,064
vs 11,700–11,720. The scratch remains bounded by existing admitted
compact dimensions and the liquid CSR high-water cap.

[All 28 matched receipts](../benchmarks/results/cloud-native-contact-reuse-2026-12-31.json)

## Reproduce

Use the same Blood compiler and release flags for both builds. For the
baseline, copy the new direct benchmark producer into a separate checkout
of the pinned parent; leave its engine sources unchanged.

```sh
blood test --release -k 'compact cube rebuild reuses warm bins' --show-output
blood test --release -k 'fresh contact density refresh borrows warm rows' --show-output
blood build vloodx.mixed_density_probe.main --release -o /tmp/mixed-density-probe
/tmp/mixed-density-probe
blood build vloodx.mixed_dense_trace.main --release -o /tmp/mixed-dense-trace
/tmp/mixed-dense-trace
blood build vloodx.mixed_dense_profile.main --release -o /tmp/mixed-dense-profile
/tmp/mixed-dense-profile
```

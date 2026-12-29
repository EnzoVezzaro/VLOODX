# Native compact ordered support-cell candidates

Within the existing bounded dense direct fluid index, replace the per-occupied-cell candidate vector and comparison sort with a reusable 4096-bit membership mask (64 u64 words at the existing capacity), ordered set-bit extraction, and a single compact u16 candidate CSR. Each parcel appears in at most 27 occupied query cells, so the candidate buffer is preallocated for at most 27 entries per parcel. The exact same candidate index appears once in each row, ascending as before. The final support radius predicate, all original neighbor indices, density/gradient summation order, physical participants, iterations and coupling are unchanged. Dispersed sparse and tiny all-pairs paths remain unchanged. No approximate neighbor cap, physical model or quality substitution.

Base `75ccaadce1b3e7c438af34b24a733fd951a8b753`. Native pinned Blood 0.0.26 Linux x86_64, CPU affinity 3. Six alternating matched runs of original 5,120-body ordinary dense coupled world, 60 ticks:

| Variant | p50 ns | p95 ns |
|---|---:|---:|
| base | 30593761 | 58497756 |
| bitset | 27110343 | 39111729 |
| bitset | 22237272 | 43129720 |
| base | 37484754 | 59822656 |
| base | 31393507 | 72114418 |
| bitset | 25617147 | 50327880 |

Median per-run p50 31.394 → 25.617 ms (18.4% lower); median p95 59.823 → 43.130 ms (27.9% lower). Shared cloud has evident tail variability; candidate was faster than base in all six comparisons by both measures. Target M2 qualification is separate, no 120 Hz wall-clock or rendered FPS claim.

All six runs preserved exact snapshot SHA256 `203b29010962cf1c7f67850b5734cc12a85a6fc8a525481b584b614717479890` and complete checkpoint SHA256 `9f97129b3b592bed234425ef78736eef77acdb77fded316d925b668d0be13eda`. Zero mass residual, energy residual 5.233287811279297e-5 J, 215440 thermal contacts and 449308 fluid contacts were unchanged. Seven native targeted tests passed, including scrambled 131-parcel insertion across multiple bit words with all-pairs exact sorted rows during motion, dense/direct, sparse/dispersed, 4096 capacity and ordinary coupled contact fixtures.

Target M2, three alternating pairs from integrated 9350761: median p50 17.484→13.343 ms (23.68% reduction); median p95 24.659→19.862 ms (19.45% reduction). All six exact snapshot/checkpoint SHA and complete contact/thermal ledgers match. The ordinary dense solver still misses 60 and 120 Hz p95 budgets; no display or game FPS claim. [Raw results](../benchmarks/results/m2-native-fluid-bitset-2026-12-29.json).

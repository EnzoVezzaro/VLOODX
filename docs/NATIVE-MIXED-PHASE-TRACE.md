# Mixed tick phase trace

Blood 0.0.26, opt-in CPU profiling of the same [600-tick fixture](NATIVE-DENSE-600-TICK-TRACE.md).
One authoritative mixed scheduler advances at 120 Hz. Clock readings only
measure elapsed time. No rendering, frame presentation, capture, sleep or
time feedback to the solver occurs.

```sh
blood test --engine native --release -k 'mixed phase profiler'
blood build vloodx.mixed_dense_trace.main --release -o build/dense-normal
blood build vloodx.mixed_phase_trace.main --release -o build/dense-phases
./build/dense-normal > build/normal.json
./build/dense-phases > build/phases.json
```

The ordinary executable retains its original JSON schema. The opt-in executable
returns that report under `trace`, plus `phases` and `outer_remainder_ns`.
All three arrays (including `trace.samples_ns`) use index 0 for physical tick 1.
For each tick sum its six fields and the remainder to recover the outer elapsed
nanoseconds. Exit 9 rejects a failed step, 10 rejects invalid timing accounting,
11 reports a mismatch against the pinned M2 state/checkpoint digests, contact
counts or exact mass/energy residuals after writing the report. Check status,
both hashes and both runs' ledgers before comparing timing. The reference
is specific to this workload and numeric environment.

| Field | Included work |
| --- | --- |
| gravity_support_ns | Admission, detached ground prediction, constraints, all interleaved support passes and solid baffle projections |
| liquid_step_ns | The entire native fluid tick including prediction, pressure graph, projection iterations, walls, velocity and internal diagnostics. This is not isolated pressure math. |
| coupling_ns | Initial and three additional coupling calls including baffle preparation/projection and counters. The nested liquid tick is subtracted once. |
| vapor_moisture_ns | Vapor motion, moisture and their guards |
| conduction_phase_ns | Thermal neighbor preparation, conduction and phase transitions. Zero when thermal work is disabled. |
| diagnostics_ns | Final density refresh if required, tick increment and surrounding control flow |
| outer_remainder_ns | Owning-world setup, teardown, movement/contact counters, return and measurement overhead outside the inner intervals |

The profile adds 14 clock reads per accepted inner tick, 15 with thermal
processing. Both owning paths retain the two Matter Lab reads. The benchmark
adds two independent outer reads in either mode. Markers include
some timing overhead. Compare paired uninstrumented runs on the same build
settings, retaining misses and all samples. Inspect the phase rows at the
actual slow ticks and separately in windows 1–60, 61–300 and 301–600.
Adding separate phase percentiles cannot recover the total percentile.

Normal `vloodx.mixed_world.step` disables all phase timing branches and
passes a constant callback. It performs zero inner clock reads. On a
successful mixed tick, `vloodx.voxel.step` retains the two existing reads
around the solver and owning-world counters. `vloodx.voxel.profile_mixed_tick`
measures the same interval including profiling overhead. Both publish
`step_ns` through the ordinary Matter Lab snapshot. Rejection preserves
the last successful reading and emits no new phase row. The phase sum is
bounded by `step_ns`, which is bounded by the outer benchmark sample.
Other simulation modes keep their prior timing behavior.
There is no new SDK ABI or MCP method. Neither phase data nor callbacks enter
the world or checkpoints. Untimed calls may still incur guards, stack scratch
or different inlining. Measure these costs against the parent separately.
The liquid boundary relies on the existing preflight and the same native
one-step and deferred projection operations as the combined adapter. Recheck
this correspondence if the fluid adapter changes.

Actual independent native M2 profiling after merge of the instrument and native-build test placement correction: all 600 physical steps retained exact snapshot and checkpoint SHA (a88e57d7...), native contact and conservation ledgers. Late 301–600 median phase costs: gravity/support 3.726 ms, native liquid 7.526 ms, solid-liquid coupling 7.082 ms, vapor/moisture 0 (fixture does not contain those paths), conduction/phase 2.975 ms, diagnostic 0.178 ms. Total instrumented p50 21.652 ms, p95 24.342 ms. Timing overhead and host variability excluded from conclusions about uninstrumented throughput. [Raw actual per-tick phases](../benchmarks/results/m2-native-astra-phase-trace-2026-12-29.json). Existing owning mixed step retains its original total-time field; no additional timing calls in normal inner solver.

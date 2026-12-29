---
name: vloodx-performance
description: Measure and optimize Vloodx using reproducible workloads and profiling evidence.
---

# Vloodx performance

## Establish a baseline

Before optimization, record:
- source revision and build configuration;
- compiler/toolchain version;
- CPU, GPU, memory, and operating system;
- backend and thread count;
- world dimensions and active-element count;
- workload mix and simulation step count;
- warm-up policy, repetitions, and timing statistics.

## Separate workloads

Measure free-element motion, collision, connected structures, fracture, fluids, material interactions, world mutation, and mixed scenes independently. Avoid relying on one synthetic benchmark to represent all workloads.

## Profile before changing architecture

Use profiles to identify compute, memory bandwidth, synchronization, scheduling, allocation, and cache bottlenecks. A data-oriented or GPU rewrite is not automatically faster.

## Compare fairly

- Keep input worlds and seeds fixed.
- Compare equivalent correctness settings.
- Report median and tail latency, not only best-case timing.
- Include memory use and allocation behavior.
- Verify output against the scalar reference within documented tolerances.
- Repeat runs and disclose environmental noise.

## Backend progression

Treat scalar CPU as the correctness reference. Evaluate SIMD and GPU paths only when the workload justifies them and the current Blood/native toolchain supports the required integration. Never claim a backend is available based solely on an architecture proposal.

## Optimization acceptance

A performance change must preserve required semantics, pass conformance/regression tests, and demonstrate a repeatable improvement on its target workload. Document regressions on other workloads rather than hiding them.

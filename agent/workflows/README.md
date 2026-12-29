# Agent workflows

These workflows are intended to become executable through the CLI and MCP server as those interfaces are implemented. The steps below are process contracts, not claims that commands already exist.

## Build a world

1. Inspect project configuration and supported world schema.
2. Define dimensions, materials, boundaries, and initial elements.
3. Validate the world before running it.
4. Run a bounded headless scenario.
5. Inspect state and diagnostics.
6. Save a reproducible fixture with its configuration and seed.

## Verify destruction

1. Create a deterministic structure fixture.
2. Inspect connectivity and support relationships.
3. Apply an authorized force operation.
4. Run a bounded simulation.
5. Assert fracture, fragment motion, and any fluid passage behavior supported by the current engine.
6. Capture diagnostics and profile output.
7. Record unsupported assertions as blocked.

## Investigate a regression

1. Reproduce from a fixed fixture and seed.
2. Identify the first divergent state or invariant.
3. Reduce the scenario while preserving the failure.
4. Compare against the scalar reference where available.
5. Add a regression test before applying a fix.
6. Re-run targeted and broader validation.

## Optimize a workload

1. Establish a reproducible baseline.
2. Capture a profile.
3. Identify the measured bottleneck.
4. Make one focused change.
5. Run correctness and backend conformance tests.
6. Compare repeated measurements and report environment and variance.

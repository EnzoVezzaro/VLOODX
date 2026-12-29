---
name: vloodx-destructible-worlds
description: Design and verify destructible physical-pixel worlds with real structural failure.
---

# Destructible worlds

## Goal

Destruction must change authoritative simulation state. Do not implement an explosion as a sprite swap, shader-only hole, or canned animation while leaving the physical world unchanged.

## Model the scenario

Identify:
- materials and their physical properties;
- connected structures and support relationships;
- force or explosion inputs;
- boundaries and collision behavior;
- expected fragment and fluid behavior;
- numerical tolerances and deterministic requirements.

## Verification loop

1. Construct a deterministic test world containing a supported structure.
2. Record its initial connectivity, element count, and material distribution.
3. Apply a bounded, documented force/explosion operation.
4. Assert that affected physical elements move or that connectivity changes as expected.
5. Remove or break a critical support and verify structural failure.
6. Verify fragments enter the supported free-element simulation path.
7. Add a fluid region and verify that it can pass through newly created openings when the fluid model is implemented.
8. Capture diagnostics and profile the scenario.
9. Repeat the scenario to check determinism within the declared backend contract.

## Important edge cases

- structures with redundant supports;
- partial fractures and disconnected islands;
- simultaneous fractures;
- boundary-adjacent structures;
- high-speed fragments and collision tunneling;
- very small and very large connected components;
- material transitions during fracture;
- resource exhaustion and configured operation limits.

## Reporting

Separate observed behavior from expected behavior. If a subsystem is not implemented, mark that assertion blocked rather than simulating success in a mock. Include the scenario seed, world dimensions, step count, backend, and tolerance policy in reports.

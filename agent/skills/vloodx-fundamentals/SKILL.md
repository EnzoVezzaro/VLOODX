---
name: vloodx-fundamentals
description: Understand Vloodx architecture and use verified project interfaces safely.
---

# Vloodx fundamentals

## First, establish reality

1. Read the repository README, ARCHITECTURE, ROADMAP, and AGENTS instructions.
2. Inspect the current source tree and toolchain configuration.
3. Verify the actual Blood compiler version and available commands before proposing source changes.
4. Treat roadmap items and proposed APIs as unimplemented until code and tests prove otherwise.

## Understand the engine boundary

Vloodx is reusable physical-pixel simulation infrastructure. It is not a game-specific framework. Simulation state is authoritative; rendering is derived. The host application may be written in another language and should eventually integrate through the public SDK/C ABI.

## Plan a change

- Identify the affected subsystem and public contract.
- State assumptions, units, timestep, and determinism implications.
- Prefer the smallest coherent implementation.
- Avoid speculative packages, unverified dependencies, and empty placeholder directories.

## Verify a change

- Add tests for expected behavior and important edge cases.
- Run documented validation commands only after confirming they exist.
- Report exact commands and results, including unavailable checks.
- For performance changes, capture reproducible benchmark evidence.
- Update docs, MCP schemas, and skills when public behavior changes.

## Never

- claim planned capabilities are implemented;
- invent Blood syntax or build commands;
- make renderer output the source of physical truth;
- expose raw memory editing or arbitrary native execution to agents;
- claim performance without hardware and workload details.

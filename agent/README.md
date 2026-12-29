# Agent-native Vloodx

Agent integration is a first-class Vloodx subsystem, not an optional documentation add-on. People and coding agents should use the same supported public interfaces.

## Components

- **MCP server:** tools, resources, and prompts for supported engine operations.
- **Skills:** task-oriented instructions that teach agents how to build, inspect, test, and optimize Vloodx projects.
- **CLI:** headless, scriptable commands with machine-readable output and stable exit codes.
- **Workflows:** repeatable verification loops with deterministic scenarios and structured diagnostics.
- **Compatibility:** documented MCP clients, protocol versions, and supported Vloodx releases.

## Boundary

Agent-facing operations must call the same validated services as the SDK and runtime. Do not expose private memory layouts or undocumented engine internals. The MCP process must not become a second implementation of simulation rules.

## Planned tool domains

Project lifecycle, world inspection, materials, pixels, physics, structures, simulation, rendering, assets, diagnostics, profiling, testing, and documentation.

Names and schemas are proposals until implemented and versioned. See [MCP architecture](mcp/README.md).

## Development lifecycle

1. Update the public engine contract.
2. Add or update the SDK/runtime operation.
3. Expose it through CLI and/or MCP only when safe and useful.
4. Define input/output schemas and structured errors.
5. Add tests for permissions, limits, invalid input, and behavior.
6. Update skills and workflows with the verified command/tool names.

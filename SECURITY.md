# Security policy

## Reporting a vulnerability

Please do not publish exploitable details in a public issue. Contact the repository owner privately through GitHub's security advisory/reporting workflow when available. Include affected revision, impact, reproduction steps, and any suggested mitigation. Avoid including secrets or personal data in reports.

## Security priorities

Vloodx processes potentially untrusted project data and may expose local simulation and profiling services to tools and agents. Security-sensitive areas include:
- asset and project parsers;
- MCP request validation and authorization;
- resource exhaustion through large worlds, simulation steps, or profiling;
- native FFI and host callbacks;
- file access and path handling in CLI workflows;
- plugin and extension loading, if introduced.

## Required safeguards

- Validate all external inputs and enforce configurable size/step/time limits.
- Keep read-only inspection separate from mutation operations.
- Require explicit authorization for destructive project changes.
- Do not expose unrestricted shell execution, arbitrary native code execution, or raw process memory editing through MCP.
- Return structured errors without leaking secrets or sensitive filesystem details.
- Keep dependencies and toolchain versions reviewable.
- Add regression tests for security fixes.

## Supported versions

The project is at an early foundation stage and does not yet publish supported release branches. Security fixes should target the active development branch.

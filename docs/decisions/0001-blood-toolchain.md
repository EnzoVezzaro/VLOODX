# Decision 0001: pin the initial Blood toolchain

- Status: accepted for the initial implementation baseline
- Date: 2026-12-29
- Decision: Blood compiler 0.0.26

## Context

Vloodx is implemented in Blood, but the compiler is pre-alpha and has no
backward-compatibility guarantee before 1.0. Reusing the older Blood version
pinned by Bloodshot would couple Vloodx to an unrelated application's historical
toolchain rather than the current language release.

The upstream Blood repository identifies 0.0.26 as the compiler snapshot for
its current language skill and documents a project-level toolchain pin. The
upstream setup action supports pin-based installation in CI.

## Decision

Pin the root package to 0.0.26 and use the matching upstream GitHub Actions
setup action. Keep the pin centralized in package.blood; update it only with a
deliberate migration that runs the complete Vloodx validation suite.

## Consequences

- A clean checkout has one declared compiler version.
- CI installs the same compiler version as local development.
- Blood's pre-1.0 syntax and standard-library changes remain an explicit
  migration risk; no stable-language compatibility is implied.
- The first CI run is the authoritative compile/test check for this change.

## Validation boundary

The implementation environment used for this change cannot resolve external
hosts, so the compiler archive could not be downloaded and local compilation
could not be run. The source and tests follow the upstream 0.0.26 skill syntax,
but they are not described as locally verified. The new CI workflow must pass
before this baseline is treated as validated.

## Subsequent native validation

A macOS arm64 release archive was downloaded from the v0.0.26 release
and verified against its official SHA256SUMS. The compiler reported
`blood 0.0.26 (#26b18274, store vintage #33f2e756)`. Both native binaries
built and ran, and the actual stdio MCP handshake and CLI parity checks passed.
Linux CI remains a separate required verification.

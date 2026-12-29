---
name: vloodx-testing
description: Verify native Vloodx world, CLI, MCP and benchmark behavior with deterministic evidence.
---

Run `scripts/validate.sh` from root. This checks, tests and lints the native
Blood package, builds CLI and MCP, and connects to the actual server over stdio.
Inspect invalid requests, tool discovery and CLI parity, not just source.

For profiling, `blood build vloodx.benchmark.main --release -o build/vloodx-bench`
then `build/vloodx-bench`. Record hardware, compiler, release mode,
warm-up, dimensions, occupied count, scanned cells and per-tick timing range.
Do not equate scanned cells with active pixels, nor kernel time with display FPS.

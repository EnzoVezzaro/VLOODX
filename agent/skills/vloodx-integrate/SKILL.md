---
name: vloodx-integrate
description: Integrate the real Vloodx native physical-pixel engine using its CLI, experimental C ABI, Blood modules or bounded MCP tools; verify actual engine state rather than generating a visual mock.
---

# Vloodx

Vloodx is an independent native Blood engine, pinned to Blood 0.0.26. Matter Lab is an optional test interface, not a game runtime or SDK dependency.

1. Run `vloodx doctor` to verify the installed version. Use `vloodx-agent config` to obtain the installed MCP command and `vloodx-agent setup codex` or `vloodx-agent setup claude` only when the user wants to register the server. Do not silently alter agent configuration.
2. The product MCP server exposes `vloodx_simulate` (isolated bounded 2D scalar run), `vloodx_journal` (separate bounded grid history with caller-owned saves), `vloodx_microcells` (bounded fine-cell operations, explicitly linked or scratch), `vloodx_rigid` (independent planar disk scratch engine), `vloodx_mixed` (bounded native continuous water and solid authority; separate from voxel grid), and `vloodx_world` (one bounded scratch 3D world per session). Inspect tools/list before calling; never invent tool names. Scratch world operation names: create, put, erase, step, inspect, snapshot, configure_grid, scenario, move, resize_blocks, cube_inspect, cube_move (native metric center and stable ID), temperature, water_ripple, water_resistance, water_focus, weather_start, weather_stop, frame (bounded native frame; no step). Do not use grid edits after entering independent body mode. Journals do not capture arbitrary running scenarios; explicitly publish restored copy. Confirm the user's intended edit scope. Nothing writes project files.
3. For a native host, link `libvloodx` against the generated `vloodx-sdk.h`; ABI 1 is experimental. Register each foreign thread, create a world handle, edit, advance up to five fixed steps per call, inspect identity/material or copy caller-owned material bytes or native RGB/owner pixel elements, verify actual world ticks and ordinary weather, then destroy the same-thread handle, then leave the thread. Check sentinels and runtime traps. No raw world pointers.
4. Run the shipped C consumer example and `scripts/verify-sdk-runtime.py` native SDK/MCP parity check. Inspect actual state, conserve matter where expected, and distinguish coarse simulation from sparse fine detail. Do not claim complete coupled physics, stable ABI, GPU, persistent full-world streaming or weapon/attack-damage prediction.
5. See `docs/INTEGRATE.md`, `agent/mcp/README.md` and `docs/NATIVE-WORLD-RUNTIME.md`. Use `vloodx-agent lab` only for an optional disposable visual test; use `--allow-pages` only to pair with the official hosted lab.

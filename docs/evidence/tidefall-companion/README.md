# Tidefall companion: native controls and walkable castle

## Real model connection

On Apple Silicon macOS using Blood 0.0.30 and the installed OpenCode 2.7.0:
the isolated OpenCode-hosted free model connected the actual MCP tool but
returned provider error 429, free usage limit reached (no paid fallback).

A separately configured NVIDIA development credential, authorized by the
owner, worked with the official `https://integrate.api.nvidia.com/v1` endpoint
and exact model `nvidia/nvidia/nemotron-3.5-lightning-30b-a3b`. Native Tidefall
MCP connection verification succeeded. The model was asked to start a large
castle by mining and collecting its aimed material. It returned this reviewed
sequence through the real in-game bridge:

```
forward, turn_right, look_down, mine, collect
```

The game acknowledged the complete model receipt and required approval. (This initial bridge proof preceded the paced control queue; later tests verify one movement/work step per world tick.) In the
isolated proof, approval executed the actions, one block entered the
companion's own bag, the human's bag was unchanged, replay was rejected, and
native save/reload preserved the resulting companion inventory. No remote
credentials, player save or raw world data were sent to the model; only the
bounded near-camera and bag observation. A separate direct CLI check also
returned a real `mine, collect` proposal. This is the first model-driven
construction phase, **not** an autonomous model-built castle.

## Deterministic walkable castle replay

The reproducible fixture uses the actual seeded terrain engine with a prepared,
flat 32×32-cell test site and 99 blocks each of stone, brick, concrete, wood and
tile (495 total). This initial stock is explicit QA setup, not harvested
material or resources added to anyone's playthrough. Each of the 451 resulting
construction placements is an ordinary aimed game edit, reached with native
player-controller walking/jumping, with the same reach and collision checks.
The replay moves its camera using mouse-equivalent angles to select a real
support face; no teleporting the body, coordinate placement or bulk terrain
mutation during the build.

- Footprint: 20×18 half-metre cells = 10×9 m.
- Crenellated walls: 2–2.5 m.
- Gate: 1 m wide, open courtyard.
- Stairs: 1 m wide, four half-metre levels to an accessible 2 m terrace.
- 451 blocks placed; occupied count +451 and companion bag −451.
- The 0.56×1.8 m native actor walked out through the gate and returned,
  climbed the stairs and reached +2.0000000018 m.
- The save/reload preserved actor height, remaining bag and occupied cells.
- The first two attempted scripts stopped on real limitations (wall adjacency
  collision and occluded support face). The route was corrected rather than
  bypassing either check.

Actual native Blood frame captures (not generated art):

| Overview, QA framing camera | Gate, actual actor viewpoint | Terrace, actual actor viewpoint |
|---|---|---|
| ![](castle-overview.png) | ![](castle-gate.png) | ![](castle-terrace.png) |

Capture command is documented in the desktop README. No user save was opened
or altered. The rehearsal demonstrates supported native construction and
walkability, not the model's ability to plan and complete all 451 placements
autonomously. The companion currently executes a bounded reviewed sequence
per prompt, one movement/work step per normal game tick; long-horizon planning, richer visual perception, pathfinding and
a rendered humanoid remain separate milestones.

## Shared inventory correction

The v0.8.6 model receipts above are historical evidence from the released
two-bag implementation. The current companion has no independent inventory or
tool unlock: both actors now use the player's single authoritative bag and
quarry pick. The castle fixture now stocks that shared bag, still 495 blocks,
and consumes the same 451 native placements. Old 0.8.6 saves migrate the
material counts once, preserving over-cap inventory without raising the
normal harvesting limit. See the desktop README for migration details.

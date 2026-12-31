# Tidefall on Apple Silicon

The game is written in Blood. It compiles the Vloodx source from the same checkout, the Tidefall controller and the desktop client into one local executable. Blood calls AppKit, Metal, QuartzCore and GameController directly. No Python, pygame, browser, external shader or downloaded art runs in this app. The launcher and build helper are shell scripts.

From examples/voxel-sandbox with Xcode command line tools and [Blood 0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28) on PATH, run

```sh
./desktop/build.sh
./Tidefall.command
```

Alternatively set BLOOD to an absolute compiler path. Rebuild after source changes. The temporary multi-package workspace uses its own lockfile and removes the two member toolchain declarations and the controller’s C export annotations in staging only. The engine repository and reference ABI stay on their existing pin. The bundle is CPU-native and ad-hoc signed for local play. It is not notarized for distribution. Metal is required. Errors do not switch to the reference host.

## Choose a world

The illustrated title uses native Blood drawing routines and two 960 × 540 buffers (about 3.96 MiB together) outside benchmark mode. Intro motion, replay and menu selection do not advance the world. The static scene is composed once, then reused on selection changes. Mouse hit areas and keyboard focus use the same seven rows. Click Replay Intro to watch the 3.24-second opening again.

Press Enter to skip the opening. **Open World** walks a Blood recipe-2 landscape (seed 849, 65.536 km per side, half-metre voxels). The player starts in the middle. A 2 × 2 × 4 window of 16-cell chunks shifts at a three-metre margin. Native page packets remain in memory until Save World writes ~/.tidefall-trail-v1.save. Load Trail restores them. The journal, checkpoint (64 MiB payload limit) and engine page quotas bound exploration. Loading and region switches are synchronous. A distant preview is visual only. Mining, player collision and placement require resident cells. The dry player controller and granular step run at 120 and 30 Hz respectively. Seeded rendering currently lacks cast shadows and this mode has no water or weather.

**Coral Reach** opens the coastal map. Use T for rain and wind, Y for surge, repeat to clear. Hold left on water to disturb it. Space strokes upward and Z dives in the channel. Surface lighting uses Vloodx's bounded reflection and transmission rays with native wave gradients. Water intersections still use grid geometry. A submerged material camera looks through liquid to solids with approximate distance tint. Player drag and buoyancy sample occupied liquid volume one way. Load Coral restores the coastal slot.

 Move with WASD, sprint with Shift, jump with Space and look with the mouse. Hold the left button over a block within six metres to mine. Select materials with 1–9, 0 (road), R (concrete), or the wheel. Right click to build. Holding repeats after 36 player ticks and every 24 ticks thereafter, with a new native pick and collision check each time. Craft a quarry pick with C after collecting two stone and one wood. Alternatively collect quartz at the market, pier and headland. E opens the inventory from play. Select a material with a click, or press E to return. Click the recipe or use C to craft. Quartz is a collectible only. Escape opens the pause menu and releases the mouse. Use arrows and Enter or click. Save World overwrites the single native slot at ~/.tidefall-coral-v1.json. Load World replaces the in-memory session. Quit does not autosave. Reference saves are separate.

Coral Reach is one 48 × 36 × 18 grid at 0.5 m per cell. This coastal map is local and single-player. Collision samples the world one way. The character is not a dynamic rigid body. The world advances at 30 Hz and player movement at 120 Hz. A gap of a second or longer suspends catch-up. Title art is a procedural illustration, separate from game physics. The eleven-slot bar exposes every ordinary placeable material. The last two slots extend the allowed slot index in the save format. Older clients cannot load saves made with road or concrete selected. The outline uses adjacent visible owner IDs from the native render within six metres. It does not expose hidden faces. The GameController path and contact sound cues require device testing.

## Measured local presentation

Run the instrumented application in a foreground Space on an idle desktop.

```sh
open -n -W --env TIDEFALL_BENCH=1 --stderr "$PWD/tidefall.csv" dist/Tidefall.app
```

[Raw M2 run](m2-180.csv), macOS 26.6.2, engine source 5893705, Blood 0.0.28, native CPU release opt 3. One stationary camera, ordinary world ticking, full shading and shadows. Vloodx traces 480 × 270 samples in parallel, including IDs and depth. Blood expands each to 2 × 2 and draws the HUD at 960 × 540. A shared Metal staging buffer blits those pixels and waits for GPU completion. The audit also polls the drawable two submissions behind for up to 60 ms. Normal gameplay does not poll. These measurements are specific to that audit workload.

Numeric rows contain submission index, cumulative player ticks, simulation ns, raster plus HUD ns, transfer plus GPU wait and flush ns, instrumented interval ns, and presentedTime in seconds for submission index minus two. The last two timestamps use tail rows with explicit indices. Zero is unconfirmed. GPU completion alone is not a display receipt.

178 of 180 timestamps were positive. The first two submissions were unconfirmed. Discarding the first 30 submissions leaves 150 consecutive confirmed frames. The 149 display intervals averaged 59.21 frames/s, with a longest gap of 33.33 ms. The median and nearest-rank p95 for the matching submission rows were

| Phase | Median ms | p95 ms |
| --- | ---: | ---: |
| Simulation including frames without a world tick | 0.025 | 0.100 |
| Raster and HUD | 8.782 | 9.567 |
| Transfer, GPU wait and flush | 0.576 | 0.609 |
| Instrumented interval including receipt polling | 16.622 | 16.925 |

This does not establish 120 FPS, normal uninstrumented frame times, moving-camera throughput or whole-engine coverage. The raster and HUD alone exceed 8.33 ms at the median. Keep the same camera, sample count, shading, ID and depth outputs for comparisons.

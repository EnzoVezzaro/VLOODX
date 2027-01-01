# Tidefall on Apple Silicon

The game is written in Blood. It compiles the Vloodx source from the same checkout, the Tidefall controller and the desktop client into one local executable. Blood calls AppKit, Metal, QuartzCore and GameController directly. No Python, pygame, browser, external shader or downloaded art runs in this app. The launcher and build helper are shell scripts.

From examples/voxel-sandbox with Xcode command line tools and [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30) on PATH, run

```sh
./desktop/build.sh
./Tidefall.command
```

Alternatively set BLOOD to an absolute compiler path. Rebuild after source changes. The temporary multi-package workspace uses its own lockfile and removes the two member toolchain declarations and the controller’s C export annotations in staging only. The engine repository and reference ABI stay on their existing pin. The bundle is CPU-native and ad-hoc signed for local play. It is not notarized for distribution. Metal is required. Errors do not switch to the reference host.

## Continuous-water trial (opt-in)

After building, launch the native binary directly on Apple Silicon to try the bounded continuous-liquid model:

```sh
TIDEFALL_CONTINUOUS_WATER=1 ./dist/Tidefall.app/Contents/MacOS/Tidefall
```

This starts a new world with the native particle basin and physical contact-limited soil wetting. G adds a coarse 125 kg source; the model tracks retained mass separately and shows wet soil. T enables the actual bounded rain source and prescribed wind. The continuous trial supports metric heat transfer, phase changes, and a live water admission across eligible adjacent resident regions. The ordinary game remains the default; arbitrary cross-region pressure, general two-way rigid/fluid coupling, and the production frame-rate target remain open. Existing saves restore their saved authority; they are not silently converted. The portable headless replay tests this path on Linux; macOS display performance has not been verified for this revision.

## The Living Isles

Open World starts one seeded Vloodx session. Load Game restores that session from
`~/.tidefall-trail-v1.save`. Escape pauses, Resume returns to play and Save Game
writes the current expedition. Saving is manual. Replaying the intro advances
no physics. Earlier trail saves retain their original terrain and edits. They
do not receive a new spring on top of player construction. Dense-map saves
are neither read nor overwritten.

| Input | Action |
| --- | --- |
| WASD, mouse, Shift | Walk, look, sprint |
| Space, Z | Jump or swim up, dive |
| Hold left, right | Mine or disturb the spring, place |
| 1–9, 0, R, E | Select material, open inventory |
| C, Q | Craft a pick from two stone and one wood, drop the selected block |
| F | Collect a complete mineral/wood fragment group in reach |
| G, H | Pour water on soil; heat exposed vegetation |
| T, Y | Toggle local rain with wind, or pulses on the spring |
| Escape | Pause or return |
| Shift-Command-3 / Shift-Command-4 | macOS screenshot (releases captured pointer without changing the view; click the game once to resume) |
| Control-Command-F / green window button (F11 when not reserved by the OS) | Toggle macOS fullscreen (use Escape to pause before clicking the window button) |

Extended controller input uses the sticks, triggers, shoulders, A to jump
or swim, X to sprint, Y to craft, B to pause, D-pad down to dive and up
to drop. Test physical hardware separately.

The seed spans 65,536 × 65,536 × 256 metres at 0.5 m per cell. A moving
2 × 2 × 4 window of 16³ chunks holds at most 65,536 resident sites.
Distant terrain is a read-only preview. Returning to visited areas uses
the journal, whose cold pages consume memory as exploration proceeds.
The native 480 × 270 visibility pass feeds a 960 × 540 logical display. The window can be resized or enter native fullscreen, with aspect-preserving letterboxing and pointer coordinates mapped back to the same game canvas. The fullscreen shortcut pauses an active expedition without changing camera or physics. Cached
pixels require an unchanged camera and world revision. Region switches
invalidate them. Surface colour can change without rerunning visibility.

## Starting valley

Head toward the water. Try diving under the pier, dropping wood and stone
over the spring, removing the four wheel mounts, or watering the soil beside
the pier. All blocks belong to the same streamed store. Checkpoints carry
the player, inventory, journal, weather timer, wave state and tracked IDs.

* Player motion runs at 120 fixed steps per simulation second. Water overlap
  uses submerged box volume with one-way buoyancy, drag and swimming input.
  The player does not displace parcels. Water is transparent to underwater
  material picks. Placement still requires empty space outside the player.
* The ordinary game updates all resident coarse water at 30 Hz through the
  native engine. Gravity and lateral transfers conserve whole water IDs
  and can follow excavated downhill channels beyond the authored pond.
  Missing regions and physical fragments are not empty destinations.
  The local wave solver still transports zero-sum offsets on the pond surface.
  This is a coarse approximation, not continuous 3D pressure or off-page flow.
* Loose non-grain blocks take one vertical grid step at 10 Hz. Stone and
  other heavy blocks exchange with liquid below. Wood and leaves can rise
  through liquid. This discrete rule does not resolve partial draft or
  continuous acceleration. The wagon is a supported assembly, not a vehicle
  drivetrain. Up to 128 loose parts can be tracked.
* Rain adds moisture to three garden sites. Growth needs moist soil, open
  space and a clear short sun ray. Biomass is external and moisture is a
  gate. Wind shifts a few supported tips. These local rules do not model
  global ecology or atmospheric transport.

## Physical material preview

Mining an ordinary supported material releases physical fragments instead of placing an instant copy in inventory; F is a separate collection action. Soil compaction, retained water, native thermal phases and attached vegetation have bounded material ledgers. Cutting an eligible small dry tree releases oriented wood and leaves, with actual contacts, elastic angular constraints and tensile bond failure. Unsupported combinations are refused rather than passed off as physical interactions. Read the [tested behavior and remaining limitations](../../../docs/TIDEFALL-LIVING-MATTER.md) before interpreting these as a general physics solver.

The headless runner uses the actual game, controller and native renderer, without AppKit/Metal or a Python substitute:

```sh
./desktop/headless.sh /tmp/tidefall-native-proof
```

The replay emits the real PPM frames, physical receipts and timing logs. The desktop presentation and Apple Silicon frame-rate target still need an actual Mac validation.

## Presentation audit

From examples/voxel-sandbox on an idle foreground desktop run

```sh
open -n -W --env TIDEFALL_BENCH=1 --stderr "$PWD/tidefall.csv" dist/Tidefall.app
```

The audit records 180 stationary frames with separate simulation, render,
transfer and presentation timing. Cached stationary frames cannot establish
moving-camera performance. The historical m2-180.csv covers an earlier scene
and is inapplicable to the streamed game. A fixed simulation rate is not FPS.

## Native spring title and review

The title uses a private seed 849 session. Its 67° camera descends toward the pier for the opening. The presentation clock targets 60 Hz. After frame 224 the view is held and only the reflected colour on identified spring water changes over a 24-second loop. There is no simulation step in the title. Open World and Load discard the preview. Pause uses the current expedition’s last visibility buffer. Bench mode skips title allocation.

The 5 s opening uses a lossless packed raster of [the approved SVG](../../../docs/brand/vloodx.svg) in `src/brand.blood`. The original Tidefall letter masks and crest path come from the Living Isles lettering study at `a1c6b8c4`. All drawing is native Blood. No film, Bloodshot executable or external asset cache is required.

Run the shared screen capture on Cloud from the repository root with Blood 0.0.30 on PATH.

```bash
out="$(mktemp -d)"
TIDEFALL_SHORE=1 BLOOD_JOBS=1 bash examples/voxel-sandbox/desktop/headless.sh "$out"
cat "$out/replay.log"
ls -lh "$out"/*.ppm
```

Return the log and 15 lossless 960×540 images. Review at original size and 320×180.

| Capture | Review |
| --- | --- |
| spawn, title-24, title-72 | Compare actual gameplay to the signature and the moving camera. |
| title-158, title-198, title-250 | Check the curl, letter counters and staggered entrance. |
| title-300, title-390, hover, focus | Check the resting view, water motion, midpoint and settled Controls focus. |
| pause, controls-0, controls-1 | Check the frozen world, confirmed save, gameplay and building bindings. |
| items-ready, items-equipped | Check 36 px icons, 84 px inspection view, glass hover, selected wood and consumed ingredients. |

The capture exercises the actual store/load helpers in a fresh directory under the temporary build workspace. It checks serialized expedition equality and zero preview ticks. Inventory uses a separate bag populated through the controller. Require zero unresolved rays in every logged view.

On an Apple Silicon test account run `bash examples/voxel-sandbox/desktop/build.sh` and open the resulting app. Verify skip, replay, all six actions, pause, save, reload, missing save, Controls, Inventory and Quit. Mouse hover, left/right arrows and controller bumpers move inventory focus. Click, Return or A selects. Escape or B cancels. C, Y or the recipe crafts with sufficient stock. Check 16:10 fullscreen, windowed and fractional scaling, letterbox misses, Command capture and returning to play. Measure presentation cadence and compare simulation timing against v0.8.3. Screenshots alone cannot validate input or FPS.


### Native menu review

The title and controls are drawn by Blood, including the private spring backdrop,
logo transition, focus states and material previews. Preview water ripples are
visual presentation in an isolated title scene, not a claim of a simulating
world while the game is paused. The save and expedition state are unchanged.

The native capture tool exercises 15 frames and the title, controls, inventory,
hover, pause and save/load routes. It does not qualify the physical Mac display
frame rate or every input device.

![Native Tidefall title](../../../docs/screenshots/tidefall/native-menu-084.png)

![Native Tidefall inventory](../../../docs/screenshots/tidefall/native-inventory-084.png)

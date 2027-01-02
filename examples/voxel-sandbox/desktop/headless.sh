#!/usr/bin/env bash
# Native gameplay and frame replay without AppKit/Metal presentation.
set -euo pipefail
cd "$(dirname "$0")"
blood=${BLOOD:-blood}
"$blood" --version | grep -q '^blood 0\.0\.30 ' || { echo 'Use Blood 0.0.30' >&2; exit 1; }
root="$(cd ../../.. && pwd)"
out="${1:-$PWD/../dist/headless}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
stage=$(mktemp -d "${TMPDIR:-/tmp}/tidefall-headless.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/"{engine,desktop/src,controller/src}
cp package.lock workspace.blood "$stage/"
sed '/    ffi: Ffi/d' package.blood > "$stage/desktop/package.blood"
sed '/toolchain:/d' "$root/package.blood" > "$stage/engine/package.blood"
sed '/toolchain:/d' ../controller/package.blood > "$stage/controller/package.blood"
cp -R "$root/src" "$stage/engine/"
for source in ../controller/src/*.blood; do
  sed '/^@export("tide_/d' "$source" > "$stage/controller/src/${source##*/}"
done
for f in agents auto_earth game_construction earth_discovery companion companion_qa brand frontier hud interface island items light navigation play play_tests peer_avatar peer_transport peer_game peer_live peer_ui peer_save_worker save spring_title viewport wordmark; do
  cp "src/$f.blood" "$stage/desktop/src/"
done
if [ "${TIDEFALL_DISTRICT_PERF:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/midtown/earth-grid.json"
  cp headless/district_perf.blood "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_TALL_SIGNED_SLAB:-0}" = 1 ]; then
  cp headless/tall_signed_region.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_AUTO_EARTH:-0}" = 1 ]; then
  cp headless/auto_earth_qualification.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_CONSTRUCTION_MESH:-0}" = 1 ]; then
  cp headless/construction_mesh.blood "$stage/desktop/src/main.blood"
  cat headless/parked_game.blood >> "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_CONSTRUCTION_DIRECT:-0}" = 1 ]; then
  cp headless/construction_network.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_CONSTRUCTION_CAPTURE:-0}" = 1 ]; then
  cp headless/construction_overlay.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_EARTH_DISCOVERY:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/manhattan/earth-grid.json"
  cp headless/earth_discovery.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_EARTH_DISPLAY_PLAZA:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/midtown/earth-grid.json"
  cp headless/display_plaza_replay.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_EARTH_IMPORT:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/midtown/earth-grid.json"
  cp headless/earth_district_import_replay.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_EARTH_DISTRICT:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/midtown/earth-grid.json"
  cp headless/showcase_district_replay.blood "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_EARTH_PLAZA:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/midtown/earth-grid.json"
  cp headless/original_plaza_replay.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_EARTH_SEAM:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/midtown/earth-grid.json"
  cp headless/earth_companion_seam_replay.blood "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_EARTH_MIDTOWN:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/midtown/earth-grid.json"
  cp headless/earth_midtown_replay.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_EARTH_LIVE:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/manhattan/earth-grid.json"
  cp headless/earth_live.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_EARTH_COOP:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/manhattan/earth-grid.json"
  cp headless/earth_coop.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_EARTH_CAPTURE:-0}" = 1 ]; then
  export TIDEFALL_EARTH_GRID="$root/data/earth/manhattan/earth-grid.json"
  export TIDEFALL_EARTH_OVERVIEW="$root/data/earth/global/etopo5-overview.json"
  cp headless/earth_replay.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_COMPANION_CASTLE:-0}" = 1 ]; then
  test "${TIDEFALL_CAPTURE:-0}" = 0 && test "${TIDEFALL_SHORE:-0}" = 0 && test "${TIDEFALL_AGENTS_CAPTURE:-0}" = 0 || { echo 'Choose one capture mode' >&2; exit 1; }
  cp headless/companion_castle.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_AGENTS_CAPTURE:-0}" = 1 ]; then
  test "${TIDEFALL_CAPTURE:-0}" = 0 && test "${TIDEFALL_SHORE:-0}" = 0 || { echo 'Choose one capture mode' >&2; exit 1; }
  cp headless/agent_capture.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_SHORE:-0}" = 1 ]; then
  test "${TIDEFALL_CAPTURE:-0}" = 0 || { echo 'Choose one capture mode' >&2; exit 1; }
  mkdir "$stage/test-save"
  test ! -e "$stage/test-save/.tidefall-trail-v1.save"
  export TIDEFALL_CAPTURE_HOME="$(cd "$stage/test-save" && pwd)"
  cp headless/shore.blood "$stage/desktop/src/main.blood"
  sed -n '/^priv fn save_frame(/,/^}/p' headless/replay.blood >> "$stage/desktop/src/main.blood"
elif [ "${TIDEFALL_CAPTURE:-0}" = 1 ]; then
  cp headless/capture.blood "$stage/desktop/src/main.blood"
else
  cp headless/replay.blood "$stage/desktop/src/main.blood"
fi
sed -n '/^priv fn shortcut(/,$p' src/main.blood >> "$stage/desktop/src/main.blood"
cd "$stage"
export BLOOD_JOBS=${BLOOD_JOBS:-2}
"$blood" check isles
if [ "${TIDEFALL_EARTH_DISTRICT:-0}" = 1 ]; then "$blood" test vloodx --engine native -k "Showcase" --timeout 120; fi
if [ "${TIDEFALL_EARTH_IMPORT:-0}" = 1 ]; then
  "$blood" test vloodx --engine native -k "Earth tall" --timeout 240
  "$blood" test vloodx --engine native -k "Earth chart" --timeout 240
  "$blood" test vloodx --engine native -k "Earth natural" --timeout 240
  "$blood" test vloodx --engine native -k "native genesis" --timeout 240
  "$blood" test vloodx --engine native -k "Showcase" --timeout 240
fi
if [ "${TIDEFALL_DISTRICT_PERF:-0}" = 1 ]; then
  "$blood" test vloodx --engine native -k "authored optical cache evicts" --timeout 120
else
  "$blood" test isles tidefall --engine native --timeout 120
fi
"$blood" build isles.main --release --opt 3 -o "$out/tidefall-replay"
cd "$out"
if [ "${TIDEFALL_TALL_SIGNED_SLAB:-0}" != 1 ] && [ "${TIDEFALL_AUTO_EARTH:-0}" != 1 ] && [ "${TIDEFALL_CONSTRUCTION_MESH:-0}" != 1 ] && [ "${TIDEFALL_CONSTRUCTION_DIRECT:-0}" != 1 ] && [ "${TIDEFALL_EARTH_COOP:-0}" != 1 ] && [ "${TIDEFALL_EARTH_LIVE:-0}" != 1 ] && [ "${TIDEFALL_EARTH_DISCOVERY:-0}" != 1 ]; then
  if [ "${TIDEFALL_EARTH_IMPORT:-0}" = 1 ] && [ "$(uname -s)" = Linux ] && [ -x /usr/bin/time ]; then
    /usr/bin/time -f 'IMPORT max_rss_kib=%M' ./tidefall-replay 2>&1 | tee replay.log
  else
    ./tidefall-replay | tee replay.log
  fi
fi

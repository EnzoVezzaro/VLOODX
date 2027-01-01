#!/usr/bin/env bash
# Cloud only. The director requests a small contact pass before final-quality stills.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "${1:?Pass the path to the fresh, pinned Bloodshot checkout}"
mode="${2:-first}"
if [[ "$(git rev-parse HEAD)" != a4ad8321fb685638162e38f2cd6b572f6c2b6d7e ]]; then
    echo "Expected the pinned Bloodshot checkout" >&2
    exit 1
fi
case "$(uname -s)" in
    Linux) export BLOODSHOT_TRACE=cpu ;;
    Darwin) unset BLOODSHOT_TRACE ;;
    *) echo "Use the Linux or Apple Silicon workflow" >&2; exit 1 ;;
esac
film=./target/living_isles
case "$mode" in
    first)
        python3 -B "$here/stage.py" --bloodshot "$PWD"
        ./scripts/bloodshot setup --no-oidn
        ./scripts/bloodshot build living_isles
        ./scripts/bloodshot test --only examples/flagship/living_isles/ --engine vm
        "$film" --lint --json > target/isles-lint.json || { cat target/isles-lint.json >&2; exit 1; }
        ./scripts/bloodshot scout living_isles > target/isles-scout.json
        dest=target/isles-first
        mkdir "$dest"
        export BLOODSHOT_SPP=8
        "$film" --stills "$dest" --layout-size --at f72,f198,f300
        ;;
    detail|motion)
        diff -r "$here/living_isles" src/examples/flagship/living_isles
        test -x "$film" && test -f target/isles-first.complete || exit 1
        dest="target/isles-$mode"
        mkdir "$dest"
        if [[ "$mode" == detail ]]; then
            export BLOODSHOT_SPP=48
            "$film" --stills "$dest" --at f24,f72,f198,f300
        else
            export BLOODSHOT_SPP=8
            "$film" --stills "$dest" --layout-size --at f143,f144,f145,f158,f250,f275,f299,f300,f301,f660,f1020,f1380,f1738,f1739
        fi
        ;;
    *) echo "Expected first, detail or motion" >&2; exit 1 ;;
esac
python3 -B - "$dest" "$mode" <<'PY'
from pathlib import Path
import struct
import sys

count, size = {"first": (3, (960, 540)), "detail": (4, (1920, 1080)),
               "motion": (14, (960, 540))}[sys.argv[2]]
frames = sorted(Path(sys.argv[1]).glob("*.png"))
if len(frames) != count:
    raise SystemExit(f"Expected {count} PNG frames, got {len(frames)}")
for frame in frames:
    with frame.open("rb") as fp:
        header = fp.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", header[16:24]) != size:
        raise SystemExit(f"Unexpected image header or size for {frame}")
    print(frame.name, size)
PY
if [[ "$mode" == first ]]; then touch target/isles-first.complete; fi
printf 'PNG review directory %s/%s\n' "$PWD" "$dest"

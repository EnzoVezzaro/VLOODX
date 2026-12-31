#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "$(uname -sm)" != "Darwin arm64" ]; then
    echo "Native Tidefall requires Apple Silicon macOS." >&2
    exit 2
fi
if [ "$#" -ne 0 ]; then
    echo "Launch without arguments." >&2
    exit 2
fi
app="$PWD/dist/Tidefall.app"
binary="$app/Contents/MacOS/Tidefall"
if [ ! -x "$binary" ] || [ -n "$(find desktop/src controller/src ../../src desktop/package.blood desktop/build.sh -newer "$binary" -print -quit)" ]; then
    ./desktop/build.sh
fi
codesign --verify --strict "$app"
exec open -n "$app"

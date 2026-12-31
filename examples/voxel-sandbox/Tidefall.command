#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "$(uname -sm)" != "Darwin arm64" ]; then
    echo "Native Tidefall requires Apple Silicon macOS. For the legacy benchmark use Tidefall-reference.command." >&2
    exit 2
fi
if [ "$#" -ne 0 ]; then
    echo "Launch without arguments. For legacy flags use Tidefall-reference.command." >&2
    exit 2
fi
app="$PWD/dist/Tidefall.app"
if [ ! -x "$app/Contents/MacOS/Tidefall" ]; then
    ./desktop/build.sh
fi
codesign --verify --strict "$app"
exec open "$app"

#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
case "$(uname -s)" in
    Darwin) lib=libtide.dylib ;;
    Linux) lib=libtide.so ;;
    *) exit 2 ;;
esac
if [ ! -f "$lib" ] || [ controller/src/main.blood -nt "$lib" ] || [ controller/src/field.blood -nt "$lib" ]; then
    ./build-controller.sh
fi
# Optional preinstalled SDK and pygame-ce. Otherwise bootstrap from pinned versions.
if [ -z "${TIDE_SDK:-}" ]; then
    exec ./sdk.sh ./Tidefall.command "$@"
fi
if [ -z "${1:-}" ] || [ "$1" != "--trace" ]; then
    if ! python3 -c 'import pygame' >/dev/null 2>&1; then
        cache="${XDG_CACHE_HOME:-$HOME/.cache}/tidefall/pygame-ce-2.5.9"
        export PYTHONPATH="$cache${PYTHONPATH:+:$PYTHONPATH}"
        python3 -c 'import pygame' >/dev/null 2>&1 || python3 -m pip install --only-binary=:all: --target "$cache" pygame-ce==2.5.9
    fi
fi
exec python3 tidefall.py "$@"

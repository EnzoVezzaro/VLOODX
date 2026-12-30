#!/bin/sh
# Fetch into a fresh private directory. Never load a library from PATH.
set -eu
case "$(uname -s)-$(uname -m)" in
 Darwin-arm64) target=macos-arm64; ext=dylib; digest=1d39f8cc62155aa295817e14301b9e8b7c82f0b3719e2d37cac02d45acf4ec41 ;;
 Linux-x86_64) target=linux-x64; ext=so; digest=5df63017dc4fff4d56717a22e9f8550a772b57c7679d1504ea3433aaa96a48ce ;;
 *) exit 2 ;;
esac
root=vloodx-v0.7.4
file=$root-$target.tar.gz
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
gh release download v0.7.4 -R EnzoVezzaro/VLOODX -D "$dir" -p "$file" -p "$root-SHA256SUMS.txt"
(
 cd "$dir"
 echo "365f1bb3c091529297ef30e46555585b168ada7fb2d544df217e827029b3449f  $root-SHA256SUMS.txt" | shasum -a 256 -c -
 grep -Fx "$digest  $file" "$root-SHA256SUMS.txt" | shasum -a 256 -c -
 tar xf "$file" "$root/lib/libvloodx.$ext" "$root/include/vloodx-sdk.h" "$root/bin/vloodx-mcp"
)
export TIDE_SDK="$dir/$root" PYTHONDONTWRITEBYTECODE=1
"$@"

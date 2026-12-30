#!/bin/sh
# Fetch into a fresh private directory. Never load a library from PATH.
set -eu
case "$(uname -s)-$(uname -m)" in
 Darwin-arm64) target=macos-arm64; ext=dylib; version=v0.8.0; manifest=c5630ef8eb3539dc98944a42480687028edd462f1236890f4008c73060f09544; digest=d80da781e7ea757df9210d6e8ef099739b8f5f41993029a7b61dd8ee2a9d0a70 ;;
 Linux-x86_64) target=linux-x64; ext=so; version=v0.8.1; manifest=9200c43390300d11d5f930738dd48349ef2de3f03d3a26656a0318082478387c; digest=116fe805872e762e5b7e991629058a94b8fff7468c694a1e2831db7d5c9bc5be ;;
 *) exit 2 ;;
esac
root=vloodx-$version
file=$root-$target.tar.gz
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
gh release download "$version" -R EnzoVezzaro/VLOODX -D "$dir" -p "$file" -p "$root-SHA256SUMS.txt"
(
 cd "$dir"
 echo "$manifest  $root-SHA256SUMS.txt" | shasum -a 256 -c -
 grep -Fx "$digest  $file" "$root-SHA256SUMS.txt" | shasum -a 256 -c -
 tar xf "$file" "$root/lib/libvloodx.$ext" "$root/include/vloodx-sdk.h" "$root/bin/vloodx-mcp" "$root/manifest.json"
)
export TIDE_SDK="$dir/$root" PYTHONDONTWRITEBYTECODE=1
"$@"

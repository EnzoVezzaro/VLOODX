#!/usr/bin/env bash
# Fetch only official versioned release assets, verify the published checksum,
# and install into a user-owned versioned directory. Never register MCP silently.
set -euo pipefail
version="${VLOODX_VERSION:-v0.7.4}"
[[ "$version" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Invalid version" >&2; exit 2; }
prefix="${VLOODX_PREFIX:-$HOME/.local}"
case "$(uname -s)-$(uname -m)" in Darwin-arm64) target=macos-arm64;; Linux-x86_64) target=linux-x64;; *) echo "No verified binary for this platform; build from source." >&2; exit 2;; esac
archive="vloodx-$version-$target.tar.gz"; sums="vloodx-$version-SHA256SUMS.txt"
url="https://github.com/EnzoVezzaro/vloodx/releases/download/$version"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
curl --proto '=https' -fL --retry 2 "$url/$archive" -o "$tmp/$archive"
curl --proto '=https' -fL --retry 2 "$url/$sums" -o "$tmp/$sums"
expected=$(awk -v a="$archive" '$2==a {print $1}' "$tmp/$sums")
[[ "$expected" =~ ^[a-fA-F0-9]{64}$ ]] || { echo "Missing checksum" >&2; exit 1; }
if command -v sha256sum >/dev/null; then actual=$(sha256sum "$tmp/$archive" | awk '{print $1}'); else actual=$(shasum -a 256 "$tmp/$archive" | awk '{print $1}'); fi
[[ "$expected" == "$actual" ]] || { echo "Checksum mismatch" >&2; exit 1; }
dest="$prefix/share/vloodx/$version"; mkdir -p "$prefix/share/vloodx" "$prefix/bin"
[[ ! -e "$dest" ]] || { echo "Version already exists: $dest"; exit 1; }
for entry in vloodx vloodx-mcp vloodx-agent; do
 link="$prefix/bin/$entry"
 if [[ -e "$link" || -L "$link" ]]; then
   [[ -L "$link" && "$(readlink "$link")" == "$prefix/share/vloodx/"* ]] || { echo "Refusing to overwrite $link" >&2; exit 1; }
 fi
done
tar -xzf "$tmp/$archive" -C "$tmp"
root="$tmp/vloodx-$version"; test -x "$root/bin/vloodx"; test -x "$root/bin/vloodx-mcp"; test -x "$root/bin/vloodx-agent"
mv "$root" "$dest"
for entry in vloodx vloodx-mcp vloodx-agent; do ln -sfn "$dest/bin/$entry" "$prefix/bin/$entry"; done
"$prefix/bin/vloodx" doctor
printf 'Installed to %s. Add %s/bin to PATH if needed.\n' "$dest" "$prefix"
printf 'For agents: vloodx-agent config  or  vloodx-agent setup codex|claude\n'

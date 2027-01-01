#!/usr/bin/env bash
# Fetch only official versioned release assets, verify checksum, stage and
# validate the packaged native runtime before changing user-local links.
set -euo pipefail
repo="https://github.com/EnzoVezzaro/vloodx"
version="${VLOODX_VERSION:-latest}"
if [[ "$version" == latest ]]; then
 # Vloodx publishes pre-releases, which GitHub's /releases/latest skips.
 # Pick the highest published vX.Y.Z tag instead.
 version=$(curl --proto '=https' -fsSL --max-time 20 -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/EnzoVezzaro/vloodx/releases?per_page=20" | python3 -c 'import json,re,sys
tags=[r["tag_name"] for r in json.load(sys.stdin) if not r.get("draft") and re.fullmatch(r"v\d+\.\d+\.\d+",r.get("tag_name",""))]
if not tags: sys.exit(1)
print(max(tags,key=lambda t:tuple(int(p) for p in t[1:].split("."))))') || { echo "Could not resolve the latest release; set VLOODX_VERSION=vX.Y.Z." >&2; exit 1; }
fi
[[ "$version" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Invalid version" >&2; exit 2; }
prefix="${VLOODX_PREFIX:-$HOME/.local}"
command -v python3 >/dev/null || { echo "Python 3 is required for verified archive extraction." >&2; exit 2; }
case "$(uname -s)-$(uname -m)" in Darwin-arm64) target=macos-arm64;; Linux-x86_64) target=linux-x64;; *) echo "No verified binary for this platform; build from source." >&2; exit 2;; esac
if [[ ( "$version" == v0.8.1 || "$version" == v0.8.2 || "$version" == v0.8.3 ) && "$target" == macos-arm64 ]]; then
 echo "No $version macOS binary. Pin VLOODX_VERSION=v0.8.0 or build from source." >&2
 exit 2
fi
archive="vloodx-$version-$target.tar.gz"; sums="vloodx-$version-SHA256SUMS.txt"
url="$repo/releases/download/$version"
tmp="$(mktemp -d)"
stage="" lock="" dest="" published=0 success=0 changed=0
entries=(vloodx vloodx-mcp vloodx-agent)
old=("" "" "")
cleanup() {
 status=$?
 if [[ "$success" != 1 && "$published" == 1 ]]; then
   for ((i=0;i<changed;i++)); do
     link="$prefix/bin/${entries[i]}"
     if [[ -L "$link" && "$(readlink "$link")" == "$dest/bin/${entries[i]}" ]]; then
       rm -f "$link"
       [[ -z "${old[i]}" ]] || ln -s "${old[i]}" "$link"
     elif [[ ! -e "$link" && ! -L "$link" && -n "${old[i]}" ]]; then
       ln -s "${old[i]}" "$link"
     fi
   done
   rm -rf "$dest"
 fi
 [[ -z "$stage" ]] || rm -rf "$stage"
 [[ -z "$lock" ]] || rmdir "$lock" 2>/dev/null || true
 rm -rf "$tmp"
 exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
curl --proto '=https' -fL --retry 2 "$url/$archive" -o "$tmp/$archive"
curl --proto '=https' -fL --retry 2 "$url/$sums" -o "$tmp/$sums"
expected=$(awk -v a="$archive" '$2==a {print tolower($1)}' "$tmp/$sums")
[[ "$expected" =~ ^[a-f0-9]{64}$ ]] || { echo "Missing or ambiguous checksum" >&2; exit 1; }
if command -v sha256sum >/dev/null; then actual=$(sha256sum "$tmp/$archive" | awk '{print $1}'); else actual=$(shasum -a 256 "$tmp/$archive" | awk '{print $1}'); fi
[[ "$expected" == "$actual" ]] || { echo "Checksum mismatch" >&2; exit 1; }
mkdir -p "$prefix"
prefix="$(cd "$prefix" && pwd -P)"
for dir in "$prefix/share" "$prefix/share/vloodx" "$prefix/bin"; do
 [[ ! -L "$dir" ]] || { echo "Refusing symlinked installation directory: $dir" >&2; exit 1; }
 mkdir -p "$dir"
done
lock="$prefix/share/vloodx/.install-lock"
if ! mkdir "$lock"; then lock=""; echo "Another install is active (or a stale lock exists)." >&2; exit 1; fi
dest="$prefix/share/vloodx/$version"
if [[ -d "$dest" && ! -L "$dest" && -L "$prefix/bin/vloodx" && "$(readlink "$prefix/bin/vloodx")" == "$dest/bin/vloodx" ]]; then
 success=1
 printf 'Vloodx %s is already installed and active in %s.\n' "$version" "$dest"
 exit 0
fi
[[ ! -e "$dest" && ! -L "$dest" ]] || { echo "Version already exists: $dest" >&2; exit 1; }
for i in "${!entries[@]}"; do
 entry="${entries[i]}"
 link="$prefix/bin/$entry"
 if [[ -e "$link" || -L "$link" ]]; then
   [[ -L "$link" ]] || { echo "Refusing to overwrite $link" >&2; exit 1; }
   previous="$(readlink "$link")"
   # Only exact previous versioned links for this command are replaceable.
   rest="${previous#"$prefix/share/vloodx/"}"
   prevver="${rest%/bin/$entry}"
   [[ "$previous" == "$prefix/share/vloodx/$prevver/bin/$entry" && "$prevver" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || {
     echo "Refusing to overwrite unrelated link: $link" >&2; exit 1;
   }
   old[i]="$previous"
 fi
done
stage="$(mktemp -d "$prefix/share/vloodx/.install-stage.XXXXXX")"
# tarfile extraction is deliberately manual: only regular files and directories,
# a single versioned root, no symlink/hardlink/device paths, no duplicate paths.
python3 - "$tmp/$archive" "$stage" "vloodx-$version" <<'PY'
from pathlib import Path, PurePosixPath
import os, shutil, sys, tarfile
archive, target, base = sys.argv[1:]
target = Path(target)
seen = set()
total = 0
with tarfile.open(archive, "r:gz") as bundle:
    for member in bundle:
        name = member.name
        path = PurePosixPath(name)
        if (path.is_absolute() or not path.parts or path.parts[0] != base
                or any(p in {"", ".", ".."} for p in name.rstrip("/").split("/"))
                or "\\" in name or any(ord(c) < 32 for c in name)
                or path in seen or not (member.isdir() or member.isfile())):
            raise SystemExit("Unsafe or duplicate release member: " + repr(name))
        seen.add(path)
        total += member.size
        if len(seen) > 20000 or total > 536870912:
            raise SystemExit("Release archive exceeds extraction bounds")
        out = target.joinpath(*path.parts)
        if member.isdir():
            out.mkdir(parents=True, exist_ok=True)
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            with bundle.extractfile(member) as source, out.open("xb") as dest:
                shutil.copyfileobj(source, dest)
            out.chmod(0o644 | (member.mode & 0o111))
PY
root="$stage/vloodx-$version"
test -x "$root/bin/vloodx"; test -x "$root/bin/vloodx-mcp"; test -x "$root/bin/vloodx-agent"
# Old v0.7.4 assets may lack the additive identity manifest. Every archive,
# old or new, must still execute the native CLI and report the requested version.
python3 - "$root" "${version#v}" "$target" <<'PY'
import json, pathlib, subprocess, sys
root, version, target = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
manifest = root / "manifest.json"
if manifest.exists():
    data = json.loads(manifest.read_text())
    if data.get("version") != version or data.get("target") != target or data.get("abi_version") != 1:
        raise SystemExit("Release identity mismatch")
doctor = json.loads(subprocess.check_output([root / "bin/vloodx", "doctor"], text=True, timeout=20))
if doctor.get("engine") != "vloodx" or doctor.get("version") != version:
    raise SystemExit("Native CLI version mismatch")
PY
mv "$root" "$dest"
published=1
for i in "${!entries[@]}"; do
 entry="${entries[i]}"
 link="$prefix/bin/$entry"
 # Count even a failed replacement so rollback can restore previous links.
 changed=$((i+1))
 ln -sfn "$dest/bin/$entry" "$link"
done
"$prefix/bin/vloodx" doctor
success=1
printf 'Installed to %s. Add %s/bin to PATH if needed.\n' "$dest" "$prefix"
printf 'For agents: vloodx-agent config  or  vloodx-agent setup codex|claude\n'

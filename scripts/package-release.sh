#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
BLOOD=${BLOOD:-blood}
ver=$(sed -n 's/.*version: "\([^"]*\)".*/\1/p' package.blood | head -1)
[[ "$ver" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
case "$(uname -s)-$(uname -m)" in Darwin-arm64) target=macos-arm64; ext=dylib;; Linux-x86_64) target=linux-x64; ext=so;; *) echo "Release target not validated: $(uname -sm)" >&2; exit 2;; esac
"$BLOOD" --version | grep '0.0.26'
mkdir -p build dist
"$BLOOD" build vloodx.main --release -o build/vloodx
"$BLOOD" build vloodx.mcp_server.main --release -o build/vloodx-mcp
BLOOD="$BLOOD" ./scripts/build-sdk.sh
"$BLOOD" build vloodx.lab.main --release -o build/vloodx-lab
python3 scripts/verify-mcp.py
python3 scripts/verify-regionized-world.py
python3 scripts/verify-shallow-host.py
python3 scripts/verify-perspective-host.py
python3 scripts/verify-shallow-hydrostatic-host.py
python3 scripts/verify-sdk-runtime.py
python3 scripts/verify-cli-world.py
python3 scripts/verify-sdk-parallel.py
base="vloodx-v$ver"; stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
root="$stage/$base"
mkdir -p "$root"/{bin,lib,include,build,examples/sdk,examples/cli}
cp build/vloodx build/vloodx-mcp scripts/vloodx-agent scripts/vloodx-agent-config.py "$root/bin/"
cp "build/libvloodx.$ext" "$root/lib/"
cp build/vloodx-sdk.h "$root/include/"
cp build/vloodx-lab "$root/build/"
cp examples/sdk/*.c "$root/examples/sdk/"
cp examples/cli/*.json "$root/examples/cli/"
cp -R docs agent studio benchmarks "$root/"
cp README.md LICENSE THIRD-PARTY-NOTICES.md ROADMAP.md ARCHITECTURE.md "$root/"
find "$root" -type d -name __pycache__ -prune -exec rm -rf {} +
# Do not package unused static-hosted copies of the developer interface.
rm -rf "$root/docs/lab"
printf 'Vloodx %s pre-alpha (%s)\nStart: bin/vloodx doctor\nAgent: bin/vloodx-agent config\nSDK: docs/INTEGRATE.md\nOptional lab: bin/vloodx-agent lab\n' "$ver" "$target" > "$root/START.txt"
python3 - "$root" "$ver" "$target" "$ext" "$("$BLOOD" --version)" "$(git rev-parse HEAD)" <<'PYMANIFEST'
import ctypes as C, json, pathlib, subprocess, sys
root, version, target, ext, blood, commit = sys.argv[1:]
root = pathlib.Path(root)
doctor = json.loads(subprocess.check_output([root/"bin/vloodx", "doctor"], text=True))
assert doctor["version"] == version and doctor["engine"] == "vloodx"
lib = C.CDLL(str(root/"lib"/("libvloodx."+ext)))
lib.blood_thread_enter.restype=C.c_int
lib.vloodx_sdk_version.restype=C.c_uint32
lib.vloodx_sdk_capabilities.restype=C.c_uint64
assert lib.blood_thread_enter()==0
try:
    abi, capabilities=lib.vloodx_sdk_version(),lib.vloodx_sdk_capabilities()
finally:
    lib.blood_thread_leave()
assert abi==1
manifest={"schema":1,"product":"vloodx","version":version,"target":target,"abi_version":abi,
          "capabilities":capabilities,"toolchain":blood,"source_commit":commit,
          "source_dirty":bool(subprocess.check_output(["git","status","--porcelain","--untracked-files=normal"],text=True).strip()),
          "status":"experimental-pre-alpha"}
(root/"manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
PYMANIFEST
archive="dist/$base-$target.tar.gz"
# BSD tar on macOS otherwise writes AppleDouble xattr entries outside the
# declared archive root. The package format deliberately contains only
# regular files/directories, so suppress host metadata at creation.
COPYFILE_DISABLE=1 tar -czf "$archive" -C "$stage" "$base"
python3 - "$archive" <<'PYSUM'
import hashlib,pathlib,sys
archive=pathlib.Path(sys.argv[1])
digest=hashlib.file_digest(archive.open("rb"),"sha256").hexdigest()
archive.with_suffix(archive.suffix+".sha256").write_text(f"{digest}  {archive.name}\n")
PYSUM
python3 scripts/verify-distribution.py "$archive"
echo "Built $archive and per-target checksum; release manifest must combine validated target rows."

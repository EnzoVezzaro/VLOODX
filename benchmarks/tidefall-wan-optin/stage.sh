#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$(cd ../.. && pwd)";stage="${1:?stage required}"
upstream="${BLOOD_QUIC_SOURCE:?exact pinned Blood v0.0.30 checkout required}"
expected=c28f09053cb2fdabfd3bd6ee6aa8222ad3614309
[ "$(git -C "$upstream" rev-parse HEAD)" = "$expected" ] || { echo 'Wrong official Blood source pin' >&2;exit 1; }
mkdir -p "$stage/engine" "$stage/quic-game" "$stage/upstream"
# Archive exact tracked package source. No fetch or installed library changes.
git -C "$upstream" archive "$expected" pkg/quic pkg/tls pkg/verify | tar -xf - -C "$stage/upstream"
# Only staged manifest edges and the qualification-only certificate accessor are changed.
sed -i 's/Dep { name: "tls", caps:/Dep { name: "tls", source: .Path{path:"..\/tls"}, caps:/' "$stage/upstream/pkg/quic/package.blood"
sed -i 's/Dep { name: "verify" }/Dep { name: "verify", source: .Path{path:"..\/verify"} }/' "$stage/upstream/pkg/tls/package.blood"
patch -d "$stage/upstream/pkg/quic" -p1 < quic-peer-cert.patch
sed '/toolchain:/d' "$root/package.blood" > "$stage/engine/package.blood"
cp -R "$root/src" "$stage/engine/"
sed 's/ toolchain:"0.0.30",//;s/name:"quic",source:.Blood/name:"quic",source:.Path{path:"..\/upstream\/pkg\/quic"}/' package.blood > "$stage/quic-game/package.blood"
cp main.blood ice.blood signal.blood ice_port.c signal_port.c wan_policy.c wan_policy.h "$stage/quic-game/"
printf 'Workspace { toolchain:"0.0.30", members:["quic-game","engine","upstream/pkg/quic","upstream/pkg/tls","upstream/pkg/verify"] }\n' > "$stage/workspace.blood"
cp "$root/package.lock" "$stage/"
cd "$stage"
# Fresh CI workspace: populate the exact official lock without changing it.
lock_sha=$(sha256sum package.lock | cut -d' ' -f1)
"${BLOOD:-blood}" pkg fetch
[ "$(sha256sum package.lock | cut -d' ' -f1)" = "$lock_sha" ]
"${BLOOD:-blood}" check tidefall_quic_native --offline

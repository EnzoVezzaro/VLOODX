#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
root="$(cd ../.. && pwd)"
stage="${1:?stage directory required}"
mkdir -p "$stage/"{engine,wan}
sed '/toolchain:/d' "$root/package.blood" > "$stage/engine/package.blood"
cp -R "$root/src" "$stage/engine/"
if [ -f "$stage/engine/src/earth_actor_journal.blood" ]; then
  cmp actor_ledger.blood "$stage/engine/src/earth_actor_journal.blood"
else
  cp actor_ledger.blood "$stage/engine/src/"
fi
sed 's/ toolchain:"0.0.30",//' package.blood > "$stage/wan/package.blood"
cp main.blood encounter.blood ledger_profile.blood gossip.blood overlay.blood "$stage/wan/"
printf 'Workspace { toolchain:"0.0.30", members:["wan","engine"] }\n' > "$stage/workspace.blood"
cp "$root/package.lock" "$stage/"
cd "$stage"
"${BLOOD:-blood}" check tidefall_wan

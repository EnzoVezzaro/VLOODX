#!/usr/bin/env bash
# Run the native load entry with exactly the protocol helpers from main.blood,
# without compiling the separate engine-physics encounter fixture.
set -euo pipefail
cd "$(dirname "$0")"
stage="${1:?stage directory required}"
mkdir -p "$stage"
sed '/^priv fn run(args:/,$d' main.blood > "$stage/main.blood"
cat >> "$stage/main.blood" <<'BLOOD'
pub fn main()->u8 needs {std.sys.Net,std.sys.Stdio,std.sys.Random,std.sys.Env} {
    provide {std.tasks.PoolTasks} {load_run(std.os.args())}
}
BLOOD
cp load.blood "$stage/"
cat > "$stage/package.blood" <<'BLOOD'
Package {name:"tidefall_wan",entry:"tidefall_wan.main",toolchain:"0.0.30",caps:[.Stdio,.Net,.Random,.Env,.Scheduler]}
BLOOD
cd "$stage"
"${BLOOD:-blood}" check
"${BLOOD:-blood}" build --release -o "${2:-$stage/tidefall-wan-load}"

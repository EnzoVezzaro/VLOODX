#!/bin/sh
set -eu
cd "$(dirname "$0")/controller"
case "$(uname -s)" in
 Darwin) suffix=dylib ;;
 Linux) suffix=so ;;
 *) exit 2 ;;
esac
blood --version | grep -F 'blood 0.0.26 '
BLOOD_JOBS=1 blood build tidefall.main --emit cdylib --release --emit-header ../controller.h -o "../libtide.$suffix"

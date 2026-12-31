#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
BLOOD=${BLOOD:-blood}
mkdir -p build
case "$(uname -s)" in
 Darwin) lib=build/libvloodx.dylib; rpath='@loader_path';;
 Linux) lib=build/libvloodx.so; rpath='$ORIGIN';;
 *) echo "SDK build not validated on this host." >&2; exit 2;;
esac
"$BLOOD" build vloodx.sdk.main --release --emit cdylib --emit-header build/vloodx-sdk.h -o "$lib"
"${CC:-clang}" -std=c11 -Wall -Wextra -Werror -Ibuild examples/sdk/native_consumer.c -Lbuild -lvloodx "-Wl,-rpath,$rpath" -o build/sdk-consumer
build/sdk-consumer

"${CC:-clang}" -std=c11 -Wall -Wextra -Werror -Ibuild examples/sdk/constrained_consumer.c -Lbuild -lvloodx "-Wl,-rpath,$rpath" -o build/sdk-constrained-consumer
build/sdk-constrained-consumer

"${CC:-clang}" -std=c11 -Wall -Wextra -Werror -Ibuild examples/sdk/medium_contact_consumer.c -Lbuild -lvloodx "-Wl,-rpath,$rpath" -o build/sdk-medium-contact-consumer
build/sdk-medium-contact-consumer

"${CC:-clang}" -std=c11 -Wall -Wextra -Werror -Ibuild examples/sdk/perspective_consumer.c -Lbuild -lvloodx "-Wl,-rpath,$rpath" -o build/sdk-perspective-consumer
build/sdk-perspective-consumer

"${CC:-clang}" -std=c11 -Wall -Wextra -Werror -Ibuild examples/sdk/seeded_consumer.c -Lbuild -lvloodx "-Wl,-rpath,$rpath" -o build/sdk-seeded-consumer
build/sdk-seeded-consumer

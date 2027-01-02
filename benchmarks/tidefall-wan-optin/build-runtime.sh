#!/usr/bin/env bash
# DRAFT: build on approved ubuntu-24.04 x64 standard runner, not Cloud binary.
# No STUN or gameplay calls. Downloads only pinned public official sources.
set -euo pipefail
[ "${TIDEFALL_RUNTIME_BUILD_APPROVED:-}" = BUILD_PINNED_PUBLIC_RELEASES ] || { echo 'Runtime build approval not supplied'; exit 2; }
cd "$(dirname "$0")";script_dir="$PWD"
out="${1:?new private bundle directory}";mkdir -p "$out";out="$(cd "$out" && pwd)";test ! -e "$out/tidefall-wan"
work="$(mktemp -d)";trap 'rm -rf "$work"' EXIT
prefix="$work/prefix";mkdir -p "$prefix" "$out/lib" "$out/licenses"
# On ubuntu-24.04 x86-64 require standard system ABI; no fallback install.
[ "$(uname -m)" = x86_64 ]; command -v clang >/dev/null; command -v perl >/dev/null;command -v make >/dev/null;command -v pkg-config >/dev/null
python3 -c 'import ctypes; ctypes.CDLL("libnice.so.10"); ctypes.CDLL("libsodium.so.23")'
blood --version | grep -F 'blood 0.0.30 (#b47e811c,'
[ "$(git -C "${BLOOD_QUIC_SOURCE:?official pinned Blood checkout}" rev-parse HEAD)" = c28f09053cb2fdabfd3bd6ee6aa8222ad3614309 ]
[ "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" -ge 2097152 ]
cd "$work"
curl --proto '=https' --tlsv1.2 -fsSL --max-time 90 -o openssl.tar.gz https://github.com/openssl/openssl/releases/download/openssl-3.5.10/openssl-3.5.10.tar.gz
printf '809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03  openssl.tar.gz\n' | sha256sum -c -
curl --proto '=https' --tlsv1.2 -fsSL --max-time 90 -o ngtcp2.tar.xz https://github.com/ngtcp2/ngtcp2/releases/download/v1.25.0/ngtcp2-1.25.0.tar.xz
printf '2a34d2484ba17847a5d11965704e9dd0fac4c6d8efc75ffe1ec7de66d8c6b6fb  ngtcp2.tar.xz\n' | sha256sum -c -
tar -xzf openssl.tar.gz;tar -xJf ngtcp2.tar.xz
(cd openssl-3.5.10; ./Configure linux-x86_64 shared no-tests --prefix="$prefix" --libdir=lib;make -j2 build_sw;make install_sw)
export PKG_CONFIG_PATH="$prefix/lib/pkgconfig" LD_LIBRARY_PATH="$prefix/lib" CPPFLAGS="-I$prefix/include" LDFLAGS="-L$prefix/lib"
(cd ngtcp2-1.25.0; ./configure --prefix="$prefix" --enable-lib-only --with-openssl --without-gnutls --disable-static; make -j2;make install)
pkg-config --modversion openssl libngtcp2 libngtcp2_crypto_ossl
# Explicit compiler wrapper supplies exact prefix, not system OpenSSL 3.0.
cat > "$work/blood-cc" <<WRAP
#!/usr/bin/env bash
exec clang -I'$prefix/include' -L'$prefix/lib' "\$@"
WRAP
chmod 700 "$work/blood-cc"
BLOOD_JOBS=1 BLOOD_CC="$work/blood-cc" bash "$script_dir/stage.sh" "$work/stage"
(cd "$work/stage"; BLOOD_JOBS=1 BLOOD_CC="$work/blood-cc" blood build tidefall_quic_native.main --release --opt 2 -o "$out/tidefall-wan")
for name in libssl.so.3 libcrypto.so.3 libngtcp2.so.16 libngtcp2_crypto_ossl.so.0; do cp -L "$prefix/lib/$name" "$out/lib/$name";done
cp "$work/openssl-3.5.10/LICENSE.txt" "$out/licenses/OpenSSL-LICENSE.txt"
cp "$work/ngtcp2-1.25.0/COPYING" "$out/licenses/ngtcp2-COPYING.txt"
# System libnice/libsodium remain system packages; no copying system libs from Cloud.
(cd "$out"; sha256sum tidefall-wan lib/* licenses/* > manifest.sha256;sha256sum -c manifest.sha256; LD_LIBRARY_PATH="$out/lib" ldd tidefall-wan | tee dependencies.txt; ! grep -q 'not found' dependencies.txt)
# No WAN execution: build artifact needs independent local loopback qualification before approval.

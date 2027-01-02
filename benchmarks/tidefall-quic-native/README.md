# Native Tidefall payload over verified QUIC (local qualification)

Two independent native peers share the same measured Earth chart, each with its own identity and local durable signed game record. One peer listens on **loopback only**; that peer is not a central world server. The caller obtains the listener actor's public key out-of-band in the fixture (the previously verified signed address-discovery path is a separate test). OpenSSL verifies a disposable CA and hostname; ALPN must match. A reciprocal actor-key-signed challenge binds both endpoint identities and the scoped region. Reliable bidi streams carry signed native root and construction events with monotonic session cursors; expendable signed pose datagrams use RFC 9221. The native ledger reconciles conflicting source roots and the signed overlay, certifies the same physical+construction digest, and persists independently before positive acknowledgment. This is a connected local proof, not real Internet multiplayer or globally exclusive partition consensus.

Transport dependency: official Blood v0.0.30 source commit `c28f09053cb2fdabfd3bd6ee6aa8222ad3614309`, `pkg/quic` uses its explicit narrow C shim with `libngtcp2` / `libngtcp2_crypto_ossl` and OpenSSL. The Vloodx physics, signed records and game ledger are native Blood; networking uses established native library FFI, so the entire dependency graph is **not pure Blood**. Upstream pure-Blood `pkg/tls` is explicitly pre-alpha/unaudited and is not the production TLS record implementation here; `pkg/quic` uses only its reference-name parser while OpenSSL performs TLS verification. The actor signatures still use Blood's existing std.crypto implementation, whose unaudited status remains a production gate; independent cross-provider parity is not an audit.

No package download, library install, public listener or port forwarding is performed. Stage from an already present exact official source checkout and existing native libraries (tested local dependency setup ngtcp2 1.25.0, OpenSSL 3.5.10). For Linux qualification:

```sh
BLOOD_QUIC_SOURCE=/path/to/exact/blood BLOOD=/path/to/blood BLOOD_JOBS=1 \
  bash benchmarks/tidefall-quic-native/stage.sh /tmp/tidefall-quic-native-stage
(cd /tmp/tidefall-quic-native-stage && BLOOD_JOBS=1 BLOOD_CC=/path/to/existing-quic-cc-wrapper \
  /path/to/blood build tidefall_quic_native.main --release --opt 2 -o /tmp/tidefall-quic-native)
LD_LIBRARY_PATH=/path/to/existing/ngtcp2/lib \
  python benchmarks/tidefall-quic-native/test.py /tmp/tidefall-quic-native /path/to/earth-grid.json
```

The test deliberately suppresses selected pose echoes at the application layer; it does not claim to simulate real UDP packet loss. No public reachability, ICE/STUN or symmetric-NAT behavior is tested. Public deployment still needs a verified reachable peer-owned bootstrap, address classification/consent, secure NAT traversal, resource/admission limits, vetted actor crypto, and genuinely distinct networks. Direct failure must be visible; no silent relay or central world service.

## Measured native result

The isolated Linux run completed successfully with the exact official package
and preinstalled native dependencies. Two independent processes completed
five reliable signed exchanges; five signed pose sends yielded three echoes,
with two intentionally suppressed by the application. Both native stores
persisted the same digest, including one active and one unfunded conflicting
claim, 8,192 conserved units, and one retained token. Wrong CA, wrong hostname,
and wrong actor all failed without leaving a committed game state. See
`receipt.jsonl` for the native measurements.

The measured handshake was 22.26 ms. The five reliable round trips had median
2.08 ms and maximum 87.51 ms; five samples do not establish meaningful
tail-latency estimates. These are local loopback measurements, not an Internet
network benchmark.

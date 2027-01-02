# Combined ICE→QUIC direct loopback qualification

Only an isolated Linux fixture. Preserve exact `tidefall-quic-native` signed gameplay records, actor challenge, scope, canonical conservation and durable stores. The port uses existing system `libnice.so.10` through public opaque ABI dynamically linked (no headers installed; no custom cryptography). For production replace this manually declared ABI with pinned headers/package and reviewed integration. No paid dependencies, no external service, no public bind. ICE UDP host-only loopback, regular nomination, consent freshness enabled, UPnP disabled. Fixed 64 datagram queue (2048B max), fail closed overflow/nonready/tuple change, exact nominated socket retained by libnice; no QUIC `Client.connect` or `Server.bind` calls. The native Blood `Connection` sans-I/O API consumes/produces packets through the same selected socket. Trusted harness exchanges only SDP offers via local files; not a production signed encrypted signaling channel. The previous QUIC fixture's disposable CA/SAN and actor challenge are reused, not yet a pinned actor-specific TLS trust bootstrap.

Build by staging `main.blood`, `ice.blood`, `ice_port.c`, `package.blood` as `quic-game` in the exact prior isolated `tidefall-quic-native-stage` layout (engine + upstream pinned Blood c28f0905 pkg/quic/tls/verify). Change only staged dependency path from `.Blood` to the archived `../upstream/pkg/quic`; use original staging script for exact upstream sources. `blood check tidefall_quic_native --offline`. Native build release only with >=2GiB available; BLOOD_JOBS=1 and existing compiler wrapper/libs. Then run `LD_LIBRARY_PATH=<ngtcp2/OpenSSL prefix lib> python test.py <native binary> <earth-grid.json>`. Negative scenarios test wrong ICE password, wrong TLS CA/SAN and actor identity, no durable world state. Positive checks exact digest, conflict conservation and independent stores. The C-only probe independently exercises exact bridge ABI using two loopback connections in one Python process; `cc -std=c11 -shared -fPIC -O2 ice_port.c -ldl -o libice_port_probe.so; python probe.py ./libice_port_probe.so`. This does not qualify NAT or Internet connectivity. Namespace networking denied by host. No production changes.

## Native measured result

Two independent native clients retained the exact selected UDP candidate pair
(no QUIC socket rebind), exchanging five reliable signed game records and
three of five signed pose echoes (two application-level suppressions).
The address-only local signaling was 306 bytes, no world data. The
independent durable stores matched the canonical physical/construction
digest. Wrong ICE credentials, wrong CA, wrong hostname and wrong actor
left no committed game state. See `receipt.json`.

The post-ICE TLS handshake took 40.84 ms and the five reliable exchanges
had median 7.08 ms, maximum 45.78 ms. This is loopback and five samples,
not an Internet RTT or production-security audit. The native engine and
ledger are Blood; the isolated C FFI bridge uses installed libnice and
official Blood QUIC's ngtcp2/OpenSSL transport dependency.

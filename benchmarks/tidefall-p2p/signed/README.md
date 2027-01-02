# Signed incremental region sync: restart experiment

Two separate native Blood 0.0.30 programs own independent local files and exchange signed, bounded request/response envelopes over localhost TCP. Each request includes the peer's durable cursor. Both processes exit after each encounter; the next pair reloads its previous peer file. No game integration or external network is used.

```sh
blood build tidefall_p2p_signed.main --release -o signed-peer
python3 repeat.py
```

The eight independent runs (24 pairs of restarted processes) produced matching canonical digests on both peers. The native test rejects altered payload/signature, wrong sender, recipient and encounter. The runner checks unchanged file hashes on no-op encounters and changed hashes after updates.

| Encounter | Unique fixture claims | Wire bytes each direction | Client median | p95 (8 samples) |
|---|---:|---:|---:|---:|
| Initial 1,024 claims each | 1,792 | 8,448 | 1.436 ms | 1.787 ms |
| Restart, no new claims | 1,792 | 256 | 0.977 ms | 1.994 ms |
| Restart, 16 new claims each | 1,820 | 384 | 1.073 ms | 4.734 ms |

Timing starts after TCP connect; includes the signed two-way exchange, reload and atomic file replacement if changed. It excludes process startup, TCP connect and WAN latency. This is a small local fixture, not a production benchmark of a planetary database or its physical transactions.

Ed25519 keys are fixed public test identities, not real identities. Encounter IDs are deterministic test counters, not securely negotiated nonces; replay resistance across restarts is not yet production-safe. The disk checksum detects accidental corruption but does not authenticate storage; temp-file rename is atomic under normal operation, not evidence of fsync or power-loss durability. No encryption, secure key provisioning, ownership consensus, NAT traversal, adversarial peer protection or actual Vloodx conservation validation is claimed. The next production milestone needs those guarantees and actual world transactions, not merely canonical fixture claims.

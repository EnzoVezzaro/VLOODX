# Sparse voxel benchmarks — independent artifact verification

2026-12-29. GitHub-hosted Linux x86-64, Blood 0.0.26 and Rust 1.101.0; five fresh-world repetitions per implementation. These are scalar kernel comparisons, not complete engine benchmarks. The two runs use distinct shared runner environments and must not be pooled into a single speedup.

## CI run 52523133796 (Azure)

- [Raw artifact and workflow](https://github.com/EnzoVezzaro/VLOODX/actions/runs/52523133796)
- Commit: `10bfe5320767ee9ef763d9beadfcb3f604d22e00`
- Host: `Linux-7.0.0-1020-azure-x86_64-with-glibc2.39`
- Independent check: all 20 sample records, final-state parity, medians and RSS matched the published comparison JSON.

| Sparse storage | Blood (ms) | Rust (ms) |
|---|---:|---:|
| Build/fill | 11.177 | 17.000 |
| 500,000 reads | 5.785 | 3.568 |
| 50,000 edits | 8.801 | 4.727 |
| Full scan | 8.080 | 5.288 |

Peak RSS: Blood 27,596 KiB; Rust 26,676 KiB.

| Granular solver | Blood (ms) | Rust (ms) |
|---|---:|---:|
| Median step | 1.022 | 1.042 |
| p95 step | 1.062 | 1.078 |
| p99 step | 1.077 | 1.156 |
| 100 ticks | 102.564 | 104.518 |

Peak RSS: Blood 3,096 KiB; Rust 3,544 KiB.

Artifact SHA-256:

- `blood-granular-rss-kb`: `446aa1680db78e8013564375cf4e484216d85c275ab62cb9e088c0968e7fec41`
- `blood-granular.json`: `668947c7601c44f3b65a567974266d9bff6011d11efed936d35b6640c303546e`
- `blood-sparse-rss-kb`: `c375b6ce02698f39cdc78d725c6432b1469bce24555c97e78d09b51b2ad2398d`
- `blood-sparse.json`: `4b7a699f78ef36102a8b5c23d33d509e20bbec871fbd2a28a8f06c29e79f50cf`
- `comparison.json`: `c11b8c4ec8219201ae8a5952ab9f2b8e3b05ea0d03e255c041a63a5f22be28c1`
- `granular-comparison.json`: `8496de155a172e4e598fd19529e9ad3b4a5f64a2939992dd8cc51df264636887`
- `rust-granular-rss-kb`: `260d4afb8b4437b739d3864c951f44b9f7f45d74a5adf1c0047ac28c175ab9ae`
- `rust-granular.json`: `94ddd7614b4966d432accb8724ace6a81c6e6a8b10a77a1c8164fc1e2e04304d`
- `rust-sparse-rss-kb`: `73d442bf3d52cc69eb9cfb49f4ba4555cafd38053599b9b317ddc509415481d6`
- `rust-sparse.json`: `2d5183d315e9527d796a30987e51d3e2243355c03ceedd252b927b4e91c56c4d`

## CI run 52523365888 (AWS)

- [Raw artifact and workflow](https://github.com/EnzoVezzaro/VLOODX/actions/runs/52523365888)
- Commit: `62752b3970270d3d8781cdfb649696889668312b`
- Host: `Linux-7.0.0-1018-aws-x86_64-with-glibc2.39`
- Independent check: all 20 sample records, final-state parity, medians and RSS matched the published comparison JSON.

| Sparse storage | Blood (ms) | Rust (ms) |
|---|---:|---:|
| Build/fill | 8.611 | 14.570 |
| 500,000 reads | 3.043 | 1.529 |
| 50,000 edits | 5.805 | 3.467 |
| Full scan | 6.230 | 5.128 |

Peak RSS: Blood 27,724 KiB; Rust 26,756 KiB.

| Granular solver | Blood (ms) | Rust (ms) |
|---|---:|---:|
| Median step | 0.598 | 0.703 |
| p95 step | 0.620 | 0.724 |
| p99 step | 0.644 | 0.785 |
| 100 ticks | 59.935 | 70.680 |

Peak RSS: Blood 3,144 KiB; Rust 3,740 KiB.

Artifact SHA-256:

- `blood-granular-rss-kb`: `dc792935a13aa314dfe53fca3d073af074856524436cd2bb6b0dafcaf62c5df1`
- `blood-granular.json`: `c137bfb21ed59039b575ae3e2afdd90f78d4d4f4e5d29f79c704426d26bb98cb`
- `blood-sparse-rss-kb`: `544eaabc69c74a60b1c7d96727d74e0336446f60770ce6da42b5748b880e3a00`
- `blood-sparse.json`: `af60fe263b3554617a53201c772ecba7e6b92b253b8602fd343cf609bc34e413`
- `comparison.json`: `a2971916b0be131ced364f8bafa887f5230968828f1d01aa07561ae6296b2eeb`
- `granular-comparison.json`: `f79b7ebe71864ac5712f89ba73c50824c47c529943ecbdbce0ea7bdcbb73f88e`
- `rust-granular-rss-kb`: `461495a28c7dbafd68a5d572935def4abaac4ec16813c779c14881f8bb357f0e`
- `rust-granular.json`: `668c86d9caa6c47e82b72c2f07344e525d9552b11c1e57598dee906a1ec44fbc`
- `rust-sparse-rss-kb`: `9347ce9564ff2479a176121ff8424763ce776f26746459631a1c90c68c029042`
- `rust-sparse.json`: `9c5a1d6c27e228cbc200dbc093687c0c9f65c0143ad1a939d357e4b8f7657491`

## Interpretation

Both runs reproduce matching deterministic final states. Blood builds the sparse fixture faster and is competitive in the small granular step; Rust wins reads, edits and scans. Neither run measures the live renderer, full-world simulation, fluid/thermal coupling, GPU, or an engine such as Godot or Luanti. Current sparse storage and scheduler integration into the authoritative live world must be tested separately, including seam transfer, support wake, conservation, stable identity, dirty chunk invalidation and rendering. No general language superiority is implied.

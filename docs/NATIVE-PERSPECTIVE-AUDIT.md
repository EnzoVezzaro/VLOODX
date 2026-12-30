# Native perspective render audit (P0a)

Opt-in, read-only diagnostic over the actual ordinary native Blood perspective, including linked visual fine occupancy. It does not render an alternate world, change the existing render or pick API, accelerate a frame, or assert scene aesthetic quality. No new capability bit or MCP/CLI operation is introduced in this tranche. The additive SDK export is present in the generated header from this source; released v0.8.0 binaries do not contain it.

## Native entry

`vloodx.voxel.perspective_audit_words(w, view, words, receipt, repeat, geometry_budget)` accepts borrowed immutable exact-length five-word pixels and the native receipt. The optional repeat buffer is either empty or the same exact length. Each pixel is RGB24, full owner64, material, axial f64 bits, radial f64 bits. Geometry budget is a maximum 0..width×height; no second frame is allocated. All pixels are scanned for coherence and optional repeat equality; geometry checks use the actual native unindexed lattice selector and native live phase/pigment/shadows, not the compact occupancy accelerated path. For a partial budget, prioritize center and distinct corners, then deterministic uniform interior candidates without duplicating anchors. The actual checked count may be smaller than budget. Public native pick is independently compared at the selected anchors only (explicit count); no claim of exhaustive pick on a full frame.

Status values: 0 unsupported authority; 1 fail; 2 incomplete (one or more required exhaustive geometry/repeat checks were not evaluated); 3 pass (complete shape/receipt/coherence, every geometry sample exactly matches, and every supplied repeat sample matches; no error). No skipped required check counts as pass. A caller-provided repeat establishes equality of supplied buffers, not independent production or cryptographic provenance. Whole-buffer coherence validates RGB24, miss sentinel, supported material, ordinary nonzero owner, finite nonnegative depth words, axial clip and radial maximum; signed zero is admitted as zero but exact reference comparison retains its bits. Unowned linked paint is valid. Partial audit does not authenticate unprobed ownership, phase or radial/axial correspondence. Exact reference comparison includes RGB from the actual phase and selected cell, not a separate phase plane. Camera/pick normal and point are not packed in the five-word buffer. The audit itself does not establish full historical state authenticity; integration tests verify no owning state changes.

## Additive C entry (generated native SDK header)

`vloodx_world_perspective_audit(handle, width, height, camera[12], camera_len, flags, words, words_len, metadata, metadata_len, repeat, repeat_len, geometry_budget, report, report_len)` returns 18 when a report is written, or 0 if invalid camera/flags, report/metadata shape or owning thread handle rejects transport. On return 0 no report writes are made. Metadata length must be exactly five (render width,height,tick,visible,workers); report capacity at least 18. Required report words and input buffers must be disjoint, valid caller-owned storage. No retained pointers, callbacks, world lease mutation, state writes or report tail writes. The ordinary registered native thread owns the World. A valid camera on an unsupported World returns an explicit status 0 report; malformed frame or repeat lengths report status 1 without reading either pixel slice. Invalid budget/receipt also stops before reading.

Report word offsets, fixed schema 1:

| Offset | Meaning |
|---:|---|
| 0 | report schema (1) |
| 1 | status (0 unsupported / 1 fail / 2 incomplete / 3 pass) |
| 2 | error mask |
| 3–6 | width, height, authoritative tick, total pixels (0 until valid camera) |
| 7–9 | scanned pixels, observed visible pixels, observed unowned hits |
| 10–12 | requested geometry budget, checked pixels, mismatching pixels |
| 13–14 | repeat checked and mismatching pixels |
| 15–16 | actual native public pick probes and mismatches |
| 17 | first bad pixel index, or UINT64_MAX if none / no pixel-specific error |

Error mask: 1 unsupported; 2 invalid native camera; 4 frame/repeat length or budget; 8 receipt; 16 RGB24; 32 miss sentinel; 64 material/ordinary owner; 128 nonfinite/negative/out-of-range depth; 256 repeat word mismatch; 512 unindexed geometry/phase/color/depth mismatch; 1024 pick mismatch; 2048 visible-count receipt mismatch. Multiple per-pixel errors OR together. Transport failure (return 0) and an explicit unsupported audit report are different. Keep this audit outside production frame timing. Full HD exhaustive geometry costs another read-only ray traversal; a sampled receipt is intentionally incomplete.

## Acceptance assets

Four native tests use actual ordinary ice, linked gap/unowned paint, real wet spillway/coast and malformed inputs. `scripts/verify-perspective-audit.py` calls the generated C library: independent exact-sized and oversized render, exhaustive small audits, FHD sampled audits, same actual state/clock, repeat mismatch, NaN, invalid receipt/shape, insufficient report/tail, unsupported authority and wrong registered thread. Existing `scripts/verify-perspective-host.py` remains unchanged and verifies C/MCP/CLI pixel, pick, ownership, structural rejection and sentinels. For large coast where native checkpoint isn't supported, actual material plane, occupied stable IDs and owning contract are compared; no full checkpoint claim. For linked native fixture inspect actual fine material/grain IDs and solver statistics rather than invent a checkpoint.

Geometry acceleration and new beauty modes are separate experiments and are not part of this diagnostic. No FPS or performance claim.


## Actual P0a qualification

Exact implementation base 8eda1367db323e0be6e712a37ed5449eaab466a3, pinned Blood 0.0.26 Linux x86-64, actual native 8-worker provider. Native check and lint exit0, focused audit 4/4, full release 575/575. Generated native C SDK consumers passed, and existing C/MCP/CLI perspective host passed all 15 numerical fixtures and 80 paired structural rejections. The new actual C audit script is registered in ordinary validation.

| Actual native fixture | Full pixels scanned and repeat compared | Unindexed geometry checks | Public pick probes | Audit status |
|---|---:|---:|---:|---|
| Ordinary 33×33 | 1,089 | 1,089 | 5 | PASS |
| Native spillway scene17 65×33, two physical ticks | 2,145 | 2,145 | 5 | PASS |
| Native coast scene12 65×33 | 2,145 | 2,145 | 5 | PASS |
| Native spillway scene17 1920×1080 | 2,073,600 | 257 | 5 | INCOMPLETE |
| Native coast scene12 1920×1080 | 2,073,600 | 257 | 5 | INCOMPLETE |

All five words and receipt metadata matched actual direct and independent oversized output. Zero observed unindexed or public pick mismatch. Sampled FHD audits are explicitly **incomplete**, even with full repeat comparison. Actual native FHD word SHA256 wet `c53e95210875337397ed5a7ba54f9af9be6d60b1948ac1d68ba4031ec9f2bef2`; coast `6dcb72506aac3dad19cdded6712bea1c9c69675150079b913fedcf811310068b`. Actual state receipts unchanged, malformed buffers/metadata/flags/lease/thread and unsupported authority fail closed, report tail unchanged. Linked fine gap and actual unowned paint pass native exhaustive checks; actual fine material/grain IDs and stats unchanged. There is no owning checkpoint claim for linked or large coast. No throughput measurements or acceleration claim.

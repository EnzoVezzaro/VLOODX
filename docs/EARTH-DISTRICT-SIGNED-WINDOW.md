# Owner-opt-in prebuilt district commitment (QA only)

Status: source-only qualification. Not a shared-world admission.

A small chunk window (1–64 16³ cells) is committed by an explicitly trusted
owner's Ed25519 public key. The signed body binds the existing Earth world and
grid hash, height, vertical base, versioned authored district record, exact
window, leaf count and Merkle root. Each leaf commits the global chunk
coordinate, all physical material bytes and all authored finish bytes with
separate domain-framed hashes. The verifier checks the signature against a
pinned expected owner, explicit prebuilt opt-in and the local chart. Each chunk
proof needs at most six siblings. It is also regenerated from the local
versioned recipe and measured chart, not accepted as arbitrary peer data.

The verified API exposes resident, natural coordinate identity read-only.
It refuses wrong owners/worlds/roots/positions/recipes, out-of-window
coordinates, edited/removed or same-material replacement cells. An immutable
prebuilt genesis is not credited to a player, does not grant stock, and never
overwrites or restores an edited cell.

This bounded protocol certifies a window, not the full district. The production
shared world still rejects imported regions. The next integration must define
the canonical owner/trust policy and conflict rules across neighboring
manifest windows, then version the existing signed construction journal for
tall coordinates and ordinary physical identity/stock rules. A signature
authenticates a publisher; it does not by itself make a constructed area valid
or authorize public admission. All ordinary lease/disconnect behavior remains
unchanged.

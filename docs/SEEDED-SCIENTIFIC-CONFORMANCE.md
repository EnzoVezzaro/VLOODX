# Seeded native scientific conformance

The standalone external client in [scripts/verify-scientific-properties.py](../scripts/verify-scientific-properties.py) drives the **actual native product MCP binary**. It imports only Python standard-library modules, launches isolated native processes, and uses no web runtime or alternate solver. The deterministic seed is printed for every case. Use its optional `--seeds 64` for the extended bounded suite; six seeds are the default.

```sh
blood build vloodx.mcp_server.main --release -o build/vloodx-mcp
python3 scripts/verify-scientific-properties.py --seeds 64
```

Each seed runs three independent checks with randomized but bounded input:

1. Ordinary grid materials and stable identity inventory across metric pitch variation, irregular exact elapsed-time partitions and explicit equivalent steps in a second world. Byte-identical authoritative checkpoint and atomic invalid-edit rejection.
2. Small continuous mixed solid/water scene with randomized ordinary cube edge, density, and coordinates. Actual reversible water/ice identity transition using the native enthalpy ledger, deterministic explicitly stepped vs host-clock replay, finite sampled positions/velocities and container bounds, mass and thermal energy conservation, real contact counts, final settled overlap limit (2 mm).
3. Ordinary thermal/moisture exchange over a sparse region seam. Evicted region becomes unavailable (not empty), its heat and moisture remain conserved in the page reservation, and the insulation behavior persists while absent. A second process loads the checkpoint manifest, restores the matching page, rejects invalid/stale page inputs, and produces identical continued checkpoint after heat transfer. IDs and integer ledgers remain exact.

## Recorded independent Linux/x86-64 evidence

Source: `ee564fe0d24c11a1d409d31182274fb3ab44225f`. Official Blood 0.0.26 Linux x86-64 archive SHA-256 `48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6`; native link used local Debian Clang 19.1.7. Compiled MCP binary SHA-256 `a3efa333cd3067143a31cfba59a845d9e3834fa0a2ff81cddb59eb204e2e0077`.

- **192/192 checks passed** across seeds 0–63 in two successive runs (4.688 s and 5.325 s). This duration is suite wall time, not an engine frame-time or hardware-speed comparison.
- Metric grid pitches covered 25, 50, 125, 250, 500 mm and native clock rates 30/60 Hz. Exact full checkpoint and stable material identity inventory matched the explicit-step oracle.
- Mixed scenes ran 242 model ticks at 120 Hz each. Across recorded post-advance/sample batches, maximum mass residual was 0 kg and maximum thermal-enthalpy ledger residual was 3.493×10⁻¹⁰ J. Actual minimum contact counts were 2,484 solid and 801 liquid-solid contacts per completed fixture.
- Maximum final sampled two-solid overlap was 22.562 µm, below the fixture's 2 mm engineering limit. Every tested isolated parcel froze and thawed retaining its ID; positions, velocities, total mass and thermal ledger were finite at inspected points.
- Sparse logical page heat/moisture, integer residuals, material identities, invalid-operation atomicity and deterministic checkpoint continuation all passed.

These are small-world regression/property tests over a declared input domain, not a universal physical accuracy or capacity guarantee. They do not establish angular or multiphase continuum convergence, all-region streaming performance, maximum-body behavior, cross-platform bitwise floating-point equivalence, continuous collision guarantees, or mechanical-plus-thermal total energy conservation. Exact replay is compared between isolated processes on one native Linux build; the thermal enthalpy residual is not a full mechanical energy ledger.

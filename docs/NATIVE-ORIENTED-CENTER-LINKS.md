# Native oriented center distance links

The standalone and owning oriented rigid-body worlds now support bounded XPBD center-to-center distance links using the actual native OBB center positions and inverse masses. Existing oriented body pins are fixed native bodies, not a second assembly. The model is deliberately limited to centers (no local anchor offsets, rotational constraints, universal joints, plasticity or fracture).

## API and bounds

- Native oriented_distance_add(world, link_id, first_id, second_id, rest_m, compliance_m_per_n), oriented_distance_remove, oriented_distance and oriented_constraint_report.
- Owning wrappers owned_oriented_distance_add, owned_oriented_distance_remove, owned_oriented_distance, owned_oriented_constraints and owned_oriented_pin. Existing native oriented_pin supports linked bodies, while preventing both endpoints of any supported link from becoming fixed.
- Maximum 64 links on the existing 32-body authority; unique positive link IDs and unordered endpoint pairs; valid stable body IDs. Rest 0.02–100 m, compliance zero for hard distance or 1e-9–1 m/N for elastic links. Rest must be at least the sum of inscribed sphere radii and cannot exceed a closed box diagonal. Initial extension is bounded by max(0.05 m, 0.25 × rest). Zero-length axes and unsupported fixed/fixed links reject.
- A direct edit validates local topology; a mutually incompatible global hard constraint graph can be locally admissible, but its candidate tick is rejected atomically if hard residual remains above max(1e-5 m, 1e-4 × rest) after the finite solve. No unsupported global convergence guarantee.

At 120 Hz, predicted native centers receive 32 deterministic XPBD projections using inverse masses and compliance/dt², with accumulated within-tick lambda. Projections interleave existing OBB positional contact sweeps; the resulting link displacement alone contributes Δx/dt to each movable body's SI velocity. Existing native OBB impulse contacts then run, including actual six-plane contacts when enabled. The candidate is committed only after finite/containment/hard-residual validation. No alternate body store or independently stepped solver owns geometry.

Reports expose actual link length, extension, XPBD residual, signed force (-lambda/dt²; positive tension), and elastic energy C²/(2c) for compliance c > 0. Hard constraints have no stored spring energy. The report also includes last-step kinetic work from link-induced velocity correction, not a purported total mechanical energy-conservation proof. The model is iterative, dissipative and bounded; rotational contact, gravity, friction and geometric position correction can affect total energy. The native target speed cap is 100 m/s; rejected candidate ticks preserve prior complete state.

## Persistence and qualification

Native oriented checkpoint schema 3 stores original exact body payload, optional closed bounds, ordered stable-ID links, lambda, last reported work and iterations. No links means existing open schema 1 / closed schema 2 bytes and code paths remain unchanged. Owning checkpoint schema 5 uses that nested authority, and validates fixed and material identities on restore. Removing the last link returns the existing no-links schema. The owning world contract adds bit15 (32768) for native oriented links/pins.

Tests exercise a 1 kg elastic hanging block (expected static extension m*g*c and force m*g), unequal freely moving masses under hard projection, global incompatible hard topology rejected without a tick, fixed owning anchor and exact resumed native/owning checkpoints, corrupt link endpoint rejection, and a compliant floor-supported ordinary stack (actual floor/pair contacts, final penetration below 10 µm, center-link extension below 5 mm and upper center within 10 mm of nominal height after 120 ticks). These are bounded deterministic model tests, not a certified structural-engineering solver or arbitrary OBB constraint convergence claim.

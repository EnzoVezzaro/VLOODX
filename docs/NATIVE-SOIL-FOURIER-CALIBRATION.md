# Native ordinary soil-water Fourier interface calibration

This bounded soil interface uses the one-dimensional Fourier series-resistance relation, as documented in MIT Unified Thermodynamics [§16.2 Introduction to Conduction](https://web.mit.edu/16.unified/www/FALL/thermodynamics/notes/node116.html) and [§16.4 Thermal Resistance Circuits](https://web.mit.edu/16.unified/www/FALL/thermodynamics/notes/node118.html): heat transferred over one native 120 Hz step is A × (Ta−Tb) / (La/ka + Lb/kb) / 120. The material conductivity, actual thermal energy and sensible/latent temperature state remain the existing native authority. The same conserved no-crossing heat limiter is used for the previous and calibrated paths.

- Ordinary soil-to-solid interface: choose the same axis priority as the cube narrowphase, use exact tangential overlap lengths of the actual axis-aligned solid faces, and each body's own half-thickness for its series path. The previous contact tolerance remains the numerical proximity gate. Sub-nanometre overlap noise is treated as zero, so exact edge/corner contact has no invented full-face thermal conductance.
- Free liquid-to-soil: representative projected circular contact footprint of the actual parcel contact envelope, clipped by the soil face. The pi/4 factor approximates the circle within the clipped bounding square; it is not a resolved wetting angle or measured contact area. The water and soil half-thicknesses form the two characteristic paths.
- Retained liquid-to-soil: representative distributed pore-water cross-section is the actual retained saturation times declared porosity (35%) of one host face, apportioned among retained parcel IDs, capped by each nominal liquid cross-section. The nominal liquid and actual host half-thicknesses form the paths. This avoids giving every retained parcel an entire host face or using the small liquid edge for both resistance lengths. The existing liquid phase boundaries continue to limit pore-water heating/cooling, with no unmodeled phase change.

This calibration applies to material-8 soil interfaces only; the original non-soil contact/thermal paths are deliberately unchanged. It is a finite-volume interface approximation using catalogue material properties, not a calibrated real-world soil conductivity fit, variable contact resistance, multidimensional transient conduction PDE, water wetting model, or complete coupled CFD. It preserves actual heat, mass, identities and checkpoint states; no additional render or physics authority is introduced.

## Quantitative native analytical fixture

Run pinned Blood: blood build vloodx.mixed_soil_fourier_benchmark.main --release -o build/soil-fourier and execute build/soil-fourier. The benchmark reports actual native measured enthalpy transfer compared with independently calculated Fourier series-resistance flux for each physical interface. On Cloud Linux:

| Interface | Area (m²) | Analytical J per step | Native measured J | Absolute residual J |
|---|---:|---:|---:|---:|
| Unequal soil/steel partial face | 0.003 | 0.001991150442477876 | 0.001991150435060263 | 7.42e-12 |
| Free water/soil representative footprint | 0.00384845100065 | 0.003078760800517998 | 0.003078760801145108 | 6.27e-13 |
| Actual retained water/soil pore cross-section | 0.000625 | 0.0003571428571428572 | 0.0003571428533177823 | 3.83e-12 |

Maximum total-energy residual across the three native isolated interfaces is exactly zero. A real edge-only soil/steel contact produces no heat or thermal-contact counter increment. Existing ordinary wet soil and steel/quartz checkpoint fixture also passes. No performance claim from Cloud.

Final Cloud native verification against c0b3dd4: 37/37 relevant tests passed including wet-soil drainage, vapor local exchange, native sparse bridge and exact checkpoint continuation. Legacy 5,120-element dense water/ice benchmark after 60 ticks preserved snapshot SHA256 203b29010962cf1c7f67850b5734cc12a85a6fc8a525481b584b614717479890 and complete checkpoint SHA256 9f97129b3b592bed234425ef78736eef77acdb77fded316d925b668d0be13eda; mass residual zero, heat/contact counters unchanged. The new soil-specific interaction changes its physical flux intentionally; no universal calibration claim.

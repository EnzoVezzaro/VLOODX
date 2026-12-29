# Vloodx visual identity

Vloodx is a physical-pixel simulation engine, not a Blood language fork or an official Anomaly product. Its visual identity is original, with a crimson, near-black and warm paper palette inspired by the direct typography of [Blood](https://github.com/anomalyco/blood).

- Logo: [vloodx.svg](vloodx.svg), approved fine-voxel droplet and condensed original lockup (outlined lettering, no embedded font). [Light](vloodx-light.svg), [icon](vloodx-icon.svg), [favicon](favicon.svg).
- Product banner: [banner.svg](banner.svg) and PNG. Compact red/black product identity.
- Advertising placement: [sponsor-banner.svg](sponsor-banner.svg) and PNG. Clearly an available placement; no claimed sponsor, impressions or endorsement.
- Palette: Crimson `#E71938`, hot red `#FF415D`, black cherry `#14080B`, bone `#FFF3ED`, muted rose `#E7B4B7`.
- Motion: native solver-generated crimson matter; use native frame pixels for all simulation previews. No copied Blood artwork or generated screenshots passed off as simulation.
- Do not imply that Vloodx models real biological blood, certified engineering, or an officially endorsed product.

## Native motion

Run `scripts/render-brand.sh` with the pinned Blood compiler and FFmpeg. The source [brand_motion.blood](../../src/brand_motion.blood) initializes a crimson-colored shallow-water reference scene, advances the conservative native solver, and renders each PPM pixel from depth and gradients in Blood. FFmpeg only scales and encodes the pre-rendered frames. The 96-frame, 960×480, four-second [motion clip](crimson-native.mp4) was generated locally and is an abstract color treatment, not a biological-fluid simulation. The native test verifies deterministic output, frame changes and conserved volume.

The approved mark is used for current branding only. Historical test captures and the v0.7.0 release remain immutable evidence; they are not re-rendered or relabeled.

// Vloodx GPU presentation. Draws no voxel itself.
// Presentation: the native frame buffer drawn as-is to the canvas.
struct Camera {
  pw: u32, ph: u32, w: u32, d: u32,
  h: u32, turn: u32, shadows: u32, scale: i32,
  ox: i32, oy: i32, brick: u32, background: u32,
  bx: u32, by: u32, bz: u32, pad: u32,
}
@group(0) @binding(0) var<uniform> cam: Camera;
@group(0) @binding(1) var<storage, read> frame: array<u32>;

struct VOut { @builtin(position) pos: vec4<f32> }
@vertex
fn vs_present(@builtin(vertex_index) i: u32) -> VOut {
  let xy = vec2<f32>(f32((i << 1u) & 2u), f32(i & 2u));
  return VOut(vec4<f32>(xy * 2.0 - 1.0, 0.0, 1.0));
}
@fragment
fn fs_present(v: VOut) -> @location(0) vec4<f32> {
  let x = u32(v.pos.x);
  let y = u32(v.pos.y);
  let rgb = frame[y * cam.pw + x];
  return vec4<f32>(f32(rgb >> 16u) / 255.0, f32((rgb >> 8u) & 255u) / 255.0, f32(rgb & 255u) / 255.0, 1.0);
}

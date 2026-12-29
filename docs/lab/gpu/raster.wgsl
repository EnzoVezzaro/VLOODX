// Vloodx GPU raster (WebGPU slice 1): one invocation per pixel walks the
// isometric pixel ray through the same state buffer the matter kernels
// update, skipping empty 8x8x8 bricks, and writes the native pixel (RGB) and
// owner ((cell+1)*4 + face) exactly as the CPU raster encodes them. The
// camera block is written by Blood (vloodx.voxel.gpu_camera_words) from the
// same camera_fit the CPU raster uses.

struct Camera {
  pw: u32, ph: u32, w: u32, d: u32,
  h: u32, turn: u32, shadows: u32, scale: i32,
  ox: i32, oy: i32, brick: u32, background: u32,
  bx: u32, by: u32, bz: u32, pad: u32,
}

@group(0) @binding(0) var<uniform> cam: Camera;
@group(0) @binding(1) var<storage, read> state: array<u32>;
@group(0) @binding(2) var<storage, read> bricks: array<u32>;
@group(0) @binding(3) var<storage, read> palette: array<u32>;
@group(0) @binding(4) var<storage, read_write> frame: array<u32>;
@group(0) @binding(5) var<storage, read_write> owner: array<u32>;

const LOOSE: u32 = 0x20000u;
// Ray direction in screen-aligned (u, v, z) lattice space: one cell down in
// z moves 0.94/(2*0.49) cells back in u and v (native projection).
const K: f32 = 0.95918367;

fn fx(v: i32) -> f32 { return f32(v) / 65536.0; }

// Screen-aligned (u, v) to world (x, y) for the four native turns.
fn world_xy(u: u32, v: u32) -> vec2<u32> {
  switch cam.turn {
    case 0u: { return vec2<u32>(u, v); }
    case 1u: { return vec2<u32>(cam.w - 1u - v, u); }
    case 2u: { return vec2<u32>(cam.w - 1u - u, cam.d - 1u - v); }
    default: { return vec2<u32>(v, cam.d - 1u - u); }
  }
}
fn at(x: u32, y: u32, z: u32) -> u32 { return (z * cam.d + y) * cam.w + x; }

fn occluded(x: u32, y: u32, z: u32) -> bool {
  let limit = min(12u, min(x, cam.h - 1u - z));
  for (var k = 1u; k <= limit; k++) {
    let s = state[at(x - k, y, z + k)];
    if (s != 0u && !((s & 255u) == 3u && ((s >> 8u) & 7u) == 0u && (s & LOOSE) == 0u)) { return true; }
  }
  return false;
}

fn pigment(s: u32) -> u32 {
  let mode = (s >> 8u) & 7u;
  if (mode == 3u) { return 0xb8ecfau; }
  if (mode == 4u) { return 0xe8eef5u; }
  if ((s & 0x800u) != 0u) { return 0x775338u; }
  return palette[s & 255u];
}
fn tint(rgb: u32, light: u32) -> u32 {
  let r = min(255u, (rgb >> 16u) * light / 256u);
  let g = min(255u, ((rgb >> 8u) & 255u) * light / 256u);
  let b = min(255u, (rgb & 255u) * light / 256u);
  return (r << 16u) | (g << 8u) | b;
}

fn brick_empty(c: vec3<i32>) -> bool {
  let xy = world_xy(u32(c.x), u32(c.y));
  let b = ((u32(c.z) / 8u) * cam.by + xy.y / 8u) * cam.bx + xy.x / 8u;
  return bricks[b] == 0u;
}

@compute @workgroup_size(8, 8, 1)
fn cs_raster(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= cam.pw || g.y >= cam.ph) { return; }
  let p = g.y * cam.pw + g.x;
  frame[p] = cam.background;
  owner[p] = 0u;
  let s = fx(cam.scale);
  let a = (f32(g.x) + 0.5 - fx(cam.ox)) / s;
  let b = (f32(g.y) + 0.5 - fx(cam.oy)) / s;
  let U = f32(select(cam.d, cam.w, cam.turn % 2u == 0u));
  let V = f32(select(cam.w, cam.d, cam.turn % 2u == 0u));
  let H = f32(cam.h);
  // Point of this pixel's ray at height H, then walk down and back.
  let sum = (b + 0.94 * H) / 0.49;
  let o = vec3<f32>((sum + a) * 0.5, (sum - a) * 0.5, H);
  let dir = vec3<f32>(-K, -K, -1.0);
  // Slab clip against [0,U]x[0,V]x[0,H].
  let t0 = (vec3<f32>(U, V, H) - o) / dir;
  let t1 = (vec3<f32>(0.0) - o) / dir;
  let tlo = min(t0, t1);
  let thi = max(t0, t1);
  var tmin = max(max(tlo.x, tlo.y), max(tlo.z, 0.0));
  let tmax = min(min(thi.x, thi.y), thi.z);
  if (tmin >= tmax) { return; }
  // Face entered: 0 top, 1 the +u side, 2 the +v side (native face codes).
  var face = 0u;
  if (tlo.x >= tlo.y && tlo.x >= tlo.z) { face = 1u; } else if (tlo.y >= tlo.z) { face = 2u; }
  let iu = i32(U);
  let iv = i32(V);
  let ih = i32(H);
  let inv = vec3<f32>(1.0 / K, 1.0 / K, 1.0);
  var t = tmin;
  for (var guard = 0u; guard < 8192u; guard++) {
    let q = o + dir * (t + 1e-4);
    var c = vec3<i32>(floor(q));
    if (c.x < 0 || c.y < 0 || c.z < 0 || c.x >= iu || c.y >= iv || c.z >= ih) { return; }
    if (brick_empty(c)) {
      // Jump to where the ray leaves this brick: walking down and back, it
      // exits through the brick's low u, v or z plane.
      let xy = world_xy(u32(c.x), u32(c.y));
      // Brick bounds in screen space depend on the turn; take the lattice
      // cell's own brick-aligned floor along each screen axis.
      let lo = vec3<f32>(brick_floor_u(c.x), brick_floor_v(c.y), f32((c.z / 8) * 8));
      let te = (q - lo) * inv;
      var step = min(te.x, min(te.y, te.z));
      if (te.x <= te.y && te.x <= te.z) { face = 1u; } else if (te.y <= te.z) { face = 2u; } else { face = 0u; }
      t = t + 1e-4 + max(step, 0.0);
      continue;
    }
    // Cell-by-cell inside an occupied brick.
    let xy = world_xy(u32(c.x), u32(c.y));
    let i = at(xy.x, xy.y, u32(c.z));
    let sv = state[i];
    if (sv != 0u) {
      var light = 262u + (xy.x * 17u + xy.y * 31u + u32(c.z) * 47u) % 29u;
      if (cam.shadows != 0u && occluded(xy.x, xy.y, u32(c.z))) { light = light * 68u / 100u; }
      if (face == 1u) { light = light * 64u / 100u; } else if (face == 2u) { light = light * 83u / 100u; }
      frame[p] = tint(pigment(sv), light);
      owner[p] = (i + 1u) * 4u + face;
      return;
    }
    let te = (q - vec3<f32>(c)) * inv;
    if (te.x <= te.y && te.x <= te.z) { face = 1u; } else if (te.y <= te.z) { face = 2u; } else { face = 0u; }
    t = t + 1e-4 + max(min(te.x, min(te.y, te.z)), 0.0);
  }
}

// Brick floors along the screen axes. Bricks are aligned in world x/y; a
// turn mirrors an axis, so the floor is taken in world space and mapped back.
fn brick_floor_u(cu: i32) -> f32 {
  switch cam.turn {
    case 0u, 1u: { return f32((cu / 8) * 8); }
    default: {
      let n = select(i32(cam.d), i32(cam.w), cam.turn == 2u);
      let wx = n - 1 - cu;
      return f32(n - 1 - (wx / 8) * 8 - 7);
    }
  }
}
fn brick_floor_v(cv: i32) -> f32 {
  switch cam.turn {
    case 0u, 3u: { return f32((cv / 8) * 8); }
    default: {
      let n = select(i32(cam.w), i32(cam.d), cam.turn == 2u);
      let wy = n - 1 - cv;
      return f32(n - 1 - (wy / 8) * 8 - 7);
    }
  }
}


// Vloodx GPU matter kernels (WebGPU slice 1).
//
// The world lives in three cell buffers that the raster reads directly:
// state (material, mode, wet, bonds, moved, loose), slot (identity) and body
// (object and rigid part). Every dispatch is one 256-byte block of a plan
// that Blood writes (src/voxel_gpu.blood); the host binding only records
// them in order. Kernels implement the native lattice transport of
// vloodx.voxel.step for loose matter (sand, water, released voxels) and the
// rigid fall of detached object parts.

struct Plan {
  kind: u32, gx: u32, gy: u32, gz: u32,
  w: u32, d: u32, h: u32, z: u32,
  sign: u32, round: u32, count: u32, pad0: u32,
}

@group(0) @binding(0) var<uniform> plan: Plan;
@group(0) @binding(1) var<storage, read_write> state: array<u32>;
@group(0) @binding(2) var<storage, read_write> slot: array<u32>;
@group(0) @binding(3) var<storage, read_write> body: array<u32>;
@group(0) @binding(4) var<storage, read_write> want: array<u32>;
@group(0) @binding(5) var<storage, read_write> claim: array<u32>;
@group(0) @binding(6) var<storage, read_write> bricks: array<atomic<u32>>;
@group(0) @binding(7) var<storage, read_write> parts: array<atomic<u32>>;
@group(0) @binding(8) var<storage, read_write> edits: array<u32>;

const MOVED: u32 = 0x10000u;
const LOOSE: u32 = 0x20000u;

fn cell(x: u32, y: u32, z: u32) -> u32 { return (z * plan.d + y) * plan.w + x; }
fn inside(x: i32, y: i32, z: i32) -> bool {
  return x >= 0 && y >= 0 && z >= 0 && u32(x) < plan.w && u32(y) < plan.d && u32(z) < plan.h;
}
fn empty_at(x: i32, y: i32, z: i32) -> bool {
  return inside(x, y, z) && state[cell(u32(x), u32(y), u32(z))] == 0u;
}
fn brick_of(i: u32) -> u32 {
  let plane = plan.w * plan.d;
  let z = i / plane;
  let y = (i % plane) / plan.w;
  let x = i % plan.w;
  let nx = (plan.w + 7u) / 8u;
  let ny = (plan.d + 7u) / 8u;
  return ((z / 8u) * ny + y / 8u) * nx + x / 8u;
}
fn move_cell(i: u32, j: u32) {
  state[j] = state[i] | MOVED;
  slot[j] = slot[i];
  body[j] = body[i];
  state[i] = 0u;
  slot[i] = 0u;
  body[i] = 0u;
  let a = brick_of(i);
  let b = brick_of(j);
  if (a != b) {
    atomicSub(&bricks[a], 1u);
    atomicAdd(&bricks[b], 1u);
  }
}

// Loose matter: sand, water and voxels broken off an object. Welded object
// voxels and assembly members (mode 1) hold their place.
fn mobile(s: u32, b: u32) -> bool {
  let m = s & 255u;
  if (m == 0u || ((s >> 8u) & 7u) == 1u || (s & MOVED) != 0u) { return false; }
  let loose = (s & LOOSE) != 0u;
  if (b != 0u && !loose) { return false; }
  return m == 2u || m == 3u || loose;
}
fn liquid(s: u32) -> bool { return (s & 255u) == 3u && (s & LOOSE) == 0u; }
fn liquid_cell(s: u32) -> bool { return liquid(s) && ((s >> 8u) & 7u) == 0u; }

// Native scan directions for this tick: +sign x, -sign x, +sign y, -sign y.
fn dir(k: u32) -> vec2<i32> {
  let s = select(-1, 1, plan.sign == 1u);
  switch k {
    case 0u: { return vec2<i32>(s, 0); }
    case 1u: { return vec2<i32>(-s, 0); }
    case 2u: { return vec2<i32>(0, s); }
    default: { return vec2<i32>(0, -s); }
  }
}
// Native scan rank of a cell within its layer.
fn rank(xy: u32) -> u32 {
  let plane = plan.w * plan.d;
  return select(plane - 1u - xy, xy, plan.sign == 1u);
}

@compute @workgroup_size(8, 8, 1)
fn cs_clear(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= plan.w || g.y >= plan.d || g.z >= plan.h) { return; }
  let i = cell(g.x, g.y, g.z);
  state[i] = state[i] & ~MOVED;
}

// The first open move of the native dynamic_move order, evaluated on the
// layer as it stands. 0 means none.
@compute @workgroup_size(8, 8, 1)
fn cs_want(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= plan.w || g.y >= plan.d) { return; }
  let xy = g.y * plan.w + g.x;
  want[xy] = 0u;
  let i = cell(g.x, g.y, plan.z);
  let s = state[i];
  if (!mobile(s, body[i])) { return; }
  let x = i32(g.x);
  let y = i32(g.y);
  let z = i32(plan.z);
  let mode = (s >> 8u) & 7u;
  if (liquid(s) && mode >= 3u) {
    let dz = select(-1, 1, mode == 4u);
    if (empty_at(x, y, z + dz)) { want[xy] = cell(g.x, g.y, u32(z + dz)) + 1u; }
    return;
  }
  if (empty_at(x, y, z - 1)) { want[xy] = cell(g.x, g.y, u32(z - 1)) + 1u; return; }
  for (var k = 0u; k < 4u; k++) {
    let o = dir(k);
    if (empty_at(x + o.x, y + o.y, z) && empty_at(x + o.x, y + o.y, z - 1)) {
      want[xy] = cell(u32(x + o.x), u32(y + o.y), u32(z - 1)) + 1u;
      return;
    }
  }
  // Whole-cell pressure proxy: only a loaded liquid column flows sideways.
  if (liquid(s) && inside(x, y, z + 1) && liquid_cell(state[cell(g.x, g.y, u32(z + 1))])) {
    for (var k = 0u; k < 4u; k++) {
      let o = dir(k);
      if (empty_at(x + o.x, y + o.y, z)) {
        want[xy] = cell(u32(x + o.x), u32(y + o.y), u32(z)) + 1u;
        return;
      }
    }
  }
}

fn consider(best: ptr<function, u32>, sx: i32, sy: i32, goal: u32) {
  if (sx < 0 || sy < 0 || u32(sx) >= plan.w || u32(sy) >= plan.d) { return; }
  let xy = u32(sy) * plan.w + u32(sx);
  if (want[xy] != goal + 1u) { return; }
  if (*best == 0u || rank(xy) < rank(*best - 1u)) { *best = xy + 1u; }
}

// Each empty target in layers z-1, z and z+1 grants itself to the earliest
// source in native scan order that wants it.
@compute @workgroup_size(8, 8, 1)
fn cs_claim(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= plan.w || g.y >= plan.d || g.z >= 3u) { return; }
  let plane = plan.w * plan.d;
  let at = g.z * plane + g.y * plan.w + g.x;
  claim[at] = 0u;
  let tz = i32(plan.z) + i32(g.z) - 1;
  if (tz < 0 || u32(tz) >= plan.h) { return; }
  let t = cell(g.x, g.y, u32(tz));
  if (state[t] != 0u) { return; }
  var best = 0u;
  let x = i32(g.x);
  let y = i32(g.y);
  if (g.z == 0u) {
    consider(&best, x, y, t);
    for (var k = 0u; k < 4u; k++) { let o = dir(k); consider(&best, x - o.x, y - o.y, t); }
  } else if (g.z == 1u) {
    for (var k = 0u; k < 4u; k++) { let o = dir(k); consider(&best, x - o.x, y - o.y, t); }
  } else {
    consider(&best, x, y, t);
  }
  claim[at] = best;
}

@compute @workgroup_size(8, 8, 1)
fn cs_apply(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= plan.w || g.y >= plan.d) { return; }
  let xy = g.y * plan.w + g.x;
  let w = want[xy];
  if (w == 0u) { return; }
  let t = w - 1u;
  let plane = plan.w * plan.d;
  let tz = t / plane;
  let layer = tz + 1u - plan.z;
  if (claim[layer * plane + (t % plane)] != xy + 1u) { return; }
  move_cell(cell(g.x, g.y, plan.z), t);
}

// Rigid parts. parts[2p]: bit 0 free (detached), bits 16..31 group+1 (0 is
// the part itself). parts[2g+1]: the group is blocked this tick.
fn group_of(p: u32) -> u32 {
  let f = atomicLoad(&parts[2u * p]);
  let g = f >> 16u;
  return select(g - 1u, p, g == 0u);
}

@compute @workgroup_size(64, 1, 1)
fn cs_rigid_reset(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= plan.count) { return; }
  atomicStore(&parts[2u * g.x + 1u], 0u);
}

@compute @workgroup_size(8, 8, 1)
fn cs_rigid_check(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= plan.w || g.y >= plan.d || g.z >= plan.h) { return; }
  let i = cell(g.x, g.y, g.z);
  let b = body[i];
  if (b == 0u || (state[i] & LOOSE) != 0u) { return; }
  let p = b & 0xffffu;
  if (p >= plan.count || (atomicLoad(&parts[2u * p]) & 1u) == 0u) { return; }
  let grp = group_of(p);
  if (g.z == 0u) { atomicOr(&parts[2u * grp + 1u], 1u); return; }
  let j = i - plan.w * plan.d;
  let below = body[j];
  if (state[j] != 0u && (below == 0u || group_of(below & 0xffffu) != grp || (atomicLoad(&parts[2u * (below & 0xffffu)]) & 1u) == 0u)) {
    atomicOr(&parts[2u * grp + 1u], 1u);
  }
}

@compute @workgroup_size(8, 8, 1)
fn cs_rigid_move(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= plan.w || g.y >= plan.d || plan.z == 0u) { return; }
  let i = cell(g.x, g.y, plan.z);
  let b = body[i];
  if (b == 0u || (state[i] & LOOSE) != 0u) { return; }
  let p = b & 0xffffu;
  if (p >= plan.count || (atomicLoad(&parts[2u * p]) & 1u) == 0u) { return; }
  if (atomicLoad(&parts[2u * group_of(p) + 1u]) != 0u) { return; }
  move_cell(i, i - plan.w * plan.d);
}

// Occupancy of 8x8x8 bricks, for the raster's empty-space skipping.
@compute @workgroup_size(64, 1, 1)
fn cs_bricks_zero(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= plan.count) { return; }
  atomicStore(&bricks[g.x], 0u);
}
@compute @workgroup_size(8, 8, 1)
fn cs_bricks(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= plan.w || g.y >= plan.d || g.z >= plan.h) { return; }
  let i = cell(g.x, g.y, g.z);
  if (state[i] != 0u) { atomicAdd(&bricks[brick_of(i)], 1u); }
}

// Per-voxel edits, validated by Blood: 8 words each, index, op, state, slot,
// body, verdict. Applied in list order by one invocation so an edit batch is
// exact and deterministic.
@compute @workgroup_size(1, 1, 1)
fn cs_edit() {
  for (var k = 0u; k < plan.count; k++) {
    let e = k * 8u;
    let i = edits[e];
    let op = edits[e + 1u];
    var ok = 0u;
    if (op == 4u) {
      // Detach one part: it falls on its own as a rigid group.
      atomicStore(&parts[2u * i], 1u);
      ok = 1u;
    } else if (op == 5u) {
      // Release a whole object: its parts fall as one rigid group.
      let base = (i - 1u) * 8u;
      for (var q = 0u; q < 8u; q++) {
        atomicStore(&parts[2u * (base + q)], 1u | ((base + 1u) << 16u));
      }
      ok = 1u;
    } else if (i < plan.w * plan.d * plan.h) {
      if (op == 1u && state[i] == 0u) {
        state[i] = edits[e + 2u];
        slot[i] = edits[e + 3u];
        body[i] = edits[e + 4u];
        atomicAdd(&bricks[brick_of(i)], 1u);
        ok = 1u;
      } else if (op == 2u && state[i] != 0u) {
        state[i] = 0u;
        slot[i] = 0u;
        body[i] = 0u;
        atomicSub(&bricks[brick_of(i)], 1u);
        ok = 1u;
      } else if (op == 3u && body[i] != 0u) {
        body[i] = 0u;
        state[i] = state[i] | LOOSE;
        ok = 1u;
      }
    }
    edits[e + 5u] = ok;
  }
}

// Synthetic terrain for worlds beyond the native lattice cap, evaluated per
// cell from Blood's parameters in edits[0..8]: W, D, H, seed, sea level,
// relief, sand band. Integer value noise, two octaves.
fn hash(x: u32, y: u32, seed: u32) -> u32 {
  var h = x * 374761393u + y * 668265263u + seed * 2246822519u;
  h = (h ^ (h >> 13u)) * 1274126177u;
  return h ^ (h >> 16u);
}
fn noise(x: u32, y: u32, cellsize: u32, seed: u32) -> u32 {
  let cx = x / cellsize;
  let cy = y / cellsize;
  let fx = x % cellsize;
  let fy = y % cellsize;
  let a = hash(cx, cy, seed) & 1023u;
  let b = hash(cx + 1u, cy, seed) & 1023u;
  let c = hash(cx, cy + 1u, seed) & 1023u;
  let d = hash(cx + 1u, cy + 1u, seed) & 1023u;
  let top = a * (cellsize - fx) + b * fx;
  let bot = c * (cellsize - fx) + d * fx;
  return (top * (cellsize - fy) + bot * fy) / (cellsize * cellsize);
}
@compute @workgroup_size(8, 8, 1)
fn cs_fill(@builtin(global_invocation_id) g: vec3<u32>) {
  if (g.x >= plan.w || g.y >= plan.d || g.z >= plan.h) { return; }
  let seed = edits[3];
  let sea = edits[4];
  let relief = edits[5];
  let band = edits[6];
  let n = (noise(g.x, g.y, 64u, seed) * 3u + noise(g.x, g.y, 16u, seed + 7u)) / 4u;
  let ground = 2u + n * relief / 1023u;
  let i = cell(g.x, g.y, g.z);
  var m = 0u;
  if (g.z < ground) {
    if (g.z + 4u < ground) { m = 1u; }
    else if (ground <= sea + band) { m = 2u; }
    else { m = 8u; }
  } else if (g.z < sea) {
    m = 3u;
  }
  state[i] = m;
  slot[i] = select(0u, i + 1u, m != 0u);
  body[i] = 0u;
}

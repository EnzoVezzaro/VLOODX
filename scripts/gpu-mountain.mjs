// PR #52 review scenario (#66): what the GPU world does today with a mountain,
// a support cut, and a voxel object broken up by hand.
//   VLOODX_WEBGPU=/path/to/webgpu/index.js node scripts/gpu-mountain.mjs
// Every change here is a manual edit (erase, break off, detach, release).
// PR #52 has no impact, stress or fracture law: nothing breaks by itself.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { Engine, GpuWorld } from "../studio/gpu/binding.mjs";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const webgpu = await import(process.env.VLOODX_WEBGPU || "webgpu");
Object.assign(globalThis, webgpu.globals);
const wasm = readFileSync(join(root, "build/vloodx-lab.wasm"));
const sources = Object.fromEntries(["matter", "raster", "present"].map((k) => [k, readFileSync(join(root, `studio/gpu/${k}.wgsl`), "utf8")]));
const engine = new Engine((await WebAssembly.instantiate(wasm, {})).instance.exports);
// Keep the Dawn instance referenced for the whole run.
const gpu = webgpu.create([]);
globalThis.vloodxGpu = gpu;
const world = await GpuWorld.open({ gpu, engine, sources });
const out = (o) => console.log(JSON.stringify(o));
const W = 256, D = 256, H = 64;
const L = await world.load({ op: "terrain", width: W, depth: D, height: H, seed: 11 });
const view = { fw: 1600, fh: 900, fit_width: 1600, fit_height: 900, zoom: 1000, turn: 0, pan_x: 0, pan_y: 0, shadows: true };

// Census of the GPU world: occupied cells, loose (mobile) cells, cells in
// rigid object parts, total of each material.
async function census() {
  const n = L.cells * 4;
  const s = new Uint32Array((await world.read(world.state, 0, n)).buffer), b = new Uint32Array((await world.read(world.body, 0, n)).buffer);
  let occupied = 0, loose = 0, rigid = 0; const mass = {};
  for (let i = 0; i < L.cells; i++) {
    const m = s[i] & 255; if (!m) continue;
    occupied++; mass[m] = (mass[m] || 0) + 1;
    if (b[i] && !(s[i] & 0x20000)) rigid++;
    else if (m === 2 || m === 3 || (s[i] & 0x20000)) loose++;
  }
  return { s, occupied, loose_cells: loose, rigid_cells: rigid, mass };
}
async function timed(label, ticks = 5) {
  const tk = [], rs = [];
  for (let k = 0; k < ticks; k++) {
    let t = performance.now(); world.tick(1); await world.done(); tk.push(performance.now() - t);
    t = performance.now(); world.render(view); await world.done(); rs.push(performance.now() - t);
  }
  const med = (a) => +a.sort((x, y) => x - y)[Math.floor(a.length / 2)].toFixed(1);
  const c = await census();
  out({ phase: label, tick_ms: med(tk), raster_ms: med(rs), occupied: c.occupied, loose_cells: c.loose_cells, rigid_cells: c.rigid_cells, mass: c.mass });
  return c;
}
const zAt = (s, x, y) => { for (let z = H - 1; z >= 0; z--) if (s[(z * D + y) * W + x] & 255) return z; return -1; };

const before = await timed("intact terrain");
// Highest column: the "mountain" peak.
let peak = [0, 0, -1];
for (let y = 0; y < D; y += 2) for (let x = 0; x < W; x += 2) { const z = zAt(before.s, x, y); if (z > peak[2]) peak = [x, y, z]; }
out({ peak: { x: peak[0], y: peak[1], z: peak[2] } });

// Support cut: erase a 12x12 block through the mountain's lower half, under
// the peak. Native structural release is not on the GPU, so the mass above
// stays where it is.
const [px, py, pz] = peak, cut = [];
for (let z = 2; z < Math.floor(pz / 2); z++) for (let y = py - 6; y < py + 6; y++) for (let x = px - 6; x < px + 6; x++)
  if (x >= 0 && y >= 0 && x < W && y < D) cut.push({ op: "edit", edit: 2, x, y, z });
for (let k = 0; k < cut.length; k += 4000) world.edit(cut.slice(k, k + 4000));
await world.done();
const afterCut = await timed("support cut under peak (manual erase)");
out({ peak_height_after_cut: zAt(afterCut.s, px, py), erased: before.occupied - afterCut.occupied });

// A voxel object as the "rock": 744 voxels in six rigid parts, dropped on
// the mountain, then broken by hand.
world.vehicle(px - 30 < 0 ? 4 : px - 30, py - 5 < 0 ? 4 : py - 5, H - 10);
await world.done();
await timed("object placed (held)");
world.edit([{ op: "edit", edit: 5, body: 1 << 16 }]);
let t0 = performance.now(); for (let k = 0; k < 60; k++) world.tick(1); await world.done();
out({ phase: "object released, 60 ticks", ms_per_tick: +((performance.now() - t0) / 60).toFixed(1) });
await timed("object resting");
world.edit([{ op: "edit", edit: 4, body: (1 << 16) + 2 }]);
const c1 = await census();
const brk = [];
for (let i = 0, n = 0; i < L.cells && n < 200; i++) if (c1.s[i] & 255) {
  const b = new Uint32Array((await world.read(world.body, i * 4, 4)).buffer)[0];
  if (b >>> 16 === 1 && (b & 65535) === 1) { brk.push({ op: "edit", edit: 3, x: i % W, y: Math.floor(i / W) % D, z: Math.floor(i / (W * D)) }); n++; }
}
world.edit(brk);
for (let k = 0; k < 30; k++) world.tick(1); await world.done();
const end = await timed("tyre detached + 200 voxels broken off (manual)");
out({ mass_conserved: JSON.stringify(end.mass) === JSON.stringify((await census()).mass) });
process.exit(0);

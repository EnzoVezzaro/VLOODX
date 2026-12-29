// GPU world parity and benchmark harness (headless WebGPU through Dawn).
//   VLOODX_WEBGPU=/path/to/node_modules/webgpu/index.js node scripts/gpu-bench.mjs [parity|cpu|gpu|stress|all]
// Loads build/vloodx-lab.wasm (scripts/build-web-engine.sh) and the WGSL in
// studio/gpu. Prints one JSON object per measurement line.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { Engine, GpuWorld } from "../studio/gpu/binding.mjs";
import { unpackFrame } from "../studio/native-frame.mjs";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const webgpu = await import(process.env.VLOODX_WEBGPU || "webgpu");
Object.assign(globalThis, webgpu.globals);
const gpu = webgpu.create([]);
const wasm = readFileSync(join(root, "build/vloodx-lab.wasm"));
const sources = Object.fromEntries(["matter", "raster", "present"].map((k) => [k, readFileSync(join(root, `studio/gpu/${k}.wgsl`), "utf8")]));
const engine = async () => new Engine((await WebAssembly.instantiate(wasm, {})).instance.exports);
const now = () => performance.now();
const out = (o) => console.log(JSON.stringify(o));
const median = (a) => { const s = [...a].sort((x, y) => x - y); return s[Math.floor(s.length / 2)]; };
const mode = process.argv[2] || "all";
const FW = 1600, FH = 900;
const view = (fw = FW, fh = FH) => ({ fw, fh, fit_width: fw, fit_height: fh, zoom: 1000, turn: 0, pan_x: 0, pan_y: 0, shadows: true });

const adapter = await gpu.requestAdapter();
out({ adapter: adapter.info?.description || adapter.info?.vendor || "unknown", max_storage_binding: adapter.limits.maxStorageBufferBindingSize });

async function scenarios() {
  const e = await engine(); e.scratch(1 << 20);
  const ok = [];
  for (let s = 0; s < 20; s++) {
    try { const r = e.gpu({ op: "scenario", scenario: s }).reply; ok.push(s); out({ scenario: s, gpu: "supported", cells: r.cells, size: `${r.width}x${r.depth}x${r.height}` }); }
    catch (err) { out({ scenario: s, gpu: "refused", reason: err.message }); }
  }
  return ok;
}

// Same tick count on the native CPU engine and on the GPU; compare every cell's
// material and identity, and every pixel of the first frame.
async function parity(s, ticks) {
  const ge = await engine(), ce = await engine();
  const world = await GpuWorld.open({ gpu, engine: ge, sources });
  const layout = await world.load({ op: "scenario", scenario: s });
  ce.scratch(layout.world_bytes + (1 << 20));
  ce.gpu({ op: "scenario", scenario: s });
  // Frame parity at tick 0 (detail 1, shadows on).
  const v = view(960, 540);
  world.render(v); await world.done();
  const [rgb, own] = await world.frameBytes();
  const cf = unpackFrame(ce.lab_call({ op: "frame", ...v, detail: 1, grid: false }));
  const g32 = new Uint32Array(rgb.buffer), o32 = new Uint32Array(own.buffer);
  let px = 0, same = 0, sameOwner = 0, covered = 0;
  for (let i = 0; i < g32.length; i++) {
    const c = (cf.rgba[i * 4] << 16) | (cf.rgba[i * 4 + 1] << 8) | cf.rgba[i * 4 + 2];
    px++; if (c === g32[i]) same++;
    if (cf.owners[i] === o32[i]) sameOwner++;
    if (cf.owners[i]) covered++;
  }
  // Matter parity after `ticks`.
  for (let t = 0; t < ticks; t++) world.tick(1);
  await world.done();
  const applied = await world.sync();
  for (let t = 0; t < ticks; t++) ce.lab_call({ op: "step", steps: 1, cached: true });
  const gw = ge.gpu({ op: "pack" }).bytes.slice(), cw = ce.gpu({ op: "pack" }).bytes.slice();
  const n = layout.cells, gs = new Uint32Array(gw.buffer), cs = new Uint32Array(cw.buffer);
  let cellsSame = 0, idSame = 0, live = 0, gMass = 0, cMass = 0;
  for (let i = 0; i < n; i++) {
    if ((gs[i] & 255) === (cs[i] & 255)) cellsSame++;
    if (gs[n + i] === cs[n + i]) idSame++;
    if (cs[i] & 255) live++;
    if ((gs[i] & 255) === 2 || (gs[i] & 255) === 3) gMass++;
    if ((cs[i] & 255) === 2 || (cs[i] & 255) === 3) cMass++;
  }
  out({ parity: s, ticks, applied_moves: applied.count === ticks, pixels: px, pixel_rgb_equal: +(same / px).toFixed(5), pixel_owner_equal: +(sameOwner / px).toFixed(5), cpu_covered: covered,
    cells: n, cell_material_equal: +(cellsSame / n).toFixed(6), cell_identity_equal: +(idSame / n).toFixed(6), loose_mass_gpu: gMass, loose_mass_cpu: cMass });
  world.destroyWorld(); world.device.destroy();
}

async function cpuBench(s, reps) {
  const e = await engine();
  e.scratch(1 << 20);
  e.gpu({ op: "scenario", scenario: s });
  const v = { ...view(), detail: 1, grid: false };
  e.lab_call({ op: "frame", ...v });
  const step = [], frame = [], both = [];
  for (let k = 0; k < reps; k++) {
    let t = now(); e.lab_call({ op: "step", steps: 1, cached: true }); step.push(now() - t);
    t = now(); e.lab_call({ op: "frame", ...v }); frame.push(now() - t);
    t = now(); e.lab_call({ op: "step_frame", steps: 1, compact: true, ...v }); both.push(now() - t);
  }
  out({ cpu: s, engine: "Blood WebAssembly (CPU)", px: `${FW}x${FH}`, step_ms: +median(step).toFixed(2), frame_ms: +median(frame).toFixed(2), step_frame_ms: +median(both).toFixed(2) });
}

async function gpuBench(load, reps, label) {
  const e = await engine();
  const world = await GpuWorld.open({ gpu, engine: e, sources });
  let t = now();
  const layout = await world.load(load);
  const loadMs = now() - t;
  const v = view();
  world.render(v); await world.done();
  const tick = [], raster = [], both = [];
  for (let k = 0; k < reps; k++) {
    t = now(); world.tick(1); await world.done(); tick.push(now() - t);
    t = now(); world.render(v); await world.done(); raster.push(now() - t);
    t = now(); world.tick(1); world.render(v); await world.done(); both.push(now() - t);
  }
  const bytes = layout.cells * 12 + layout.bricks * 4 + FW * FH * 8;
  out({ gpu: label, cells: layout.cells, size: `${layout.width}x${layout.depth}x${layout.height}`, px: `${FW}x${FH}`, load_ms: +loadMs.toFixed(1),
    tick_ms: +median(tick).toFixed(2), raster_ms: +median(raster).toFixed(2), tick_raster_ms: +median(both).toFixed(2), gpu_mb: +(bytes / 1048576).toFixed(1) });
  world.destroyWorld(); world.device.destroy();
  return median(both);
}

// Composite object: a voxel vehicle (six rigid parts) released in the air,
// then one tyre detached and one voxel broken off.
async function vehicle(s) {
  const e = await engine();
  const world = await GpuWorld.open({ gpu, engine: e, sources });
  const layout = await world.load({ op: "terrain", width: 96, depth: 64, height: 48, seed: s });
  const made = world.vehicle(20, 20, layout.height - 10);
  const shape = async () => {
    const n = layout.cells * 4, body = new Uint32Array((await world.read(world.body, 0, n)).buffer);
    const parts = new Map();
    for (let i = 0; i < layout.cells; i++) if (body[i] >> 16 === 1) {
      const p = body[i] & 65535, z = Math.floor(i / (layout.width * layout.depth));
      const r = parts.get(p) || { voxels: 0, cells: [], zmin: 1e9 };
      r.voxels++; r.cells.push(i); r.zmin = Math.min(r.zmin, z); parts.set(p, r);
    }
    return parts;
  };
  const key = (r) => { const plane = layout.width * layout.depth; return r.cells.map((i) => i - r.zmin * plane).join(","); };
  const before = await shape();
  world.edit([{ op: "edit", edit: 5, body: 1 << 16 }]);
  for (let t = 0; t < 40; t++) world.tick(1);
  await world.done();
  const fallen = await shape();
  let kept = true, voxels = 0;
  for (const [p, r] of before) { const q = fallen.get(p); voxels += q?.voxels || 0; if (!q || key(q) !== key(r)) kept = false; }
  const drop = before.get(1).zmin - fallen.get(1).zmin;
  // Detach one tyre of the landed vehicle: it keeps its own shape.
  const wheel = [...fallen.get(2).cells][0];
  world.edit([{ op: "edit", edit: 4, body: (1 << 16) + 2 }]);
  world.edit([{ op: "edit", edit: 3, x: 0, y: 0, z: 0, ...cellXYZ(layout, fallen.get(1).cells[0]) }]);
  for (let t = 0; t < 20; t++) world.tick(1);
  await world.done();
  const after = await shape();
  out({ vehicle: "terrain 96x64x48", edits: made.count, parts: before.size, voxels_after_fall: voxels, shape_kept: kept, fell_cells: drop, wheels_fell_with_body: [2, 3, 4, 5].every((p) => before.get(p).zmin - fallen.get(p).zmin === drop),
    tyre_detached_kept_shape: key(after.get(2)) === key(fallen.get(2)), broken_voxel_left_body: after.get(1).voxels === fallen.get(1).voxels - 1, wheel_cell: wheel >= 0 });
  world.destroyWorld(); world.device.destroy();
}

const cellXYZ = (l, i) => ({ x: i % l.width, y: Math.floor(i / l.width) % l.depth, z: Math.floor(i / (l.width * l.depth)) });
const ok = mode === "stress" ? [] : await scenarios();
if (mode === "vehicle" || mode === "all") await vehicle(3);
if (mode === "parity" || mode === "all") for (const s of ok) await parity(s, 30);
if (mode === "cpu" || mode === "all") for (const s of ok) await cpuBench(s, 5);
if (mode === "gpu" || mode === "all") for (const s of ok) await gpuBench({ op: "scenario", scenario: s }, 5, s);
if (mode === "stress" || mode === "all") {
  // Ramp a GPU-filled world until a limit breaks it.
  for (const [w, d, h] of [[256, 256, 64], [512, 256, 64], [512, 512, 64], [1024, 512, 64], [1024, 1024, 64], [1024, 1024, 128], [2048, 1024, 128], [2048, 2048, 128]]) {
    try { await gpuBench({ op: "terrain", width: w, depth: d, height: h, seed: 7 }, 3, "terrain"); }
    catch (err) { out({ stress_break: `${w}x${d}x${h}`, cells: w * d * h, reason: String(err.message || err) }); break; }
  }
}
process.exit(0);

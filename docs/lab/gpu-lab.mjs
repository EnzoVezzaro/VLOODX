// GPU World page. Starts the Blood engine (WebAssembly) and the WebGPU
// binding; every world, camera, edit and schedule comes from Blood, every
// tick and frame runs in WGSL on the GPU. No CPU fallback.
import { Engine, GpuWorld } from "./gpu/binding.mjs";

const $ = (id) => document.getElementById(id);
const SCENES = [[2, "Voxel structures"], [3, "Bridge & support"], [4, "Isometric city"], [5, "City stress test"], [6, "Prism burst"],
  [7, "Storm vortex"], [8, "Living fountain"], [12, "Caribbean coastal plaza"], [13, "River highlands"], [15, "Tidal archipelago"], [18, "Dry Highlands"]];
const TERRAIN = [[256, 256, 64], [512, 512, 64], [1024, 512, 64], [1024, 1024, 64], [2048, 1024, 64], [2048, 2048, 64], [2048, 2048, 128]];
for (const [s, name] of SCENES) $("world").add(new Option(name, `s${s}`, false, s === 12));
for (const [w, d, h] of TERRAIN) $("world").add(new Option(`GPU terrain ${w}×${d}×${h} · ${(w * d * h / 1e6).toFixed(1)} M voxels`, `t${w}x${d}x${h}`));

let world, layout, playing = true, turn = 0, zoom = 1000, tool = { tool: "put", material: 2 }, stopped = false;
const stats = { fps: 0, frame: 0, tick: 0, raster: 0 };

function stop(err) {
  stopped = true;
  $("error").hidden = false;
  $("error").textContent = `GPU world stopped (no fallback):\n${err?.message || err}`;
  console.error(err);
}
window.addEventListener("unhandledrejection", (e) => stop(e.reason));

function view() {
  const c = $("canvas"), dpr = Math.min(devicePixelRatio || 1, 2);
  const s = Math.min(1, 1920 / (c.clientWidth * dpr), 1080 / (c.clientHeight * dpr));
  const fw = Math.max(96, Math.floor(c.clientWidth * dpr * s)), fh = Math.max(96, Math.floor(c.clientHeight * dpr * s));
  if (c.width !== fw || c.height !== fh) { c.width = fw; c.height = fh; }
  return { fw, fh, fit_width: fw, fit_height: fh, zoom, turn, pan_x: 0, pan_y: 0, shadows: true };
}

async function load(value) {
  const t = performance.now();
  if (value[0] === "s") layout = await world.load({ op: "scenario", scenario: Number(value.slice(1)) });
  else { const [w, d, h] = value.slice(1).split("x").map(Number); layout = await world.load({ op: "terrain", width: w, depth: d, height: h, seed: 7 }); }
  stats.load = performance.now() - t;
}

async function frame() {
  if (stopped) return;
  try {
    const t0 = performance.now();
    if (playing) { world.tick(Number($("ticks").value)); await world.done(); }
    const t1 = performance.now();
    world.render(view()); await world.done();
    const t2 = performance.now();
    stats.tick = t1 - t0; stats.raster = t2 - t1;
    stats.fps = 0.9 * stats.fps + 0.1 * (1000 / Math.max(1, performance.now() - (stats.last || t0)));
    stats.last = performance.now();
    const mb = (layout.cells * 12 + layout.bricks * 4 + $("canvas").width * $("canvas").height * 8) / 1048576;
    $("stats").textContent = `${layout.width}×${layout.depth}×${layout.height} · ${(layout.cells / 1e6).toFixed(2)} M cells\n` +
      `tick ${stats.tick.toFixed(1)} ms · raster ${stats.raster.toFixed(1)} ms · ${stats.fps.toFixed(0)} fps\n` +
      `GPU memory ${mb.toFixed(0)} MB · ${$("canvas").width}×${$("canvas").height} px`;
    requestAnimationFrame(frame);
  } catch (err) { stop(err); }
}

async function edit(ev) {
  const c = $("canvas"), r = c.getBoundingClientRect();
  const px = Math.floor((ev.clientX - r.left) * c.width / r.width), py = Math.floor((ev.clientY - r.top) * c.height / r.height);
  const owner = await world.ownerAt(py * c.width + px);
  const pick = world.engine.gpu({ op: "pick", owner, turn }).reply;
  if (!pick.hit) return;
  if (tool.tool === "put") world.edit([{ op: "edit", edit: 1, x: pick.nx, y: pick.ny, z: pick.nz, material: tool.material }]);
  else if (tool.tool === "erase") world.edit([{ op: "edit", edit: 2, x: pick.x, y: pick.y, z: pick.z }]);
  else if (tool.tool === "break") world.edit([{ op: "edit", edit: 3, x: pick.x, y: pick.y, z: pick.z }]);
  else {
    const body = await world.bodyAt(pick.index);
    if (!body) return;
    world.edit([{ op: "edit", edit: tool.tool === "detach" ? 4 : 5, body }]);
  }
}

async function bench() {
  const out = [];
  const note = (s) => { out.push(s); $("bench").textContent = out.join("\n"); };
  note("cells      tick ms  raster ms  MB");
  playing = false;
  for (const [w, d, h] of TERRAIN) {
    try {
      layout = await world.load({ op: "terrain", width: w, depth: d, height: h, seed: 7 });
      const v = view(), tk = [], rs = [];
      for (let k = 0; k < 5; k++) {
        let t = performance.now(); world.tick(1); await world.done(); tk.push(performance.now() - t);
        t = performance.now(); world.render(v); await world.done(); rs.push(performance.now() - t);
      }
      const m = (a) => a.sort((x, y) => x - y)[2].toFixed(1);
      note(`${(w * d * h / 1e6).toFixed(1).padStart(6)} M  ${m(tk).padStart(7)}  ${m(rs).padStart(9)}  ${((w * d * h * 12) / 1048576).toFixed(0)}`);
    } catch (err) { note(`breaks at ${(w * d * h / 1e6).toFixed(1)} M: ${err.message.split("\n")[0]}`); break; }
  }
  playing = true;
}

try {
  const wasm = await WebAssembly.instantiateStreaming(fetch(new URL("vloodx-lab.wasm", import.meta.url)), {});
  const engine = new Engine(wasm.instance.exports);
  const sources = Object.fromEntries(await Promise.all(["matter", "raster", "present"].map(async (k) =>
    [k, await (await fetch(new URL(`gpu/${k}.wgsl`, import.meta.url))).text()])));
  if (!navigator.gpu) throw new Error("This browser has no WebGPU. The GPU world has no fallback engine.");
  const context = $("canvas").getContext("webgpu"), format = navigator.gpu.getPreferredCanvasFormat();
  world = await GpuWorld.open({ gpu: navigator.gpu, engine, sources, context, format });
  context.configure({ device: world.device, format, alphaMode: "opaque" });
  const info = world.adapter.info || {};
  $("adapter").textContent = `Blood 0.0.26 · WebGPU · ${info.vendor || ""} ${info.architecture || info.description || ""}`.trim();
  await load($("world").value);
  $("world").onchange = () => load($("world").value).catch(stop);
  $("play").onclick = () => { playing = !playing; $("play").textContent = playing ? "Pause" : "Play"; $("play").setAttribute("aria-pressed", playing); };
  $("turn").onclick = () => { turn = (turn + 1) % 4; };
  $("zoomIn").onclick = () => { zoom = Math.min(16000, Math.round(zoom * 1.25)); };
  $("zoomOut").onclick = () => { zoom = Math.max(100, Math.round(zoom / 1.25)); };
  for (const b of $("tools").children) b.onclick = () => {
    for (const o of $("tools").children) o.setAttribute("aria-pressed", o === b);
    tool = { tool: b.dataset.tool, material: Number(b.dataset.material || 0) };
  };
  $("vehicle").onclick = () => { try { world.vehicle(4, 4, layout.height - 10); } catch (err) { stop(err); } };
  $("canvas").onclick = (ev) => edit(ev).catch(stop);
  $("runBench").onclick = () => bench().catch(stop);
  requestAnimationFrame(frame);
} catch (err) { stop(err); }

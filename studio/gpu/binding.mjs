// Vloodx WebGPU binding. Moves the bytes Blood writes into GPU buffers and
// records the dispatches Blood lists, in order. It computes no physics, no
// raster, no camera, no index and no schedule: every size, block and record
// comes from the Blood engine (src/lab_gpu.blood, src/voxel_gpu.blood).
// There is no CPU fallback: any WebGPU or engine failure throws.

const KINDS = ["cs_want", "cs_claim", "cs_apply", "cs_clear", "cs_rigid_reset", "cs_rigid_check",
  "cs_rigid_move", "cs_bricks", "cs_bricks_zero", "cs_fill", "cs_edit"];
const BRICKS = 7, BRICKS_ZERO = 8, FILL = 9, EDIT = 10;
const enc = new TextEncoder(), dec = new TextDecoder();

export class GpuFailure extends Error {}
const fail = (m) => { throw new GpuFailure(m); };

// Blood engine (WebAssembly) access: one JSON request, binary out, JSON reply.
export class Engine {
  constructor(exports) {
    this.e = exports;
    this.e.__wasm_call_ctors?.();
    this.lab = this.e.vloodx_lab_open();
    if (!this.lab) fail("The Vloodx engine failed to start");
    this.cap = 0; this.out = 0;
  }
  scratch(n) {
    if (n <= this.cap) return;
    if (this.out) this.e.blood_free(this.out, this.cap, 16);
    this.out = this.e.blood_alloc(n, 16) >>> 0;
    if (!this.out) fail("Engine out of memory");
    this.cap = n;
  }
  text(n) {
    const q = this.e.blood_alloc(n, 16) >>> 0;
    if (!q) fail("Engine out of memory");
    const got = Number(this.e.vloodx_lab_reply(this.lab, q, n));
    const t = dec.decode(new Uint8Array(this.e.memory.buffer, q, got));
    this.e.blood_free(q, n);
    return t;
  }
  raw(fn, request) {
    const req = enc.encode(JSON.stringify(request)), size = Math.max(1, req.length);
    const p = this.e.blood_alloc(size, 16) >>> 0;
    if (!p) fail("Engine out of memory");
    new Uint8Array(this.e.memory.buffer, p, req.length).set(req);
    const n = Number(fn(p, req.length));
    this.e.blood_free(p, size);
    if (!n) fail("The Vloodx engine stopped");
    const reply = JSON.parse(this.text(n));
    if (reply.error) fail(reply.error);
    return reply;
  }
  // GPU request; returns the reply and a view of the binary result.
  gpu(request) {
    const reply = this.raw((p, n) => this.e.vloodx_gpu_call(this.lab, p, n, this.out, this.cap), request);
    const bytes = reply.bytes ? new Uint8Array(this.e.memory.buffer, this.out, reply.bytes) : null;
    return { reply, bytes };
  }
  // Native lab command (the CPU engine, for reference measurements only).
  lab_call(request) {
    return this.raw((p, n) => this.e.vloodx_lab_call(this.lab, p, n), request).state;
  }
  input() { return new Uint8Array(this.e.memory.buffer, this.out, this.cap); }
}

export class GpuWorld {
  static async open({ gpu, engine, sources, context = null, format = null }) {
    if (!gpu) fail("WebGPU is not available here. The GPU world has no fallback engine.");
    const adapter = await gpu.requestAdapter({ powerPreference: "high-performance" });
    if (!adapter) fail("No WebGPU adapter. The GPU world has no fallback engine.");
    const limits = {
      maxStorageBufferBindingSize: adapter.limits.maxStorageBufferBindingSize,
      maxBufferSize: adapter.limits.maxBufferSize,
      maxStorageBuffersPerShaderStage: Math.min(10, adapter.limits.maxStorageBuffersPerShaderStage),
    };
    const device = await adapter.requestDevice({ requiredLimits: limits });
    // Kernel compile errors stop here, loudly, with the WGSL message.
    for (const [name, code] of Object.entries(sources)) {
      const info = await device.createShaderModule({ code }).getCompilationInfo();
      const errors = info.messages.filter((m) => m.type === "error");
      if (errors.length) fail(`${name}.wgsl: ` + errors.map((m) => `${m.lineNum}:${m.linePos} ${m.message}`).join("; "));
    }
    device.pushErrorScope("validation");
    const world = new GpuWorld(adapter, device, engine, sources, context, format);
    const bad = await device.popErrorScope();
    if (bad) fail(`WebGPU pipeline: ${bad.message}`);
    return world;
  }
  constructor(adapter, device, engine, sources, context, format) {
    Object.assign(this, { adapter, device, engine, context, format });
    this.errors = [];
    device.lost?.then((info) => this.errors.push(`GPU device lost: ${info.message}`));
    device.addEventListener?.("uncapturederror", (ev) => this.errors.push(ev.error.message));
    const storage = (n, ro = false) => ({ binding: n, visibility: GPUShaderStage.COMPUTE, buffer: { type: ro ? "read-only-storage" : "storage" } });
    this.matterLayout = device.createBindGroupLayout({ entries: [
      { binding: 0, visibility: GPUShaderStage.COMPUTE, buffer: { type: "uniform", hasDynamicOffset: true, minBindingSize: 48 } },
      ...[1, 2, 3, 4, 5, 6, 7, 8].map((n) => storage(n)),
    ] });
    const matter = device.createShaderModule({ code: sources.matter });
    const ml = device.createPipelineLayout({ bindGroupLayouts: [this.matterLayout] });
    this.kinds = KINDS.map((entryPoint) => device.createComputePipeline({ layout: ml, compute: { module: matter, entryPoint } }));
    this.rasterLayout = device.createBindGroupLayout({ entries: [
      { binding: 0, visibility: GPUShaderStage.COMPUTE, buffer: { type: "uniform" } },
      storage(1, true), storage(2, true), storage(3, true), storage(4), storage(5),
    ] });
    this.raster = device.createComputePipeline({ layout: device.createPipelineLayout({ bindGroupLayouts: [this.rasterLayout] }),
      compute: { module: device.createShaderModule({ code: sources.raster }), entryPoint: "cs_raster" } });
    if (context) {
      const module = device.createShaderModule({ code: sources.present });
      this.presentLayout = device.createBindGroupLayout({ entries: [
        { binding: 0, visibility: GPUShaderStage.FRAGMENT, buffer: { type: "uniform" } },
        { binding: 1, visibility: GPUShaderStage.FRAGMENT, buffer: { type: "read-only-storage" } },
      ] });
      this.present = device.createRenderPipeline({ layout: device.createPipelineLayout({ bindGroupLayouts: [this.presentLayout] }),
        vertex: { module, entryPoint: "vs_present" }, fragment: { module, entryPoint: "fs_present", targets: [{ format }] } });
    }
    this.passBuffer = device.createBuffer({ size: 256, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    this.camera = device.createBuffer({ size: 64, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  }
  buffer(size, usage = GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST | GPUBufferUsage.COPY_SRC) {
    return this.device.createBuffer({ size: Math.max(16, size), usage });
  }
  check() { if (this.errors.length) fail(this.errors.join("; ")); }

  // Loads a native scenario (uploaded from the Blood world) or a synthetic
  // terrain filled on the GPU. Returns Blood's layout reply.
  async load(request) {
    const eng = this.engine;
    eng.scratch(1 << 20);
    let { reply, bytes } = eng.gpu({ ...request, limit: this.device.limits.maxStorageBufferBindingSize });
    const layout = reply, terrain = bytes ? bytes.slice() : null;
    this.layout = layout;
    this.destroyWorld();
    const cells = layout.cells, d = this.device;
    eng.scratch(Math.max(1 << 20, layout.native ? layout.world_bytes : 0, layout.plan_tick_bytes * 8));
    this.state = this.buffer(cells * 4);
    this.slot = this.buffer(cells * 4);
    this.body = this.buffer(cells * 4);
    this.want = this.buffer(layout.width * layout.depth * 4);
    this.claim = this.buffer(layout.width * layout.depth * 12);
    this.bricks = this.buffer(layout.bricks * 4);
    this.parts = this.buffer(65536 * 8);
    this.edits = this.buffer(1 << 20);
    this.palette = this.buffer(1024, GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST);
    d.queue.writeBuffer(this.palette, 0, new Uint32Array(layout.palette));
    this.plan = d.createBuffer({ size: layout.plan_tick_bytes * 8, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    this.matterGroup = (planBuffer) => d.createBindGroup({ layout: this.matterLayout, entries: [
      { binding: 0, resource: { buffer: planBuffer, size: 48 } },
      ...[this.state, this.slot, this.body, this.want, this.claim, this.bricks, this.parts, this.edits]
        .map((buffer, k) => ({ binding: k + 1, resource: { buffer } })),
    ] });
    this.planGroup = this.matterGroup(this.plan);
    this.passGroup = this.matterGroup(this.passBuffer);
    if (layout.native) {
      ({ bytes } = eng.gpu({ op: "pack" }));
      const n = cells * 4;
      d.queue.writeBuffer(this.state, 0, bytes, 0, n);
      d.queue.writeBuffer(this.slot, 0, bytes, n, n);
      d.queue.writeBuffer(this.body, 0, bytes, 2 * n, n);
    } else {
      d.queue.writeBuffer(this.edits, 0, terrain);
      this.pass({ op: "pass", kind: FILL });
    }
    this.pass({ op: "pass", kind: BRICKS_ZERO });
    this.pass({ op: "pass", kind: BRICKS });
    this.frameSize = 0;
    await d.queue.onSubmittedWorkDone();
    this.check();
    return layout;
  }
  destroyWorld() {
    for (const b of ["state", "slot", "body", "want", "claim", "bricks", "parts", "edits", "palette", "plan", "frame", "owner"]) {
      this[b]?.destroy(); this[b] = null;
    }
  }
  pass(request) {
    const { bytes } = this.engine.gpu(request);
    this.device.queue.writeBuffer(this.passBuffer, 0, bytes);
    const c = this.device.createCommandEncoder(), p = c.beginComputePass();
    this.dispatch(p, bytes, 0, this.passGroup, true);
    p.end(); this.device.queue.submit([c.finish()]);
  }
  dispatch(pass, bytes, at, group, single) {
    const w = new DataView(bytes.buffer, bytes.byteOffset + at, 16);
    pass.setPipeline(this.kinds[w.getUint32(0, true)]);
    pass.setBindGroup(0, group, [single ? 0 : at]);
    pass.dispatchWorkgroups(w.getUint32(4, true), w.getUint32(8, true), w.getUint32(12, true));
  }
  // Runs `ticks` matter ticks: Blood's plan, recorded block by block.
  tick(ticks = 1) {
    const { reply, bytes } = this.engine.gpu({ op: "plan", ticks });
    this.device.queue.writeBuffer(this.plan, 0, bytes);
    const c = this.device.createCommandEncoder(), p = c.beginComputePass();
    for (let at = 0; at < reply.bytes; at += 256) this.dispatch(p, bytes, at, this.planGroup, false);
    p.end(); this.device.queue.submit([c.finish()]);
    return reply;
  }
  // Applies Blood-validated edit records (put, erase, break, detach, release).
  edit(requests) {
    const records = [];
    for (const r of requests) {
      const { reply, bytes } = this.engine.gpu(r);
      records.push(bytes.slice(0, reply.bytes));
    }
    let at = 0;
    for (const r of records) { this.device.queue.writeBuffer(this.edits, at, r); at += r.length; }
    this.pass({ op: "pass", kind: EDIT, count: at / 32 });
  }
  vehicle(x, y, z) {
    const { reply, bytes } = this.engine.gpu({ op: "vehicle", x, y, z });
    this.device.queue.writeBuffer(this.edits, 0, bytes.slice(0, reply.bytes));
    this.pass({ op: "pass", kind: EDIT, count: reply.count });
    return reply;
  }
  // Rasterizes the GPU world from Blood's camera and, with a canvas,
  // presents it. The frame and owner buffers stay on the GPU.
  render(view) {
    const { reply, bytes } = this.engine.gpu({ op: "view", ...view });
    const d = this.device, size = view.fw * view.fh * 4;
    if (size !== this.frameSize) {
      this.frame?.destroy(); this.owner?.destroy();
      this.frame = this.buffer(size); this.owner = this.buffer(size);
      this.frameSize = size;
      this.rasterGroup = d.createBindGroup({ layout: this.rasterLayout, entries: [this.camera, this.state, this.bricks, this.palette, this.frame, this.owner]
        .map((buffer, binding) => ({ binding, resource: { buffer } })) });
      if (this.present) this.presentGroup = d.createBindGroup({ layout: this.presentLayout, entries: [this.camera, this.frame]
        .map((buffer, binding) => ({ binding, resource: { buffer } })) });
    }
    d.queue.writeBuffer(this.camera, 0, bytes, 0, 64);
    const c = d.createCommandEncoder(), p = c.beginComputePass();
    p.setPipeline(this.raster); p.setBindGroup(0, this.rasterGroup); p.dispatchWorkgroups(reply.gx, reply.gy, 1);
    p.end();
    if (this.present && this.context) {
      const r = c.beginRenderPass({ colorAttachments: [{ view: this.context.getCurrentTexture().createView(), loadOp: "clear", storeOp: "store", clearValue: [0, 0, 0, 1] }] });
      r.setPipeline(this.present); r.setBindGroup(0, this.presentGroup); r.draw(3); r.end();
    }
    d.queue.submit([c.finish()]);
  }
  async done() { await this.device.queue.onSubmittedWorkDone(); this.check(); }
  async read(buffer, offset, size) {
    const d = this.device, out = d.createBuffer({ size, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
    const c = d.createCommandEncoder(); c.copyBufferToBuffer(buffer, offset, out, 0, size); d.queue.submit([c.finish()]);
    await out.mapAsync(GPUMapMode.READ);
    const copy = new Uint8Array(out.getMappedRange()).slice();
    out.unmap(); out.destroy(); this.check();
    return copy;
  }
  // Picking: the owner word under one pixel, read back (4 bytes).
  async ownerAt(index) { return new Uint32Array((await this.read(this.owner, index * 4, 4)).buffer)[0]; }
  async bodyAt(cell) { return new Uint32Array((await this.read(this.body, cell * 4, 4)).buffer)[0]; }
  async frameBytes() { return [await this.read(this.frame, 0, this.frameSize), await this.read(this.owner, 0, this.frameSize)]; }
  // Brings the GPU world back into the native Blood authority.
  async sync() {
    const n = this.layout.cells * 4;
    const parts = [await this.read(this.state, 0, n), await this.read(this.slot, 0, n), await this.read(this.body, 0, n)];
    const into = this.engine.input();
    parts.forEach((p, k) => into.set(p, k * n));
    return this.engine.gpu({ op: "apply" }).reply;
  }
}

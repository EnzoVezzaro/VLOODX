// Loader only: starts the Blood-compiled Vloodx engine (vloodx-lab.wasm)
// in this worker and hands it JSON commands. No physics or rendering here.
const enc = new TextEncoder(), dec = new TextDecoder();
let e, lab;
const ready = (async () => {
  const url = new URL("vloodx-lab.wasm", import.meta.url);
  const { instance } = await WebAssembly.instantiateStreaming(fetch(url), {});
  e = instance.exports;
  e.__wasm_call_ctors?.();
  lab = e.vloodx_lab_open();
  if (!lab) throw new Error("The Vloodx engine failed to start");
})();
self.onmessage = async ({ data: { id, request } }) => {
  try {
    await ready;
    const req = enc.encode(request), size = Math.max(1, req.length);
    const p = e.blood_alloc(size, 16) >>> 0;
    if (!p) throw new Error("Engine out of memory");
    new Uint8Array(e.memory.buffer, p, req.length).set(req);
    const n = Number(e.vloodx_lab_call(lab, p, req.length));
    e.blood_free(p, size);
    if (!n) throw new Error("The Vloodx engine stopped");
    const q = e.blood_alloc(n, 16) >>> 0;
    if (!q) throw new Error("Engine out of memory");
    const got = Number(e.vloodx_lab_reply(lab, q, n));
    const text = dec.decode(new Uint8Array(e.memory.buffer, q, got));
    e.blood_free(q, n);
    self.postMessage({ id, text });
  } catch (err) {
    self.postMessage({ id, error: String(err?.message || err) });
  }
};

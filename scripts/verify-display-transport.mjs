// Ordinary, exact transport tests. No rendering or physics is implemented here.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {performance} from 'node:perf_hooks';
import {unpackFrame,updateDisplayFrame} from '../studio/native-frame.mjs';
const digest=a=>createHash('sha256').update(a).digest('hex');
const eq=(a,b)=>{assert.equal(a.serial,b.serial);assert.deepEqual(a.rgba,b.rgba);assert.deepEqual(a.owners,b.owners)};
const word=n=>Array.from({length:4},(_,i)=>String.fromCharCode(48+((n>>>(i*6))&63))).join('');
const run=(n,rgb,owner)=>String.fromCharCode(47+n)+word(rgb)+word(owner);
const skip=n=>'/'+word(n);
const N=96*96;
const full={width:96,height:96,serial:1,base:0,delta:false,visible_pixels:64,pixels:run(64,0xABCDEF,5)+run(64,0,0).repeat(N/64-1)};
const delta={...full,serial:2,base:1,delta:true,visible_pixels:65,pixels:skip(63)+run(2,0x123456,0xffffff)+skip(N-65)};
let prev=updateDisplayFrame(full),legacy=unpackFrame(full);
const originalOwners=legacy.owners.slice(),originalRgb=legacy.rgba.slice();
const immutable=unpackFrame(delta,legacy);
assert.deepEqual(legacy.owners,originalOwners);assert.deepEqual(legacy.rgba,originalRgb);
for(const bad of [
 {...delta,pixels:delta.pixels.slice(0,-1)}, {...delta,pixels:delta.pixels+'x'},
 {...delta,pixels:skip(0)+delta.pixels}, {...delta,pixels:skip(N+1)},
 {...delta,pixels:skip(63)+run(2,0,1).slice(0,-1)+'\u0100'+skip(N-65)},
 {...delta,visible_pixels:64}, {...delta,base:0}, {...delta,serial:4},
 {...delta,width:97}, {...delta,visible_pixels:-1}, {...delta,visible_pixels:NaN},
]){
 assert.throws(()=>updateDisplayFrame(bad,prev));
 assert.deepEqual(prev.owners,originalOwners);assert.deepEqual(prev.rgba,originalRgb);
}
const updated=updateDisplayFrame(delta,prev);
eq(updated,immutable);assert.equal(updated.rgba,prev.rgba);assert.equal(updated.owners,prev.owners);
assert.throws(()=>updateDisplayFrame(delta,prev)); // consumed lease
const idle={...delta,serial:3,base:2,pixels:skip(N)};
const next=updateDisplayFrame(idle,updated);
eq(next,unpackFrame(idle,immutable));assert.equal(next.changed,false);assert.equal(next.rgba,updated.rgba);
assert.throws(()=>updateDisplayFrame({...idle,serial:4,base:3,pixels:skip(N-1)},next));
assert.throws(()=>updateDisplayFrame({...full,base:1},next));
const reset=updateDisplayFrame({...full,serial:10},next);assert.notEqual(reset.rgba,next.rgba);
assert.throws(()=>updateDisplayFrame({...idle,base:3,serial:4},next)); // reset invalidates prior lease
const wrap=updateDisplayFrame({...full,serial:2147483647});
assert.equal(updateDisplayFrame({...idle,serial:1,base:2147483647,visible_pixels:64},wrap).serial,1);
assert.throws(()=>updateDisplayFrame({...idle,base:10,serial:11,visible_pixels:64},{...reset}));
console.log('PASS synthetic record framing, visibility changes, serial wrap, stale lease, transactional malformed rejection, reset and legacy immutability');

// Published artifact, not a mock renderer. Use exact native Blood packet history.
const wasm=readFileSync(new URL('../docs/lab/vloodx-lab.wasm',import.meta.url));
const {instance}=await WebAssembly.instantiate(wasm,{});
const e=instance.exports;e.__wasm_call_ctors?.();
const h=e.vloodx_lab_open(),enc=new TextEncoder(),dec=new TextDecoder();
assert(h);
function call(args){
 const req=enc.encode(JSON.stringify(args)),p=e.blood_alloc(req.length,16)>>>0;
 assert(p);new Uint8Array(e.memory.buffer,p,req.length).set(req);
 let n;try{n=Number(e.vloodx_lab_call(h,p,req.length))}finally{e.blood_free(p,req.length)}
 assert(n);const q=e.blood_alloc(n,16)>>>0;assert(q);
 let r;try{const got=Number(e.vloodx_lab_reply(h,q,n));assert.equal(got,n);r=JSON.parse(dec.decode(new Uint8Array(e.memory.buffer,q,got)))}finally{e.blood_free(q,n)}
 assert(!r.error,r.error);return r.state;
}
let actual,oldActual,checks=0,bytes=0;
function verify(f){
 oldActual=unpackFrame(f,f.delta?oldActual:null);
 const prior=actual;actual=updateDisplayFrame(f,prior);eq(actual,oldActual);
 if(f.delta){assert.equal(actual.rgba,prior.rgba);assert.equal(actual.owners,prior.owners)}
 checks++;bytes+=f.pixels.length;return f;
}
const view={op:'frame',fw:1920,fh:1080,detail:1};
call({op:'reset',scenario:0});
const before=call({op:'snapshot'});
const f0=verify(call(view));
const stable=verify(call({...view,base:f0.serial}));
assert(stable.delta);assert.equal(stable.pixels.length,5);assert(!actual.changed);
assert.deepEqual(call({op:'snapshot'}),before);
const changed=verify(call({...view,op:'step_frame',steps:1,base:stable.serial,compact:true}).frame);
assert.equal(changed.tick,before.tick+1);assert(changed.delta);
const after=call({op:'snapshot'});
assert.equal(after.tick,before.tick+1);assert.equal(after.occupied,before.occupied);
const newView=verify(call({...view,zoom:1500,base:0}));
assert(!newView.delta);assert.equal(newView.tick,after.tick);
assert.deepEqual(call({op:'snapshot'}),after);
const low=verify(call({...view,fw:320,fh:180,base:0}));
assert.equal(low.tick,after.tick);
call({op:'reset',scenario:19});
const mixed=verify(call({...view,fw:320,fh:180,base:0}));
assert(mixed.mixed_owner_ids.length>0);assert.equal(mixed.mixed_mode,true);
verify(call({...view,fw:320,fh:180,base:mixed.serial}));
console.log(JSON.stringify({wasm_sha256:digest(wasm),wasm_bytes:wasm.length,actual_packets:checks,packet_bytes:bytes,full_bytes:f0.pixels.length,unchanged_bytes:stable.pixels.length,step_delta_bytes:changed.pixels.length,initial_tick:before.tick,final_tick:after.tick,occupied:after.occupied,mixed_owner_ids:mixed.mixed_owner_ids.length,final_rgba_sha:digest(actual.rgba),final_owner_sha:digest(Buffer.from(actual.owners.buffer))}));

// Replay the exact captured unchanged FHD payload, varying only serial/base
// in accordance with the native protocol. Decode-only; NOT FPS or native speed.
function sample(fn,rounds=36){
 let a=fn(f0),times=[];
 for(let i=0;i<rounds;i++){
  const packet={...stable,base:a.serial,serial:a.serial%2147483647+1};
  const t=performance.now();a=fn(packet,a);times.push(performance.now()-t);
 }
 assert.equal(digest(a.rgba),digest(unpackFrame(f0).rgba));
 times.sort((a,b)=>a-b);return {p50:times[Math.floor(times.length*.5)],p95:times[Math.floor(times.length*.95)]};
}
sample(unpackFrame,4);sample(updateDisplayFrame,4);
const traces=[sample(unpackFrame),sample(updateDisplayFrame),sample(updateDisplayFrame),sample(unpackFrame)];
console.log(JSON.stringify({decode_only_replay_ms_ABBA:traces,frame_pixels:f0.width*f0.height,previous_buffer_copy_bytes_legacy:f0.width*f0.height*8,new:0,unchanged_owner_scan_entries_legacy:f0.width*f0.height,new_unchanged_owner_scan_entries:0}));
assert.equal(readFileSync(new URL('../studio/native-frame.mjs',import.meta.url),'utf8'),readFileSync(new URL('../docs/lab/native-frame.mjs',import.meta.url),'utf8'));
assert.equal(readFileSync(new URL('../studio/lab.js',import.meta.url),'utf8'),readFileSync(new URL('../docs/lab/lab.js',import.meta.url),'utf8'));
console.log('PASS published Blood packet RGB/owner parity, physical tick/occupancy unchanged by frame, mixed owner dictionary and hosted JS synchronization.');

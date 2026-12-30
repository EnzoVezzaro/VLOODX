process.on("uncaughtException",error=>{console.error(error.message); console.error(String(error.stack).split("\n").slice(1,3).map(x=>x.slice(-180)).join("\n"));process.exit(1)});
// Runs actual Lab JS handlers with a deterministic DOM adapter and real Blood
// WASM. No browser DOM/compositor claim; page smoke is a separate gate.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
const wasm=readFileSync(process.argv[2]||new URL('../docs/lab/vloodx-lab.wasm',import.meta.url));
const {instance}=await WebAssembly.instantiate(wasm,{}), e=instance.exports;
e.__wasm_call_ctors?.();const h=e.vloodx_lab_open(),enc=new TextEncoder(),dec=new TextDecoder();
const calls=[];
function native(args){
 calls.push(args);
 const req=enc.encode(JSON.stringify(args)),p=e.blood_alloc(req.length,16)>>>0;
 new Uint8Array(e.memory.buffer,p,req.length).set(req);
 let n;try{n=Number(e.vloodx_lab_call(h,p,req.length))}finally{e.blood_free(p,req.length)}
 const q=e.blood_alloc(n,16)>>>0;
 try{return JSON.parse(dec.decode(new Uint8Array(e.memory.buffer,q,Number(e.vloodx_lab_reply(h,q,n)))))}finally{e.blood_free(q,n)}
}
const html=readFileSync(new URL('../studio/index.html',import.meta.url),'utf8');
function el(tag='div'){
 const nodes=new Map();
 return {tag,dataset:{},children:[],value:'',textContent:'',hidden:false,disabled:false,
  selectedOptions:[{text:'Brick'}],validity:{valid:true},classList:{toggle(){},add(){},remove(){},contains(){return false}},
  append(...xs){this.children.push(...xs)},setAttribute(k,v){this[k]=v},addEventListener(){},
  querySelector(k){if(!nodes.has(k))nodes.set(k,el());return nodes.get(k)},closest(k){return this.querySelector(k)},
  querySelectorAll(k){return this.children.filter(c=>k==='[data-mode]'&&c.dataset.mode)},
  getBoundingClientRect(){return {left:0,top:0,width:640,height:480}},getContext(){return {putImageData(){}}}};
}
const ids=new Map(),modes=[],weather=[],filters=[];
for(const token of html.matchAll(/<([\w-]+)\s+([^>]+)>/g)){
 const attrs=token[2],n=el(token[1]);
 for(const match of attrs.matchAll(/([\w-]+)="([^"]*)"/g)){
  const [,k,v]=match;
  if(k==='id')ids.set(v,n);
  if(k.startsWith('data-'))n.dataset[k.slice(5)]=v;
 }
 if(n.dataset.mode)modes.push(n);
 if(n.dataset.weather)weather.push(n);
 if(n.dataset.filter)filters.push(n);
}
const get=id=>{assert(ids.has(id),'Missing actual HTML element: '+id);return ids.get(id)};
get('sceneFilter').children=filters;
get('belt').children=['hand','pan'].map(get).concat(modes.filter(b=>['inspect','paint','erase','ripple'].includes(b.dataset.mode)));
get('detail').value='16';get('surfaceMaterials').value='recipe';get('solver').value='cached';get('tickRate').value='1';get('batch').value='5';
const powers=el(),hint=el(),store=new Map();
globalThis.document={getElementById:get,createElement:el,body:el(),addEventListener(){},
 querySelector:k=>k==='meta[name="vloodx-token"]'?{content:'local'}:k==='.powers'?powers:k==='.hint'?hint:k==='dialog[open]'?null:k==='[data-mode="micro_open"]'?modes.find(n=>n.dataset.mode==='micro_open'):el(),
 querySelectorAll:k=>k==='[data-mode]'?modes:k==='[data-weather]'?weather:k==='.scene'?get('scenes').children:[]};
globalThis.localStorage={getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v)};
globalThis.devicePixelRatio=1;globalThis.ImageData=class{constructor(data,width,height){Object.assign(this,{data,width,height})}};
globalThis.ResizeObserver=class{observe(){}};
globalThis.fetch=async(url,{body})=>{const r=native(JSON.parse(body));return {ok:!r.error,text:async()=>JSON.stringify(r)}};
const moduleUrl=new URL('../studio/lab.js',import.meta.url),source=readFileSync(moduleUrl,'utf8');
const start=source.indexOf('if(hosted){\n const controls=');
assert(start>0);
const executable=source.slice(0,start).replaceAll('"./native-frame.mjs"',JSON.stringify(new URL('./native-frame.mjs',moduleUrl).href)).replaceAll('"./lab-labels.mjs"',JSON.stringify(new URL('./lab-labels.mjs',moduleUrl).href));
const lab=await import('data:text/javascript;base64,'+Buffer.from(executable+`
 // Disable only clock scheduling for deterministic handler-level test.
 resume=()=>{};
 width=640;height=480;
 export {resetScene,edit,tool,advance,refreshShallow,frameRequest,nativePlaybackHz,call};
 export const idle=async()=>{await tail;await frameTask};
 export const display=()=>({state,nativeImage,mode,scene,shallowMode});
`).toString('base64'));
const wait=lab.idle;
function clickCell(x,y,z){
 const {state,nativeImage:f}=lab.display();
 const target=(z*state.depth+y)*state.width+x+1;
 const index=f.owners.findIndex(o=>o===target*4);
 assert(index>=0,'No native top owner '+[x,y,z]);
 lab.edit(index%f.width+.5,Math.floor(index/f.width)+.5);
}
assert.equal(get('sceneTotal').textContent,'22 SCENES');
assert.deepEqual(filters.map(b=>b.querySelector('small').textContent),['6','16','22']);
for(const scene of [20,21]){
 await lab.resetScene(scene);await wait();
 assert.equal(lab.nativePlaybackHz(),120);assert.equal(lab.frameRequest().detail,1);assert.equal(lab.frameRequest().grid,false);
 assert.equal(get('physicalCubeSize').disabled,true);
 assert.equal(get('legacyEditSection').hidden,true);assert.equal(powers.hidden,true);
 assert.equal(get('shallowPanel').hidden,false);assert.equal(get('shallowLift').hidden,scene===20);
 assert.match(get('shallowLedger').textContent,/tick|kg/);
 assert.equal(lab.display().nativeImage.serial>0,true);
 lab.tool('paint');assert.equal(lab.display().mode,'inspect'); // unsupported mode cannot route
 clickCell(2,2,1);await wait();
 assert.match(get('shallowProbe').textContent,/Native top-down ray/);
 assert.match(get('inspector').textContent,scene===20?/256\/256 Q/:/static #/);
 if(scene===20){lab.tool('shallow_remove');clickCell(2,2,1);await wait()}
 else{lab.tool('shallow_lift');clickCell(2,2,1);await wait();clickCell(5,2,0);await wait()}
 const dry=(await lab.call({op:'shallow_inspect',x:2,y:2,z:1})).state;
 assert.equal(dry.material,0);assert.equal(dry.volume_q,0);
 for(let i=0;i<4;i++)await lab.advance(30);
 await lab.refreshShallow();
 const center=(await lab.call({op:'shallow_inspect',x:2,y:2,z:1})).state;
 assert.equal(center.volume_q,228);
 assert.match(get('shallowLedger').textContent,/8\.0000 kg · 2,048 Q/);
 assert.match(get('inspector').textContent,/228\/256 Q/);
 await get('shallowSave').onclick();await wait();
 const saved=store.get('vloodx.shallow.checkpoint.v1.'+scene);assert(saved);
 await lab.advance(5);const continuation=(await lab.call({op:'shallow_checkpoint'})).state.checkpoint;
 await lab.resetScene(scene);await wait();
 await get('shallowRestore').onclick();await wait();
 assert.equal((await lab.call({op:'shallow_checkpoint'})).state.checkpoint,saved);
 await lab.advance(5);
 assert.equal((await lab.call({op:'shallow_checkpoint'})).state.checkpoint,continuation);
 console.log('PASS native UI handlers, scene',scene,'center',center.volume_q,'visible owner and ray, exact checkpoint continuation');
}
await lab.resetScene(0);await wait();
assert.equal(get('shallowPanel').hidden,true);assert.equal(get('legacyEditSection').hidden,false);assert.equal(get('hand').hidden,false);
assert.equal(get('physicalCubeSize').disabled,false);
assert(!calls.some(c=>['paint','resize_blocks','weather_start','micro_open'].includes(c.op)));
console.log(JSON.stringify({host:'Node DOM adapter + actual native WASM; not browser',sha256:createHash('sha256').update(wasm).digest('hex'),catalog:[22,6,16],native_calls:calls.length,actions:[...new Set(calls.map(c=>c.op))]}));

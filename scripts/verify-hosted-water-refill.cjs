// Run the actual hosted worker under Node V8; this does not exercise browser presentation.
const {Worker:NodeWorker}=require('node:worker_threads');
const assert=require('node:assert/strict');
const http=require('node:http'), fs=require('node:fs'), crypto=require('node:crypto');
const path=require('node:path');
const lab=path.resolve('docs/lab');
const wasm=process.argv[2]||path.join(lab,'vloodx-lab.wasm');
const bytes=fs.readFileSync(wasm);
const m=new WebAssembly.Module(bytes);
assert.deepEqual(WebAssembly.Module.imports(m),[]);
const server=http.createServer((req,res)=>{
 let name=req.url;
 if(name==='/') {res.setHeader('Content-Type','text/html');return res.end('<!doctype html><title>Native hosted smoke</title>')}
 if(name==='/engine-worker.mjs'){res.setHeader('Content-Type','text/javascript');return res.end(fs.readFileSync(path.join(lab,'engine-worker.mjs')))}
 if(name==='/wrapper.mjs'){res.setHeader('Content-Type','text/javascript');return res.end('')}
 if(name==='/vloodx-lab.wasm'){res.setHeader('Content-Type','application/wasm');return res.end(bytes)}
 res.statusCode=404;res.end()
});
(async()=>{
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 try {
 const worker=new NodeWorker(`
    const {parentPort,workerData}=require('node:worker_threads');
    globalThis.self={postMessage:(data)=>parentPort.postMessage(data)};
    const originalFetch=globalThis.fetch;
    globalThis.fetch=(url,opts)=>originalFetch(new URL(url,workerData.base),opts);
    const fs=require('node:fs');
    const originalCode=fs.readFileSync(workerData.workerFile,'utf8');
    // Node host only changes import.meta.url resolution; load the actual browser worker source and transport unchanged.
    const source=originalCode.replace('import.meta.url',JSON.stringify(workerData.base+'/engine-worker.mjs'));
    import('data:text/javascript;base64,'+Buffer.from(source).toString('base64')).then(()=>{
      parentPort.on('message',data=>self.onmessage({data}));
      parentPort.postMessage({ready:true});
    });
 `,{eval:true,workerData:{base:'http://127.0.0.1:'+server.address().port,workerFile:path.join(lab,'engine-worker.mjs')}});
 await new Promise((resolve,reject)=>{worker.once('message',resolve);worker.once('error',reject)});
 const result=await (async()=>{
  let n=0;
  const cmd=(op,args={})=>new Promise((resolve,reject)=>{
   const id=++n;
   const onmsg=(data)=>{if(data.id===id){worker.off('message',onmsg);if(data.error)return reject(new Error(data.error));const r=JSON.parse(data.text);if(r.error)return reject(new Error(r.error));resolve(r.state)}};
   worker.on('message',onmsg);
   worker.postMessage({id,request:JSON.stringify({op,...args})});
  });
  const chk=(t,m)=>{if(!t)throw Error(m)};
  const expand=(runs,size)=>{const out=[];for(let i=0;i<runs.length;i+=2)for(let k=0;k<runs[i];k++)out.push(runs[i+1]);return out.length?out:Array(size).fill(0)};
  try {
   await cmd('reset',{scenario:2,compact:true});
   // Isolated ordinary shallow pool with real walls in an otherwise existing grid scene.
   for(let z=1;z<=3;z++)for(let y=0;y<6;y++)for(let x=0;x<6;x++)if(x===0||x===5||y===0||y===5)await cmd('paint',{x,y,z,material:1,compact:true});
   for(let z=1;z<=2;z++)for(let y=1;y<=4;y++)for(let x=1;x<=4;x++)await cmd('paint',{x,y,z,material:3,compact:true});
   const initial=await cmd('step',{steps:1});
   const cell=await cmd('inspect',{x:2,y:2,z:1});
   await cmd('erase',{x:2,y:2,z:2,radius:0,compact:true});
   const before=await cmd('step',{steps:1});
   const q=expand(before.water_runs,before.width*before.depth);
   const idx=2*before.width+2;
   const beforeHead=512+q[idx];
   for(let i=0;i<48;i++)await cmd('step',{steps:5,compact:true});
   const after=await cmd('snapshot');
   const heights=expand(after.water_runs,after.width*after.depth);
   const heads=[];
   for(let y=1;y<=4;y++)for(let x=1;x<=4;x++)heads.push((x===2&&y===2?512:768)+heights[y*after.width+x]);
   const hi=Math.max(...heads),lo=Math.min(...heads);
   const current=await cmd('inspect',{x:2,y:2,z:1});
   const removed=await cmd('inspect',{x:2,y:2,z:2});
   const mats=expand(after.runs,after.width*after.depth*after.height);
   chk(initial.occupied-1===after.occupied,'occupancy');
   chk(mats.filter(x=>x===3).length===31,'water count');
   chk(cell.id===current.id&&current.material===3&&removed.material===0,'native identity/real vacancy');
   chk(after.water_balance_q===0&&heads.reduce((a,h)=>a+h-256,0)===31*256,'volume conservation');
   chk(lo>730&&hi-lo<=1,'native surface did not settle: '+JSON.stringify(heads));
   const frame=await cmd('frame',{fw:640,fh:480,zoom:1000,turn:0,detail:1,shadows:false});
   chk(frame.pixels.length>0&&frame.visible_pixels>0,'native frame empty');
   return {beforeHead,afterHead:512+heights[idx],low:lo,high:hi,water:31,volume_q:31*256,remaining_id:current.id,water_balance_q:after.water_balance_q,tick:after.tick,rendered_pixels:frame.visible_pixels,frame_size:[frame.width,frame.height],actual_worker:true,host:"Node V8 worker_threads"};
  } finally {await worker.terminate()}
 })();
 console.log(JSON.stringify({sha256:crypto.createHash('sha256').update(bytes).digest('hex'),wasm_bytes:bytes.length,imports:0,...result}));
 } finally {server.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

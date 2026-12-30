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
  try {
   const digest=v=>crypto.createHash('sha256').update(v).digest('hex');
   const {unpackFrame}=await import('file://'+path.join(lab,'native-frame.mjs'));
   const view={fw:640,fh:480,zoom:1000,turn:0,detail:1,shadows:false};
   const results=[];
   const expectError=async(op,args)=>{await assert.rejects(cmd(op,args))};
   for(const scenario of [20,21]){
    const initial=await cmd('reset',{scenario,cell_mm:100,compact:true});
    assert.equal(initial.physics_hz,120);
    const contract=await cmd('world_contract');
    assert.equal(contract.kind,6);assert.equal(contract.native_hz,120);assert.equal(contract.operations,6291728);
    const initialPool=await cmd('shallow_snapshot');
    assert.equal(initialPool.dynamics.volume_q,scenario===20?2304:2048);
    const centerArgs={x:2,y:2,z:1};
    const ray={origin_x:.25,origin_y:.25,origin_z:.45,dir_x:0,dir_y:0,dir_z:-1,limit_m:1};
    const before=await cmd('shallow_inspect',centerArgs);
    assert.equal(before.material,scenario===20?3:4);
    let step=await cmd('step_live_frame',{...view,steps:24,compact:true});
    assert.equal(step.snapshot.tick,24);assert.equal(step.material_delta,false);
    let image=unpackFrame(step.frame);
    assert.equal(image.owners.length,640*480);
    const beforeEdit=(await cmd('shallow_checkpoint')).checkpoint;
    await expectError('resize_blocks',{edge_dmm:500});
    await expectError('shallow_restore',{checkpoint:'{}'});
    await expectError('shallow_pick',{dir_x:0,dir_y:0,dir_z:0});
    assert.equal((await cmd('shallow_checkpoint')).checkpoint,beforeEdit);
    if(scenario===20) await cmd('shallow_remove',centerArgs);
    else {
      await expectError('shallow_lift',{...centerArgs,tx:5,ty:2,id:before.solid_id+1});
      assert.equal((await cmd('shallow_checkpoint')).checkpoint,beforeEdit);
      await cmd('shallow_lift',{...centerArgs,tx:5,ty:2,id:before.solid_id});
      assert.equal((await cmd('shallow_inspect',{x:5,y:2,z:1})).solid_id,before.solid_id);
    }
    const dry=await cmd('shallow_inspect',centerArgs);
    assert.equal(dry.volume_q,0);assert.equal(dry.material,0);
    const dryHit=(await cmd('shallow_pick',ray)).hit;
    assert.equal(dryHit.cell.material,1);
    step=await cmd('step_live_frame',{...view,steps:1,compact:true,base:image.serial});
    assert.equal(step.snapshot.tick,25);
    image=unpackFrame(step.frame,image);
    assert.equal((await cmd('shallow_inspect',centerArgs)).volume_q,40);
    for(let i=0;i<4;i++){
      const steps=i===3?29:30;
      const f=await cmd('step_live_frame',{...view,steps,compact:true,base:image.serial});
      image=unpackFrame(f.frame,image);
    }
    const after=await cmd('shallow_snapshot'), current=await cmd('shallow_inspect',centerArgs);
    assert.equal(after.dynamics.tick,144);assert.equal(after.dynamics.hz,120);
    assert.equal(after.dynamics.volume_q,2048);assert.equal(after.dynamics.mass_kg,8);
    assert.equal(after.active_roots,8);assert.equal(after.dynamics.edit_count,1);
    assert.equal(after.dynamics.removed_volume_q,scenario===20?256:0);
    assert.equal(current.volume_q,228);assert.equal(current.material,3);
    const roots=new Map();
    for(const c of after.cells)for(const f of c.fragments)roots.set(f.root,(roots.get(f.root)||0)+f.q);
    assert.equal(roots.size,8);assert([...roots.values()].every(q=>q===256));
    assert.equal(after.cells.filter(c=>c.volume_q>0).length,9);
    const hit=(await cmd('shallow_pick',ray)).hit;assert.deepEqual(hit.cell,current);
    assert(Math.abs(hit.distance_m-.2609375)<1e-8);
    const target=current.index+1;let pixels=0;
    for(const owner of image.owners)if(Math.floor(owner/4)===target)pixels++;
    assert(pixels>0,'actual center not rasterized');
    const full=unpackFrame(await cmd('frame',view));
    assert.deepEqual(full.owners,image.owners);assert.deepEqual(full.rgba,image.rgba);
    const checkpoint=(await cmd('shallow_checkpoint')).checkpoint;
    const savedDigest=digest(checkpoint);
    const advanced=await cmd('step',{steps:5,compact:true});
    assert.equal(advanced.tick,149);
    const expected=(await cmd('shallow_checkpoint')).checkpoint;
    await cmd('reset',{scenario:0,compact:true});
    const restored=await cmd('shallow_restore',{checkpoint});
    assert.equal(restored.tick,144);assert.equal((await cmd('shallow_checkpoint')).checkpoint,checkpoint);
    const restoredFrame=unpackFrame(await cmd('frame',view));
    assert.deepEqual(restoredFrame.rgba,full.rgba);assert.deepEqual(restoredFrame.owners,full.owners);
    await cmd('step',{steps:5,compact:true});
    assert.equal((await cmd('shallow_checkpoint')).checkpoint,expected);
    results.push({scenario,tick:144,volume_q:after.dynamics.volume_q,mass_kg:after.dynamics.mass_kg,center_q:current.volume_q,root_counts:[...roots.values()],center_top_m:current.top_m,ray_distance_m:hit.distance_m,owner:target*4,center_pixels:pixels,native_rgba_sha:digest(full.rgba),native_owner_sha:digest(Buffer.from(full.owners.buffer)),checkpoint_sha:savedDigest,continued_checkpoint_sha:digest(expected),removed_q:after.dynamics.removed_volume_q,residual:[after.dynamics.residual_x,after.dynamics.residual_y]});
   }
   return {host:"Node V8 worker_threads",actual_worker:true,results};
  } finally {await worker.terminate()}
 })();
 console.log(JSON.stringify({sha256:crypto.createHash('sha256').update(bytes).digest('hex'),wasm_bytes:bytes.length,imports:0,...result}));
 } finally {server.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

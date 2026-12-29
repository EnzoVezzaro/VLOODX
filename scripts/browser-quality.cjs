// Only run on a disposable lab. The test edits the current scene.
const {chromium}=require("playwright");
const assert=require("node:assert/strict"),fs=require("node:fs");
const port=Number(process.argv[2]);
assert(Number.isInteger(port)&&port>1023&&port<65536);
const origin="http://127.0.0.1:"+port;
fs.mkdirSync("build/quality",{recursive:true});
(async()=>{
 const browser=await chromium.launch({channel:"chrome"});
 try{
 const p=await browser.newPage({viewport:{width:1560,height:990}});
 p.setDefaultTimeout(10000);
 const errors=[],ops=[];
 p.on("pageerror",e=>errors.push(e.message));
 const lab=r=>r.url().endsWith("/api/lab");
 p.on("request",r=>{if(lab(r))ops.push(r.postDataJSON())});
 const reply=op=>p.waitForResponse(r=>lab(r)&&r.request().postDataJSON().op===op);
 const click=id=>p.click("#"+id);
 const run=async(op,fn)=>{const response=reply(op);await fn();const result=await(await response).json();assert(result.state,result.error);return result.state};
 const scene=i=>run("reset",()=>p.click('[data-scenario="'+i+'"]'));
 const ready=()=>p.waitForSelector('#view[data-renderer="native"][aria-busy="false"]');
 const shot=async name=>{await ready();await p.screenshot({path:"build/quality/"+name+".png"})};
 await p.goto(origin);await p.waitForSelector(".scene.active");
 const headers={Origin:origin,"X-Vloodx-Token":await p.locator('meta[name="vloodx-token"]').getAttribute("content")};
 const inspect=async({x,y,z})=>(await(await p.request.post(origin+"/api/lab",{headers,data:{op:"inspect",x,y,z}})).json()).state;
 await ready();assert.equal(await p.inputValue("#renderer"),"native");
 await click("settings");if(await p.isChecked("#autoPlay"))await click("autoPlay");await click("saveSettings");
 await p.click('[data-filter="nature"]');
 assert.equal(await p.locator(".scene:visible").count(),5);
 await p.click('[data-filter="labs"]');assert.equal(await p.locator(".scene:visible").count(),13);
 await p.click('[data-filter="all"]');assert.equal(await p.locator(".scene:visible").count(),18);
 await p.locator("#view").focus();
 for(const [i,mode] of ["hand","pan","inspect","paint","erase","ripple"].entries()){
  await p.keyboard.press(String(i+1));
  assert.equal(await p.getAttribute('#belt [aria-pressed=true]',"data-mode"),mode);
 }
 await p.keyboard.press("Escape");assert.equal(await p.getAttribute("#hand","aria-pressed"),"true");
 await run("step",()=>p.keyboard.press("."));await ready();
 await p.setViewportSize({width:390,height:844});await ready();
 const fits=await p.locator("#belt").evaluate(el=>[...el.children].every(b=>{
  const r=b.getBoundingClientRect();
  return r.left>=0&&r.right<=innerWidth&&r.width>=40&&r.height>=44;
 }));
 assert(fits);await shot("mobile-belt");
 await p.setViewportSize({width:1560,height:990});await ready();
 console.log("PASS scene filters, keyboard and touch-sized tool slots");
 const about=p.locator("#aboutBlood summary");
 assert.equal(await p.locator("#brandFilm").getAttribute("src"),null);
 for(const [path,type] of [["brand.css","text/css"],["brand.svg","image/svg+xml"],["brand-motion.mp4","video/mp4"]]){
  const asset=await p.request.get(origin+"/"+path);
  assert.equal(asset.status(),200);assert.equal(asset.headers()["content-type"],type);
 }
 await p.emulateMedia({reducedMotion:"reduce"});await about.click();
 assert.equal(await p.locator("#brandFilm").isVisible(),false);
 await p.emulateMedia({reducedMotion:"no-preference"});
 await p.waitForFunction(()=>document.querySelector("#brandFilm").currentTime>0);
 await shot("crimson");await about.click();
 await p.waitForFunction(()=>document.querySelector("#brandFilm").paused);
 console.log("PASS brand assets, opt-in playback and reduced motion");
 const work=await scene(14);await click("fit");await ready();
 const box=await p.locator("#view").boundingBox();
 const x=box.x+box.width*.45,y=box.y+box.height*.67;
 const grab=async()=>{
  await p.mouse.move(x,y);
  const c=await run("inspect",()=>p.mouse.down());
  await p.mouse.move(x+54,y-86,{steps:8});
  return c;
 };
 const first=await grab();
 const src=ops.filter(o=>o.op==="inspect").at(-1);
 await p.keyboard.press("Escape");await p.mouse.up();
 await p.waitForFunction(()=>document.querySelector("#status").textContent.includes("cancelled"));
 assert.equal((await inspect(src)).id,first.id);assert(!ops.some(o=>o.op==="release"));
 assert.equal((await grab()).id,first.id);
 const packet=reply("snapshot");
 const pos=await run("release",()=>p.mouse.up());
 assert.equal(pos.id,first.id);assert(pos.z>src.z+5);
 const elevated=(await(await packet).json()).state;
 assert.equal(elevated.occupied,work.occupied);assert.equal(elevated.tick,0);
 const held=await inspect(pos);
 assert.deepEqual([held.id,held.vx,held.vy,held.vz],[first.id,0,0,0]);
 await shot("release");
 await run("step",()=>click("step"));assert((await inspect(pos)).vz<0);
 await p.selectOption("#batch","5");
 let rest;
 for(let i=0;i<16;i++)rest=await run("step",()=>click("step"));
 const landed=await inspect({...pos,z:1});
 assert.equal(landed.id,first.id);assert.equal(landed.vz,0);
 assert.equal(rest.moves,0);assert(rest.contacts>0);assert.equal(rest.occupied,work.occupied);
 await shot("rest");console.log("PASS hand cancellation, zero velocity, fall, rest",src,pos,landed.id);
 await p.selectOption("#batch","1");
 const pool=await scene(8);await ready();await click("fit");await ready();
 for(let k=0;k<3;k++){await click("zoomIn");await ready()}
 const buffer=()=>p.locator("#view").evaluate(c=>c.toDataURL());
 const still=await buffer();
 await shot("pool-still");
 for(let k=0;k<3;k++){await run("step",()=>click("step"));await ready()}
 assert.equal((await buffer())===still,true,"static water changed across ticks");
 await p.selectOption("#weather","3");
 const flowing=reply("step");
 await run("effect",()=>click("effect"));
 const active=(await(await flowing).json()).state;
 assert.equal(active.water_balance_q,0);
 assert.equal(active.occupied,pool.occupied);
 assert(active.effect_total>0);
 await run("stop_effect",()=>click("stopFx"));await ready();
 assert.equal((await buffer())===still,false,"pump did not affect the displayed surface");
 await shot("pool-flow");
 await p.selectOption("#batch","5");
 let settled;
 for(let k=0;k<52;k++){
  settled=await run("step",()=>click("step"));
  assert.equal(settled.water_balance_q,0);
  assert.equal(settled.occupied,pool.occupied);
 }
 await ready();
 assert.equal((await buffer())===still,true,"water failed to settle to the original framebuffer");
 await p.selectOption("#batch","1");
 console.log("PASS fountain pixels static, pump response, exact volume and recovered framebuffer",settled.tick);
 const before=await scene(12);
 const quadrants=(s,a,stride)=>{
  const q=new Set();
  for(let i=0;i<a.length;i+=stride)q.add(Number(a[i]%s.width>=s.width/2)+2*Number(Math.floor(a[i]/s.width)>=s.depth/2));
  assert.equal(q.size,4);
 };
 for(const [button,op] of [["breeze","breeze"],["rainAll","effect"]]){
  const firstTick=reply("step");
  await run(op,()=>click(button));
  const s=(await(await firstTick).json()).state;
  if((await p.textContent("#play")).includes("Pause"))await click("play");
  if(button==="breeze"){quadrants(s,s.wind,2);assert.equal(s.occupied,before.occupied);assert.equal(s.removed,0)}
  else {quadrants(s,s.rain_hits,3);const r=s.environment;assert.equal(r.supply_nl,r.air_nl+r.soil_nl+r.retained_nl+r.removed_soil_nl+r.runoff_cells*15625000000)}
  await shot(button);await run("stop_effect",()=>click("stopFx"));
 }
 console.log("PASS global weather quadrants and ledger");
 await scene(12);await ready();await p.click('[data-mode="erase"]');
 const erased=await run("erase",()=>p.mouse.click(x,y));assert.equal(erased.removed,1);
 await ready();
 const {compare}=await import("./raster-parity.mjs");
 const {unpackFrame}=await import("../studio/native-frame.mjs");
 await click("settings");if(await p.isChecked("#shadows"))await click("shadows");await click("saveSettings");
 await ready();
 await p.selectOption("#detail","1");await ready();
 const f0=reply("frame");
 const fixture=await scene(14);
 for(let t=0;t<4;t++){
  const f=t===0?(await(await f0).json()).state:await run("frame",()=>click("rotate"));
  await ready();compare(fixture,f);
  const rgba=unpackFrame(f).rgba;
  const hash=require("node:crypto").createHash("sha256").update(rgba).digest("hex");
  const displayed=await p.locator("#view").evaluate(async c=>{
   const pixels=c.getContext("2d").getImageData(0,0,c.width,c.height).data;
   const digest=await crypto.subtle.digest("SHA-256",pixels);
   return Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,"0")).join("");
  });
  assert.equal(hash,displayed);
 }
 console.log("PASS exact RGBA canvas match in four rotations");
 await scene(12);await ready();
 for(let k=0;k<4;k++){await click("zoomIn");await ready()}
 await shot("base");
 const fine=await run("frame",()=>p.selectOption("#detail","4"));await ready();
 assert.equal(fine.detail,4);assert(fine.fine_faces>100000);
 await shot("fine");
 const flat=await run("frame",()=>click("fit"));await ready();
 assert.equal(flat.detail,4);
 await shot("fine-fit");
 await click("settings");await p.selectOption("#divisions","4");await run("resolution",()=>click("saveSettings"));await ready();
 await scene(14);await ready();
 await p.click('[data-mode="micro_open"]');
 const block=await run("micro_open",()=>p.mouse.click(x,y));
 assert.equal(block.stats.cells_per_axis,4);
 await p.selectOption("#microMaterial","4");
 const slice=await run("micro_set",()=>p.locator("#microView").click());
 assert.equal(slice.stats.overrides,1);
 const edited=await run("frame",()=>click("microClose"));await ready();
 assert.equal(edited.edited_blocks,1);
 const setDivisions=async n=>{
  await click("settings");await p.selectOption("#divisions",String(n));
  const stats=await run("resolution",()=>click("saveSettings"));await ready();
  assert.equal(stats.cells_per_axis,n);return stats;
 };
 const up=await setDivisions(16);
 assert.equal(up.overrides,64);assert.equal(up.occupied,slice.stats.occupied*64);
 assert.equal((await setDivisions(4)).overrides,1);
 console.log("PASS detail faces, zoom, fixed scene and linked 4³ edit",fine.fine_faces,flat.fine_faces);
 await scene(12);await ready();
 await p.click('[data-mode="erase"]');
 const terrain=await run("erase",()=>p.mouse.click(x,y));
 await ready();
 if(!(await p.textContent("#play")).includes("Pause"))await click("play");
 await reply("step");
 const start=ops.length;
 const stats=await setDivisions(16);
 assert.equal(stats.cell_um,15625);
 const after=(await(await reply("step")).json()).state;
 assert(after.tick>terrain.tick && after.removed===1 && after.occupied===terrain.occupied);
 assert.equal(stats.occupied,after.occupied*4096);
 assert(!ops.slice(start).some(op=>op.op==="reset"));
 await click("play");await ready();
 for(let k=0;k<8;k++){await click("zoomIn");await ready()}
 assert.equal(await p.getAttribute("#view","data-lod"),"16");
 await shot("live16");
 assert.equal((await setDivisions(8)).occupied,after.occupied*512);
 assert(!ops.slice(start).some(op=>op.op==="reset"));
 console.log("PASS live refinement and coarsening, terrain edit retained",after.tick,stats.cell_um);
 await p.selectOption("#detail","0");await ready();
 for(let n=0;n<18;n++){
  const s=await scene(n);
  if(n===16){
   assert.equal(await p.inputValue("#renderer"),"canvas");
   assert((await p.textContent("#viewBadge")).includes("LEGACY"));
  }else{
   await ready();
   assert.equal(await p.inputValue("#renderer"),"native");
   assert.equal(await p.getAttribute("#view","data-tick"),String(s.tick));
   if([12,13,15].includes(n)){
    await p.selectOption("#detail","16");await ready();
    await click("fit");await ready();
    await shot("landscape-"+n);
    await p.selectOption("#detail","0");await ready();
   }
  }
 }
 const coast=await scene(12);await ready();
 await p.selectOption("#renderer","canvas");await p.waitForFunction(()=>document.querySelector("#viewBadge").textContent.includes("LEGACY"));
 await p.selectOption("#renderer","gpu");await p.waitForFunction(()=>document.querySelector("#viewBadge").textContent.includes("WEBGL2"));
 await p.selectOption("#renderer","native");await ready();
 const timings=[];
 let prior;
 const resetPacket=await run("frame",()=>click("rotate"));
 await ready();
 assert(!resetPacket.delta);
 prior=unpackFrame(resetPacket);
 const camera={...ops.filter(op=>op.op==="frame").at(-1),base:0};
 for(let k=0;k<12;k++){
  const start=Date.now(),packet=reply("frame");
  const result=await run("step",()=>click("step"));
  const frame=(await(await packet).json()).state;
  await ready();
  assert.equal(result.tick,frame.tick);
  assert(frame.delta);prior=unpackFrame(frame,prior);
  assert.equal(frame.cells>0,true);assert.equal(result.occupied,coast.occupied);
  if(k>=2){assert(frame.reused);timings.push(Date.now()-start)}
 }
 const full=(await(await p.request.post(origin+"/api/lab",{headers,data:camera})).json()).state;
 const exact=unpackFrame(full);
 assert(Buffer.from(exact.rgba).equals(Buffer.from(prior.rgba)));
 assert(Buffer.from(exact.owners.buffer).equals(Buffer.from(prior.owners.buffer)));
 const recovered=await run("frame",()=>click("step"));await ready();assert(!recovered.delta);
 console.log("PASS 12 incremental frames match independent full pixels and picking, stale client recovered");
 console.log("PASS 18 scenes, legacy switch, live native ticks, median step-click to displayed frame ms",timings.sort((a,b)=>a-b)[5]);
 assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

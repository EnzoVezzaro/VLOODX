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
 await click("settings");if(await p.isChecked("#autoPlay"))await click("autoPlay");await click("saveSettings");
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
 assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

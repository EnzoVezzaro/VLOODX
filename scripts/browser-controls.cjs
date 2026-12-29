// Disposable loopback session only. Resets worlds and exercises actual UI events.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const port=Number(process.argv[2]);
assert(Number.isInteger(port)&&port>1023&&port<65536);
fs.mkdirSync("build/controls",{recursive:true});
(async()=>{
 const browser=await chromium.launch({channel:"chrome"});
 try{
 const p=await browser.newPage({viewport:{width:1560,height:990}});
 p.setDefaultTimeout(12000);
 let lag=false;
 const errors=[],events=[];
 p.on("pageerror",e=>errors.push(e.message));
 await p.route("**/api/lab",async route=>{
  if(lag&&route.request().postDataJSON().op==="step")await new Promise(r=>setTimeout(r,700));
  await route.continue();
 });
 p.on("response",async r=>{
  if(!r.url().endsWith("/api/lab"))return;
  const args=r.request().postDataJSON();
  const data=await r.json().catch(()=>({}));
  if(data.error)errors.push([args,data.error]);
  const s=data.state||{};
  events.push({op:args.op,tick:s.tick,hit:s.orb_hit_id,fx:s.effect_total,cached:args.cached,kind:s.effect_kind,impacts:s.impacts,drops:s.drops?.length});
 });
 const click=id=>p.click("#"+id);
 const select=(id,v)=>p.selectOption("#"+id,String(v));
 const read=id=>p.locator("#"+id).textContent();
 const shot=name=>p.screenshot({path:"build/controls/"+name+".png"});
 const waitText=(id,t)=>p.waitForFunction(([id,t])=>document.getElementById(id).textContent.includes(t),[id,t]);
 const post=async(op,fn)=>{
  const reply=p.waitForResponse(r=>r.url().endsWith("/api/lab")&&r.request().postDataJSON().op===op);
  await fn();const data=await (await reply).json();
  assert(data.state,JSON.stringify(data.error));return data.state;
 };
 const scene=async i=>{
  const sel='[data-scenario="'+i+'"]';
  const s=await post("reset",()=>p.click(sel));await p.waitForSelector(sel+".active");
  return s;
 };
 const point=async(x,y,modifier)=>{
  const a=await p.locator("#view").boundingBox();
  if(modifier)await p.keyboard.down(modifier);
  await p.mouse.click(a.x+a.width*x,a.y+a.height*y);
  if(modifier)await p.keyboard.up(modifier);
 };
 const tool=op=>p.click('[data-mode="'+op+'"]');
 const pause=async()=>{if((await read("play")).includes("Pause"))await click("play")};
 await p.goto("http://127.0.0.1:"+port);await p.waitForSelector(".scene.active");
 await select("renderer","gpu");
 await click("settings");await select("cubeSize",500);await select("gravity",3710);
 await select("startZoom",1.25);await click("shadows");await click("autoPlay");await shot("settings");
 const metric=await post("reset",()=>click("saveSettings"));
 assert.equal(metric.cell_mm,500);assert.equal(metric.gravity_mm,3710);
 await waitText("removed","50 cm");
 await p.reload();await waitText("removed","50 cm");
 await click("settings");assert.equal(await p.inputValue("#cubeSize"),"500");
 assert.equal(await p.isChecked("#autoPlay"),false);assert.equal(await p.isChecked("#shadows"),false);
 await click("defaults");await click("cancelSettings");await waitText("removed","50 cm");
 await click("settings");await select("cubeSize",250);await select("divisions",1000);
 await waitText("scaleReadout","0.25 mm");await shot("subdivision");
 const dense=await post("reset",()=>click("saveSettings"));
 assert.equal(dense.cell_mm,250);
 await p.reload();await p.waitForSelector(".scene.active");
 await tool("micro_open");const top=await post("micro_open",()=>point(.5,.62,"Shift"));
 assert.equal(top.stats.cells_per_axis,1000);assert.equal(top.stats.cell_um,250);
 assert.equal(top.stats.occupied,dense.occupied*1e9);
 await post("micro_slice",()=>select("microX",900));
 await post("micro_slice",()=>select("microY",900));
 await select("microMaterial",4);
 const detail=await post("micro_set",()=>click("microView"));
 assert.equal(detail.x0%1000,900);assert.equal(detail.y0%1000,900);assert.equal(detail.z%1000,999);
 assert.equal(detail.stats.occupied,top.stats.occupied+1);
 await waitText("microStats","1 exact");await shot("fine-1000");
 await click("microClose");console.log("PASS 1000x persistent settings and sparse edit");
 for(const [metres,sub] of [["0.01",25],["0.0001",2500],["0.0123",137]]){
  await click("settings");await select("cubeSize","custom");await p.fill("#customEdge",metres);
  await select("divisions","custom");await p.fill("#customDivisions",String(sub));
  const tiny=await post("reset",()=>click("saveSettings"));
  assert.equal(tiny.cell_mm,Number(metres)*1000);
  await tool("micro_open");
  const tile=await post("micro_open",()=>point(.5,.62));
  assert.equal(tile.stats.cells_per_axis,sub);
  assert(Math.abs(tile.stats.cell_um-Number(metres)*1e6/sub)<1e-8);
  assert.equal(tile.width,Math.min(sub,100));
  await p.waitForSelector("#microDialog[open]");await click("microClose");
 }
 console.log("PASS custom physical pitch and independent subdivision");
 await click("settings");await click("defaults");await post("reset",()=>click("saveSettings"));await waitText("removed","25 cm");
 console.log("PASS settings, persistence, cancel, defaults, native scale");
 await select("batch",2);await select("solver","full");await select("tickRate",60);
 const s=await post("step",()=>click("step"));assert.equal(s.tick,2);assert.equal(s.scanned,s.width*s.height*s.depth);
 assert.equal(await p.inputValue("#tickRate"),"60");
 await select("solver","cached");await select("batch",1);
 await click("zoomIn");const z=await read("pixelScale");await click("zoomOut");assert.notEqual(await read("pixelScale"),z);
 await click("pixel");await waitText("pixelScale","1.0 device");await click("fit");await click("rotate");await click("grid");
 await waitText("viewBadge","CPU");await click("grid");await select("renderer","canvas");await waitText("viewBadge","CPU");
 await select("renderer","gpu");await waitText("viewBadge","WEBGL2");
 await click("focus");assert(await p.locator("body.focus-lab").count());await click("focus");
 console.log("PASS playback settings, reference, GPU, view controls");
 const work=await scene(14);
 assert.equal(await p.getAttribute("#hand","aria-pressed"),"true");
 const dragAcross=async()=>{
  const box=await p.locator("#view").boundingBox();
  await p.mouse.move(box.x+box.width*.45,box.y+box.height*.67);
  await p.mouse.down();await p.mouse.move(box.x+box.width*.55,box.y+box.height*.67,{steps:7});await p.mouse.up();
 };
 await select("releaseMode","face");
 const carried=await post("move",dragAcross);await pause();
 assert.equal(carried.occupied,work.occupied);assert.notDeepEqual(carried.runs,work.runs);
 await click("pan");const beforePan=events.length;await dragAcross();assert.equal(events.length,beforePan);
 await click("hand");await click("fit");console.log("PASS default hand carry and Move camera");
 await scene(12);await click("throw");
 for(const x of [.43,.5,.58])await post("drop",()=>point(x,.54));
 await p.waitForFunction(()=>document.querySelector("#status").textContent.includes("Prism contact"));
 assert(events.some(e=>e.impacts===3&&e.drops===0));await pause();
 console.log("PASS three successive independent native impacts");
 await scene(12);
 const dropped=await post("drop",()=>click("bomb"));
 assert.equal(dropped.orb_state,1);await waitText("status","Prism contact");
 await shot("impact");await p.waitForFunction(()=>parseInt(document.querySelector("#effectMoves").textContent)>0);
 const stopped=await post("stop_effect",()=>click("stopFx"));assert(stopped.effect_total>0);assert.equal(stopped.occupied,dropped.occupied);
 console.log("PASS one-click prism",stopped.effect_total,"force inputs");
 await scene(12);await click("throw");await p.keyboard.press("Escape");assert.equal(await read("throw"),"Aim bomb");
 await click("throw");lag=true;
 const inFlight=p.waitForRequest(r=>r.url().endsWith("/api/lab")&&r.postDataJSON().op==="step");
 await click("play");await inFlight;
 const start=events.length;await point(.5,.57);await click("stopFx");await post("reset",()=>click("reset"));lag=false;
 assert.deepEqual(events.slice(start).map(e=>e.op).filter(o=>o!=="step"),["drop","stop_effect","reset"]);
 console.log("PASS delayed drop, stop, reset in order");
 for(let i=0;i<18;i++){
  const s=await scene(i);
  assert.equal(await p.isVisible("#bomb"),s.depth>1&&!s.assembly_state);
  assert.equal(await p.isDisabled("#rotate"),s.depth===1);
  if(s.depth>1&&!s.assembly_state){
   await post("drop",()=>click("bomb"));await waitText("status","Prism contact");
   const end=await post("stop_effect",()=>click("stopFx"));assert.equal(end.occupied,s.occupied);
   console.log("contact",i,end.effect_total);
  }
 }
 console.log("PASS all 18 scenes");
 for(const [id,kind] of [[6,1],[7,2],[8,3],[12,4],[15,5],[17,6],[12,7],[4,8],[12,9],[13,10]]){
  await scene(id);await select("weather",kind);
  const fx=await post("effect",()=>click("effect"));assert.equal(fx.effect_kind,kind);
  await p.waitForFunction(()=>parseInt(document.querySelector("#effectMoves").textContent)>0);
  await post("stop_effect",()=>click("stopFx"));console.log("PASS FX",kind);
 }
 await scene(14);await tool("inspect");const hit=await post("inspect",()=>point(.5,.62));assert(hit.id>0);
 await tool("paint");await select("material",4);const painted=await post("paint",()=>point(.5,.62));await pause();
 await tool("cut_column");const cut=await post("cut_column",()=>point(.5,.62));await pause();assert(cut.occupied<painted.occupied);
 await scene(14);await tool("erase");await select("radius",1);
 const erased=await post("erase",()=>point(.5,.62));await pause();assert(erased.removed>1);
 await scene(14);await tool("micro_open");await post("micro_open",()=>point(.5,.62,"Shift"));
 await p.waitForSelector("#microDialog[open]");await select("microMaterial",4);
 await post("micro_slice",()=>p.locator("#microLayer").press("ArrowLeft"));
 await post("micro_set",()=>click("microView"));
 const active=await post("micro_activate",()=>p.locator("#microView").click({modifiers:["Alt"]}));
 assert.equal(active.stats.active_particles,1);await click("microClose");
 await post("micro_demo",()=>click("microDemoOpen"));await post("micro_demo_step",()=>click("microDemoStep"));
 await post("micro_demo",()=>click("microDemo"));await click("microPlay");await waitText("microStats","0 active grains");
 await click("microClose");
 console.log("PASS inspect, paint, cut, erase, linked and separate grain controls");
 await scene(12);await tool("ripple");
 await post("ripple",()=>point(.77,.66));await pause();
 const flow=await post("resistance",()=>select("viscosity",512));assert.equal(flow.water_resistance,512);
 await click("settings");if(await p.isChecked("#autoPlay"))await click("autoPlay");
 await click("saveSettings");await scene(12);await click("fit");
 const climate=async(op,x=.77,y=.66)=>{
  await tool(op);return post(op,()=>point(x,y));
 };
 await climate("hydro");
 const patch=await climate("cfd");assert(patch.environment.detailed);
 const projected=await post("step",()=>click("step"));assert(projected.environment.cfd_steps>0);
 assert.equal(projected.flow_samples.length,64);
 assert(projected.flow_samples.some(sample=>sample.u!==0||sample.v!==0));
 await shot("currents");
 const frozen=await climate("freeze");assert(frozen.phase_marks.includes(3));
 const thaw=await climate("melt");assert.equal(thaw.phase_marks.length,0);
 const vapor=await climate("evaporate");assert(vapor.phase_marks.includes(4));
 const liquid=await climate("condense");assert.equal(liquid.phase_marks.length,0);
 assert.equal(frozen.occupied,liquid.occupied);
 await climate("shower",.5,.62);
 let rain;
 for(let i=0;i<6;i++)rain=await post("step",()=>click("step"));
 assert(rain.environment.runoff_cells>0&&rain.rain_hits.length>0);
 assert.equal(rain.occupied,liquid.occupied+rain.environment.runoff_cells);
 await waitText("climateReport","Runoff");await shot("environment");
 const sea=await scene(12);await click("fit");
 const box=await p.locator("#view").boundingBox();
 for(let n=0;n<5;n++)await click("zoomIn");
 await p.keyboard.down("Shift");
 await p.mouse.move(box.x+.88*box.width,box.y+.83*box.height);
 await p.mouse.down();await p.mouse.move(box.x+.49*box.width,box.y+.31*box.height,{steps:6});
 await p.mouse.up();await p.keyboard.up("Shift");
 await shot("swell-start");
 let wave;
 for(let i=0;i<12;i++)wave=await post("step",()=>click("step"));
 assert.equal(wave.water_balance_q,0);assert.notDeepEqual(wave.water_runs,sea.water_runs);
 await shot("swell-end");
 assert.equal(wave.scanned,0);
 await click("fit");await tool("paint");await select("material",4);
 const placement=p.waitForRequest(r=>r.url().endsWith("/api/lab")&&r.postDataJSON().op==="paint");
 const added=await post("paint",()=>point(.77,.66));
 const pos=(await placement).postDataJSON();
 const column=(s,z)=>{
  let at=(z*s.depth+pos.y)*s.width+pos.x;
  for(let i=0;i<s.runs.length;i+=2){
   if(at<s.runs[i])return s.runs[i+1];
   at-=s.runs[i];
  }
  throw Error("Truncated native column");
 };
 assert.equal(column(added,pos.z),4);assert.equal(column(added,pos.z-1),3);
 await select("batch",5);
 let sunk;
 for(let k=0;k<6;k++)sunk=await post("step",()=>click("step"));
 assert.equal(sunk.occupied,sea.occupied+1);assert.equal(sunk.water_balance_q,0);
 assert.equal(column(sunk,pos.z),3);
 assert(Array.from({length:pos.z},(_,z)=>column(sunk,z)).includes(4));
 await shot("immersion");
 console.log("PASS sleeping ocean wakes on painted brick and displaces water",pos);
 console.log("PASS live hydro, CFD, all phase tools and precipitation");
 assert.deepEqual(errors,[]);console.log("PASS ripple and resistance, no page or API errors");
 }catch(e){console.error(e);throw e}finally{await browser.close()}
})().catch(()=>process.exitCode=1);

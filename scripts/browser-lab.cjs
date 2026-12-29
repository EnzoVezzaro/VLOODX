// Run against a disposable local Matter Lab. Resets its ephemeral state.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const port=Number(process.argv[2]);
assert(Number.isInteger(port)&&port>=1024&&port<=65535,"supply a disposable studio port");
const dir="build/browser";
fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const browser=await chromium.launch({channel:"chrome"});
 try{
  const page=await browser.newPage({viewport:{width:1600,height:1000}});
  const errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  const screenshot=name=>page.screenshot({path:dir+"/"+name+".png"});
  page.setDefaultTimeout(12000);
  await page.goto("http://127.0.0.1:"+port);
  await page.waitForSelector(".scene.active");
  const read=id=>page.locator("#"+id).textContent();
  const action=async fn=>{
   const result=page.waitForResponse(r=>r.url().endsWith("/api/lab"));
   await fn();
   const response=await result;
   assert(response.ok(),await response.text().then(s=>s.slice(0,90)));
   const {state:s}=await response.json();
   if(s.tick!==undefined)await page.waitForFunction(t=>document.querySelector("#tick").textContent===String(t),s.tick);
   return s;
  };
  const click=sel=>page.click(sel);
  const scene=async id=>{
   const sel='[data-scenario="'+id+'"]';
   const s=await action(()=>click(sel));
   await page.waitForSelector(sel+".active");
   return s;
  };
  await screenshot("plaza");
  const start=await read("occupied");
  await page.selectOption("#batch","5");
  const step=()=>action(()=>click("#step"));
  for(let i=0;i<4;i++)await step();
  assert.equal(await read("occupied"),start);
  const faces=await read("submitted");
  await screenshot("coast");
  await click("#fit");
  assert.equal(await read("submitted"),faces);
  await screenshot("full-redraw");
  for(let i=0;i<3;i++)await click("#zoomIn");
  await screenshot("market");
  await click("#fit");
  await page.selectOption("#renderer","canvas");
  await screenshot("reference");
  await page.selectOption("#renderer","gpu");
  await page.evaluate(()=>{
   window.intervals=[];
   let last=performance.now();
   new MutationObserver(()=>{
    const now=performance.now();window.intervals.push(now-last);last=now;
   }).observe(document.querySelector("#tick"),{childList:true});
  });
  await click("#play");
  await page.waitForFunction(()=>window.intervals.length>=20);
  await click("#play");
  const times=await page.evaluate(()=>window.intervals.slice(1).sort((a,b)=>a-b));
  console.log({start,faces,cpu:await read("drawMs"),gpu:await read("gpuMs"),renderer:await read("viewBadge"),
   medianUpdateMs:times[Math.floor(times.length*.5)],p95UpdateMs:times[Math.floor(times.length*.95)]});
  await page.waitForTimeout(400);
  for(const [id,title] of [[13,"river"],[15,"islands"],[16,"rigid"],[17,"flood"]]){
   const initial=await scene(id);
   await screenshot(title+"-start");
   for(let i=1;i<=(id<16?3:20);i++){
    const s=await step();
    assert.equal(s.occupied,initial.occupied);
    assert.equal(s.water_balance_q,0);
    if(i===6||i===12)await screenshot(title+"-"+s.tick);
    if(id===16&&i===20)assert(s.bodies[0].x>11);
    if(id===17&&i===20)assert(s.water_transfers>0);
   }
   await screenshot(title+"-end");
  }
  await scene(17);
  await action(()=>page.selectOption("#viscosity","64"));
  await click("#effect");
  await page.waitForFunction(()=>parseInt(document.querySelector("#releasedCells").textContent)>0);
  await click("#play");
  await screenshot("erosion");
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});

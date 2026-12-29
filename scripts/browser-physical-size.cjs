const {chromium}=require("playwright"),assert=require("node:assert/strict");
(async()=>{const b=await chromium.launch({channel:"chrome"});try{
 const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 const errors=[],sizes=[],frames=[];p.on("pageerror",e=>{errors.push(e.message);console.error("pageerror",e.message)});
 p.on("response",async r=>{if(!r.url().endsWith("/api/lab"))return;try{const req=r.request().postDataJSON(),res=await r.json();if(req.op==="resize_blocks")sizes.push({req,res});if(["frame","step_frame"].includes(req.op))frames.push({req,state:req.op==="step_frame"?res.state.frame:res.state});}catch{}});
 const ready=()=>p.waitForSelector('#view[data-renderer="native"][aria-busy="false"]');
 await p.goto("http://127.0.0.1:"+(process.argv[2]||4247)+"/");await ready();
 await p.click('[data-filter="labs"]');await p.click('[data-scenario="14"]');await p.waitForFunction(()=>document.getElementById("sceneName").textContent==="Calibrated cube workshop");await ready();
 const before=frames.at(-1);assert(before);
 assert.equal(await p.locator("#zoomIn,#zoomOut,#startZoom").count(),0);
 if(process.env.VLOODX_EVIDENCE)await p.screenshot({path:process.env.VLOODX_EVIDENCE+"/cube-before.png"});
 async function resize(mm){await p.click("#physicalCubeSize");await p.locator("#physicalSizeInput").fill(String(mm));await p.locator("#physicalSizeInput").press("Enter");
  await p.waitForFunction(mm=>document.getElementById("physicalCubeSize").textContent.includes(mm+" mm"),mm);
  await ready();await p.waitForTimeout(300);
  const result=sizes.at(-1);assert(result);assert.equal(result.req.edge_dmm,mm*10);assert.equal(result.res.state.cube_size_mm,mm);assert.equal(result.res.state.cube_count,1734);assert(result.res.state.cube_mode);
  if((await p.locator("#play").innerText()).includes("Pause"))await p.click("#play");await ready();return result.res.state;
 }
 const a=await resize(125),c=await resize(175);
 assert.equal(a.tick,0);assert(c.tick>=a.tick);assert(frames.some(f=>f.req.op==="step_frame"&&f.state.tick>0));assert(frames.every(f=>f.req.zoom===1000));assert.deepEqual(errors,[]);
 if(process.env.VLOODX_EVIDENCE)await p.screenshot({path:process.env.VLOODX_EVIDENCE+"/cube-after.png"});
 await p.click('[data-filter="nature"]');await p.click('[data-scenario="13"]');await p.waitForFunction(()=>document.getElementById("sceneName").textContent==="River highlands");await ready();
 const oldEdge=await p.locator("#physicalCubeSize").innerText();
 await p.click("#physicalCubeSize");await p.locator("#physicalSizeInput").fill("100");await p.locator("#applyCubeSize").click();
 await p.waitForFunction(()=>document.getElementById("status").textContent.includes("solid-only scene"));
 assert.equal(await p.locator("#physicalCubeSize").innerText(),oldEdge);assert.deepEqual(errors,[]);
 console.log(JSON.stringify({unsupportedSceneUnchanged:true,first:a.cube_size_mm,second:c.cube_size_mm,bodies:c.cube_count,firstTick:a.tick,secondTick:c.tick,frameCount:frames.length,zeroCameraZoomChanges:true,errors}));
}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});

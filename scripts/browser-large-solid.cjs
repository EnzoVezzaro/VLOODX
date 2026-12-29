const {chromium}=require("playwright"),assert=require("node:assert/strict");
(async()=>{const b=await chromium.launch({channel:"chrome"});try{
 const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 const errors=[],sizes=[],frames=[];p.on("pageerror",e=>errors.push(e.message));p.on("response",async r=>{if(!r.url().endsWith("/api/lab"))return;try{const req=r.request().postDataJSON(),res=await r.json();if(req.op==="resize_blocks")sizes.push(res.state);if(["frame","step_frame","step_live_frame"].includes(req.op))frames.push({req,state:req.op==="frame"?res.state:res.state.frame});}catch{}});
 const ready=()=>p.waitForSelector('#view[data-renderer="native"][aria-busy="false"]');
 await p.goto("http://127.0.0.1:"+(process.argv[2]||4247)+"/");await ready();const [sceneResponse]=await Promise.all([p.waitForResponse(r=>{if(!r.url().endsWith("/api/lab"))return false;try{const req=r.request().postDataJSON();return req.op==="reset"&&Number(req.scenario)===18}catch{return false}}),p.click('[data-scenario="18"]')]);const initial=(await sceneResponse.json()).state.occupied;await p.waitForFunction(()=>document.getElementById("sceneName").textContent.includes("Dry Highlands"));await ready();
 await p.click("#physicalCubeSize");await p.locator("#physicalSizeInput").fill("125");await p.locator("#applyCubeSize").click();
 await p.waitForFunction(()=>document.querySelector("#physicalCubeSize").textContent.includes("125 mm"));await ready();
 if((await p.locator("#play").innerText()).includes("Pause"))await p.click("#play");
 await ready();await p.waitForTimeout(300);
 assert(sizes.length);assert(initial>=200000);assert.equal(sizes.at(-1).cube_count,initial);assert.equal(sizes.at(-1).occupied,initial);assert.equal(sizes.at(-1).cube_size_mm,125);assert.equal(sizes.at(-1).physics_hz,60);
 assert(frames.some(f=>["step_frame","step_live_frame"].includes(f.req.op)&&f.state.tick>0));assert(frames.every(f=>f.req.zoom===1000));assert.deepEqual(errors,[]);
 const f=frames.at(-1).state;console.log(JSON.stringify({bodies:sizes.at(-1).cube_count,edge:sizes.at(-1).cube_size_mm,simulationHz:sizes.at(-1).physics_hz,nativeRasterMs:f.raster_ns/1e6,frameWidth:f.width,frameHeight:f.height,visiblePixels:f.visible_pixels,errors}));
 if(process.env.VLOODX_EVIDENCE)await p.screenshot({path:process.env.VLOODX_EVIDENCE+"/dry-highlands-after.png"});
}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});

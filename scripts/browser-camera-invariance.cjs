const {chromium}=require("playwright"),assert=require("node:assert/strict");
(async()=>{const b=await chromium.launch({channel:"chrome"});try{
 const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:2});
 const frames=[],errors=[];
 p.on("pageerror",e=>errors.push(e.message));p.on("response",async r=>{if(!r.url().endsWith("/api/lab"))return;const req=r.request().postDataJSON();if(!["frame","step_frame"].includes(req?.op))return;try{const state=(await r.json()).state;frames.push({frame:req.op==="step_frame"?state.frame:state,req})}catch(error){errors.push(error.message)}});
 const port=Number(process.argv[2]||4193);const ready=()=>p.waitForSelector('#view[data-renderer="native"][aria-busy="false"]:not([data-camera-preview="true"])');
 await p.goto("http://127.0.0.1:"+port+"/");await ready();await p.click('[data-scenario="13"]');await p.waitForFunction(()=>document.getElementById("sceneName").textContent==="River highlands");await ready();
 const full=frames.at(-1);const n=frames.length;await p.click("#rainAll");await p.waitForFunction(()=>document.querySelector("#view").dataset.livePreview==="true");await p.waitForTimeout(500);
 const active=frames.slice(n).find(x=>x.frame.tick>full.frame.tick);assert(active);assert.equal(active.req.op,"step_frame");assert.equal(active.frame.width,full.frame.width);assert.equal(active.frame.height,full.frame.height);assert.equal(active.frame.detail,full.frame.detail);
 const ratio=active.frame.width/full.frame.width;assert.equal(active.req.zoom,full.req.zoom);
 const scaleError=Math.abs(active.frame.scale/full.frame.scale/ratio-1);
 const oxError=Math.abs(active.frame.ox/active.frame.width-full.frame.ox/full.frame.width);
 const oyError=Math.abs(active.frame.oy/active.frame.height-full.frame.oy/full.frame.height);
 assert(scaleError<0.003&&oxError<0.003&&oyError<0.003,JSON.stringify({scaleError,oxError,oyError}));
 if((await p.locator("#play").innerText()).includes("Pause"))await p.click("#play");
 await ready();await p.waitForFunction(()=>document.querySelector("#view").dataset.livePreview==="false");
 const final=frames.at(-1);assert.equal(final.req.zoom,full.req.zoom);assert.equal(final.frame.width,full.frame.width);assert.equal(final.frame.height,full.frame.height);assert.equal(final.frame.detail,full.frame.detail);const stopped=frames.length;await p.waitForTimeout(500);assert.equal(frames.length,stopped);assert.deepEqual(errors,[]);
 console.log(JSON.stringify({full:full.frame.width,active:active.frame.width,restored:final.frame.width,scaleError,oxError,oyError,errors}));
}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1})

const {chromium}=require("playwright"),assert=require("node:assert/strict"),{pathToFileURL}=require("node:url"),path=require("node:path");
(async()=>{const {unpackFrame}=await import(pathToFileURL(path.resolve(__dirname,"../studio/native-frame.mjs")));const b=await chromium.launch({channel:"chrome"});try{
 const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 const errors=[],ops=[];let pixels=null,decodeTail=Promise.resolve();
 p.on("pageerror",e=>errors.push(e.message));
 p.on("response",r=>{if(!r.url().endsWith("/api/lab"))return;decodeTail=decodeTail.then(async()=>{try{const req=r.request().postDataJSON(),res=await r.json();ops.push({req,res});if(["frame","step_frame"].includes(req.op)&&res.state){const f=req.op==="step_frame"?res.state.frame:res.state;pixels=unpackFrame(f,f.delta?pixels:null);pixels.serial=f.serial}}catch(error){errors.push(error.message)}})});
 const ready=()=>p.waitForSelector('#view[data-renderer="native"][aria-busy="false"]');
 await p.goto("http://127.0.0.1:"+(process.argv[2]||4247)+"/");await ready();
 await p.click('[data-filter="labs"]');await p.click('[data-scenario="14"]');await p.waitForFunction(()=>document.getElementById("sceneName").textContent==="Calibrated cube workshop");await ready();
 await p.click("#physicalCubeSize");await p.locator("#physicalSizeInput").fill("125");await p.locator("#applyCubeSize").click();
 await p.waitForFunction(()=>document.querySelector("#physicalCubeSize").textContent.includes("125 mm"));await ready();await p.waitForTimeout(300);
 if((await p.locator("#play").innerText()).includes("Pause"))await p.click("#play");
 await ready();await decodeTail;assert(pixels);assert(ops.some(o=>o.req.op==="step_frame"));
 const {width:w,height:h,owners}=pixels;const box=await p.locator("#view").boundingBox();let chosen=null;
 // Pick a visible floor cube near the middle of the native buffer. Owner IDs are
 // carried directly from the Blood framebuffer, never guessed from color.
 for(let y=Math.floor(h*.60);y<h*.82&&!chosen;y++)for(let x=Math.floor(w*.40);x<w*.60;x++){
  const owner=owners[y*w+x],index=(owner>>>2)-1;if(owner&&index>=0&&index<1700){chosen={x:box.x+(x+.5)*box.width/w,y:box.y+(y+.5)*box.height/h,index};break}
 }
 assert(chosen);
 await p.locator('[data-mode="inspect"]').click();await p.mouse.click(chosen.x,chosen.y);
 await p.waitForFunction(()=>document.getElementById("status").textContent==="Native body inspected");
 const selected=ops.filter(o=>o.req.op==="cube_inspect").at(-1).res.state;assert.equal(selected.index,chosen.index);
 await p.click("#hand");await p.mouse.move(chosen.x,chosen.y);await p.mouse.down();
 await p.waitForFunction(()=>document.getElementById("status").textContent.startsWith("Holding"));
 await p.mouse.move(chosen.x,chosen.y-35,{steps:6});await p.mouse.up();
 await p.waitForFunction(()=>document.getElementById("inspector").textContent.includes("Released #"));
 const release=ops.filter(o=>o.req.op==="cube_release").at(-1).res.state;
 assert.equal(release.id,selected.id);assert.equal(release.edge_mm,selected.edge_mm);assert(release.z_mm>selected.z_mm);assert.deepEqual(errors,[]);
 if((await p.locator("#play").innerText()).includes("Pause"))await p.click("#play");
 await ready();
 console.log(JSON.stringify({id:release.id,edge:release.edge_mm,initialZ:selected.z_mm,releaseZ:release.z_mm,nativeBodyPicker:true,errors}));
}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});

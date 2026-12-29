const {chromium}=require("playwright"),assert=require("node:assert/strict");
(async()=>{const b=await chromium.launch({channel:"chrome"});try{const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:2});let marks=[],ticks=[],faces=[],dims=[],raster=[],errs=[];p.on("pageerror",e=>errs.push(e.message));let enabled=false;
p.on("response",async r=>{if(!enabled||!r.url().endsWith("/api/lab")||r.request().postDataJSON()?.op!=="frame")return;try{const f=(await r.json()).state;marks.push(performance.now());ticks.push(f.tick);faces.push(f.faces);dims.push([f.width,f.height,f.detail]);raster.push(f.raster_ns/1e6)}catch{}});
const ready=()=>p.waitForSelector('#view[data-renderer="native"][aria-busy="false"]:not([data-camera-preview="true"])');await p.goto("http://127.0.0.1:"+Number(process.argv[2]||4193)+"/");await ready();await p.locator('[data-scenario="13"]').click();await p.waitForFunction(()=>document.querySelector("#sceneName").textContent==="River highlands");await ready();
await p.click("#zoomIn");await ready();await p.click("#zoomIn");await ready();
const fullBefore={w:await p.locator("#view").evaluate(x=>x.width),lod:await p.locator("#view").getAttribute("data-lod"),tick:Number(await p.locator("#view").getAttribute("data-tick"))};
// Exercise actual natural rain and flowing terrain, not a fixed static image.
enabled=true;await p.click("#rainAll");await p.waitForTimeout(6000);enabled=false;if((await p.locator("#play").innerText()).includes("Pause"))await p.click("#play");await ready();
const fullAfter={w:await p.locator("#view").evaluate(x=>x.width),lod:await p.locator("#view").getAttribute("data-lod")};
const diffs=marks.slice(1).map((x,i)=>x-marks[i]);const pct=(a,p)=>a.slice().sort((a,b)=>a-b)[Math.floor((a.length-1)*p)];const duration=(marks.at(-1)-marks[0])/1000;
console.log(JSON.stringify({start:fullBefore,after:fullAfter,frames:marks.length,elapsed:duration,fps:(marks.length-1)/duration,ticks:ticks.at(-1)-ticks[0],p50:pct(diffs,.5),p95:pct(diffs,.95),nativeRasterMedian:pct(raster,.5),facesMedian:pct(faces,.5),dims:[...new Set(dims.map(JSON.stringify))],errs}));
}finally{await b.close()}})().catch(e=>{console.error(e.message);process.exitCode=1})

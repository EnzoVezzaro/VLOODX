// Use a disposable local studio. This test resets the scene and runs playback.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const port=Number(process.argv[2]);
assert(Number.isInteger(port)&&port>1023&&port<=65535);
(async()=>{
 const browser=await chromium.launch({channel:"chrome"});
 try{
  const p=await browser.newPage({viewport:{width:1560,height:990}});
  const errors=[];
  p.on("pageerror",e=>errors.push(e.message));
  const ready=()=>p.waitForSelector('#view[data-renderer="native"][aria-busy="false"]');
  await p.goto("http://127.0.0.1:"+port);
  await ready();
  const replies=[];
  p.on("response",async response=>{
   if(response.url().endsWith("/api/lab")&&response.request().postDataJSON().op==="frame"){
    const {state}=await response.json();
    replies.push({tick:state.tick,bytes:state.pixels.length,delta:state.delta});
   }
  });
  for(const detail of ["0","4"]){
   await p.selectOption("#detail",detail);await ready();
   await p.click("#reset");await ready();
   await p.locator("#view").evaluate(canvas=>{
    window.frameMarks=[];
    window.frameObserver=new MutationObserver(()=>window.frameMarks.push([performance.now(),Number(canvas.dataset.tick)]));
    window.frameObserver.observe(canvas,{attributes:true,attributeFilter:["data-tick"]});
   });
   replies.length=0;
   await p.click("#play");await p.waitForTimeout(4500);await p.click("#play");
   await ready();
   const marks=await p.evaluate(()=>{window.frameObserver.disconnect();return window.frameMarks.slice(4)});
   const steady=replies.slice(4);
   assert(marks.length>10&&steady.length>10);
   assert(marks.every((m,i)=>i===0||m[1]>marks[i-1][1]));
   const gaps=marks.slice(1).map((m,i)=>m[0]-marks[i][0]).sort((a,b)=>a-b);
   console.log({detail,canvasWritesPerSecond:(marks.length-1)*1000/(marks.at(-1)[0]-marks[0][0]),
    p95GapMs:gaps[Math.floor(.95*gaps.length)],deltaCount:steady.filter(f=>f.delta).length,
    frames:steady.length,meanRunBytes:Math.round(steady.reduce((n,f)=>n+f.bytes,0)/steady.length)});
  }
  assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

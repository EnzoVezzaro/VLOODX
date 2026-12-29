// Exercise the separate reference lab in a disposable loopback process.
const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const port=Number(process.argv[2]);
assert(Number.isInteger(port)&&port>=1024&&port<=65535);
(async()=>{
 const b=await chromium.launch({channel:"chrome"});
 try{
  const p=await b.newPage({viewport:{width:1520,height:950}});
  p.setDefaultTimeout(6000);
  const errors=[];
  p.on("pageerror",e=>errors.push(e.message));
  const post=async(op,fn)=>{
   const reply=p.waitForResponse(r=>r.url().endsWith("/api/lab")&&r.request().postDataJSON().op===op);
   await fn();
   const data=await (await reply).json();
   assert(data.state,data.error);return data.state;
  };
  await p.goto("http://127.0.0.1:"+port);
  await p.waitForSelector("#stats b");
  for(const mode of ["hydro","particles","weather","earth","thermal","cfd"]){
   const sel='[data-mode="'+mode+'"]';
   const start=await post("reset",()=>p.click(sel));await p.waitForSelector(sel+".active");
   if(mode==="hydro"||mode==="cfd"){
    const rect=await p.locator("#view").boundingBox();
    const changed=await post("disturb",()=>p.mouse.click(rect.x+rect.width*.5,rect.y+rect.height*.46));
    assert.notDeepEqual(changed,start);
   }
   if(mode==="weather"){
    const windy=await post("wind",()=>p.locator("#wind").press("ArrowLeft"));
    assert.equal(windy.summary.wind_mm_s,3000);
   }
   const step=await post("step",()=>p.click("#step"));assert.notDeepEqual(start,step);
   await post("step",()=>p.click("#play"));await p.click("#play");
   const reset=await post("reset",()=>p.click("#reset"));assert.deepEqual(start,reset);
   if(mode==="weather")assert.equal(await p.inputValue("#wind"),"4");
   console.log("PASS",mode);
  }
  assert.deepEqual(errors,[]);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

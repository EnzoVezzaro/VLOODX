// Host verification only. Input is one native frame and its independent RGB24 pack.
const {chromium}=require("playwright"), fs=require("node:fs"), assert=require("node:assert/strict");
async function verify([shader,input,reference]){
  const src=fs.readFileSync(shader,"utf8"), words=fs.readFileSync(input), rgb=fs.readFileSync(reference);
  assert(words.length>0 && words.length%40===0 && words.length<=2073600*40);
  assert.equal(rgb.length,words.length/40*3);
  const browser=await chromium.launch({channel:"chrome",headless:true});
  try {
    const page=await browser.newPage();
    await page.route("http://localhost/**",r=>r.fulfill({contentType:"text/html",body:"<!doctype html>"}));
    await page.goto("http://localhost/");
    const result=await page.evaluate(async ([code,bytes])=>{
      const a=await navigator.gpu.requestAdapter();
      if(!a || a.info.isFallbackAdapter) throw Error("No non-fallback adapter");
      const d=await a.requestDevice();
      d.pushErrorScope("validation");
      const s=d.createShaderModule({code});
      const pipe=await d.createComputePipelineAsync({layout:"auto",compute:{module:s,entryPoint:"pack"}});
      const p=Uint8Array.fromBase64(bytes), size=p.length/10, u=GPUBufferUsage;
      const frame=d.createBuffer({size:p.length,usage:u.STORAGE|u.COPY_DST});
      const output=d.createBuffer({size,usage:u.STORAGE|u.COPY_SRC});
      const read=d.createBuffer({size,usage:u.MAP_READ|u.COPY_DST});
      d.queue.writeBuffer(frame,0,p);
      const group=d.createBindGroup({layout:pipe.getBindGroupLayout(0),entries:[frame,output].map((buffer,binding)=>({binding,resource:{buffer}}))});
      const enc=d.createCommandEncoder(), pass=enc.beginComputePass();
      pass.setPipeline(pipe); pass.setBindGroup(0,group);
      pass.dispatchWorkgroups(Math.ceil(size/256)); pass.end();
      enc.copyBufferToBuffer(output,0,read,0,size);
      d.queue.submit([enc.finish()]);
      const err=await d.popErrorScope();
      if(err)throw Error(err.message);
      await read.mapAsync(GPUMapMode.READ);
      const data=new Uint8Array(read.getMappedRange()).toBase64();
      read.unmap(); d.destroy();
      return {data,vendor:a.info.vendor,architecture:a.info.architecture};
    },[src,words.toString("base64")]);
    const rgba=Buffer.from(result.data,"base64");
    assert.equal(rgba.length,words.length/10);
    for(let i=0;i<rgba.length;i+=4){
      assert.equal(rgba[i+3],255);
      for(let j=0;j<3;j++)assert.equal(rgba[i+j],rgb[3*i/4+j]);
    }
    console.log("Exact RGBA pixels",rgba.length/4,result.vendor,result.architecture);
  } finally {await browser.close()}
}
verify(process.argv.slice(2)).catch(e=>{console.error(e);process.exitCode=1});

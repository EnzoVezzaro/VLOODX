// Lossless transport only. RGB, owner and face are final Blood raster outputs.
function digit(s,i){
 const n=s.charCodeAt(i)-48;
 if(n<0||n>63)throw Error("Invalid frame digit");
 return n;
}
function word(s,i){return digit(s,i)|(digit(s,i+1)<<6)|(digit(s,i+2)<<12)|(digit(s,i+3)<<18)}
export function unpackFrame(frame,previous=null){
 const {width,height,pixels}=frame;
 if(!Number.isInteger(width)||!Number.isInteger(height)||width<96||height<96||
    width*height>2073600||typeof pixels!=="string"||(!frame.delta&&pixels.length%9))throw Error("Invalid native frame");
 if(frame.delta&&(!previous||previous.serial!==frame.base||previous.width!==width||previous.height!==height))throw Error("Missing native frame base");
 const rgba=frame.delta?previous.rgba.slice():new Uint8ClampedArray(width*height*4);
 const owners=frame.delta?previous.owners.slice():new Uint32Array(width*height);
 let at=0,visible=0;
 for(let i=0;i<pixels.length;){
  if(frame.delta&&pixels.charCodeAt(i)===47){
   if(i+5>pixels.length)throw Error("Incomplete frame skip");
   const skip=word(pixels,i+1);
   if(!skip||at+skip>owners.length)throw Error("Invalid frame skip");
   at+=skip;i+=5;continue;
  }
  if(i+9>pixels.length)throw Error("Incomplete pixel run");
  const end=at+1+digit(pixels,i),rgb=word(pixels,i+1),owner=word(pixels,i+5);
  i+=9;
  if(end>owners.length)throw Error("Oversized native frame");
  if(owner)visible+=end-at;
  while(at<end){
   owners[at]=owner;
   rgba[at*4]=rgb>>>16;rgba[at*4+1]=(rgb>>>8)&255;rgba[at*4+2]=rgb&255;rgba[at*4+3]=255;
   at++;
  }
 }
 if(frame.delta){
  visible=0;
  for(let i=0;i<owners.length;i++)if(owners[i])visible++;
 }
 if(at!==owners.length||visible!==frame.visible_pixels)throw Error("Incomplete native frame");
 return {width,height,serial:frame.serial,rgba,owners};
}
// Private, exclusively owned display buffers. Do not retain/mutate earlier views
// across calls to this opt-in API. The public unpackFrame above remains immutable.
const displayBases=new WeakMap();
export function updateDisplayFrame(frame,previous=null){
 const {width,height,pixels,serial,visible_pixels}=frame;
 const count=width*height;
 if(!Number.isInteger(width)||!Number.isInteger(height)||width<96||height<96||
    count>2073600||typeof pixels!=="string"||typeof frame.delta!=="boolean"||
    !Number.isInteger(serial)||serial<1||serial>2147483647||
    !Number.isInteger(visible_pixels)||visible_pixels<0||visible_pixels>count)
  throw Error("Invalid native display frame");
 if(!frame.delta){
  if(frame.base!==0)throw Error("Invalid full frame base");
  const next=unpackFrame(frame);
  next.changed=true;
  if(previous)displayBases.delete(previous);
  displayBases.set(next,visible_pixels);
  return next;
 }
 const before=previous&&displayBases.get(previous);
 if(before===undefined||previous.serial!==frame.base||previous.width!==width||
    previous.height!==height||serial!==previous.serial%2147483647+1||
    !(previous.rgba instanceof Uint8ClampedArray)||previous.rgba.length!==count*4||
    !(previous.owners instanceof Uint32Array)||previous.owners.length!==count)
  throw Error("Missing native display frame base");
 const {rgba,owners}=previous;
 // The first pass validates every record and updates the visibility ledger from
 // changed runs only. No pixel is mutated until the entire packet is accepted.
 let at=0,visible=before,changed=false;
 for(let i=0;i<pixels.length;){
  if(pixels.charCodeAt(i)===47){
   if(i+5>pixels.length)throw Error("Incomplete frame skip");
   const skip=word(pixels,i+1);
   if(!skip||at+skip>count)throw Error("Invalid frame skip");
   at+=skip;i+=5;continue;
  }
  if(i+9>pixels.length)throw Error("Incomplete pixel run");
  const end=at+1+digit(pixels,i);
  word(pixels,i+1); // validate RGB
  const owner=word(pixels,i+5);
  if(end>count)throw Error("Oversized native frame");
  const present=owner!==0;
  for(let j=at;j<end;j++){
   const old=owners[j]!==0;
   if(old!==present)visible+=present?1:-1;
  }
  changed=true;at=end;i+=9;
 }
 if(at!==count||visible!==visible_pixels)throw Error("Incomplete native frame");
 // No copying, no full owner scan, and no pixel stores for skip-only deltas.
 // The validated immutable string can be decoded again without allocating spans.
 if(changed){
  at=0;
  for(let i=0;i<pixels.length;){
   if(pixels.charCodeAt(i)===47){at+=word(pixels,i+1);i+=5;continue}
   const end=at+1+digit(pixels,i),rgb=word(pixels,i+1),owner=word(pixels,i+5);
   for(;at<end;at++){
    owners[at]=owner;
    rgba[at*4]=rgb>>>16;rgba[at*4+1]=(rgb>>>8)&255;rgba[at*4+2]=rgb&255;rgba[at*4+3]=255;
   }
   i+=9;
  }
 }
 const next={width,height,serial,rgba,owners,changed};
 displayBases.delete(previous); // consumed; stale bases may never be reused
 displayBases.set(next,visible);
 return next;
}
export function faceAt(owner,s,turn){
 if(!owner)return null;
 const i=(owner>>>2)-1;
 const side=owner&3;
 const normal=side===0?[0,0,1]:[[1,0,0],[0,1,0],[-1,0,0],[0,-1,0]][(turn+side-1)%4];
 return {x:i%s.width,y:Math.floor(i/s.width)%s.depth,z:Math.floor(i/(s.width*s.depth)),normal};
}

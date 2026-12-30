// Presentation only: use the rendered catalog and native cell packet as the
// sources of truth. Mode 0 is not a bond/support flag.
export function sceneMatches(id,filter,worlds){
 return filter==="all"||worlds.has(Number(id))===(filter==="nature");
}

export function updateSceneCounts(totalLabel,filterButtons,sceneButtons,worlds){
 const ids=Array.from(sceneButtons,b=>b.dataset.scenario);
 totalLabel.textContent=ids.length+" SCENES";
 for(const button of filterButtons){
  const count=ids.filter(id=>sceneMatches(id,button.dataset.filter,worlds)).length;
  button.querySelector("small").textContent=String(count);
 }
}

export function gridCellModeLabel(cell){
 if(!cell.material)return "empty";
 switch(cell.mode){
 case 0:
  if(cell.material===3)return "liquid parcel";
  if(cell.material===2)return "granular parcel";
  // Bonds describe authored connectivity, not weight-bearing support. The
  // inspection packet doesn't expose a supported flag, so do not infer it.
  return cell.bonds>0?"bonded solid":"unbonded solid cell";
 case 1:return "assembly member";
 case 2:return "loose solid";
 case 3:return "ice";
 case 4:return "vapor";
 case 5:return "free-flight / settling parcel";
 default:return "native mode "+cell.mode;
 }
}

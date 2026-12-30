import assert from 'node:assert/strict';
import fs from 'node:fs';
import {gridCellModeLabel,sceneMatches,updateSceneCounts} from '../studio/lab-labels.mjs';

// The UI uses the same predicate for badges and scene visibility.
// Include the last scene, which caused the actual 19/20 mismatch.
const buttons=Array.from({length:20},(_,i)=>({dataset:{scenario:String(i)}}));
const worlds=new Set([8,12,13,15,17,18]);
const total={textContent:''};
function filterButton(filter){
 const small={textContent:''};
 return {dataset:{filter},querySelector(selector){assert.equal(selector,'small');return small},small};
}
const filters=['nature','labs','all'].map(filterButton);
updateSceneCounts(total,filters,buttons,worlds);
assert.equal(total.textContent,'20 SCENES');
assert.deepEqual(filters.map(b=>b.small.textContent),['6','14','20']);
for(const b of filters)assert.equal(Number(b.small.textContent),buttons.filter(x=>sceneMatches(x.dataset.scenario,b.dataset.filter,worlds)).length);
buttons.push({dataset:{scenario:'20'}});
updateSceneCounts(total,filters,buttons,worlds);
assert.equal(total.textContent,'21 SCENES');
assert.deepEqual(filters.map(b=>b.small.textContent),['6','15','21']);

// Native mode 0 is normal material occupancy, not a bond/support flag.
const m=(material,mode=0,bonds=0)=>gridCellModeLabel({material,mode,bonds});
assert.equal(m(0),'empty');
assert.equal(m(3),'liquid parcel');
assert.equal(m(2),'granular parcel');
assert.equal(m(4),'unbonded solid cell');
assert.equal(m(4,0,5),'bonded solid');
assert.equal(m(4,1),'assembly member');
assert.equal(m(4,2),'loose solid');
assert.equal(m(3,3),'ice');
assert.equal(m(3,4),'vapor');
assert.equal(m(3,5),'free-flight / settling parcel');
assert.equal(m(2,5),'free-flight / settling parcel');
assert(!m(3).includes('bond')&&!m(2).includes('bond'));
assert.equal(m(4,99),'native mode 99');

// Canonical local and generated hosted assets must use identical label code.
for(const f of ['lab.js','lab-labels.mjs'])assert.equal(fs.readFileSync('docs/lab/'+f,'utf8'),fs.readFileSync('studio/'+f,'utf8'));
for(const d of ['studio','docs/lab']){
 const html=fs.readFileSync(d+'/index.html','utf8');
 assert.match(html,/id="sceneTotal"><\/span>/);
 assert.match(html,/Lab[s] <small><\/small>/);
 assert(!html.includes('19 SCENES'));
 const js=fs.readFileSync(d+'/lab.js','utf8');
 assert.match(js,/updateSceneCounts\(\$\("sceneTotal"\)/);
 assert.match(js,/button\.hidden=!sceneMatches/);
 assert.match(js,/\$\{gridCellModeLabel\(s\)\}/);
}
console.log('PASS derived scene counts and truthful native material labels, 20→21 dynamic catalog, local/hosted parity');

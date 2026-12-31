/* Offline regression checks for the model and media course examples. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const m = require("../course-shared/labs/model-systems.js");
const e = require("../comfyUI-course/tools/edit-labs.js");
const same = (a,b)=>assert.ok(Math.abs(a-b)<1e-7, [a,b].join(" vs "));
for (const [source,page] of [
  ["course-shared/labs/model-systems.js","ai-course/site/assets/learning/labs/model-systems.js"],
  ["comfyUI-course/tools/edit-labs.js","comfyUI-course/site/assets/edit-labs.js"]]){
  const load = file=>fs.readFileSync(path.join(__dirname,"..",file));
  assert.deepEqual(load(source),load(page));
}
assert.equal(m.read(5,3).hit,false);
assert.equal(m.read(11,3).hit,true);
assert.equal(m.read(5,3).group,m.read(11,3).group);
for(let width=1;width<=11;width++){
  assert.equal(m.read(1,width).selected.length,width+1);
  assert.ok(m.read(1,width).hit);
}
for(let a=0;a<=4;a++)same(m.draft(4,a,16).ratio,(a+1)/2);
assert.equal(m.draft(2,6,10).count,3);
assert.deepEqual(m.round(10,3).at(-1),[1000,970,0,970]);
for(let d=1;d<=9;d++){
  for(const [i,[_direct,shown,carry,fine]] of m.round(25,d).entries()){
    assert.equal(shown+carry,fine);
    assert.equal(fine,1000-i*d);
    assert.ok(Math.abs(carry)<=5);
  }
}
for(const [fragment,region,count] of [[false,false,2],[true,false,5],[false,true,3],[true,true,5]]){
  const r=m.move(fragment,region,10);
  assert.equal(r.runs.length,count);
  assert.equal(r.runs.flat().length,5);
  same(r.us,488.28125+40*count);
}
assert.ok(m.move(false,false,10).us<630 && m.move(true,false,10).us>630);
assert.deepEqual([0,1,2].map(x=>e.judge(x).pass),[false,false,true]);
assert.equal(e.judge(1).drift,12);
for(let n=0;n<=2;n++){
  assert.ok(e.forecast(n,false).errors.every(x=>x===0));
  assert.equal(Math.max(...e.forecast(n,true).errors),n*3);
}
same(e.timing(10,10,.1).saved,22.5);
same(e.timing(10,10,.1).speed,40/31);
same(e.timing(10,10,.1).calls,1.5);
same(e.timing(10,10,1).speed,1);
assert.ok(e.timing(10,10,1.2).speed<1);
console.log("PASS: four model experiments, three media experiments and packaged scripts");

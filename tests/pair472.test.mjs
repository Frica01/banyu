import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window={devicePixelRatio:1};
const {personArm472,pairPoint472,pairSide472,pairEase472,studioPerson67}=await import('../static/engine.js');
test('arm anchors are finite in every direction and stride',()=>{
  for(const dir of ['front','side','back'])for(const step of [null,0,1,2,3,4,5,6,7])for(const seated of [false,true])for(const sign of [-1,1]){
    const arm=personArm472(dir,step,seated,sign);
    assert.ok(Object.values(arm).flat().every(Number.isFinite));
    assert.ok(arm.shoulder[1]<arm.elbow[1]&&arm.elbow[1]<arm.wrist[1]);
  }
});
test('contact uses correct world-facing arm; pat recipient and distant partner excluded',()=>{
  for(const mode of ['hand','hug','dance','cuddle','goodnight']){
    assert.equal(pairSide472(0,0,mode,42,0,false),1);
    assert.equal(pairSide472(1,0,mode,-42,0,false),-1);
    assert.equal(pairSide472(0,0,mode,42,0,true),-1);
    assert.equal(pairSide472(0,0,mode,120,0,false),0);
    assert.equal(pairSide472(0,0,mode,NaN,0,false),0);
  }
  assert.equal(pairSide472(1,0,'pat',-42,0,false),0);
  assert.equal(pairSide472(0,0,'pat',42,0,false),1);
  assert.equal(pairSide472(0,0,'ride',42,0,false),0);
});
test('overlay tracks sprite scaling, mirror and rotation about foot origin',()=>{
  const p={x:100,y:200,displayWidth:224,displayHeight:224,flipX:false,rotation:0};
  const point=[122,224*.98];assert.ok(pairPoint472(p,point).every((v,i)=>Math.abs(v-[110,200][i])<1e-8));
  assert.ok(pairPoint472({...p,flipX:true},point).every((v,i)=>Math.abs(v-[90,200][i])<1e-8));
  const r=pairPoint472({...p,rotation:Math.PI/2},point);
  assert.ok(Math.abs(r[0]-100)<1e-8&&Math.abs(r[1]-210)<1e-8);
});
test('short contact fades in and out; ongoing hand contact remains',()=>{
  for(const mode of ['hug','cuddle','goodnight','pat']){
    assert.equal(pairEase472(mode,0,4),0);assert.equal(pairEase472(mode,2,4),1);assert.equal(pairEase472(mode,4,4),0);
    assert.ok(pairEase472(mode,.3,4)>0&&pairEase472(mode,.3,4)<1);
  }
  assert.equal(pairEase472('hand',0,4),1);assert.equal(pairEase472('dance',0,8),1);
});
test('reaching arm is removed from base silhouette only on the requested side',()=>{
  let paths=[];
  globalThis.Path2D=class {constructor(d){this.d=d;}};
  globalThis.document={createElement(){return {width:0,height:0,getContext(){return {beginPath(){},roundRect(){},ellipse(){},fill(p){if(p)paths.push(p.d);},stroke(){},createLinearGradient(){return {addColorStop(){}};}};}};}};
  const cfg={hair:'short',hairColor:'chestnut',top:'cardigan',topColor:'mint',bottom:'pants',bottomColor:'denim',head:'none',accessory:'none'};
  function render(side){paths=[];studioPerson67(cfg,'front',null,false,false,side);return paths.slice();}
  const full=render(0),left=render(-1),right=render(1);
  assert.equal(full.length-left.length,2);assert.equal(full.length-right.length,2);assert.notDeepEqual(left,right);
});

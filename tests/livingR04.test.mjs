import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window={devicePixelRatio:1};
const {motionBudgetR04,windR04,clothFrameR04,airPointR04,studioCurtainR04}=await import('../static/engine.js');
test('quality and reduced-motion bound decorative update frequency and counts',()=>{
 const low=motionBudgetR04('economy'),mid=motionBudgetR04(),high=motionBudgetR04('high'),off=motionBudgetR04('high',true);
 assert.deepEqual([low.hz,mid.hz,high.hz],[8,15,24]);assert.equal(off.hz,0);
 for(const key of ['grass','air','water'])assert.ok(low[key]<=mid[key]&&mid[key]<=high[key]&&off[key]===0);
 assert.equal(low.cloth,false);assert.equal(off.cloth,false);
});
test('wind is smooth, deterministic and limited, cloth uses only three variants',()=>{
 for(const weather of ['clear','rain','mist'])for(let t=0;t<20;t+=.05){
   const a=windR04(t,340,weather);assert.ok(Math.abs(a)<=1);assert.equal(a,windR04(t,340,weather));
   assert.ok(Math.abs(a-windR04(t+.001,340,weather))<.003);
   assert.ok([-1,0,1].includes(clothFrameR04(t,340,weather,motionBudgetR04('high'),true)));
   assert.equal(clothFrameR04(t,340,weather,motionBudgetR04('economy'),true),0);
   assert.equal(clothFrameR04(t,340,weather,motionBudgetR04('high'),false),0);
 }
});
test('floating particles stay within local area with bounded opacity',()=>{
 for(let i=0;i<8;i++)for(let t=0;t<60;t+=.2){const p=airPointR04(i,t,400,220);assert.ok(Math.abs(p.x-400)<=26&&p.y>=156&&p.y<=214&&p.alpha>=0&&p.alpha<=.23);}
});
test('curtain art is a reusable finite 64x144 canvas for all three finishes',()=>{
 let calls=0;
 globalThis.Path2D=class{constructor(d){assert.ok(!/NaN|Infinity|undefined/.test(d));this.d=d;}};
 globalThis.document={createElement(){return {width:0,height:0,getContext(){return {scale(){},beginPath(){},roundRect(){},ellipse(){},fill(){calls++;},stroke(){calls++;},createLinearGradient(){return {addColorStop(){}};}};}};}};
 for(const style of ['linen','rose','ocean']){calls=0;const c=studioCurtainR04(style);assert.equal(c.width,64);assert.equal(c.height,144);assert.ok(calls>=10);}
});

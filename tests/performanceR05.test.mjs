import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window={devicePixelRatio:1};
const {createPerfR05,applySpriteR05,frameLimitR05,landscapePixel474,studioLandscape474}=await import('../static/engine.js');
test('bounded frame sampler reports average FPS, P95, work and slow frames, resets',()=>{
 const p=createPerfR05(4);p.record(0,0);p.record(16,3);p.record(32,4);p.record(92,5);p.record(108,4);
 assert.deepEqual(p.snapshot(),{samples:4,fps:4000/108,p95Ms:60,updateMs:4,slowFrames:1});
 p.record(124,3);assert.equal(p.snapshot().samples,4);p.reset();assert.equal(p.snapshot().samples,0);
 assert.equal(frameLimitR05('economy'),30);assert.equal(frameLimitR05('high'),60);
});
test('unchanged sprite skips redundant setters, live modifications are restored',()=>{
 let calls=0;const s={visible:true,x:10,y:20,displayWidth:40,displayHeight:60,flipX:false,angle:0,alpha:1,
 setVisible(v){calls++;this.visible=v;},setPosition(x,y){calls++;this.x=x;this.y=y;},setDisplaySize(w,h){calls++;this.displayWidth=w;this.displayHeight=h;},setFlipX(v){calls++;this.flipX=v;},setAngle(v){calls++;this.angle=v;},setAlpha(v){calls++;this.alpha=v;}};
 applySpriteR05(s,10,20,40,60,false,0,1);assert.equal(calls,0);
 s.angle=.5;s.alpha=.36;s.visible=false;applySpriteR05(s,10,20,40,60,false,0,1);assert.equal(calls,3);
 applySpriteR05(s,12,20,40,60,true,0,1);assert.equal(calls,5);
});
test('row optimized grading exactly matches scalar pixels and retains alpha',()=>{
 const w=31,h=19,base=new Uint8ClampedArray(w*h*4);
 for(let i=0;i<base.length;i++)base[i]=(i*73+19)%256;
 for(const mode of ['home','town','forest','mountain']){
  const data=base.slice();globalThis.document={createElement(){return {width:0,height:0,getContext(){return {drawImage(){},getImageData(){return {data}},putImageData(){}};}};}};
  studioLandscape474({width:w,height:h},mode);
  for(let y=0,i=0;y<h;y++)for(let x=0;x<w;x++,i+=4){
   const expected=base[i+3]<16?[...base.slice(i,i+3)]:landscapePixel474(base[i],base[i+1],base[i+2],x,y,mode);
   assert.deepEqual([...data.slice(i,i+4)],[...expected,base[i+3]]);
  }
 }
});

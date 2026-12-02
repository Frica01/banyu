import test from 'node:test';
import assert from 'node:assert/strict';

// Capture Canvas draw calls without a browser. Browser render/visual checks remain separate.
globalThis.window={devicePixelRatio:1};
const renders=[];
globalThis.Path2D=class {constructor(d){assert.equal(typeof d,'string');assert.ok(!/NaN|Infinity|undefined/.test(d),d);this.d=d;}};
globalThis.document={createElement(tag){
  assert.equal(tag,'canvas');const calls=[];renders.push(calls);
  const ctx={beginPath(){},roundRect(...v){calls.push(['rect',...v]);},ellipse(...v){calls.push(['ellipse',...v]);},fill(p){if(p)calls.push(['fill',p.d,this.fillStyle]);},stroke(p){calls.push(['stroke',p.d,this.strokeStyle]);},createLinearGradient(...v){assert.ok(v.every(Number.isFinite));return {addColorStop(i,c){assert.match(c,/^#[0-9a-f]{6}$/i);}};}};
  return {width:0,height:0,getContext(){return ctx;}};
}};
const {studioPerson67}=await import('../static/engine.js');
const base={hair:'short',hairColor:'chestnut',top:'cardigan',topColor:'mint',bottom:'pants',bottomColor:'denim',head:'none',accessory:'none'};
function draw(config,dir='front',step=null,seated=false,blink=false){
  const canvas=studioPerson67(config,dir,step,seated,blink);assert.equal(canvas.width,224);assert.equal(canvas.height,224);
  const calls=renders.pop();assert.ok(calls.length>25);return JSON.stringify(calls);
}
test('all directions, walking frames, blink and seated draw finite paths',()=>{
  for(const dir of ['front','side','back']){
    const still=draw(base,dir);const frames=Array.from({length:8},(_,i)=>draw(base,dir,i));
    assert.ok(new Set(frames).size>=6);assert.notEqual(still,draw(base,dir,null,true));
    if(dir!=='back')assert.notEqual(still,draw(base,dir,null,false,true));
  }
  assert.equal(new Set(['front','side','back'].map(d=>draw(base,d))).size,3);
});
test('all existing clothing options are renderable and visually differentiated',()=>{
  for(const [k,values] of Object.entries({hair:['short','bob','long','bun'],hairColor:['chestnut','ink','honey','rose','silver'],top:['cardigan','sailor','sweater'],topColor:['rose','cream','mint','ocean','lavender','ochre'],bottom:['pants','skirt','dress'],bottomColor:['denim','cream','rose','sage','walnut'],head:['none','bow','beret','sunhat'],accessory:['none','glasses','scarf']})){
    for(const value of values)for(const dir of ['front','side','back'])draw({...base,[k]:value},dir,3);
  }
  for(const k of ['hair','top','bottom','head','accessory'])assert.notEqual(draw(base),draw({...base,[k]:{hair:'long',top:'sailor',bottom:'skirt',head:'beret',accessory:'glasses'}[k]}));
});

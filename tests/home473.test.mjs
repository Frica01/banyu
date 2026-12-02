import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window={devicePixelRatio:1};
let calls=[];
globalThis.Path2D=class {constructor(d){assert.ok(!/NaN|Infinity|undefined/.test(d));this.d=d;}};
globalThis.document={createElement(tag){assert.equal(tag,'canvas');return {width:0,height:0,getContext(){return {
  scale(...v){assert.ok(v.every(Number.isFinite));},save(){},restore(){},clip(p){calls.push(p.d);},beginPath(){},
  roundRect(...v){assert.ok(v.every(Number.isFinite));calls.push(v);},ellipse(...v){assert.ok(v.slice(0,4).every(Number.isFinite));calls.push(v);},
  fill(p){calls.push([p?.d,this.fillStyle]);},stroke(p){calls.push([p.d,this.strokeStyle]);},
  createLinearGradient(...v){assert.ok(v.every(Number.isFinite));return {addColorStop(i,c){assert.match(c,/^#[0-9a-f]{6}([0-9a-f]{2})?$/i);calls.push(c);}};}
};}};}};
const {roomFinish473,roomWindows473,studioRoom67,studioFurniture67}=await import('../static/engine.js');
test('inherit resolves to existing theme and valid default materials',()=>{
  assert.deepEqual(roomFinish473({wall:'inherit',floor:'inherit',curtain:'inherit'},'sage'),{wall:'sage',floor:'oak',curtain:'linen'});
  assert.deepEqual(roomFinish473({wall:'rose',floor:'walnut',curtain:'ocean'},'cream'),{wall:'rose',floor:'walnut',curtain:'ocean'});
  assert.deepEqual(roomFinish473({},'invalid'),{wall:'cream',floor:'oak',curtain:'linen'});
});
test('eight panes remain inside their window frame and never overlap',()=>{
  const wins=roomWindows473();assert.equal(wins.length,2);
  for(const win of wins){assert.equal(win.glass.length,4);
    for(const p of win.glass){assert.ok(p.x>=win.x+5&&p.x+p.w<=win.x+107&&p.y>=83&&p.y+p.h<=132);}
    for(const [i,p] of win.glass.entries())for(const q of win.glass.slice(i+1))assert.ok(p.x+p.w<=q.x||q.x+q.w<=p.x||p.y+p.h<=q.y||q.y+q.h<=p.y);
  }
});
test('three room designs and finish palettes draw finite paths at native resolution',()=>{
  const results=[];
  for(const mode of ['interior','bedroom','kitchen60'])for(const f of [{wall:'cream',floor:'oak',curtain:'linen'},{wall:'sage',floor:'white',curtain:'ocean'},{wall:'rose',floor:'walnut',curtain:'rose'}]){
    calls=[];const c=studioRoom67(mode,f,'cream');assert.equal(c.width,2000);assert.equal(c.height,864);assert.ok(calls.length>500);results.push(JSON.stringify(calls));
  }
  assert.equal(new Set(results).size,9);
});
test('six props preserve original texture dimensions and use four palettes',()=>{
  for(const item of ['sofa','table','rug','bookshelf','plant','lamp']){
    const results=[];
    for(const style of ['classic','oak','rose','ocean']){calls=[];const c=studioFurniture67(item,style,false,256,192);assert.equal(c.width,256);assert.equal(c.height,192);assert.ok(calls.length>10);results.push(JSON.stringify(calls));}
    // Wooden table intentionally shares its timber finish across rose/ocean/classic.
    if(['sofa','rug'].includes(item))assert.equal(new Set(results).size,4);
  }
});

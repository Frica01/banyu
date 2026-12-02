import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window={devicePixelRatio:1};
const {labelScaleR03,wallLayoutR03,roomWindows473}=await import('../static/engine.js');
test('scene label size is bounded independently of zoom and DPR',()=>{
 for(const dpr of [1,1.5,2])for(const zoom of [.8,1.8,3])for(const size of [11,13,22]){
  const v=labelScaleR03(size,zoom*dpr,dpr);assert.ok(v>0&&v<=1);assert.ok(v*size*zoom<=14+1e-8);
  assert.ok(labelScaleR03(size,zoom*dpr,dpr,true)*size*zoom<=16+1e-8);
 }
});
test('player wall display frames fit between windows with no overlap',()=>{
 const {shelf,photo,cards}=wallLayoutR03(),[a,b]=roomWindows473();
 const left=a.x+112,right=b.x;
 const boxes=[{x:shelf.x-shelf.width/2,w:shelf.width},{x:photo.x-photo.width/2,w:photo.width},{x:cards.x,w:cards.w}];
 // card is allowed near shelf, but no frame crosses a window.
 for(const p of boxes)assert.ok(p.x>=left&&p.x+p.w<=right);
 assert.ok(shelf.x+shelf.width/2<photo.x-photo.width/2);
});

import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window={devicePixelRatio:1};
const {sweepIdleR14,textureBytesR14,battleSheetsR14}=await import('../static/engine.js');
test('idle reclamation keeps visible objects and waits through transient absence',()=>{
 let destroyed=0;const obj=visible=>({visible,destroy(){destroyed++}}),a=obj(true),b=obj(false),c=obj(false),m=new Map([['a',a],['b',b],['c',c]]);
 assert.equal(sweepIdleR14(m,0),0);c.visible=true;assert.equal(sweepIdleR14(m,14000),0);
 const removed=[];assert.equal(sweepIdleR14(m,15000,15000,k=>removed.push(k)),1);
 assert.deepEqual(removed,['b']);assert.equal(destroyed,1);assert.equal(m.size,2);assert.ok(m.has('a')&&m.has('c'));
});
test('texture bytes are a conservative raw RGBA accounting, not heap or GPU measurement',()=>{
 const textures={getTextureKeys:()=>['a','b'],get:k=>({source:k==='a'?[{width:224,height:224}]:[{width:100,height:50},{width:0,height:0}]})};
 assert.deepEqual(textureBytesR14(textures),{textureSources:2,textureRGBABytes:(224*224+5000)*4});
 assert.equal(new Set(battleSheetsR14()).size,10);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {advanceTapR12,tapVectorR12,terrainRoute,segmentClear} from '../static/world25.js';
test('corner tolerance cannot skip across a blocked segment',()=>{
 const g={bounds:[0,0,100,100],rects:[[40,40,60,60]]};
 const route=[[20,45],[37,35],[65,35],[80,45]];
 assert.equal(segmentClear(g,[37,43],route[2]),false);
 assert.equal(advanceTapR12(g,route,1,[37,43]),1);
 assert.equal(advanceTapR12(g,route,1,[37,35]),2);
});
test('clear waypoints advance and final tolerance stops smoothly',()=>{
 const g={bounds:[0,0,100,100]},p=[[0,0],[20,20],[80,80]];
 assert.equal(advanceTapR12(g,p,1,[19,19]),2);
 assert.equal(advanceTapR12(g,p,2,[75,77]),3);
 const v=tapVectorR12([80,80],[70,80],true);assert.deepEqual(v,[10/24,0]);
 assert.equal(Math.hypot(...tapVectorR12([80,80],[0,80],false)),1);
});
test('real terrain route around rectangle contains only clear segments',()=>{
 const g={bounds:[0,0,160,160],rects:[[60,50,100,110]]};
 const path=terrainRoute(g,[20,80],[140,80]);assert.ok(path?.length>=3);
 for(let i=1;i<path.length;i++)assert.ok(segmentClear(g,path[i-1],path[i]));
});

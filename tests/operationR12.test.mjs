import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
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

test('living world story projection and explicit actions preserve authoritative progress',()=>{
 const source=readFileSync(new URL('../static/diorama.js',import.meta.url),'utf8');
 const block=source.split('// BEGIN LIVING WORLD III PURE\n')[1].split('// END LIVING WORLD III PURE')[0];
 const {storyProjection,storyClaimMessage,storyDirectMessage,storyHint,storyResidentCanRecord}=new Function(block+'\nreturn {storyProjection,storyClaimMessage,storyDirectMessage,storyHint,storyResidentCanRecord};')();
 const q={id:'fisher',scene:'town',npc:'fisher',reward:3},light={id:'lighthouse',scene:'coastfarm',reward:5},s={story_rebirth:{current:q,ready:false,done:2,total:6},region_journey:{chapter:{current:light,unlocked:false,ready:true}},atmosphere:{ecology:{quests:[{id:'fisher',status:'active',ready:false}]}}};
 const before=JSON.stringify(s);
 assert.equal(storyProjection(s).chapter,1);
 assert.equal(storyClaimMessage(storyProjection(s)),null);
 assert.match(storyHint(storyProjection(s),s,'town',null),/垂钓/);
 assert.equal(storyResidentCanRecord(storyProjection(s),'fisher',true,false),false);
 assert.equal(JSON.stringify(s),before);
 s.story_rebirth.ready=true;
 const ready=storyProjection(s);
 assert.deepEqual(storyClaimMessage(ready),{type:'story_rebirth',action:'claim',step:'fisher'});
 assert.equal(storyResidentCanRecord(ready,'fisher',true,false),true);
 assert.equal(storyResidentCanRecord(ready,'vendor',true,false),false);
 assert.equal(storyResidentCanRecord(ready,'fisher',false,false),false);
 assert.equal(storyResidentCanRecord(ready,'fisher',true,true),false);
 s.story_rebirth.current=null;
 assert.equal(storyProjection(s),null);
 s.region_journey.chapter.unlocked=true;
 const second=storyProjection(s);
 assert.equal(second.chapter,2);
 assert.deepEqual(storyClaimMessage(second),{type:'region_journey',action:'chapter_claim',target:'lighthouse'});
 assert.deepEqual(storyDirectMessage(light,{key:'light',type:'coastfarm',action:'discover'}),{type:'coastfarm',action:'discover',target:'light'});
 for(const invalid of [null,{key:'shell',type:'coastfarm',action:'discover'},{key:'light',type:'coastfarm',action:'animals'},{key:'light',type:'npc',action:'discover'}])assert.equal(storyDirectMessage(light,invalid),null);
 assert.equal(storyDirectMessage(q,{key:'light',type:'coastfarm',action:'discover'}),null);
 assert.equal(storyResidentCanRecord(second,'fisher',true,false),false);
 assert.equal(storyHint(second,s,'coastfarm',null),'目标已完成 · 记录 +5金币');
 s.region_journey.chapter.current=null;assert.equal(storyProjection(s),null);
 assert.equal(storyClaimMessage(null),null);
});

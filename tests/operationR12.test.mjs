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

test('living world nature clues are local, bounded, condition aware and read only',()=>{
 const source=readFileSync(new URL('../static/engine.js',import.meta.url),'utf8');
 const block=source.split('// BEGIN LIVING WORLD IV PURE\n')[1].split('// END LIVING WORLD IV PURE')[0].replace(/export function /g,'function ');
 const {natureAnimalAction,wildCanInteract,natureActionLabel,natureStatus,nearbyNatureClue}=new Function(block+'\nreturn {natureAnimalAction,wildCanInteract,natureActionLabel,natureStatus,nearbyNatureClue};')();
 const eco={id:'firefly',scene:'forest',point:[520,475],name:'萤火虫',condition:'night',visible:false,seen:false};
 const deer={id:'bamboo_deer',scene:'bamboo',point:[810,410],name:'白斑竹鹿',kind:'animal',visible:true,found:true};
 const chest={id:'bamboo_cache',scene:'bamboo',point:[550,480],name:'竹根木匣',kind:'treasure',visible:true,found:false};
 const state={world:{unlocked:[]},atmosphere:{ecology:{wildlife:[eco]}},wildjourney:{targets:[deer,chest]}};
 const before=JSON.stringify(state);
 assert.equal(natureAnimalAction(eco),false);
 assert.equal(natureAnimalAction({...eco,visible:true,seen:true}),true);
 assert.equal(wildCanInteract(deer),true);
 assert.equal(wildCanInteract({...deer,visible:false}),false);
 assert.equal(wildCanInteract({...chest,found:true}),false);
 assert.equal(wildCanInteract(chest),true);
 assert.equal(natureActionLabel(deer),'再次观察白斑竹鹿');
 assert.equal(natureActionLabel(chest),'调查隐秘线索');
 assert.match(natureStatus({...deer,visible:false}),/暂未出现/);
 assert.match(natureStatus(deer),/再次观察/);
 assert.equal(nearbyNatureClue(state,{x:420,y:475},'forest').id,'firefly');
 assert.match(nearbyNatureClue(state,{x:420,y:475},'forest').line,/夜色/);
 assert.equal(nearbyNatureClue(state,{x:520,y:475},'forest'),null);
 assert.equal(nearbyNatureClue(state,{x:300,y:475},'forest'),null);
 assert.equal(nearbyNatureClue(state,{x:420,y:475},'home'),null);
 assert.equal(nearbyNatureClue(state,{x:660,y:480},'bamboo').id,'bamboo_cache');
 for(const busy of [{combat:{}},{party:{}},{activity:{}},{race:{}},{invite:{}},{bond:{}},{dates57:{active:true}},{navigation:{busy:true}}])assert.equal(nearbyNatureClue({...state,...busy},{x:420,y:475},'forest'),null);
 assert.equal(nearbyNatureClue({wildjourney:{targets:[{...chest,found:true}]}},{x:650,y:480},'bamboo'),null);
 assert.equal(nearbyNatureClue({world:{unlocked:[]},atmosphere:{ecology:{wildlife:[{id:'bird',scene:'mountain',point:[550,220],visible:false,condition:'day'}]}}},{x:450,y:220},'mountain'),null);
 assert.equal(JSON.stringify(state),before);
});

test('living world captured small-landscape speech failure finds a nearby safe HUD edge',()=>{
 const source=readFileSync(new URL('../static/engine.js',import.meta.url),'utf8');
 const block=source.split('// BEGIN LW SPEECH FALLBACK PURE\n')[1].split('// END LW SPEECH FALLBACK PURE')[0];
 const fn=new Function(block+'\nreturn speechFallbackPosition;')();
 // Actual diagnostic run 47369250625 / artifact 15858247499, original failed sample 17.
 const f={"px":0.9563381320116411,"py":0.17945588331551665,"hw":0.0969718309859155,"hh":0.03375,"width":852,"height":450,"hud":[[0.014084507042253521,0,0.9859154929577465,0.13333333333333333],[0.6088798415492958,0.14,0.9788732394366197,0.3566666666666667],[0.774290272887324,0.14,0.9823943661971831,0.29333333333333333],[0.02112676056338028,0.14,0.11000770246478873,0.2733333333333333],[0.4469080105633803,0.14666666666666667,0.5947953345070423,0.3570833333333333],[0.4053284551056338,0.8966666666666666,0.5946715448943662,0.9666666666666667],[0.028169014084507043,0.8333333333333334,0.31690140845070425,0.96],[0.7887323943661971,0.8,0.971830985915493,0.96]],"candidates":[[0.8910281690140844,0.17945588331551665,false],[0.8910281690140844,0.26720588331551665,false],[0.8910281690140844,0.3212058833155167,false],[0.8108803855327679,0.17945588331551665,false],[0.8910281690140844,0.17945588331551665,false],[0.7042113714482607,0.17945588331551665,false],[0.8910281690140844,0.17945588331551665,false],[0.5490564418707959,0.17945588331551665,false],[0.8910281690140844,0.17945588331551665,false],[0.7042113714482607,0.26720588331551665,false],[0.8910281690140844,0.26720588331551665,false],[0.5490564418707959,0.26720588331551665,false],[0.8910281690140844,0.26720588331551665,false],[0.7042113714482607,0.3212058833155167,false],[0.8910281690140844,0.3212058833155167,false],[0.5490564418707959,0.3212058833155167,false],[0.8910281690140844,0.3212058833155167,false],[0.7042113714482607,0.09845588331551665,false],[0.8910281690140844,0.09845588331551665,false],[0.5490564418707959,0.09845588331551665,false],[0.8910281690140844,0.09845588331551665,false],[0.7042113714482607,0.38195588331551666,false],[0.8910281690140844,0.38195588331551666,false],[0.5490564418707959,0.38195588331551666,false],[0.8910281690140844,0.38195588331551666,false]]};
 const {px,py,hw,hh,width,height,hud,candidates}=f;
 assert.equal(candidates.length,25);assert.equal(candidates.some(c=>c[2]),false);
 const before=JSON.stringify(hud);
 const p=fn(px,py,hw,hh,width,height,hud);assert.ok(p);
 const [x,y]=p;
 assert.ok(x-hw>=.012-1e-9&&x+hw<=.988+1e-9&&y-hh>=.012-1e-9&&y+hh<=.988+1e-9);
 assert.ok(!hud.some(([l,t,r,b])=>x+hw+.008>l&&x-hw-.008<r&&y+hh+.008>t&&y-hh-.008<b));
 assert.ok(Math.hypot((x-px)*width,(y-py)*height)<=.35*Math.min(width,height));
 assert.deepEqual(fn(px,py,hw,hh,width,height,hud),p);
 assert.equal(JSON.stringify(hud),before);
 assert.equal(fn(px,py,hw,hh,width,height,[[0,0,1,1]]),undefined);
 assert.equal(fn(1.06,py,hw,hh,width,height,hud),undefined);
 assert.equal(fn(px,py,.5,hh,width,height,hud),undefined);
 assert.equal(fn(px,py,hw,hh,0,height,hud),undefined);
});

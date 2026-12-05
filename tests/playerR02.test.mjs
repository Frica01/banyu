import test from 'node:test';
import assert from 'node:assert/strict';
import {todayIdeasR02,indoorFrameR02,homecomingGreetingR02} from '../static/world25.js';
const fixture=(mode='duo',partner=true)=>({world:{mode},players:[{id:0,scene:'home'},...(partner?[{id:1,scene:'home'}]:[])],dates57:{active:null},atmosphere:{weather:'clear'}});
test('recommendations use actual mode and partner availability without forcing tasks',()=>{
 const solo=todayIdeasR02(fixture('solo',false),0);
 assert.equal(solo[0].key,'date');assert.ok(!solo.some(x=>x.title.includes('伙伴')));
 const offline=todayIdeasR02(fixture('duo',false),0);
 assert.equal(offline[0].key,'welcome');assert.ok(!offline.some(x=>x.key==='date'));
 const duo=todayIdeasR02(fixture(),0);
 assert.equal(duo[0].key,'date');assert.ok(duo.length<=3);
});
test('return notes, active dates and rain reflect snapshot state',()=>{
 const state=fixture();state.homecoming={pending:[{},{}]};state.atmosphere.weather='rain';state.players[0].scene='interior';
 let ideas=todayIdeasR02(state,0);assert.equal(ideas[0].key,'welcome');assert.match(ideas[0].desc,/2 条/);assert.match(ideas.find(x=>x.key==='date').desc,/下雨/);
 state.dates57.active={id:'test'};ideas=todayIdeasR02(state,0);assert.equal(ideas[0].title,'继续这一刻');
 for(const key of ['combat','party','activity','race','invite'])assert.deepEqual(todayIdeasR02({...state,[key]:{}},0),[]);
 assert.deepEqual(todayIdeasR02(state,9),[]);
});
test('desktop room camera fills more space while preserving full painted footprint',()=>{
 for(const [w,h] of [[1440,900],[1920,1080],[1024,768],[800,600]]){
  const f=indoorFrameR02(w,h);assert.ok(w/f.zoom>=820-1e-8&&h/f.zoom>=433-1e-8);assert.equal(f.x,600);assert.equal(f.y,232);
  assert.ok(f.zoom>=Math.min(w/1010,h/560)||f.zoom===1.85);
 }
});

test('homecoming uses real private pending/gift and actual presence without side effects',()=>{
 const solo=fixture('solo',false);assert.match(homecomingGreetingR02(solo,0),/自己的节奏/);
 const state=fixture('duo',false);assert.match(homecomingGreetingR02(state,0),/岛上的时光/);
 state.players.push({id:1,scene:'forest'});assert.match(homecomingGreetingR02(state,0),/伙伴也在岛上/);
 state.homecoming={pending:[{id:'real'}],gift:{id:'sealed'}};
 const before=JSON.stringify(state);assert.match(homecomingGreetingR02(state,0),/一份心意/);
 assert.equal(todayIdeasR02(state,0)[0].key,'welcome');assert.match(todayIdeasR02(state,0)[0].title,/心意/);
 state.homecoming.pending=[];assert.equal(todayIdeasR02(state,0)[0].key,'welcome');assert.equal(JSON.parse(before).homecoming.gift.id,state.homecoming.gift.id);
 const sealed=JSON.stringify(state);for(let i=0;i<4;i++)homecomingGreetingR02(state,0);assert.equal(JSON.stringify(state),sealed);
 for(const key of ['combat','party','activity','race','invite','bond'])assert.equal(homecomingGreetingR02({...state,[key]:{}},0),null);
 assert.equal(homecomingGreetingR02(state,9),null);
 const other={...state,homecoming:{pending:[],gift:null}};assert.doesNotMatch(homecomingGreetingR02(other,1),/心意/);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import {todayIdeasR02,indoorFrameR02,homecomingGreetingR02,hearthPresenceR02,hearthSeatR02,hearthPortionR02,dateSuggestionR02,memoryReviewSeasonsR02} from '../static/world25.js';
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

test('quiet companionship is factual, room scoped, optional, and read only',()=>{
 const s=fixture();s.now=100;s.players.forEach(p=>p.scene='interior');
 const seat={item:'sofa',slot:1},pose={kind:'read',scene:'interior',item:'sofa',slot:1,until:null};s.players[1].lifePose=pose;
 const before=JSON.stringify(s);assert.equal(hearthPresenceR02(s,0).tab,'rest');assert.match(hearthSeatR02(s,0,seat),/伙伴在这里阅读/);assert.equal(todayIdeasR02(s,0)[0].key,'hearth');assert.equal(JSON.stringify(s),before);
 s.players[0].lifePose={...pose,kind:'rain'};assert.match(hearthSeatR02(s,0,seat),/两人都在这里/);assert.equal(hearthSeatR02(s,0,{...seat,slot:2}),'');
 s.players[1].lifePose={...pose,until:100};assert.equal(hearthSeatR02(s,0,seat),'');assert.equal(hearthPresenceR02(s,0).tab,null);
 s.players[1].lifePose=pose;s.players[1].scene='bedroom';assert.equal(hearthSeatR02(s,0,seat),'');assert.match(hearthPresenceR02(s,0).text,/其他地方/);
 s.players[1].scene='interior';for(const key of ['combat','party','race','activity','invite','bond'])assert.equal(hearthPresenceR02({...s,[key]:{}},0),null);
 assert.equal(hearthPresenceR02({...s,dates57:{active:{}}},0),null);assert.equal(hearthPresenceR02(s,9),null);
 s.players.pop();assert.match(hearthPresenceR02(s,0).text,/暂时不在岛上/);s.world.mode='solo';assert.match(hearthPresenceR02(s,0).text,/自己的小屋/);assert.equal(hearthPortionR02(s,0,{eaten:[0]}),'');
});
test('meal portions and quiet suggestions use actual peer activity; active date and gifts retain priority',()=>{
 const s=fixture();s.now=100;s.players.forEach(p=>p.scene='interior');s.players[1].lifePose={kind:'eat',scene:'interior',slot:0,item:'table',until:106};
 assert.equal(hearthPresenceR02(s,0).tab,'table');assert.match(hearthPortionR02(s,0,{eaten:[1]}),/已经享用/);assert.match(hearthPortionR02(s,0,{eaten:[0]}),/仍在餐桌/);
 s.homecoming={gift:{id:'sealed'}};assert.equal(todayIdeasR02(s,0)[0].key,'welcome');s.dates57.active={id:'date'};assert.equal(todayIdeasR02(s,0)[0].key,'date');
});

test('date suggestions respect real proximity, nine spots, unlocks and weather without modifying state',()=>{
 const s=fixture();s.players.forEach(p=>Object.assign(p,{scene:'home',x:330,y:310}));s.dates57.spots=[['sunset','town'],['garden','home'],['stars','mountain'],['picnic','forest'],['fireworks','town'],['kite','home'],['cinema','interior'],['dinner','interior'],['fishing','home']].map(([id,scene])=>({id,scene,point:[800,450],name:id,unlocked:id!=='stars'}));
 const original=JSON.stringify(s);assert.equal(dateSuggestionR02(s,0).id,'garden');assert.equal(JSON.stringify(s),original);
 s.atmosphere.weather='rain';assert.equal(dateSuggestionR02(s,0).id,'cinema');assert.match(todayIdeasR02(s,0).find(q=>q.key==='date').desc,/下雨/);
 s.atmosphere.weather='mist';assert.equal(dateSuggestionR02(s,0).id,'cinema');
 s.atmosphere={phase:'night',weather:'clear'};assert.equal(dateSuggestionR02(s,0).id,'fireworks');s.dates57.spots.find(q=>q.id==='stars').unlocked=true;assert.equal(dateSuggestionR02(s,0).id,'stars');
 s.atmosphere.phase='dusk';assert.equal(dateSuggestionR02(s,0).id,'sunset');s.players.forEach(p=>Object.assign(p,{x:800,y:450}));assert.match(dateSuggestionR02(s,0).reason,/两人已经抵达/);
 assert.equal(s.dates57.spots.length,9);for(const k of ['combat','party','activity','race','invite','bond'])assert.equal(dateSuggestionR02({...s,[k]:{}},0),null);
 s.players.pop();assert.equal(dateSuggestionR02(s,0),null);s.world.mode='solo';assert.match(dateSuggestionR02(s,0).reason,/你已在附近/);s.dates57.spots.forEach(q=>q.unlocked=false);assert.equal(dateSuggestionR02(s,0),null);
});

test('review indexes only recorded seasons, preserves unknown, and never mutates archive',()=>{
 const v={tab:'review',year:2026,total:5,seasonCounts:{winter:1,spring:2,unknown:2,summer:0,autumn:0,fake:90}};
 const before=JSON.stringify(v);
 assert.deepEqual(memoryReviewSeasonsR02(v),[{season:'spring',label:'春日',count:2,year:2026},{season:'winter',label:'冬日',count:1,year:2026},{season:'unknown',label:'未记录季节',count:2,year:2026}]);
 assert.equal(JSON.stringify(v),before);assert.deepEqual(memoryReviewSeasonsR02({...v,seasonCounts:{}}),[]);
 assert.deepEqual(memoryReviewSeasonsR02({...v,tab:'letters'}),[]);assert.deepEqual(memoryReviewSeasonsR02({...v,year:'2026'}),[]);
 assert.deepEqual(memoryReviewSeasonsR02({...v,seasonCounts:{spring:-1,summer:'2',winter:1.5}}),[]);
});

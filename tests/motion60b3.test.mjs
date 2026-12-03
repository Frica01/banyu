import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import vm from 'node:vm';
const src=readFileSync(new URL('../static/engine.js',import.meta.url),'utf8');
const part=src.slice(src.indexOf('const movementActive63='),src.indexOf('const walkSheet='));
const {movementActive63,idleBreath63,petMotion63,sharedActivity63,pillow63}=vm.runInNewContext(part+';({movementActive63,idleBreath63,petMotion63,sharedActivity63,pillow63})');
test('movement hysteresis and stop snap',()=>{
  assert.equal(movementActive63(false,3,8),false);
  assert.equal(movementActive63(false,3,10),true);
  assert.equal(movementActive63(true,3,6),true);
  assert.equal(movementActive63(true,3,4),false);
  assert.equal(movementActive63(true,.6,100),false);
});
test('breathing and pet animation are bounded and reduced-motion safe',()=>{
  for(let i=0;i<200;i++){
    const t=i/30;
    assert.ok(Math.abs(idleBreath63(t,0,false)-1)<=.01);
    assert.equal(idleBreath63(t,1,true),1);
    for(const mode of ['rest','sun','play','social','follow','wander','greet']){
      const p=petMotion63(mode,true,t,1,false),r=petMotion63(mode,true,t,1,true);
      assert.ok(p.lift>=0&&p.lift<=4&&Math.abs(p.angle)<=2&&p.stretch>=.85&&p.stretch<=1.03);
      assert.equal(r.lift,0);assert.equal(r.angle,0);
      assert.equal(r.stretch,['rest','sun'].includes(mode)?.88:1);
    }
  }
});
test('actual smoothing starts, stops, and snaps without changing target',async()=>{
  globalThis.window={devicePixelRatio:1,innerWidth:844,innerHeight:390};
  let scene;
  globalThis.Phaser={CANVAS:1,AUTO:0,Scene:class{},Scale:{NONE:0},Game:class{constructor(config){scene=new config.scene[0]();}}};
  const {createGame}=await import('../static/engine.js');createGame(()=>({}));scene.motion=new Map();
  const target={x:0,y:0,id:0};scene.smoothed('actor',target,.016,true);
  target.x=12;let v=scene.smoothed('actor',target,.016,true);
  assert.ok(v.moving);assert.equal(v.direction,'side');assert.ok(v.stride>0);
  for(let i=0;i<100;i++)v=scene.smoothed('actor',target,.016,true);
  assert.equal(v.moving,false);assert.equal(v.x,12);assert.equal(target.x,12);
  target.x=600;v=scene.smoothed('actor',target,.016,true);assert.equal(v.x,600);assert.equal(v.moving,false);
});

test('shared activity requires matching kind, furniture, scene and active interval',()=>{
  const pose={kind:'sleep',scene:'bedroom',slot:0,item:'doublebed',until:null};
  const actors=[{lifePose:pose},{lifePose:{...pose}}];
  assert.equal(sharedActivity63(actors,'bedroom',100),true);
  for(const patch of [{kind:'read'},{item:'bed'},{slot:1},{scene:'interior'},{until:100}]){
    assert.equal(sharedActivity63([actors[0],{lifePose:{...pose,...patch}}],'bedroom',100),false);
  }
  assert.equal(sharedActivity63([actors[0],{}],'bedroom',100),false);
  assert.equal(sharedActivity63([actors[0]],'bedroom',100),false);
  const yard={kind:'sit',scene:'yard60',yardId:7,item:'yard_swing'};
  assert.equal(sharedActivity63([{lifePose:yard},{lifePose:{...yard}}],'yard60',100),true);
  assert.equal(sharedActivity63([{lifePose:yard},{lifePose:{...yard,yardId:8}}],'yard60',100),false);
});
test('pillow anchors stay inside bed art and distinguish two seat positions',()=>{
  for(const item of ['bed','doublebed'])for(const side of [false,true]){
    const a=pillow63(item,side,0),b=pillow63(item,side,1);
    for(const p of [a,b])assert.ok(p.u>0&&p.u<1&&p.v>0&&p.v<1&&p.size>0);
    assert.ok(a.u!==b.u||a.v!==b.v);
  }
});

test('blinks are short, staggered and disabled with reduced motion',()=>{
  const {blink63}=vm.runInNewContext(part+';({blink63})');
  assert.equal(blink63(4.6,0,false),true);
  assert.equal(blink63(4.6,1,false),false);
  assert.equal(blink63(4.6,0,true),false);
  assert.equal(blink63(4.71,0,false),false);
});
test('pair contact does not bridge invisible or distant travelers',()=>{
  const {contact63}=vm.runInNewContext(part+';({contact63})');
  const a={x:0,y:0,visible:true};
  assert.equal(contact63(a,{x:42,y:0,visible:true}),true);
  assert.equal(contact63(a,{x:89,y:0,visible:true}),false);
  assert.equal(contact63(a,{x:42,y:0,visible:false}),false);
  assert.equal(contact63(a,null),false);
});
test('diagonal facing retains hysteresis on movement and stop',()=>{
  const line=src.split('\n').find(s=>s.startsWith('const directionFor='));
  const directionFor=vm.runInNewContext(line+';directionFor');
  assert.equal(directionFor(9,10,'side'),'side');
  assert.equal(directionFor(9,10,'front'),'front');
  assert.equal(directionFor(9,-10,'back'),'back');
  assert.equal(directionFor(0,0,'side'),'side');
  assert.equal(directionFor(12,-10,'back'),'side');
});

test('combat turn debounce and pose facing lock',async()=>{const {battleFacingR16}=await import('../static/engine.js');let v=battleFacingR16(null,{direction:'side',flip:false},null,.016);v=battleFacingR16(v,{direction:'side',flip:true},null,.016);assert.equal(v.flip,false);v=battleFacingR16(v,{direction:'front',flip:false},null,.016);assert.equal(v.direction,'side');for(let i=0;i<5;i++)v=battleFacingR16(v,{direction:'side',flip:true},null,.016);assert.equal(v.flip,true);v=battleFacingR16(v,{direction:'back',flip:false},'attack:1',.016);assert.equal(v.direction,'back');v=battleFacingR16(v,{direction:'side',flip:true},'attack:1',.1);assert.equal(v.direction,'back');});

import assert from 'node:assert/strict';
import {existsSync, statSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
globalThis.window={devicePixelRatio:1,innerWidth:844,innerHeight:390};
const entries=[];let instance;
globalThis.Phaser={CANVAS:1,AUTO:0,Scene:class{},Scale:{NONE:0},Game:class{constructor(config){const scene=new config.scene[0]();instance=scene;scene.load={image:(key,url)=>entries.push({key,url}),spritesheet:(key,url)=>entries.push({key,url}),svg:(key,url)=>entries.push({key,url})};scene.preload();}}};
const root=new URL('../static/',import.meta.url);
const {createGame,portraitRow66,materialPixel66}=await import(new URL('engine.js',root));
createGame(()=>({}));
for(const key of ['rc5-rc2-town','rc5-rc2-forest','rc5-rc2-mountain','rc5-cave41','rc5-sea32','rc5-island33-fern','rc5-island33-amber','rc5-island33-moon','v57-date-sunset','v57-date-garden','v57-date-stars','v57-date-picnic','v57-date-fishing'])assert.ok(!entries.some(e=>e.key===key),`not needed at startup: ${key}`);
const paths=entries.map(e=>fileURLToPath(new URL(e.url.slice(1),root)));
assert.equal(new Set(entries.map(e=>e.key)).size,entries.length,'duplicate key');
for(const path of paths)assert.ok(existsSync(path),path);
for(const obsolete of ['world35-forest','world39-forest','rc7-daily-warden','rc6-battle-warden','cottage','ruins','rampart'])assert.ok(!entries.some(e=>e.key===obsolete),obsolete);
const daily=['warden','mystic','warden-alt','mystic-alt','warden-sailor','mystic-garden','collection6','collection7','collection8','collection9'];
const battle=['warden','mystic','warden-alt','mystic-alt','ranger30'];
for(const [kind,names] of [['daily',daily]])for(const name of names){
 assert.ok(entries.some(e=>e.key===`rc8-${kind}-${name}`),`missing ${kind} ${name}`);
 assert.ok(entries.some(e=>e.key===`v59-walk-${kind}-${name}`),`missing walk ${kind} ${name}`);
}
assert.equal(entries.filter(e=>e.key.startsWith('rc8-daily-')||e.key.startsWith('rc8-battle-')).length,10);
const deferred=battle.flatMap(name=>[`rc8-battle-${name}`,`v59-walk-battle-${name}`]);
for(const key of deferred){assert.ok(!entries.some(e=>e.key===key));assert.ok(existsSync(fileURLToPath(new URL(`art/v25/${key}.webp`,root))));}
console.log(JSON.stringify({deferredBattle:deferred.length,bytes:deferred.reduce((n,key)=>n+statSync(fileURLToPath(new URL(`art/v25/${key}.webp`,root))).size,0)}));
console.log(JSON.stringify({textures:entries.length,bytes:paths.reduce((n,p)=>n+statSync(p).size,0)}));
// Runtime loader: at most three automatic attempts; a successful texture is reused.
let queued=0,complete,loaded=false;
instance.textures={exists:()=>loaded};instance.load={image(){queued++},once(event,cb){assert.equal(event,'complete');complete=cb},start(){}};
const key='rc5-rc2-town';assert.equal(instance.ensureLand64(key,0),false);assert.equal(instance.ensureLand64(key,1),false);assert.equal(queued,1);complete();
assert.equal(instance.ensureLand64(key,2999),false);assert.equal(queued,1);
assert.equal(instance.ensureLand64(key,3000),false);complete();assert.equal(instance.ensureLand64(key,6000),false);complete();assert.equal(instance.ensureLand64(key,9000),false);assert.equal(queued,3);
instance.retryScenic64();assert.equal(instance.ensureLand64(key,9001),false);assert.equal(queued,4);loaded=true;complete();assert.equal(instance.ensureLand64(key,9002),true);assert.equal(queued,4);

// Visual remapping retains the foot anchor, monotonic row order, and bounded color channels.
for(const seated of [false,true]){let prev=-1;for(let i=0;i<=224;i++){const [y,w]=portraitRow66(i/224,seated);assert.ok(y>prev);assert.ok(w>=.82&&w<=.94);prev=y;}assert.ok(Math.abs(prev-1)<1e-12);}
for(const rgb of [[212,171,114],[110,145,131],[252,252,252],[1,2,3]]){const a=materialPixel66(...rgb,20,30);assert.deepEqual(a,materialPixel66(...rgb,20,30));assert.ok(a.every(v=>Number.isInteger(v)&&v>=0&&v<=255));}

// Battle loading gate: exactly the missing atlas keys, no repeated queue, reuse after load.
const loadedBattle=new Set();let battleComplete,battleQueue=[];
instance.pendingLand64=null;instance.attemptLand64={};instance.retryLand64={};instance.textures={exists:k=>loadedBattle.has(k)};
instance.load={spritesheet(k){battleQueue.push(k)},once(event,cb){assert.equal(event,'complete');battleComplete=cb},start(){}};
assert.equal(instance.ensureBattleR14(0),false);assert.equal(battleQueue.length,10);assert.equal(instance.ensureBattleR14(1),false);assert.equal(battleQueue.length,10);
for(const k of battleQueue)loadedBattle.add(k);battleComplete();assert.equal(instance.ensureBattleR14(2),true);

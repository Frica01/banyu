import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
// Test actual client functions with simulated HTMLMediaElement and timers.
const source=fs.readFileSync(new URL('../static/diorama.js',import.meta.url),'utf8');
const code=source.slice(source.indexOf('function fadeAmbient('),source.indexOf("$('#ambientAudio').setAttribute",source.indexOf('function ambientSceneKey')));
const ctx=vm.createContext({performance,console,setInterval,clearInterval,document:{hidden:false,addEventListener(){}}, clips:[],fail:true});
vm.runInContext(`let ambientEnabled=true,sound=true,connected=true,ambientTrack=null,ambientKey='',ambientBlocked='',ambientFades=new Map();let state={atmosphere:{weather:'clear',phase:'day'},players:[{scene:'forest'}]};const me=()=>state.players[0];class Audio{constructor(url){this.url=url;this.volume=0;this.paused=true;clips.push(this)} play(){if(fail)return Promise.reject(Error('autoplay'));this.paused=false;return Promise.resolve()} pause(){this.paused=true} removeAttribute(){} load(){}};${code}`,ctx);
const run=s=>vm.runInContext(s,ctx), flush=()=>new Promise(r=>setImmediate(r));
run('updateAmbientAudio()');await flush();assert.equal(run('ambientBlocked'),'forest');run('updateAmbientAudio();updateAmbientAudio()');assert.equal(ctx.clips.length,1);
ctx.fail=false;run('updateAmbientAudio(true)');await flush();assert.equal(ctx.clips.length,2);assert.equal(run('ambientTrack.paused'),false);
for(const [scene,phase,weather,key] of [['forest','night','clear','night'],['mountain','day','clear','mountain'],['cave','day','rain','cave'],['interior','day','rain','rain'],['bedroom','night','clear','interior'],['park','day','clear','park'],['home','day','rain','rain'],['sea','night','clear','coast']]){
 run(`state.players[0].scene=${JSON.stringify(scene)};state.atmosphere.phase=${JSON.stringify(phase)};state.atmosphere.weather=${JSON.stringify(weather)};updateAmbientAudio()`);await flush();assert.equal(run('ambientKey'),key);assert.ok(run('ambientTrack.url').endsWith(`-${key}.ogg`));
}
run('document.hidden=true;updateAmbientAudio()');assert.equal(run('ambientTrack'),null);assert.equal(run('ambientFades.size'),0);assert.ok(ctx.clips.every(c=>c.paused));
run('document.hidden=false;updateAmbientAudio()');await flush();assert.equal(run('ambientKey'),'coast');run('state.combat={};updateAmbientAudio()');assert.equal(run('ambientTrack'),null);assert.ok(ctx.clips.every(c=>c.paused));
run('state.combat=null;updateAmbientAudio()');await flush();run('sound=false;updateAmbientAudio()');assert.ok(ctx.clips.every(c=>c.paused));console.log('PASS ambient routing, autoplay rejection, gesture retry, no snapshot retry storm, hidden/combat/mute stop and fade cleanup');

// The original score is real PCM, finite and quiet at the repeat seam.
const musicCode=source.slice(source.indexOf('function buildBgmBuffer('),source.indexOf('function stopMusic('));
const musicCtx=vm.createContext({Float32Array,Math});
vm.runInContext(musicCode,musicCtx);
const pcm=vm.runInContext("buildBgmBuffer({createBuffer(c,n,r){const samples=new Float32Array(n);return {duration:n/r,getChannelData:()=>samples}}})",musicCtx);
assert.ok(pcm.duration>40&&pcm.duration<50);const samples=pcm.getChannelData(0);let peak=0,energy=0;for(const v of samples){assert.ok(Number.isFinite(v));peak=Math.max(peak,Math.abs(v));energy+=v*v;}assert.ok(peak>.5&&peak<=.83&&energy/samples.length>.0001);assert.equal(samples[0],0);assert.equal(samples.at(-1),0);console.log('PASS original island theme PCM, audible signal and loop seam');

import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window={devicePixelRatio:1};
const {daylight475,colorMix475,weatherBlend475,windowBeam475,roomWindows473,rainPoint475}=await import('../static/engine.js');
test('daylight is continuous across midnight and keyframes, with readable contrast',()=>{
  assert.deepEqual(daylight475(0),daylight475(24));
  assert.deepEqual(daylight475(-1),daylight475(23));
  for(let h=0;h<24;h+=.05){
    const a=daylight475(h),b=daylight475(h+.001);
    for(const k of ['shade','warm','sun','night','dawn','dusk']){assert.ok(a[k]>=0&&a[k]<=1);assert.ok(Math.abs(a[k]-b[k])<.01);}
    assert.ok(a.shade<.5);
  }
  assert.ok(daylight475(18.5).warm>daylight475(12).warm);
  assert.ok(daylight475(6.5).shadowLength>daylight475(12).shadowLength);
  assert.ok(daylight475(22,'interior').shade<daylight475(22).shade);
  assert.equal(daylight475(12,'cave').warm,0);
});
test('color interpolation and invalid clock inputs remain bounded',()=>{
  assert.equal(colorMix475(0,0xffffff,.5),0x808080);
  assert.equal(colorMix475(0x123456,0xffffff,-1),0x123456);
  assert.deepEqual(daylight475(NaN),daylight475(12));
});
test('rain and mist blend independently and reduced motion switches instantly',()=>{
  let w={rain:1,mist:0};w=weatherBlend475(w,'mist',.05);
  assert.ok(w.rain<1&&w.rain>0&&w.mist>0&&w.mist<1);
  for(let i=0;i<160;i++)w=weatherBlend475(w,'clear',.05);
  assert.ok(w.rain<1e-6&&w.mist<1e-6);
  assert.deepEqual(weatherBlend475(w,'rain',.01,true),{rain:1,mist:0});
});
test('window beams originate at matching windows and stay in room floor',()=>{
  for(const h of [6.5,12,18.5])for(const win of roomWindows473()){
    const points=windowBeam475(win,daylight475(h,'interior'));
    assert.equal(points.length,4);
    assert.equal((points[0].x+points[1].x)/2,win.x+56);
    assert.ok(points.every(p=>p.x>=240&&p.x<=940&&p.y>=156&&p.y<=389));
  }
});
test('rain trajectories are deterministic and bounded across viewport sizes',()=>{
  for(const w of [320,1000])for(const h of [200,600])for(let i=0;i<64;i++){
    const p=rainPoint475(i,123.4,w,h);assert.deepEqual(p,rainPoint475(i,123.4,w,h));assert.ok(p.x>=0&&p.x<w&&p.y>=0&&p.y<h&&p.length<=15);
  }
});

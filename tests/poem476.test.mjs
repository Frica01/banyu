import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window={devicePixelRatio:1};
const {renderRatio476,cinemaFrame476,dailyPose476}=await import('../static/engine.js');
test('2D resolution stays within quality and pixel budget',()=>{
  for(const [quality,cap,budget] of [['economy',1,1800000],['balanced',1.5,3600000],['high',2,6000000]])for(const [w,h] of [[390,844],[1920,1080],[3840,2160]]){
    const r=renderRatio476(3,quality,w,h);assert.ok(r<=cap&&r>0&&w*h*r*r<=budget+1e-6);
  }
  assert.equal(renderRatio476(1,'balanced',800,400),1);
  assert.equal(renderRatio476(NaN,'high',800,400),1);
});
test('cinematic frame includes both people on narrow and broad viewports',()=>{
  const land={x:600,y:216,w:1000,h:432};
  for(const [w,h] of [[844,390],[390,844],[1440,900]]){
    const f=cinemaFrame476({x:540,y:330},{x:650,y:360},w,h,1,land);
    assert.ok(Number.isFinite(f.zoom)&&f.zoom>0&&f.zoom<=1.65);
    assert.ok(w/f.zoom>=260-1e-6&&h/f.zoom>=176.6-1e-6);
    assert.ok(f.x>=100&&f.x<=1100&&f.y>=0&&f.y<=432);
  }
});
test('daily poses are cosmetic and vehicle poses explicitly remain legacy',()=>{
  assert.equal(dailyPose476({aboard:true},{kind:'sit'},null,0),'legacy');
  assert.equal(dailyPose476({}, {kind:'cook'},null,0),'work');
  assert.equal(dailyPose476({}, {kind:'read'},null,0),'read');
  assert.equal(dailyPose476({},null,{emote:'👋',emoteUntil:10},1),'wave');
  assert.equal(dailyPose476({},null,{emote:'👋',emoteUntil:10},11),'idle');
});

import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window={devicePixelRatio:1};
const {clampViewZoomR07,wheelZoomR07,cameraBoundsR07,createPinchR07,anchoredCenterR09,nameplateLift,foregroundOverlap}=await import('../static/engine.js');
test('wheel and pinch zoom stay within 75–300 percent',()=>{
 assert.equal(clampViewZoomR07(NaN),1);assert.equal(clampViewZoomR07(.1),.75);assert.equal(clampViewZoomR07(99),3);
 assert.ok(wheelZoomR07(1,-100)>1);assert.ok(wheelZoomR07(1,100)<1);
 assert.equal(wheelZoomR07(3,-100),3);assert.ok(wheelZoomR07(2,-100)>2);assert.equal(wheelZoomR07(.75,100),.75);
 const g=createPinchR07();assert.equal(g.down(1,0,0,1),false);assert.equal(g.down(2,100,0,1),true);
 assert.equal(g.move(2,150,0),1.5);assert.equal(g.move(2,50,0),.75);
 assert.equal(g.up(2,50,0),false);assert.equal(g.up(1,0,0),false);assert.equal(g.active,false);
});
test('single tap, drag, cancellation, and three fingers do not confuse movement',()=>{
 const g=createPinchR07();g.down(1,10,10,1);assert.equal(g.up(1,11,11),true);
 g.down(1,10,10,1);g.move(1,40,40);assert.equal(g.up(1,10,10),false);
 g.down(1,0,0,1);assert.equal(g.up(1,0,0,true),false);
 g.down(1,0,0,1);g.down(2,100,0,1);g.down(3,0,100,1);assert.equal(g.move(3,0,200),null);assert.equal(g.up(3,0,200),false);assert.equal(g.move(2,150,0),null);
 for(const i of [1,2])assert.equal(g.up(i,0,0),false);
 g.down(1,0,0,1);g.reset();assert.equal(g.up(1,0,0),false);
});
test('camera remains within map when zoomed in and centers if viewport is larger',()=>{
 const land={x:600,y:216,w:1000,h:432};
 assert.deepEqual(cameraBoundsR07(-100,10000,800,400,2,land),{x:300,y:332});
 assert.deepEqual(cameraBoundsR07(50,500,1440,900,.75,land),{x:600,y:216});
 assert.deepEqual(cameraBoundsR07(600,216,800,400,2,land),{x:600,y:216});
});

test('anchored zoom preserves world point at cursor or pinch midpoint',()=>{const a={x:400,y:160,u:.25,v:.75};const c=anchoredCenterR09(a,800,400,2);assert.deepEqual(c,{x:500,y:110});assert.equal(c.x+(a.u-.5)*800/2,a.x);assert.equal(c.y+(a.v-.5)*400/2,a.y);const g=createPinchR07();g.down(1,20,40,1);g.down(2,100,80,1);assert.deepEqual(g.midpoint,{clientX:60,clientY:60});g.up(2,100,80);assert.equal(g.midpoint,null);});

test('multi-touch remains a gesture until all contacts release',()=>{const g=createPinchR07();g.down(1,20,20,1);assert.equal(g.gesture,false);g.down(2,60,20,1);assert.equal(g.gesture,true);assert.equal(g.up(2,60,20),false);assert.equal(g.gesture,true);assert.equal(g.up(1,20,20),false);assert.equal(g.gesture,false);});

test('nameplate collision only moves an overlapping partner above the local name',()=>{
 const a={left:10,right:100,top:20,bottom:38},b={left:40,right:150,top:24,bottom:42};
 const lift=nameplateLift(a,b);assert.equal(lift,18);assert.equal(nameplateLift({...a,top:a.top-lift,bottom:a.bottom-lift},b),0);
 assert.equal(nameplateLift(a,{...b,left:110,right:200}),0);
 assert.equal(nameplateLift(a,{...b,top:60,bottom:78}),0);
});

test('foreground fade requires meaningful actual traveler overlap',()=>{
 const person={left:10,right:50,top:10,bottom:90};
 assert.equal(foregroundOverlap({left:0,right:15,top:0,bottom:100},person),false);
 assert.equal(foregroundOverlap({left:0,right:35,top:20,bottom:80},person),true);
 assert.equal(foregroundOverlap({left:60,right:90,top:20,bottom:80},person),false);
});

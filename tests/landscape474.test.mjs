import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window={devicePixelRatio:1};
const {landscapePixel474,studioLandscape474,studioNature474,landscapePlant474,miniatureBedPlan474,paintMiniatureGround474}=await import('../static/engine.js');
test('region palettes preserve broad color families, deterministic bounded RGB',()=>{
  for(const mode of ['home','town','forest','mountain']){
    for(const rgb of [[0,0,0],[255,255,255],[64,133,79],[44,133,180],[190,142,86]]){
      const v=landscapePixel474(...rgb,17,31,mode);assert.deepEqual(v,landscapePixel474(...rgb,17,31,mode));assert.ok(v.every(x=>Number.isInteger(x)&&x>=0&&x<=255));assert.ok(v.every((x,i)=>Math.abs(x-rgb[i])<=38));
    }
    assert.ok(landscapePixel474(64,133,79,17,31,mode)[1]>100);
    const water=landscapePixel474(44,133,180,17,31,mode);assert.ok(water[2]>water[1]&&water[1]>water[0]);
  }
  assert.equal(new Set(['home','town','forest','mountain'].map(m=>JSON.stringify(landscapePixel474(97,143,90,17,31,m)))).size,4);
});
test('land grading preserves original dimensions, alpha, and transparent pixels',()=>{
  const data=new Uint8ClampedArray([64,133,79,255,44,133,180,127,190,142,86,0,9,8,7,12]);
  let written,drawn;
  globalThis.document={createElement(){return {width:0,height:0,getContext(){return {drawImage(...v){drawn=v;},getImageData(){return {data};},putImageData(v){written=v.data.slice();}};}};}};
  const image={width:2,height:2},out=studioLandscape474(image,'home');
  assert.deepEqual([out.width,out.height],[2,2]);assert.equal(drawn[0],image);
  assert.deepEqual([written[3],written[7],written[11],written[15]],[255,127,0,12]);
  assert.deepEqual([...written.slice(8)],[190,142,86,0,9,8,7,12]);assert.notDeepEqual([...written.slice(0,3)],[64,133,79]);
});
test('tree and stone use finite original paths at native texture dimensions',()=>{
  let calls=[];
  globalThis.Path2D=class {constructor(d){assert.ok(!/NaN|Infinity|undefined/.test(d));this.d=d;}};
  globalThis.document={createElement(){return {width:0,height:0,getContext(){return {scale(...v){assert.ok(v.every(Number.isFinite));},beginPath(){},roundRect(){},ellipse(...v){assert.ok(v.slice(0,4).every(Number.isFinite));calls.push(v);},fill(p){calls.push([p?.d,this.fillStyle]);},stroke(p){calls.push([p.d,this.strokeStyle]);},createLinearGradient(){return {addColorStop(){}};}};}};}};
  const signatures=[];
  for(const [kind,mode] of [['tree','home'],['tree','forest'],['rock','mountain']]){calls=[];const c=studioNature474(kind,mode,256,320);assert.equal(c.width,256);assert.equal(c.height,320);assert.ok(calls.length>20);signatures.push(JSON.stringify(calls));}
  assert.equal(new Set(signatures).size,3);
});
test('flower clusters are deterministic and stay within their local bed',()=>{
  for(const mode of ['home','town','forest','mountain'])for(let i=0;i<9;i++)for(let j=0;j<24;j++){const p=landscapePlant474(mode,i,j);assert.deepEqual(p,landscapePlant474(mode,i,j));assert.ok(Math.abs(p.dx)<=27&&Math.abs(p.dy)<=10.5&&p.h>=3&&p.h<=9);}
});

test('living world pilot uses deterministic bounded scenery marks and regional pigment',()=>{
  for(const mode of ['coastfarm','bamboo']){
    const beds=miniatureBedPlan474(mode);assert.equal(beds.length,7);assert.deepEqual(beds,miniatureBedPlan474(mode));
    for(const bed of beds){
      assert.equal(bed.stems.length,12);
      assert.ok(bed.x-bed.rx>0&&bed.x+bed.rx<1000&&bed.y-bed.ry>0&&bed.y+bed.ry<432);
      for(const s of bed.stems)assert.ok(Math.abs(s.x-bed.x)<=15&&Math.abs(s.y-bed.y)<=6&&s.h>=3&&s.h<=8&&Math.abs(s.lean)<=2.5);
    }
    for(const rgb of [[0,0,0],[255,255,255],[64,133,79],[44,133,180],[190,142,86]]){
      const out=landscapePixel474(...rgb,17,31,mode);
      assert.ok(out.every((x,i)=>Number.isInteger(x)&&x>=0&&x<=255&&Math.abs(x-rgb[i])<=38));
    }
    const water=landscapePixel474(44,133,180,17,31,mode);assert.ok(water[2]>water[1]&&water[1]>water[0]);
  }
  assert.notDeepEqual(miniatureBedPlan474('coastfarm'),miniatureBedPlan474('bamboo'));
  assert.deepEqual(miniatureBedPlan474('hiddenbay'),[]);
});
test('living world pilot paints once with finite bounded canvas commands and balanced state',()=>{
  const render=mode=>{
    const calls=[];let depth=0;
    const ctx={save(){depth++;},restore(){depth--;},beginPath(){},ellipse(...v){assert.ok(v.every(Number.isFinite));assert.ok(v[0]>=0&&v[0]<=1000&&v[1]>=0&&v[1]<=432);calls.push(['oval',this.fillStyle,...v]);},fill(){},stroke(){},moveTo(...v){assert.ok(v.every(Number.isFinite));},quadraticCurveTo(...v){assert.ok(v.every(Number.isFinite));calls.push(['stem',this.strokeStyle,this.lineWidth,...v]);}};
    const active=paintMiniatureGround474(ctx,mode);assert.equal(depth,0);
    return {active,calls};
  };
  const a=render('coastfarm'),b=render('bamboo');
  assert.equal(a.active,true);assert.equal(b.active,true);assert.deepEqual(a,render('coastfarm'));assert.deepEqual(b,render('bamboo'));
  assert.equal(a.calls.length,329);assert.equal(b.calls.length,329);assert.notDeepEqual(a.calls,b.calls);
  assert.deepEqual(render('hiddenbay'),{active:false,calls:[]});
});

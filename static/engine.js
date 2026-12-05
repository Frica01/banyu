import {furniturePos, interiorSlots, regions, spots, trailPoints, terrainValid, segmentClear, indoorFrameR02} from './world25.js?v=60.8-bugfix05';


// SOUL II: bounded, decorative ground accents. No interactive entities or textures.
const seasonPatchesSoul={
 home:[[310,250],[410,242],[806,243],[898,245],[285,397],[550,452],[925,300],[374,463]],
 town:[[300,250],[405,244],[605,243],[705,249],[815,258],[934,370],[315,464]],
 forest:[[420,259],[462,260],[663,407],[705,401],[775,231],[815,228]],
 mountain:[[403,257],[448,255],[628,410],[684,410],[775,210]]
};
const seasonPaletteSoul={
 spring:{tint:0xfff4f4,color:0xf2b6c8,light:0xffe8e2},
 summer:{tint:0xf0fff0,color:0x86b972,light:0xf0d790},
 autumn:{tint:0xffe6bf,color:0xd68d48,light:0xf3c36e},
 winter:{tint:0xe5f1ff,color:0xe2eef4,light:0xf8fcff}
};
export function seasonScenerySoul(mode,season,enabled=true){
 if(!enabled||!Object.hasOwn(seasonPatchesSoul,mode)||!Object.hasOwn(seasonPaletteSoul,season))return null;
 return {season,...seasonPaletteSoul[season],points:seasonPatchesSoul[mode]};
}

// BEGIN LIVING WORLD IV PURE
const natureClues={
 rabbit:['草叶间有轻轻的动静。','林兔就在草边，慢慢靠近。'],
 bird:['山雀常在白天停留。','枝头传来轻快的鸟鸣。'],
 firefly:['夜色落下，林间才会亮起微光。','营火附近有点点微光。'],
 snail:['雨天再来，湿润的石边会有访客。','雨润过的石边有小小的身影。'],
 bamboo_deer:['竹鹿白天活动，夜里也要休息。','竹影间有一抹白斑。'],
 ruins_moth:['入夜后，石缝间才会出现月光蝶。','石缝旁有轻盈的蝶影。'],
 bay_kingfisher:['晴天适合在海边寻找翠鸟。','海面掠过一道蓝色身影。'],
 bamboo_bell:['竹叶间似有旧风铃的声音。','竹叶间似有旧风铃的声音。'],
 bamboo_cache:['竹根旁露出一角旧木。','竹根旁露出一角旧木。'],
 ruins_tablet:['石面似乎刻着古老的潮纹。','石面似乎刻着古老的潮纹。'],
 ruins_cache:['遗迹深处有两颗石钮。','遗迹深处有两颗石钮。'],
 bay_arch:['海浪把石岸雕成了拱门。','海浪把石岸雕成了拱门。'],
 bay_cache:['沙石间藏着一处旧木匣。','沙石间藏着一处旧木匣。']
};
export function natureAnimalAction(q){
 return q?.visible===true&&(q.kind==='animal'||q.condition!==undefined);
}
export function wildCanInteract(q){
 return q?.visible===true&&(!q.found||q.kind==='animal');
}
export function natureActionLabel(q){
 return q.kind==='animal'||q.condition!==undefined?(q.found||q.seen?'再次观察':'观察')+q.name:
  q.kind==='treasure'&&!q.found?'调查隐秘线索':'调查'+q.name;
}
export function natureStatus(q){
 if(!q?.visible)return q?.found||q?.seen?'已收录 · 暂未出现':'暂未出现 · 随缘再来';
 return q.found||q.seen?'已收录 · 可再次观察':'可发现';
}
export function nearbyNatureClue(state,viewer,mode){
 if(!viewer||!state||state.combat||state.party||state.activity||state.race||state.invite||state.bond||state.dates57?.active||state.navigation?.busy)return null;
 let best=null;
 const rows=[...(state.atmosphere?.ecology?.wildlife||[]),...(state.wildjourney?.targets||[])];
 for(const q of rows){
  if(q.scene!==mode||!natureClues[q.id]||!Array.isArray(q.point))continue;
  const animal=q.kind==='animal'||q.condition!==undefined;
  if(!animal&&(q.found||!q.visible))continue;
  // Locked regions are not cues; old state still provides visibility.
  if(mode==='mountain'&&!state.world?.unlocked?.includes('mountain'))continue;
  const distance=Math.hypot(viewer.x-q.point[0],viewer.y-q.point[1]);
  if(!Number.isFinite(distance)||distance>180||distance<72)continue;
  const score=distance+(q.visible?0:38)+(q.found||q.seen?22:0);
  if(!best||score<best.score||(score===best.score&&q.id<best.id))best={id:q.id,point:q.point,line:natureClues[q.id][q.visible?1:0],score};
 }
 return best;
}
// END LIVING WORLD IV PURE

// BEGIN LW SPEECH FALLBACK PURE
// Keep the existing placements first. Only if all fail, look at the actual
// HUD edges, expanded by the measured text bounds and existing safety margin.
function speechFallbackPosition(px,py,hw,hh,width,height,hud){
  if(![px,py,hw,hh,width,height].every(Number.isFinite)||width<=0||height<=0||hw<=0||hh<=0||hw+.012>=.5||hh+.012>=.5||px<-.05||px>1.05||py<-.15||py>1.05)return undefined;
  const margin=.012,pad=.009;
  const clamp=(v,h)=>Math.max(h+margin,Math.min(1-h-margin,v));
  const xs=[clamp(px,hw),hw+margin,1-hw-margin],ys=[clamp(py,hh),hh+margin,1-hh-margin];
  for(const [l,t,r,b] of hud){
    xs.push(clamp(l-hw-pad,hw),clamp(r+hw+pad,hw));
    ys.push(clamp(t-hh-pad,hh),clamp(b+hh+pad,hh));
  }
  // Nearest unobstructed center. Do not move a speech bubble across the scene.
  let best,score=Infinity;const limit=.35*Math.min(width,height);
  for(const x of new Set(xs))for(const y of new Set(ys)){
    const d=Math.hypot((x-px)*width,(y-py)*height);
    if(d>limit||d>=score||hud.some(([l,t,r,b])=>x+hw+.008>l&&x-hw-.008<r&&y+hh+.008>t&&y-hh-.008<b))continue;
    best=[x,y];score=d;
  }
  return best;
}
// END LW SPEECH FALLBACK PURE


const Phaser = globalThis.Phaser;
const pitch = .72;
const annex60=mode=>['bedroom','kitchen60'].includes(mode);
const indoor60=mode=>mode==='interior'||annex60(mode);
// Mobile polish: view-only zoom, independent of server/world positions.
export function clampViewZoomR07(value){return Number.isFinite(value)?Math.max(.75,Math.min(3,value)):1;}
export function wheelZoomR07(value,delta,mode=0){
  if(!Number.isFinite(delta)||!delta)return clampViewZoomR07(value);
  const pixels=delta*(mode===1?16:mode===2?400:1);
  return clampViewZoomR07(value*Math.exp(-Math.max(-300,Math.min(300,pixels))*.0025));
}
export function cameraBoundsR07(x,y,width,height,zoom,land){
  const axis=(p,center,size,half)=>half*2>=size?center:Math.max(center-size/2+half,Math.min(center+size/2-half,p));
  return {x:axis(x,land.x,land.w,width/zoom/2),y:axis(y,land.y,land.h,height/zoom/2)};
}
// Cosmetic nameplate collision resolution in actual world-space text bounds.
export function nameplateLift(a,b,pad=4){
  if(a.right+pad<=b.left||b.right+pad<=a.left||a.bottom+pad<=b.top||b.bottom+pad<=a.top)return 0;
  return Math.max(0,a.bottom-b.top+pad);
}
export function foregroundOverlap(prop,person,minFraction=.18){
  const w=Math.max(0,Math.min(prop.right,person.right)-Math.max(prop.left,person.left));
  const h=Math.max(0,Math.min(prop.bottom,person.bottom)-Math.max(prop.top,person.top));
  const area=(person.right-person.left)*(person.bottom-person.top);
  return area>0&&w*h/area>=minFraction;
}
// Touch contacts only; a multi-touch sequence can never become a single tap on release.
// A world-space point stays at the requested normalized viewport position.
export function anchoredCenterR09(anchor,width,height,zoom){
 return {x:anchor.x-(anchor.u-.5)*width/zoom,y:anchor.y-(anchor.v-.5)*height/zoom};
}
export function createPinchR07(){
  const points=new Map();let multi=false,startDistance=0,startZoom=1;
  const distance=()=>{const [a,b]=points.values();return a&&b?Math.hypot(a.x-b.x,a.y-b.y):0;};
  return {
    down(id,x,y,zoom){
      if(points.has(id))return false;
      points.set(id,{x,y,sx:x,sy:y,moved:false});
      if(points.size>=2){multi=true;if(points.size===2){startDistance=Math.max(8,distance());startZoom=clampViewZoomR07(zoom);}else startDistance=0;return true;}
      return false;
    },
    move(id,x,y){
      const p=points.get(id);if(!p)return null;
      p.x=x;p.y=y;p.moved||=Math.hypot(x-p.sx,y-p.sy)>12;
      return points.size===2&&multi&&startDistance?clampViewZoomR07(startZoom*distance()/startDistance):null;
    },
    up(id,x,y,cancel=false){
      const p=points.get(id);if(!p)return false;
      const tap=!cancel&&!multi&&!p.moved&&Math.hypot(x-p.sx,y-p.sy)<=12;
      points.delete(id);if(points.size<2)startDistance=0;if(!points.size)multi=false;
      return tap;
    },
    reset(){points.clear();multi=false;startDistance=0;},
    get midpoint(){const [a,b]=points.values();return points.size===2?{clientX:(a.x+b.x)/2,clientY:(a.y+b.y)/2}:null;},
    get gesture(){return multi;},
    get active(){return points.size>0;}
  };
}
// RELEASE 05: a bounded ring of observed frame intervals and scene-update times.
// No allocation/sort in the frame hot path; summaries are created only on demand.
export function createPerfR05(capacity=180){
  const frames=new Float64Array(capacity),work=new Float64Array(capacity);
  let cursor=0,count=0,last=null;
  return {
    reset(){cursor=0;count=0;last=null;},
    record(ms,updateMs){
      if(!Number.isFinite(ms)||!Number.isFinite(updateMs))return;
      const delta=last===null?0:ms-last;last=ms;
      if(delta<=0)return;
      frames[cursor]=delta;work[cursor]=Math.max(0,updateMs);cursor=(cursor+1)%capacity;count=Math.min(capacity,count+1);
    },
    snapshot(){
      if(!count)return {samples:0,fps:0,p95Ms:0,updateMs:0,slowFrames:0};
      let sum=0,cpu=0,slow=0;const sorted=[];
      for(let i=0;i<count;i++){const d=frames[i];sum+=d;cpu+=work[i];if(d>50)slow++;sorted.push(d);}
      sorted.sort((a,b)=>a-b);
      return {samples:count,fps:1000*count/sum,p95Ms:sorted[Math.ceil(.95*count)-1],updateMs:cpu/count,slowFrames:slow};
    }
  };
}
export function applySpriteR05(sprite,x,y,width,height,flip,angle,alpha){
  // Compare live properties because occlusion, breathing and wind may modify them later.
  if(!sprite.visible)sprite.setVisible(true);
  if(sprite.x!==x||sprite.y!==y)sprite.setPosition(x,y);
  if(Math.abs(sprite.displayWidth-width)>1e-6||Math.abs(sprite.displayHeight-height)>1e-6)sprite.setDisplaySize(width,height);
  if(sprite.flipX!==flip)sprite.setFlipX(flip);
  if(Math.abs(sprite.angle-angle)>1e-6)sprite.setAngle(angle);
  if(Math.abs(sprite.alpha-alpha)>1e-6)sprite.setAlpha(alpha);
}
export function frameLimitR05(quality){return quality==='economy'?30:60;}
// RELEASE 04: bounded decorative animation; independent of simulation and FPS.
export function motionBudgetR04(quality='balanced',reduce=false){
  if(reduce)return {hz:0,grass:0,air:0,water:0,cloth:false};
  return quality==='economy'?{hz:8,grass:2,air:2,water:4,cloth:false}:quality==='high'?{hz:24,grass:5,air:8,water:15,cloth:true}:{hz:15,grass:3,air:5,water:9,cloth:true};
}
export function windR04(t,x=0,weather='clear'){
  const power=weather==='rain'?1:weather==='mist'?.38:.64;
  return power*(.65*Math.sin(t*.82+x*.012)+.35*Math.sin(t*1.63+x*.019));
}
export function clothFrameR04(t,x,weather,budget,eligible){
  if(!budget?.cloth||!eligible)return 0;
  // Three discrete bounded variants; never regenerate a texture at display refresh rate.
  return Math.round(windR04(Math.floor(t*4)/4,x,weather)*1.4);
}
export function airPointR04(i,t,x,y){
  const phase=(i*.173+t*.075)%1,alpha=Math.sin(phase*Math.PI);
  return {x:x+Math.sin(t*.37+i*2.4)*26,y:y-14-phase*42+Math.cos(i*2.1)*8,alpha:.23*alpha};
}
// RELEASE 03: ordinary text stays readable without growing with the room camera.
export function labelScaleR03(size,zoom,ratio,active=false){
  return Math.min(1,(active?16:14)/(Math.max(1,size)*Math.max(.01,zoom/Math.max(.01,ratio))));
}
export function wallLayoutR03(){
  return {shelf:{x:523,y:198,width:100,height:42},photo:{x:660,y:198,width:80,height:42},cards:{x:580,y:92,w:36,h:42}};
}
// 476: bound back-buffer size independently of asset resolution.
export function renderRatio476(dpr,quality='balanced',width=0,height=0){
  const cap=quality==='high'?2:quality==='economy'?1:1.5;
  const budget=quality==='high'?6000000:quality==='economy'?1800000:3600000;
  const natural=Math.max(.5,Math.min(Number.isFinite(dpr)&&dpr>0?dpr:1,cap));
  const area=Math.max(1,width*height);
  return Math.min(natural,Math.sqrt(budget/area));
}
export function cinemaFrame476(a,b,width,height,baseZoom,land){
  const x=(a.x+b.x)/2,y=(a.y+b.y)/2*pitch-35;
  const spanX=Math.abs(a.x-b.x)+150,spanY=Math.abs(a.y-b.y)*pitch+155;
  const zoom=Math.min(1.65,Math.max(.1,width/spanX),Math.max(.1,height/spanY),Math.max(baseZoom,height/300));
  const hw=width/zoom/2,hh=height/zoom/2;
  const clamp=(v,lo,hi,mid)=>lo<=hi?Math.max(lo,Math.min(hi,v)):mid;
  return {zoom,x:clamp(x,land.x-land.w/2+hw,land.x+land.w/2-hw,land.x),y:clamp(y,land.y-land.h/2+hh,land.y+land.h/2-hh,land.y)};
}
export function dailyPose476(actor,living,profile,now){
  if(actor.aboard)return 'legacy';
  if(living&&!['sit','eat','warm','rain','sleep'].includes(living.kind))return living.kind==='read'?'read':'work';
  if(profile?.fishUntil>now)return 'work';
  if(profile?.emote==='👋'&&profile?.emoteUntil>now)return 'wave';
  return 'idle';
}
const art = ['court', 'ruins', 'rampart', 'cottage', 'lodge', 'warden', 'warden-alt',
  'mystic', 'mystic-alt', 'turret', 'golem', 'runner', 'grunt', 'guard', 'crystal', 'sprout', 'bloom',
  'world35-forest','world35-mountain','party34-park','party34-kitchen','party34-race','party34-arena','party34-puzzle','town32','sea32','island33-fern','island33-amber','island33-moon','fox33','boat32','cache32','crop32-herb','crop32-tomato','crop32-wheat','cottage-interior31','life-rug','life-sofa','life-plant','life-bed','life-table','life-lamp','life-hearth','life-bookshelf','life-cat','life-wagon','ranger30', 'room-fight', 'room-elite', 'room-rest', 'room-boss', 'empty-plot', 'pond', 'bridge-broken', 'bridge-fixed', 'grove', 'waystone'];
const baseOutfits = ['warden', 'mystic', 'warden-alt', 'mystic-alt'];
const outfits = [...baseOutfits,'warden-sailor','mystic-garden','collection6','collection7','collection8','collection9'];
const dailyOutfit = key => `rc3-daily-${key}`;
const battleOutfit=key=>`rc3-battle-${key}`;
const directionSheet=key=>'rc8-'+key.slice(4);
const immersiveArt=['rc2-interior',...['park','kitchen','race','arena','puzzle'].map(k=>'party34-'+k)];
const directionFor=(dx,dy,previous='front')=>Math.hypot(dx,dy)<.01?previous:Math.abs(dx)>Math.abs(dy)*(previous==='side'?.68:1.05)?'side':dy<0?'back':'front';
// Separate visual facing from position interpolation and attack target changes.
// A turn must persist for 65ms; an ongoing attack/cast keeps its initial facing.
export function battleFacingR16(previous,desired,poseKey,dt){
 const next=desired.direction+':'+Number(desired.direction==='side'&&desired.flip);
 const s=previous?{...previous}:{key:next,pending:next,age:0,pose:null};
 if(poseKey&&s.pose!==poseKey){s.key=next;s.pending=next;s.age=0;s.pose=poseKey;}
 else if(!poseKey){s.pose=null;if(next===s.key){s.pending=next;s.age=0;}else{if(s.pending!==next){s.pending=next;s.age=0;}s.age+=Math.max(0,Math.min(.1,dt));if(s.age>=.065){s.key=next;s.age=0;}}}
 const [direction,flip]=s.key.split(':');return {...s,direction,flip:flip==='1'};
}
// Beta 3 motion pass: cosmetic only; all server coordinates remain authoritative.
const movementActive63=(was,gap,speed)=>gap>.65&&speed>(was?4:9);
const idleBreath63=(t,id,reduce)=>reduce?1:1+Math.sin(t*2.1+id*1.7)*.009;
const petMotion63=(mode,moving,t,id,reduce)=>{
  const rest=mode==='rest'||mode==='sun',play=mode==='play'||mode==='social';
  if(reduce)return {lift:0,angle:0,stretch:rest?.88:1};
  const phase=t*(play?5:6)+id*1.7;
  if(rest)return {lift:0,angle:0,stretch:.88+Math.sin(t*1.55+id)*.013};
  if(play)return {lift:Math.max(0,Math.sin(phase))*3,angle:Math.sin(phase)*2,stretch:1-Math.cos(phase)*.025};
  if(moving)return {lift:Math.max(0,Math.sin(phase))*1.6,angle:Math.sin(phase)*1.5,stretch:1};
  return {lift:0,angle:Math.sin(t*.9+id)*.65,stretch:idleBreath63(t,id,false)};
};
// Only group identical, active activities on the same piece of furniture.
const sharedActivity63=(actors,mode,now)=>{
  if(actors.length!==2)return false;
  const [a,b]=actors.map(q=>q.lifePose);
  const valid=p=>p?.scene===mode&&(p.until==null||p.until>now)&&['sit','eat','warm','read','rain','sleep'].includes(p.kind);
  return valid(a)&&valid(b)&&a.kind===b.kind&&a.item===b.item&&(mode==='yard60'?a.yardId!=null&&a.yardId===b.yardId:a.slot!=null&&a.slot===b.slot);
};
// Pillow coordinates are relative to the rendered bed image, not collision geometry.
const pillow63=(item,side,seat)=>{
  const double=item==='doublebed';
  if(side)return {u:double?(seat===0?.76:.68):.70,v:double?(seat===0?.39:.65):(seat===0?.39:.58),size:double?40:30};
  if(double)return {u:seat===0?.49:.71,v:seat===0?.34:.40,size:42};
  return {u:seat===0?.42:.61,v:.36,size:30};
};
// Short, staggered blinks; do not change pose or introduce a separate wardrobe atlas.
const blink63=(t,id,reduce)=>!reduce&&((t+Number(id||0)*1.73)%4.7)>=4.56;
const contact63=(a,b)=>!!a&&!!b&&a.visible&&b.visible&&Math.hypot(a.x-b.x,a.y-b.y)<=88;
const socialModes64=['hand','hug','dance','pat','cuddle','goodnight'];
const embrace64=mode=>['hug','cuddle','goodnight'].includes(mode);
const socialBlend64=(phase,duration)=>Math.max(0,Math.min(1,phase/Math.min(.88,duration*.22),(duration-phase)/Math.min(.88,duration*.22)));
const walkSheet=key=>'v59-walk-'+key.slice(4);
export const battleSheetsR14=()=>[...baseOutfits,'ranger30'].flatMap(k=>[walkSheet(battleOutfit(k)),directionSheet(battleOutfit(k))]);
export function sweepIdleR14(map,ms,grace=15000,onRemove=()=>{}){
  let removed=0;
  for(const [key,item] of map){
    if(item.visible){item.idleSinceR14=null;continue;}
    if(item.idleSinceR14==null){item.idleSinceR14=ms;continue;}
    if(ms-item.idleSinceR14>=grace){item.destroy();map.delete(key);onRemove(key);removed++;}
  }
  return removed;
}
export function textureBytesR14(textures){
  let bytes=0,count=0;
  for(const key of textures.getTextureKeys()){
    const t=textures.get(key);
    for(const src of t.source||[]){if(src.width>0&&src.height>0){bytes+=src.width*src.height*4;count++;}}
  }
  return {textureSources:count,textureRGBABytes:bytes};
}
const walkFrame=(direction,stride)=>({front:0,side:8,back:16}[direction]??0)+Math.floor((stride%96)/12);
const directionFrame=(direction,walking,stride)=>({front:0,side:5,back:10}[direction]??0)+(walking?1+Math.floor(stride/18)%4:0);
const graded=['court39','rc2-interior','rc2-town','rc2-forest','rc2-mountain','cave41','sea32','island33-fern','island33-amber','island33-moon','party34-park','cottage','lodge','grove','pond','bridge-fixed','bridge-broken','empty-plot','sprout','bloom','waystone'];
const renewed=['cottage','lodge','grove'];
const worldArt=['court39','rc2-town','rc2-forest','rc2-mountain','cave41','sea32','island33-fern','island33-amber','island33-moon','room-fight','room-elite','room-rest','room-boss','ruins','rampart','grunt','guard','runner','caster','golem','pond','bridge-fixed','bridge-broken','empty-plot','sprout','bloom','pillar'];
const coastalArt=key=>immersiveArt.includes(key)?'rc7-'+key:worldArt.includes(key)?'rc5-'+key:renewed.includes(key)?'rc4-'+key:graded.includes(key)?'rc3-'+key:key;
const legacyIdle=key=>key.startsWith('rc3-daily-')?'rc8-idle-'+key.slice(10):key;
const interactionArt = ['trail','home','town','park','cave','dock','fish','plant','seat','npc','forge','market','kitchen','cache','observe','flag','sofa','bookshelf','bed','table','hearth','lamp','rug','mountain'];
// One pose atlas per hair/lower silhouette; materials are independently recolored,
// then transparent head and face/neck accessories are composited at the same anchor.
const appearanceOptions60={hair:['short','bob','long','bun'],hairColor:['chestnut','ink','honey','rose','silver'],top:['cardigan','sailor','sweater'],topColor:['rose','cream','mint','ocean','lavender','ochre'],bottom:['pants','skirt','dress'],bottomColor:['denim','cream','rose','sage','walnut'],head:['none','bow','beret','sunhat'],accessory:['none','glasses','scarf']};
const appearanceColors60={hairColor:{chestnut:'#815744',ink:'#49434c',honey:'#c6a06b',rose:'#b88491',silver:'#b0b5c2'},topColor:{rose:'#d49aaa',cream:'#eee0bc',mint:'#91b8a5',ocean:'#83b1cc',lavender:'#b5a0cb',ochre:'#d6ac75'},bottomColor:{denim:'#617d99',cream:'#d8c6a7',rose:'#bd8ca5',sage:'#819985',walnut:'#887060'}};
const appearanceValid60=c=>!!c&&Object.keys(appearanceOptions60).every(k=>appearanceOptions60[k].includes(c[k]));
const appearanceRGB60=hex=>[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16));
const appearanceSleeve60=p=>p?.appearance60?.active&&appearanceValid60(p.appearance60.config)?parseInt(appearanceColors60.topColor[p.appearance60.config.topColor].slice(1),16):null;
const appearanceFrame60=112,appearanceAtlas60=896;

// Beta 4.6: cosmetic proportions, preserve the original foot anchor and frame names.
export function portraitRow66(y,seated=false){
  const split=seated?.68:.54,target=seated?.63:.48,top=seated?.075:.105;
  const v=y<=split?top+(target-top)*y/split:target+(1-target)*(y-split)/(1-split);
  const u=Math.max(0,Math.min(1,(y-split+.09)/.18));
  return [v,.82+.12*u*u*(3-2*u)];
}
export function materialPixel66(r,g,b,x,y){
  const l=.299*r+.587*g+.114*b,wood=r>g*1.09&&g>b*1.06&&l>42;
  const hash=((Math.imul(x+17,374761393)^Math.imul(y+31,668265263))>>>0)%19/18-.5;
  const grain=wood?Math.sin(y*.39+Math.sin(x*.039)*1.7)*3.2+hash*2:((x%3===0?1:-.5)+(y%3===0?1:-.5))*1.6+hash*2;
  const mix=wood?.13:.19;
  return [r,g,b].map((c,i)=>Math.max(0,Math.min(255,Math.round(c*(1-mix)+l*mix+grain+(i===0?1:i===2?-1:0)))));
}
// Beta 4.7: original vector studio art. Coordinates are purely visual.
function studioPen67(ctx){
  const shape=(d,fill,stroke,width=1)=>{const p=new Path2D(d);if(fill){ctx.fillStyle=fill;ctx.fill(p);}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke(p);}};
  const rect=(x,y,w,h,fill,r=0)=>{ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fillStyle=fill;ctx.fill();};
  const oval=(x,y,rx,ry,fill)=>{ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill();};
  const gradient=(x,y,x2,y2,a,b)=>{const g=ctx.createLinearGradient(x,y,x2,y2);g.addColorStop(0,a);g.addColorStop(1,b);return g;};
  return {shape,rect,oval,gradient};
}
// Beta 4.7.3: room artwork, light and weather share one local coordinate system.
export function roomFinish473(finish={},theme='cream'){
  const choose=(v,allowed,fallback)=>allowed.includes(v)?v:fallback;
  return {wall:choose(finish.wall,['cream','sage','rose'],choose(theme,['cream','sage','rose'],'cream')),floor:choose(finish.floor,['oak','white','walnut'],'oak'),curtain:choose(finish.curtain,['linen','ocean','rose'],'linen')};
}
export function roomWindows473(){
  // The room texture is 1000×432 in world space, its left edge is x=100.
  return [244,646].map(x=>({x:x+100,glass:[{x:x+105,y:84,w:49,h:23},{x:x+158,y:84,w:49,h:23},{x:x+105,y:110,w:49,h:21},{x:x+158,y:110,w:49,h:21}],sillY:141}));
}
export function studioRoom67(mode,finish,theme,separateCurtains=false){
  const canvas=document.createElement('canvas');canvas.width=2000;canvas.height=864;
  const ctx=canvas.getContext('2d');ctx.scale(2,2);const {shape,rect,oval,gradient}=studioPen67(ctx);
  const f=roomFinish473(finish,theme);
  const wall=({cream:['#f1e6cf','#bda78d'],sage:['#d9e1cf','#a5b19c'],rose:['#ead8cf','#ba9f95']})[f.wall];
  const floor=({oak:['#d4b48a','#a47c57'],white:['#e1d8c8','#bfb2a1'],walnut:['#ad8b70','#745540']})[f.floor];
  const cloth=({linen:['#e8e0ce','#b5a78f'],ocean:['#afc5c7','#6b9197'],rose:['#e1bcb0','#b1847d']})[f.curtain];
  const line=(d,col,w=1)=>shape(d,null,col,w);
  oval(500,399,372,24,'#263c353b');
  shape('M132 96 L161 66 H839 L868 96 V229 L839 156 H161 L132 229Z',gradient(132,66,868,229,'#b6a48b','#75634e'),'#776653',1);
  shape('M132 96 L161 66 V156 L132 229Z',gradient(132,100,161,150,'#a89277','#d8c7ab'));
  shape('M839 66 L868 96 V229 L839 156Z',gradient(839,100,868,150,'#b09b81','#796652'));
  rect(161,66,678,90,gradient(161,66,161,156,wall[0],wall[1]));
  // Quiet plaster texture, top rail, wainscoting and subtle shadow at the base.
  for(let i=0;i<190;i++){const x=168+(i*73)%662,y=75+(i*37)%68;line(`M${x} ${y} l${3+i%6} 0`,'#ffffff12',.55);}
  rect(161,66,678,5,'#8a745c');rect(161,71,678,3,'#e6d3b7');
  rect(161,130,678,15,gradient(0,130,0,145,'#bca589','#957b61'));
  for(let x=185;x<815;x+=48){line(`M${x} 132 v11`,'#634c3636',.7);line(`M${x+1} 132 v11`,'#e6d2ad55',.7);}
  rect(161,145,678,11,gradient(0,145,0,156,'#a48b6d','#6f5744'));rect(161,145,678,2,'#dbc6aa');
  for(const x of [173,816]){rect(x,75,11,68,'#a28d73');rect(x+1,76,3,66,'#e3cfb4');}
  const floorPath='M161 156 H839 L860 389 H140Z';
  shape(floorPath,gradient(0,156,0,389,floor[0],floor[1]));
  ctx.save();ctx.clip(new Path2D(floorPath));
  for(let row=0;row<14;row++){
    const y=156+row*16.7;
    for(let x=100-(row%3)*39,i=0;x<900;x+=117,i++){
      rect(x+1,y+1,115,15.5,(i+row)%4===0?'#fff0ca1d':(i+row)%3===0?'#50351f14':'#ffffff09');
      line(`M${x} ${y} h117 v17`,'#5d473447',.7);
      line(`M${x+2} ${y+1.5} h113`,'#fff4da35',.55);
      for(let j=0;j<4;j++){const yy=y+3+j*3;line(`M${x+5+j*9} ${yy} q24 -2 49 0 t28 0`,'#674b3521',.55);}
      if((i+row)%7===0){oval(x+79,y+8,7,2.1,'#72533827');oval(x+79,y+8,3.4,1,'#72533832');}
    }
  }
  shape('M161 156 H839 L842 187 H158Z',gradient(0,156,0,187,'#48352962','#513e3300'));
  shape('M161 156 H184 L162 389 H140Z',gradient(140,200,185,200,'#694c3b38','#694c3b00'));
  shape('M815 156 H839 L860 389 H835Z',gradient(815,200,860,200,'#694c3b00','#694c3b38'));
  for(let j=0;j<7;j++)oval(500,270+j*2,330-j*32,98-j*10,'#f8db9e04');
  ctx.restore();
  shape('M140 389 H860 V399 H140Z','#67513f');line('M141 390 H859','#e4c9a2',1);
  for(const win of roomWindows473()){
    const x=win.x-100;
    rect(x-4,74,120,67,'#6c59463b',3);
    rect(x,78,112,60,'#806851',2);
    rect(x+5,83,102,49,gradient(0,83,0,132,'#83adb8','#f4e4c3'));
    ctx.save();ctx.clip(new Path2D(`M${x+5} 83 h102 v49 h-102Z`));
    for(let j=0;j<3;j++)line(`M${x+10+j*24} ${89+j*3} q8 -2 18 0 t13 0`,'#f9efd57a',1.4);
    shape(`M${x+5} 117 q13 -13 25 -9 q10 -13 20 -8 q10 -17 25 -9 q20 13 32 21 v20 h-102Z`,'#a0b7b0');
    shape(`M${x+5} 119 q22 -5 37 -15 q13 -4 24 4 q15 2 41 12 v12 h-102Z`,'#779b95');
    rect(x+5,118,102,14,gradient(0,118,0,132,'#82afb0','#5c9299'));
    for(let j=0;j<5;j++)line(`M${x+11+(j*19)%65} ${120+j*2} h${13+j*2}`,'#e2d8b975',.75);
    shape(`M${x+5} 132 v-8 q16 -8 30 -1 q14 6 27 9Z`,'#a5a775');
    for(let j=0;j<9;j++){const xx=x+6+j*4;line(`M${xx} 132 q-1 -3 -2 -5`,'#687f65',.8);}
    ctx.restore();
    line(`M${x+10} 90 l23 -5`,'#ffffff69',1.2);
    rect(x+54,83,4,49,'#b4a088');rect(x+5,107,102,3,'#b4a088');
    line(`M${x+55} 84 v47 m-49 -23 h100`,'#e8d6b8',.85);
    rect(x-6,70,124,3,'#8a7058',1);
    if(!separateCurtains)for(const side of [-1,1]){
      const cx=side<0?x-4:x+116;
      const d=side<0?`M${cx-8} 73 h20 q-7 26 -2 39 l-5 30 h-22 q12 -23 9 -69Z`:`M${cx-12} 73 h20 q-3 43 9 69 h-22 l-5 -30 q5 -13 -2 -39Z`;
      shape(d,gradient(cx-12,73,cx+12,140,cloth[0],cloth[1]),'#806f5b70',.8);
      for(let j=0;j<4;j++)line(`M${cx-8+j*5} 75 q${side*4} 22 ${side*2} 36 l${side*5} 29`,'#65574828',.7);
      line(`M${cx-9} 112 q10 4 18 0`,'#c5a779',2);
    }
    rect(x-5,138,122,5,'#a58a69',1);line(`M${x-4} 138 h120`,'#ead7b9',1);
  }
  // Decorative objects stay on the back wall; the walkable floor and furniture slots are unchanged.
  const frame=(x,y,w,h)=>{rect(x+2,y+2,w,h,'#5e49343b',2);rect(x,y,w,h,'#8a7156',2);rect(x+3,y+3,w-6,h-6,'#f1e6d2');};
  if(mode==='bedroom'){
    frame(474,84,52,45);oval(500,101,8,8,'#c8a977');shape('M479 122 l12 -14 10 8 17 -15 v23 h-39Z','#8d9e8b');
    line('M500 80 v-3','#75614e',1);
  }else if(mode==='kitchen60'){
    rect(451,113,98,5,'#8a6d51');line('M452 113 h96','#dfc5a1',1);
    for(let i=0;i<4;i++){const x=456+i*23;rect(x,94,15,19,gradient(x,94,x+15,113,i%2?'#d0d5c2':'#efe1c6',i%2?'#a0aa94':'#c8af8d'),3);rect(x-1,91,17,4,'#a38461',1);line(`M${x+3} 99 v10`,'#ffffff67',1);}
    line('M466 118 v7 m62 -7 v7','#826d55',2);
  }else{
    // Keep the centre wall clear for actual player-owned display frames.
    line('M469 77 h62','#e2d1b3',.8);
  }
  rect(467,389,66,9,'#b29776',2);line('M469 390 h62','#e6cdb0',1);return canvas;
}
// 64×144 reusable curtain texture, pivoted at the fixed top rail.
export function studioCurtainR04(style){
  const canvas=document.createElement('canvas');canvas.width=64;canvas.height=144;
  const ctx=canvas.getContext('2d');ctx.scale(2,2);
  const {shape,rect,gradient}=studioPen67(ctx);
  const [light,dark]=({linen:['#e8e0ce','#b5a78f'],ocean:['#afc5c7','#6b9197'],rose:['#e1bcb0','#b1847d']})[style]||['#e8e0ce','#b5a78f'];
  shape('M8 1 H28 Q21 27 26 40 L21 70 H0 Q12 47 8 1Z',gradient(0,0,30,65,light,dark),'#806f5b70',.8);
  for(let j=0;j<4;j++){const x=9+j*5;
    shape(`M${x} 3 Q${x-4} 25 ${x-2} 39 L${x-7} 68`,null,'#65574850',.8);
    shape(`M${x+1} 4 Q${x-3} 25 ${x-1} 39 L${x-6} 68`,null,'#fff0d54c',.7);}
  shape('M7 39 Q17 43 26 39',null,'#c5a779',2);
  return canvas;
}
// Beta 4.7.1: hand-shaped editorial character silhouettes, in the existing 224px canvas.
// Local coordinates only: standing soles remain at y=216; seated anchor stays compatible.
// Beta 4.7.2: the vector body's arm geometry and the live contact overlay share anchors.
export function personArm472(direction,step,seated,sign){
  const side=direction==='side',walk=step!==null&&!seated;
  const swing=walk?Math.sin(step*Math.PI/4):0,bob=walk?Math.abs(swing)*2:0;
  const shoulder=(seated?54:43)+bob+27,hip=seated?140:139+bob,sw=side?12:23;
  const x=112+sign*(side?6:sw-3),y=shoulder+4,reach=walk?sign*swing*(side?13:4):0;
  return {
    shoulder:[x,y],
    elbow:[seated?112+sign*(side?11:21):x+sign*(side?4:6)+reach*.45,seated?hip+5:shoulder+36],
    wrist:[seated?112+sign*(side?2:10):x+sign*(side?1:4)+reach,seated?hip+12:shoulder+56+(walk?Math.abs(swing)*-3:0)]
  };
}
export function pairPoint472(sprite,point){
  const x=(point[0]/224-.5)*sprite.displayWidth*(sprite.flipX?-1:1);
  const y=(point[1]/224-.98)*sprite.displayHeight;
  const a=sprite.rotation||0,c=Math.cos(a),s=Math.sin(a);
  return [sprite.x+x*c-y*s,sprite.y+x*s+y*c];
}
export function pairSide472(id,leader,mode,dx,dy,flip){
  if(!socialModes64.includes(mode)||(mode==='pat'&&id!==leader)||!Number.isFinite(dx)||!Number.isFinite(dy)||Math.hypot(dx,dy*pitch)>70)return 0;
  const toward=dx===0?(id===0?1:-1):Math.sign(dx);
  return flip?-toward:toward;
}
export function pairEase472(mode,phase,duration){
  if(!embrace64(mode)&&mode!=='pat')return 1;
  const u=socialBlend64(phase,Math.max(.1,duration));
  return u*u*(3-2*u);
}
export function studioPerson67(config,direction,step,seated,blink,contactSide=0,action='idle',clothWind=0){
  const canvas=document.createElement('canvas');canvas.width=canvas.height=224;
  const ctx=canvas.getContext('2d'),{shape,rect,oval,gradient}=studioPen67(ctx);
  const c=config,side=direction==='side',back=direction==='back';
  const hair=appearanceColors60.hairColor[c.hairColor],top=appearanceColors60.topColor[c.topColor],bottom=appearanceColors60.bottomColor[c.bottomColor];
  const tone=(hex,n)=>'#'+[1,3,5].map(i=>Math.max(0,Math.min(255,Math.round(parseInt(hex.slice(i,i+2),16)+n))).toString(16).padStart(2,'0')).join('');
  const skin='#e3b99c',skinShade='#c28f78',ink='#514740',hairDark=tone(hair,-25),hairLight=tone(hair,19);
  const clothDark=tone(top,-27),clothLight=tone(top,23),lowerDark=tone(bottom,-24),lowerLight=tone(bottom,17);
  const a=step===null||seated?0:step*Math.PI/4,walk=step!==null&&!seated;
  const swing=walk?Math.sin(a):0,opposite=walk?Math.cos(a):0,bob=walk?Math.abs(swing)*2:0;
  const hx=side?115:112,hy=(seated?54:43)+bob,shoulder=hy+27,hip=seated?140:139+bob;
  const line=(d,col,w=1)=>shape(d,null,col,w);
  const fabric=(d,col,shadow,x,y,x2,y2)=>shape(d,gradient(x,y,x2,y2,col,shadow),tone(shadow,-13),.9);
  // Long hair is a silhouette behind the shoulder, not an enlarged head.
  if(c.hair==='long'||c.hair==='bob'){
    const h=c.hair==='long'?49:17,flutter=c.hair==='long'?clothWind*2:0;
    fabric(`M${hx-17} ${hy-13} Q${hx-23} ${hy-31} ${hx+1} ${hy-23} Q${hx+24} ${hy-24} ${hx+22} ${hy+6} L${hx+24+flutter} ${hy+h} Q${hx+4+flutter} ${hy+h+7} ${hx-22+flutter} ${hy+h-2} Q${hx-17} ${hy+11} ${hx-17} ${hy-13}Z`,hairLight,hairDark,hx-20,hy,hx+23,hy+h);
  }
  // Feet, knee articulation and tapered trouser legs; the grounded foot does not float.
  function leg(sign,far){
    const root=side?112+sign*4:112+sign*9;
    const stride=side?sign*swing*19:sign*swing*3;
    const rise=walk?Math.max(0,sign*opposite)*7:0;
    const foot=seated?112+sign*(side?10:16):root+stride;
    const sole=seated?207:216-rise;
    const knee=seated?root+sign*(side?19:15):root+stride*.6;
    const ky=seated?164:177-rise*.35;
    const color=far?lowerDark:bottom,light=far?bottom:lowerLight;
    const d=`M${root-8} ${hip-6} Q${knee-9} ${ky-8} ${knee-6} ${ky+1} L${foot-5} ${sole-9} L${foot+5} ${sole-9} Q${knee+8} ${ky+6} ${knee+7} ${ky-3} L${root+8} ${hip-6}Z`;
    fabric(d,light,color,root-8,hip,root+8,sole);
    if(c.bottom==='pants')line(`M${root-2} ${hip+7} Q${knee-3} ${ky} ${foot-1} ${sole-12}`,tone(color,-13),.8);
    const toe=side?9:3;
    shape(`M${foot-5} ${sole-10} L${foot+5} ${sole-10} Q${foot+5} ${sole-5} ${foot+toe+5} ${sole-4} Q${foot+toe+7} ${sole} ${foot+toe+2} ${sole} H${foot-7} Q${foot-9} ${sole-2} ${foot-5} ${sole-10}Z`,far?'#766b60':'#645951','#514740',.7);
    line(`M${foot-6} ${sole-2} H${foot+toe+2}`,'#b9a58f',1.1);
  }
  leg(-1,true);leg(1,false);
  const sw=side?12:23,waist=side?10:15;
  // A shaped arm, separate wrist/hand, sleeve cuff and bent elbow.
  function arm(sign,far){
    // A reaching arm is rendered once, by the contact overlay, not twice.
    if(sign===contactSide)return;
    let {shoulder:[x,y],elbow:[ex,ey],wrist:[wx,wy]}=personArm472(direction,step,seated,sign);
    if(sign===1&&action==='wave'){ex=x+10;ey=y+19;wx=x+15;wy=y-9;}
    if(action==='work'||action==='read'){ex+=sign*3;ey=y+30;wx=112+sign*(side?7:11)+(side?10:0);wy=y+42;}
    const color=far?clothDark:top;
    const d=`M${x-6} ${y-2} Q${ex-6} ${ey-6} ${ex-5} ${ey+2} L${wx-4} ${wy} L${wx+4} ${wy} Q${ex+6} ${ey+5} ${ex+6} ${ey-1} L${x+7} ${y-2}Z`;
    fabric(d,far?top:clothLight,color,x-6,y,x+6,wy);
    line(`M${wx-4} ${wy-3} L${wx+4} ${wy-3}`,clothDark,1.1);
    shape(`M${wx-3.5} ${wy} Q${wx-5} ${wy+5} ${wx-3} ${wy+9} Q${wx+1} ${wy+13} ${wx+4} ${wy+7} L${wx+3.5} ${wy}Z`,skin,skinShade,.65);
  }
  arm(-1,true);
  // Neck, collar, curved shoulder seam, fitted waist and layered material.
  shape(`M${hx-6} ${hy+14} L${hx-7} ${shoulder+2} Q${hx} ${shoulder+8} ${hx+7} ${shoulder+2} L${hx+5} ${hy+14}Z`,gradient(hx-7,hy,hx+7,shoulder,skin,skinShade),skinShade,.7);
  const body=`M${hx-7} ${shoulder-2} Q${112-sw+4} ${shoulder-5} ${112-sw} ${shoulder+9} Q${112-waist-3} ${hip-22} ${112-waist} ${hip-12} L${112-waist-4} ${hip+2} Q112 ${hip+6} ${112+waist+4} ${hip+2} L${112+waist} ${hip-12} Q${112+waist+4} ${hip-25} ${112+sw} ${shoulder+9} Q${112+sw-4} ${shoulder-5} ${hx+7} ${shoulder-2}Z`;
  fabric(body,clothLight,clothDark,112-sw,shoulder,112+sw,hip);
  // Restrained cloth fold highlights, avoiding the contact arm and feet.
  for(const k of [-1,1]){
    line(`M${112+k*(sw-6)} ${shoulder+12} Q${112+k*(waist-4)} ${hip-28} ${112+k*(waist-7)} ${hip-10}`,tone(top,12),1);
    line(`M${112+k*(waist-2)} ${hip-17} q${-k*4} 5 ${-k*8} 6`,tone(top,-13),.8);
  }
  if(c.bottom!=='pants'){
    const hem=seated?179:190,spread=seated?27:23,flutter=seated?0:clothWind*2;
    const shade=c.bottom==='dress'?clothDark:lowerDark,light=c.bottom==='dress'?clothLight:lowerLight;
    fabric(`M${112-waist} ${hip-9} Q112 ${hip-6} ${112+waist} ${hip-9} L${112+spread+swing*2+flutter} ${hem} Q112 ${hem+8} ${112-spread+swing*2+flutter} ${hem}Z`,light,shade,88,hip,137,hem);
    for(const k of [-1,0,1])line(`M${112+k*8} ${hip+1} Q${112+k*12} ${hem-12} ${112+k*16+swing*2+flutter} ${hem-1}`,tone(shade,-9),.8);
  }
  if(!back){
    const front=side?122:112;
    if(c.top==='cardigan'){
      shape(`M${hx-7} ${shoulder-2} L${front} ${shoulder+19} L${hx+7} ${shoulder-2} Q${hx} ${shoulder+6} ${hx-7} ${shoulder-2}Z`,'#f1e8d6');
      line(`M${front} ${shoulder+19} L${front} ${hip+1}`,clothDark,1.4);
      for(let i=0;i<4;i++)oval(front+2,shoulder+22+i*9,1.4,1.4,'#88735d');
      line(`M${112-sw+7} ${hip-19} l8 1`,clothDark,1.1);
    }else if(c.top==='sailor'){
      shape(`M${hx-7} ${shoulder-2} L${112-sw+4} ${shoulder+8} L${front} ${shoulder+22} L${112+sw-4} ${shoulder+8} L${hx+7} ${shoulder-2} L${front} ${shoulder+12}Z`,'#ece4d4',clothDark,.65);
      line(`M${front} ${shoulder+17} l-3 12 m3 -12 l4 12`,lowerDark,2);
    }else{
      line(`M${hx-7} ${shoulder-1} Q${hx} ${shoulder+9} ${hx+7} ${shoulder-1}`,clothDark,3);
      for(const k of [-1,0,1])line(`M${front+k*6} ${shoulder+17} l${k*2} 24`,tone(top,9),.7);
    }
  }else line(`M${112-sw+5} ${shoulder+13} Q112 ${shoulder+19} ${112+sw-5} ${shoulder+13}`,clothDark,1);
  line(`M${112-waist-2} ${hip-2} Q112 ${hip+1} ${112+waist+2} ${hip-2}`,clothDark,1.15);
  arm(1,false);
  // Distinct face planes: real side silhouette with nose/chin, no face on the back.
  if(c.hair==='bun')oval(hx+(side?-14:12),hy-19,9,10,hairDark);
  const headBack=`M${hx-18} ${hy+3} Q${hx-23} ${hy-23} ${hx} ${hy-24} Q${hx+21} ${hy-24} ${hx+19} ${hy+1} Q${hx+16} ${hy+19} ${hx} ${hy+20} Q${hx-16} ${hy+16} ${hx-18} ${hy+3}Z`;
  fabric(headBack,hairLight,hairDark,hx-17,hy-20,hx+19,hy+16);
  if(!back){
    const face=side?`M${hx-9} ${hy-14} Q${hx+12} ${hy-18} ${hx+15} ${hy-4} L${hx+20} ${hy+3} L${hx+15} ${hy+5} Q${hx+16} ${hy+12} ${hx+10} ${hy+17} L${hx+2} ${hy+19} Q${hx-9} ${hy+14} ${hx-11} ${hy+3}Z`:`M${hx-15} ${hy-10} Q${hx} ${hy-23} ${hx+15} ${hy-10} L${hx+15} ${hy+5} Q${hx+12} ${hy+15} ${hx} ${hy+20} Q${hx-12} ${hy+15} ${hx-15} ${hy+5}Z`;
    oval(hx-15,hy+3,3.5,5,skinShade);
    if(!side)oval(hx+15,hy+3,3.5,5,skinShade);
    shape(face,gradient(hx-15,hy-13,hx+15,hy+20,'#f0cbb0',skinShade),skinShade,.65);
    const fringe=c.hair==='short'?`M${hx-18} ${hy-1} Q${hx-24} ${hy-22} ${hx-5} ${hy-25} Q${hx+17} ${hy-29} ${hx+20} ${hy-8} L${hx+10} ${hy-13} L${hx+4} ${hy-8} L${hx-4} ${hy-15} Q${hx-10} ${hy-3} ${hx-18} ${hy-1}Z`:`M${hx-18} ${hy+3} Q${hx-24} ${hy-23} ${hx-1} ${hy-25} Q${hx+19} ${hy-25} ${hx+20} ${hy-7} Q${hx+7} ${hy-9} ${hx-3} ${hy-17} Q${hx-7} ${hy-5} ${hx-18} ${hy+3}Z`;
    fabric(fringe,hairLight,hairDark,hx-17,hy-24,hx+16,hy);
    const eyes=side?[hx+9]:[hx-7,hx+7];
    for(const x of eyes){
      line(`M${x-3.5} ${hy-4} q3 -1.5 6 0`,hairDark,1.1);
      line(`M${x-3} ${hy+1} q3 ${blink?1.8:-2} 6 0`,ink,1.1);
      if(!blink){oval(x+.4,hy+1.8,1.3,1.9,ink);oval(x+.8,hy+1.2,.45,.5,'#f8ead9');}
      if(c.accessory==='glasses')shape(`M${x-5} ${hy-3} q5 -2 10 0 v6 q-5 3 -10 0Z`,null,'#756959',1.15);
    }
    if(c.accessory==='glasses'&&!side)line(`M${hx-2} ${hy} h4`,'#756959',1.1);
    if(!side){line(`M${hx} ${hy+4} l-1 4 2 0`,skinShade,.8);oval(hx-11,hy+7,3,1.5,'#ca897850');oval(hx+11,hy+7,3,1.5,'#ca897850');}
    line(`M${hx+(side?8:-3)} ${hy+12} q3 1.5 6 -.5`,'#a46f63',1.05);
  }else{
    for(let i=0;i<3;i++)line(`M${hx-11+i*9} ${hy-17} Q${hx-16+i*10} ${hy} ${hx-9+i*9} ${hy+15}`,hairLight,.85);
  }
  line(`M${hx-12} ${hy-18} Q${hx-2} ${hy-25} ${hx+9} ${hy-19}`,hairLight,1.2);
  if(c.head==='bow'){const x=hx+(side?-12:12),y=hy-17;shape(`M${x} ${y} l-8 -5 -1 9 9 -4 8 -5 1 9Z`,'#b78589',ink,.75);oval(x,y,2.3,2.6,'#93696e');}
  if(c.head==='beret'){oval(hx-2,hy-20,20,9,bottom);line(`M${hx-17} ${hy-16} q18 4 34 0`,lowerDark,2);line(`M${hx-2} ${hy-28} l2 -3`,lowerDark,1.5);}
  if(c.head==='sunhat'){oval(hx,hy-19,29,6,'#bda27e');shape(`M${hx-16} ${hy-20} Q${hx-14} ${hy-35} ${hx} ${hy-35} Q${hx+14} ${hy-35} ${hx+16} ${hy-20}Z`,'#d8c09a','#9f8666',.8);line(`M${hx-15} ${hy-22} q15 4 30 0`,bottom,3);}
  if(c.accessory==='scarf'){rect(hx-10,shoulder-4,20,8,bottom,3);shape(`M${hx+2} ${shoulder+1} q8 4 10 19 l-7 2 -5 -21Z`,lowerLight,lowerDark,.8);}
  return canvas;
}
// Original furniture artwork. Keep existing display size and foot/seat positions.
export function studioFurniture67(item,style,side,w,h){
  const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
  const ctx=canvas.getContext('2d');ctx.scale(w/160,h/120);const {shape,rect,oval,gradient}=studioPen67(ctx);
  const palette=({rose:['#d9b1aa','#a77f79','#795f5a'],ocean:['#b6cdcd','#78999e','#506e75'],oak:['#c6c9b3','#a0a58d','#747b66'],classic:['#e4d8c1','#b5aa92','#807664']})[style]||['#e4d8c1','#b5aa92','#807664'];
  const [light,fabric,shade]=palette,wood=style==='oak'?'#a07b55':'#997555',woodLight='#d0ac80',dark='#514336';
  const line=(d,c,w=1)=>shape(d,null,c,w);
  const timber=(x,y,w,h)=>{rect(x,y,w,h,gradient(x,y,x+w,y+h,woodLight,wood),2);for(let j=0;j<4;j++)line(`M${x+2} ${y+2+j*(h-4)/4} q${w*.38} -1 ${w-4} 0`,'#63452d37',.6);};
  const textile=(x,y,w,h)=>{rect(x,y,w,h,gradient(x,y,x+w,y+h,light,shade),7);for(let j=0;j<Math.floor(h/3);j++)line(`M${x+4} ${y+3+j*3} h${w-8}`,'#f5eddb18',.55);line(`M${x+6} ${y+h-5} q${w/2-6} 2 ${w-12} 0`,'#f5e6ca7a',.8);};
  if(item==='rug'){
    shape('M20 15 H140 L156 105 H4Z','#a89b84',dark,.9);shape('M26 22 H134 L145 97 H15Z',gradient(0,22,0,97,light,fabric),'#ede1cb',2);
    for(let i=0;i<21;i++){const y=25+i*3.3,d=(y-22)*.12;line(`M${26-d} ${y} H${134+d}`,'#f3e8d234',.65);}
    shape('M80 32 L110 59 80 87 50 59Z',null,'#f1e3c4',1.6);
    shape('M80 42 L99 59 80 77 61 59Z',null,'#756b5a7a',.8);
    for(let i=0;i<21;i++){const x=9+i*7;line(`M${x} 105 l-1 5`,'#c9bba2',1.1);}
    return canvas;
  }
  if(item==='sofa'){
    oval(80,111,66,6,'#46352926');timber(15,99,8,15);timber(137,99,8,15);
    rect(10,18,140,82,gradient(0,18,0,100,light,shade),14);
    rect(16,63,128,43,shade,8);timber(20,98,120,8);
    for(let i=0;i<2;i++){textile(26+i*56,28,52,39);textile(27+i*56,68,51,24);}
    for(const x of [8,132]){rect(x,57,20,40,gradient(x,57,x+20,97,light,shade),7);line(`M${x+4} 62 v28`,'#eadcca8a',1);}
    // Loose cushion on each end, clear of the centre seat.
    for(const x of [31,110]){shape(`M${x} 45 q9 -3 17 1 l2 16 q-9 4 -19 -1Z`,fabric,shade,.7);line(`M${x+3} 47 l1 12 12 1`,'#f4e5cb7a',.7);}
    return canvas;
  }
  if(item==='table'){
    oval(80,112,65,5,'#47332428');
    for(const x of [24,126])shape(`M${x} 61 l12 0 -2 53 -8 0Z`,gradient(x,61,x+12,114,wood,dark),dark,.8);
    timber(35,66,90,8);
    shape('M17 31 H143 L155 66 H5Z',gradient(0,31,0,66,woodLight,wood),dark,1);
    shape('M5 66 H155 V75 H5Z',wood,dark,.9);line('M6 66 H154','#e9cda6',1.3);
    for(let i=0;i<8;i++)line(`M${20-i*1.5} ${35+i*3.8} q55 -2 ${120+i*4-55} 0`,'#67462f40',.7);
    return canvas;
  }
  if(item==='bookshelf'){
    timber(19,8,122,103);rect(25,13,110,89,'#6b5140',2);
    for(let row=0;row<3;row++){const y=18+row*28;
      for(let i=0;i<6;i++){const x=31+i*13,hh=13+(i*7+row*3)%10;rect(x,y+22-hh,9,hh,['#b3bda8','#b68e80','#d1bd94','#829fa2'][ (i+row)%4],1);line(`M${x+2} ${y+20-hh} v${hh-5}`,'#f8e7c567',.8);}
      timber(24,y+22,112,4);
    }timber(18,104,124,6);return canvas;
  }
  if(item==='plant'){
    oval(80,112,30,5,'#47332424');
    for(let j=0;j<7;j++){const x=39+j*13,y=17+(j*13)%29;line(`M80 78 Q${x} 54 ${x} ${y+11}`,'#64785e',2);shape(`M${x} ${y} q-21 1 -9 22 q15 8 15 -5 q4 -13 -6 -17Z`,gradient(x-12,y,x+6,y+25,'#a7ba8c','#52745d'),'#627c61',.7);}
    shape('M53 76 H107 L99 111 H61Z',gradient(53,76,107,111,'#cbb091','#a0795d'),'#8e6e56',1);oval(80,76,27,5,'#81674f');line('M57 82 H103','#ecceb0',1);return canvas;
  }
  if(item==='lamp'){
    oval(80,113,26,4,'#42332635');rect(76,37,8,72,gradient(76,37,84,109,'#d5b688','#8f6d4a'),3);oval(80,109,23,5,wood);
    shape('M61 13 Q80 6 99 13 L119 49 Q80 60 41 49Z',gradient(41,13,119,49,'#f4e4c6','#bfa37e'),'#a58c6a',1);
    for(let i=0;i<7;i++)line(`M${61+i*6} 15 L${46+i*11} 49`,'#94785329',.8);
    line('M42 49 Q80 59 118 49','#d8bc8c',2);return canvas;
  }
  return null;
}
// Beta 4.7.4: preserve the painted map silhouette; refine pigment and natural scenery.
const landscapeModes474=new Set(['home','town','forest','mountain']);
const landscapePalette474={home:[.14,3,5,2],town:[.11,5,2,-1],forest:[.12,-2,5,1],mountain:[.15,1,3,5],coastfarm:[.14,3,4,1],bamboo:[.15,-1,4,2]};
const landscapeDefault474=[.12,0,0,0];
export function landscapePixel474(r,g,b,x,y,mode,out=[0,0,0],brushHint=null){
  const l=.299*r+.587*g+.114*b;
  const grass=Math.max(0,Math.min(1,(g-r*.94+8)/43))*Math.max(0,Math.min(1,(g-b+5)/40));
  const water=Math.max(0,Math.min(1,(b-r+5)/45))*Math.max(0,Math.min(1,(g-r+8)/40));
  const earth=Math.max(0,Math.min(1,(r-b)/48))*(1-grass);
  const style=landscapePalette474[mode]||landscapeDefault474;
  const brush=brushHint??(Math.sin(x*.115+y*.047)*Math.sin(y*.14)*1.7+(((Math.imul(x+31,374761393)^Math.imul(y+17,668265263))>>>0)%23/22-.5)*2.5);
  const grain=brush*(.45+.55*Math.min(1,l/90));
  const base=l*style[0]+grain,keep=1-style[0];
  out[0]=Math.max(0,Math.min(255,Math.round(r*keep+base+style[1]-grass*3-water*4+earth*4)));
  out[1]=Math.max(0,Math.min(255,Math.round(g*keep+base+style[2]+grass*5+water*3+earth)));
  out[2]=Math.max(0,Math.min(255,Math.round(b*keep+base+style[3]+grass+water*6-earth*3)));
  return out;
}
function gradeLandscape474(ctx,w,h,mode){
  const im=ctx.getImageData(0,0,w,h),d=im.data,p=[0,0,0];
  const xPhase=new Float64Array(w),xHash=new Int32Array(w);
  for(let x=0;x<w;x++){xPhase[x]=x*.115;xHash[x]=Math.imul(x+31,374761393);}
  for(let y=0,i=0;y<h;y++){
    const yPhase=y*.047,ySin=Math.sin(y*.14),yHash=Math.imul(y+17,668265263);
    for(let x=0;x<w;x++,i+=4){
      if(d[i+3]<16)continue;
      const brush=Math.sin(xPhase[x]+yPhase)*ySin*1.7+(((xHash[x]^yHash)>>>0)%23/22-.5)*2.5;
      landscapePixel474(d[i],d[i+1],d[i+2],x,y,mode,p,brush);d[i]=p[0];d[i+1]=p[1];d[i+2]=p[2];
    }
  }
  ctx.putImageData(im,0,0);
}
export function studioLandscape474(image,mode,sx=0,sy=0,w=image.width,h=image.height){
  const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.drawImage(image,sx,sy,w,h,0,0,w,h);
  gradeLandscape474(ctx,w,h,mode);return canvas;
}

// LIVING WORLD I: a two-district miniature art pilot.
// All marks are ground paint, not colliders or interactive entities. Texture-space
// centres deliberately sit off the existing paths and away from discovery targets.
const miniatureBeds474={
  coastfarm:[[160,150],[310,316],[382,213],[637,123],[600,344],[840,329],[285,110]],
  bamboo:[[164,157],[322,133],[408,249],[269,330],[651,350],[835,273],[750,109]]
};
const miniatureColors474={
  coastfarm:{shadow:'#486d5c',wash:'#b7b78a',leaf:'#648961',lit:'#a9ba82',petal:['#e5d5a7','#d7b59b','#f0dfbd']},
  bamboo:{shadow:'#3b6554',wash:'#a7b48a',leaf:'#527a61',lit:'#98b78c',petal:['#d6dcb0','#c9c3a2','#e5ddbc']}
};
export function miniatureBedPlan474(mode){
  const beds=miniatureBeds474[mode];if(!beds)return [];
  return beds.map(([x,y],i)=>{
    let seed=(Math.imul(i+1,2654435761)^(mode==='bamboo'?0x4ba17:0x6ca51))>>>0;
    const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
    return {x,y,rx:16+rand()*10,ry:6+rand()*4,stems:Array.from({length:12},(_,j)=>({
      x:x+(rand()-.5)*30,y:y+(rand()-.5)*12,h:3+rand()*5,lean:(rand()-.5)*5,flower:j%5===0,petal:j%3
    }))};
  });
}
export function paintMiniatureGround474(ctx,mode){
  const palette=miniatureColors474[mode];if(!palette)return false;
  const oval=(x,y,rx,ry,color)=>{ctx.fillStyle=color;ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);ctx.fill();};
  const stem=(x,y,dx,dy,color,width)=>{ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();ctx.moveTo(x,y);ctx.quadraticCurveTo(x+dx*.25,y+dy*.45,x+dx,y+dy);ctx.stroke();};
  ctx.save();try{
    ctx.lineCap='round';
    for(const bed of miniatureBedPlan474(mode)){
      // Warm, upper-left pigment and a translucent lower-right contact shadow.
      oval(bed.x+3,bed.y+2,bed.rx+2,bed.ry+1,palette.shadow+'24');
      oval(bed.x-2,bed.y-1,bed.rx,bed.ry,palette.wash+'38');
      for(const s of bed.stems){
        stem(s.x,s.y,s.lean,-s.h,palette.leaf+'c0',1.25);
        stem(s.x,s.y-2,-3,-3,palette.lit+'b0',.9);
        stem(s.x,s.y-2,3,-4,palette.leaf+'a0',.9);
        if(s.flower){
          oval(s.x+s.lean-1.2,s.y-s.h,1.5,1,palette.petal[s.petal]);
          oval(s.x+s.lean+1.2,s.y-s.h,1.5,1,palette.petal[s.petal]);
          oval(s.x+s.lean,s.y-s.h,.65,.65,'#a98e61');
        }
      }
    }
  }finally{ctx.restore();}
  return true;
}

export function studioNature474(kind,mode,w,h){
  const canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;
  const ctx=canvas.getContext('2d');ctx.scale(w/200,h/240);
  const {shape,rect,oval,gradient}=studioPen67(ctx);
  const line=(d,c,s=1)=>shape(d,null,c,s);
  if(kind==='rock'){
    oval(100,230,69,7,'#36453b30');
    shape('M30 219 Q22 187 41 155 L65 132 88 84 120 64 156 102 177 169 171 223 Q105 236 30 219Z',gradient(35,80,168,230,'#b6b7aa','#68766e'),'#63716a',1.2);
    shape('M65 132 L88 84 120 64 143 112 107 146Z','#c3c3b3');
    shape('M107 146 L143 112 156 102 177 169 171 223 133 225Z','#77867f');
    shape('M30 219 L41 155 65 132 107 146 91 199Z','#9eaa9b');
    for(const d of ['M65 134 l26 22 -8 19','M120 77 l-10 34 16 15','M153 145 l-16 34 10 29','M45 179 l19 7 -4 27'])line(d,'#51645e78',1.8);
    for(let i=0;i<15;i++){const x=35+(i*23)%133,y=177+(i*17)%42;oval(x,y,3+i%5,1.4+(i%3)*.7,['#8b9d71','#a8b28a','#748a70'][i%3]);}
    return canvas;
  }
  const forest=mode==='forest',p=forest?['#b4c398','#7e9e77','#567c64','#355b50']:['#c3c99d','#99ae7a','#6b916a','#466b59'];
  oval(100,230,56,6,'#334b3630');
  shape('M78 225 Q91 207 91 159 L78 100 94 91 107 155 126 110 137 112 114 171 Q107 207 124 225 Q104 235 78 225Z',gradient(78,90,126,232,'#b09973','#6c5846'),'#625441',1.2);
  for(const d of ['M94 221 Q101 199 99 165','M109 219 Q101 190 110 167','M100 161 l-12 -31','M109 161 l20 -35'])line(d,'#d1b58b70',1.5);
  const masses=[[56,102,41,38],[142,102,41,39],[100,65,57,52],[57,64,38,37],[141,65,38,37],[101,37,37,29],[100,106,58,43]];
  for(const [i,[x,y,rx,ry]] of masses.entries()){
    oval(x+3,y+5,rx,ry,p[3]);
    const d=`M${x-rx} ${y+5} Q${x-rx-5} ${y-ry*.58} ${x-rx*.5} ${y-ry*.7} Q${x-5} ${y-ry-8} ${x+rx*.36} ${y-ry*.82} Q${x+rx+8} ${y-ry*.48} ${x+rx} ${y+5} Q${x+rx*.75} ${y+ry} ${x} ${y+ry*.86} Q${x-rx*.9} ${y+ry} ${x-rx} ${y+5}Z`;
    shape(d,gradient(x-rx,y-ry,x+rx,y+ry,p[i%2],p[2]),p[3],.8);
    for(let j=0;j<12;j++){const dx=((j*31+i*13)%61/60-.5)*rx*1.3,dy=((j*19+i*7)%43/42-.5)*ry*1.3;
      line(`M${x+dx-3} ${y+dy} q3 -3 7 -2`,j%3===0?'#e8dcb06c':'#385f4d38',1.2);}
  }
  for(let i=0;i<13;i++){const x=56+(i*29)%90,y=216+(i*7)%11;line(`M${x} ${y+8} q-3 -5 -2 -9`,p[i%4],1.5);}
  return canvas;
}
export function landscapePlant474(mode,i,j){
  const colors={home:[0xf3dfae,0xe5b9b1,0xece9d3],town:[0xcdbd9d,0xd8bdab,0xe6dfc4],forest:[0xc9d4a5,0xe2d6b5,0xb9c0d1],mountain:[0xe7e3ca,0xb7b2cb,0xd8be9c]};
  const seed=(Math.imul(i+1,1597334677)^Math.imul(j+7,3812015801))>>>0;
  return {dx:(seed%101/100-.5)*54,dy:((seed>>>8)%101/100-.5)*21,h:3+((seed>>>16)%7),color:(colors[mode]||colors.home)[(seed>>>24)%3],flower:j%5===0};
}
// Beta 4.7.5: shared clock, continuous color temperature and bounded local light.
const lightKeys475=[
  [0,.43,.00,.00,0x25375a,0xf1c899],[5,.38,.03,.06,0x354564,0xe3b19a],
  [6.5,.18,.13,.53,0x53637d,0xf2c78f],[8,.035,.045,.92,0x576c79,0xf9e4b8],
  [12,.015,.025,1,0x627a7c,0xffedc8],[16,.035,.055,.84,0x586779,0xf7d5a5],
  [18.5,.14,.21,.53,0x4e4d70,0xefaa81],[20,.40,.055,.04,0x2e3e63,0xd8a8b0],
  [24,.43,.00,.00,0x25375a,0xf1c899]
];
const clamp475=v=>Math.max(0,Math.min(1,v));
const smooth475=v=>{v=clamp475(v);return v*v*(3-2*v);};
const mix475=(a,b,t)=>a+(b-a)*t;
export function colorMix475(a,b,t){
  t=clamp475(t);let value=0;
  for(const shift of [16,8,0])value|=Math.round(mix475(a>>shift&255,b>>shift&255,t))<<shift;
  return value;
}
export function daylight475(hour,mode='home'){
  const h=Number.isFinite(hour)?((hour%24)+24)%24:12;
  const i=Math.max(0,lightKeys475.findIndex(k=>k[0]>h)-1),a=lightKeys475[i],b=lightKeys475[i+1];
  const u=smooth475((h-a[0])/(b[0]-a[0]));
  const shade=mix475(a[1],b[1],u),warm=mix475(a[2],b[2],u),sun=mix475(a[3],b[3],u);
  const night=1-smooth475((sun-.04)/.52),dawn=Math.max(0,1-Math.abs(h-6.5)/2.2),dusk=Math.max(0,1-Math.abs(h-18.5)/2.5);
  const room=indoor60(mode),cave=mode==='cave';
  return {shade:room?.04+shade*.37:cave?.035:shade,warm:room?warm*.26:cave?0:warm,sun,night,dawn,dusk,
    shadeColor:colorMix475(a[4],b[4],u),warmColor:colorMix475(a[5],b[5],u),
    shadowLength:.10+.42*Math.max(dawn,dusk),shadowDirection:h<12?1:-1};
}
export function weatherBlend475(prev,weather,dt,reduce=false){
  const k=reduce?1:1-Math.exp(-Math.max(0,Math.min(.1,Number.isFinite(dt)?dt:0))*2.3);
  return {rain:mix475(prev?.rain||0,weather==='rain'?1:0,k),mist:mix475(prev?.mist||0,weather==='mist'?1:0,k)};
}
export function windowBeam475(win,light){
  const wx=win.x+56,shift=light.shadowDirection*(30+75*light.shadowLength),end=wx+shift;
  return [{x:wx-38,y:157},{x:wx+38,y:157},{x:end+55,y:270},{x:end-55,y:270}];
}
export function rainPoint475(i,t,w,h){
  const mod=(v,n)=>((v%n)+n)%n;
  return {x:mod(i*137+t*36,w),y:mod(i*89+t*(i%2?280:200),h),length:i%2?15:8};
}
const furniture = ['flowers', 'bench', 'lamp'];
// Scenic background textures are not needed on the coast or in the house.
const remoteLand64=new Set(['rc2-town','rc2-forest','rc2-mountain','cave41','sea32','island33-fern','island33-amber','island33-moon'].map(coastalArt));
const land64=(mode,battle,party,island)=>coastalArt(battle?.adventure ? `room-${battle.adventure.kind}` : {home:'court39',coastfarm:'coastfarm-ground',bamboo:'wild-bamboo',lostruins:'wild-lostruins',hiddenbay:'wild-hiddenbay',yard60:'v60a3-yard-spring',interior:'rc2-interior',bedroom:'rc2-interior',kitchen60:'rc2-interior',town:'rc2-town',forest:'rc2-forest',mountain:'rc2-mountain',cave:'cave41',park:'party34-'+party,sea:'sea32',island:'island33-'+island,dungeon:'ruins',defense:'rampart'}[mode]);

export function createGame(readState, options = {}) {
  const host=globalThis.document?.getElementById('world');
  let pixelRatio=renderRatio476(window.devicePixelRatio||1,options.quality,host?.clientWidth||window.innerWidth,host?.clientHeight||window.innerHeight);
  const rendererType = options.renderer === 'canvas' ? Phaser.CANVAS : options.renderer === 'gpu' ? Phaser.AUTO : Phaser.CANVAS;
  class Isle extends Phaser.Scene {
    preload() {
      this.preloadStartR05=performance.now();this.load.on?.('progress',value=>options.onProgress?.(value));
      for (const key of new Set([...art.filter(k=>!['warden','warden-alt','mystic','mystic-alt','ranger30','world35-forest','world35-mountain','town32','cottage-interior31'].includes(k)).map(coastalArt),...interactionArt.map(k=>'rc1-'+k),'campfire39','eco48-rabbit','eco48-bird','eco48-firefly','eco48-snail','eco48-ore',...baseOutfits.map(k=>legacyIdle(dailyOutfit(k))),...graded.map(coastalArt),...worldArt.map(coastalArt),...immersiveArt.map(coastalArt),'v60-kitchen-counter',...['fish_stew','herb_salad','garden_stew','wheat_bread','tea','toast','coffee','cookie'].map(k=>'v60a6-'+k),'v60a3-swing-frame','v60a3-swing-seat',...['spring','summer','autumn','winter'].map(k=>'v60a3-yard-'+k),...['bed','path','fence','bench','swing','lamp','shell','stone'].map(k=>'v60a3-'+k),...['doublebed','nightstand','dresser','sideboard'].map(k=>'rc1-'+k),...['classic','rose','ocean','oak'].flatMap(c=>['rug','bed','sofa','table','doublebed','nightstand','dresser','sideboard'].map(k=>'v60-'+c+'-'+k+'-side')), ...['classic','rose','ocean','oak'].flatMap(c=>['doublebed','nightstand','dresser','sideboard'].map(k=>'v60-'+c+'-'+k)),...['rug','bed','sofa','table','plant','lamp','hearth','bookshelf'].map(k=>'v60-oak-'+k),...Object.entries({wall:['cream','sage','rose'],floor:['oak','white','walnut'],curtain:['linen','ocean','rose']}).flatMap(([part,values])=>values.map(v=>'v60-finish-'+part+'-'+v)),'v53-room-sage','v53-room-rose','v56-envelope','v58-shelf',...['butterfly','shell','stone','flower','leaf','fish','island-fern','island-amber','island-moon','story','toy'].map(k=>'v58-'+k),...['rose','ocean'].flatMap(c=>['sofa','rug','bed','table','lamp','bookshelf','hearth'].map(k=>'v58-'+c+'-'+k)),...['rose','ocean','lavender','honey'].flatMap(c=>['cat','dog','rabbit','fox'].flatMap(k=>['v58-pet-'+c+'-'+k,'v58-pet-'+c+'-'+k+'-sleep'])),...['sunset','garden','stars','picnic','fishing'].map(k=>'v57-base-'+k),...Array.from({length:10},(_,i)=>'v57-look-'+i),...['cat','dog','rabbit','fox'].flatMap(k=>['v54-pet-'+k,'v54-pet-'+k+'-sleep']),...['mint','rose','sand'].map(k=>'v54-nest-'+k),...['daisy','rose','lavender','tulip','sunflower','hydrangea','blush','moon'].flatMap(k=>['v55-flower-'+k,'v55-vase-'+k])])) if(!remoteLand64.has(key))this.load.image(key, `/art/v25/${key}.webp`);
      for (const key of outfits.map(dailyOutfit)) {
        this.load.spritesheet(walkSheet(key), `/art/v25/${walkSheet(key)}.webp`, {frameWidth:224,frameHeight:224});
        this.load.spritesheet(directionSheet(key), `/art/v25/${directionSheet(key)}.webp`, {frameWidth:224,frameHeight:224});
      }
      for (const key of outfits) this.load.spritesheet('v51-pair-'+key, `/art/v25/${'v51-pair-'+key}.webp`, {frameWidth:224,frameHeight:224});
      for(const key of [...appearanceOptions60.hair.flatMap(h=>['pants','skirt'].map(b=>'v60a4-base-'+h+'-'+b)),...['bow','beret','sunhat','glasses','scarf'].map(a=>'v60a4-accessory-'+a)].flatMap(k=>[k,k+'-preview']))this.load.image(key, `/art/v25/${key}.webp`);
      for (const key of [...furniture,'pillar']) this.load.svg(key, `/art/${key}.svg`);
    }

    create() {
      this.perfR05=createPerfR05();this.perfCountsR05={hits:0,misses:0,evictions:0,sceneChanges:0,idleReclaimed:0};this.reduceQueryR14=window.matchMedia('(prefers-reduced-motion: reduce)');this.lastSweepR14=0;this.startupMsR05=Math.max(0,performance.now()-this.preloadStartR05);
      this.land = this.add.image(0, 0, 'court').setDepth(-2000);
      this.groundDetail = this.add.graphics().setDepth(-1100);
      this.seasonGroundSoul=this.add.graphics().setDepth(-621);this.seasonStampSoul=null;
      this.breezeR04=this.add.graphics().setDepth(-619);this.airR04=this.add.graphics().setDepth(980);this.breezeTickR04=null;
      this.floor = this.add.graphics().setDepth(-1000);
      this.waterSurface = this.add.graphics().setDepth(-638);
      this.effects = this.add.graphics().setDepth(990);
      this.pairArms=this.add.graphics().setDepth(0);this.bike64=this.add.graphics().setDepth(0);
      this.markerLabels = this.add.graphics().setDepth(999);
      this.atmosphereLayer = this.add.graphics().setDepth(985);
      this.ambientShade=0;this.weatherOpacity=0;this.weather475=null;this.light475=null;
      this.entities = new Map();
      this.labels = new Map();
      this.motion = new Map();
      this.occlusion = new Map();
      this.traces=[];this.steps=new Map();this.lifeLayer=this.add.graphics().setDepth(-620);this.lightLayer=this.add.graphics().setDepth(-610);
      this.cameras.main.centerOn(600, 300 * pitch);
      this.game.canvas.setAttribute('aria-label', '伴屿游戏场景');
      const resize = () => {const host=document.getElementById('world');if(!host.clientWidth||!host.clientHeight)return;pixelRatio=renderRatio476(window.devicePixelRatio||1,options.quality,host.clientWidth,host.clientHeight);this.game.pixelRatio476=pixelRatio;const w=Math.round(host.clientWidth*pixelRatio),h=Math.round(host.clientHeight*pixelRatio);if(this.scale.gameSize.width!==w||this.scale.gameSize.height!==h)this.scale.resize(w,h);};
      const resetPerf=()=>this.perfR05.reset();document.addEventListener('visibilitychange',resetPerf);
      window.addEventListener('resize', resize);window.visualViewport?.addEventListener('resize',resize);document.addEventListener('fullscreenchange',resize);
      this.events.once('shutdown', () => {document.removeEventListener('visibilitychange',resetPerf);window.removeEventListener('resize', resize);window.visualViewport?.removeEventListener('resize',resize);document.removeEventListener('fullscreenchange',resize);});
      options.onReady?.();
    }

    performanceR05(){
      const stats=this.perfR05?.snapshot()||{samples:0,fps:0,p95Ms:0,updateMs:0,slowFrames:0};
      let generated=0;for(const cache of this.studio66?.values()||[])generated+=cache.size;
      return {...stats,...this.perfCountsR05,...textureBytesR14(this.textures),battleSheets:battleSheetsR14().filter(k=>this.textures.exists(k)).length,generated,entities:this.entities?.size||0,labels:this.labels?.size||0,startupMs:this.startupMsR05||0,scene:this.mode||'',quality:options.quality||'balanced',target:frameLimitR05(options.quality),limit:options.quality==='economy'?30:0,width:this.game.canvas.width,height:this.game.canvas.height};
    }
    appearanceCanvas(config,frame=null){
      if(!appearanceValid60(config))return null;
      const base='v60a4-base-'+config.hair+'-'+(config.bottom==='pants'?'pants':'skirt');
      if(!this.textures.exists(base))return null;
      const previewIndex=[24,29,34,55].indexOf(frame),hi=previewIndex>=0&&this.textures.exists(base+'-preview'),size=hi?224:appearanceFrame60,full=frame===null,canvas=document.createElement('canvas');canvas.width=canvas.height=full?appearanceAtlas60:size;
      const ctx=canvas.getContext('2d',{willReadFrequently:true}),sx=full?0:hi?previewIndex*size:(frame%8)*size,sy=full||hi?0:Math.floor(frame/8)*size,n=canvas.width;
      const draw=key=>{if(hi)key+='-preview';if(this.textures.exists(key))ctx.drawImage(this.textures.get(key).getSourceImage(),sx,sy,n,n,0,0,n,n);};
      draw(base);const im=ctx.getImageData(0,0,n,n),pixels=im.data;
      const hair=appearanceRGB60(appearanceColors60.hairColor[config.hairColor]),top=appearanceRGB60(appearanceColors60.topColor[config.topColor]),lower=config.bottom==='dress'?top:appearanceRGB60(appearanceColors60.bottomColor[config.bottomColor]);
      for(let i=0;i<pixels.length;i+=4){if(!pixels[i+3])continue;const r=pixels[i],g=pixels[i+1],b=pixels[i+2];let target=null,shade=1;
        const pos=i/4,x=Math.floor(((pos%n)%size)*112/size),y=Math.floor((Math.floor(pos/n)%size)*112/size);
        if(g>r+18&&g>b+18){target=top;shade=g/192;
          if(config.top==='sailor'&&Math.floor(y/4)%2===0)shade*=1.32;
          if(config.top==='sweater'&&x%4===0)shade*=.88;
          if(config.top==='cardigan'&&x>=55&&x<=56&&y>=65&&y<=86)shade*=.69;
        }else if(b>r+20&&b>g+20){target=hair;shade=b/180;}
        else if(r>g+22&&b>g+22&&Math.abs(r-b)<72){target=lower;shade=Math.max(r,b)/183;}
        if(target){for(let k=0;k<3;k++)pixels[i+k]=Math.round(Math.min(255,Math.max(0,target[k]*shade)));}
      }
      ctx.putImageData(im,0,0);
      if(config.accessory!=='none')draw('v60a4-accessory-'+config.accessory);
      if(config.head!=='none')draw('v60a4-accessory-'+config.head);
      return canvas;
    }
    appearanceTexture(config){
      if(!appearanceValid60(config))return null;
      const key='a4-look-'+Object.keys(appearanceOptions60).map(k=>config[k]).join('-');
      const cache=this.appearanceCache60||(this.appearanceCache60=new Map());
      if(this.textures.exists(key)){cache.delete(key);cache.set(key,true);return key;}
      if(cache.size>=8){
        const used=new Set([...this.entities.values()].map(s=>s.texture.key));
        for(const k of cache.keys()){if(cache.size<8)break;if(!used.has(k)){this.textures.remove(k);cache.delete(k);}}
        if(cache.size>=8)return null;
      }
      const canvas=this.appearanceCanvas(config);if(!canvas)return null;
      const tex=this.textures.addCanvas(key,canvas);if(!tex)return null;
      for(let i=0;i<57;i++)tex.add(i,0,(i%8)*appearanceFrame60,Math.floor(i/8)*appearanceFrame60,appearanceFrame60,appearanceFrame60);
      tex.refresh();cache.set(key,true);
      // Capacity checked before allocation; hidden sprites still retain texture references.
      return key;
    }

    studioCache66(kind,key,build,limit){
      this.studio66??=new Map();const cache=this.studio66.get(kind)||new Map();this.studio66.set(kind,cache);
      if(this.textures.exists(key)){if(this.perfCountsR05)this.perfCountsR05.hits++;cache.delete(key);cache.set(key,true);return this.textures.get(key);}
      if(this.perfCountsR05)this.perfCountsR05.misses++;
      if(cache.size>=limit){const used=new Set([...this.entities.values()].map(s=>s.texture.key));if(this.land?.texture?.key)used.add(this.land.texture.key);for(const old of cache.keys()){if(!used.has(old)){this.textures.remove(old);cache.delete(old);if(this.perfCountsR05)this.perfCountsR05.evictions++;break;}}}
      if(cache.size>=limit)return null;
      const tex=build();if(tex)cache.set(key,true);return tex;
    }
    wardrobe67(config,frame){return appearanceValid60(config)?studioPerson67(config,frame===29?'side':frame===34?'back':'front',null,frame===55,false):null;}
    room67(mode,finish,theme){
      const f=roomFinish473(finish,theme),key='room67-'+[mode,f.wall,f.floor,f.curtain,'r04'].join('-');
      return this.studioCache66('room67',key,()=>this.textures.addCanvas(key,studioRoom67(mode,finish,theme,true)),3)?key:null;
    }
    personConfig472(profile,outfit){
      const classic=['short','long','short','bob','short','long','bob','short','bun','long'];const i=Math.max(0,outfits.indexOf(outfit));
      return profile?.appearance60?.active&&appearanceValid60(profile.appearance60.config)?profile.appearance60.config:{hair:classic[i],hairColor:['chestnut','ink','honey','chestnut'][i%4],top:['cardigan','sweater','sailor'][i%3],topColor:['mint','lavender','cream','rose','ocean','ochre'][i%6],bottom:i%2?'skirt':'pants',bottomColor:i%2?'cream':'denim',head:'none',accessory:'none'};
    }
    person67(profile,outfit,direction,step,seated,blink,contactSide=0,action='idle',clothWind=0){
      const config=this.personConfig472(profile,outfit);
      const key='person67-472-r04-'+Object.keys(appearanceOptions60).map(k=>config[k]).join('-')+(contactSide?'-contact'+contactSide:'')+(action==='idle'?'':'-'+action)+(clothWind?'-wind'+clothWind:'')+'-'+direction+'-'+step+'-'+Number(seated)+'-'+Number(blink);
      return this.studioCache66('person67',key,()=>this.textures.addCanvas(key,studioPerson67(config,direction,step,seated,blink,contactSide,action,clothWind)),80)?key:null;
    }
    prop67(item,style,side,asset){
      if(side||!['sofa','table','rug','bookshelf','plant','lamp'].includes(item))return null;
      const frame=this.textures.getFrame(asset);if(!frame)return null;
      const key='prop67-'+item+'-'+style+'-'+frame.width+'-'+frame.height+'-473';
      return this.studioCache66('prop67',key,()=>this.textures.addCanvas(key,studioFurniture67(item,style,side,frame.width,frame.height)),20)?key:null;
    }
    portrait66(asset,frame,seated){
      const source=this.textures.get(asset)?.get(frame);if(!source?.source?.image||source.cutWidth!==source.cutHeight||!source.cutWidth)return null;
      const size=source.cutWidth,key='portrait66-'+asset+'-'+source.name+'-'+Number(seated);
      const tex=this.studioCache66('portrait',key,()=>{
        const canvas=document.createElement('canvas');canvas.width=canvas.height=size;const ctx=canvas.getContext('2d');
        // Sample one complete destination row at a time; integer row boundaries avoid alpha seams.
        const split=seated?.68:.54,target=seated?.63:.48,top=seated?.075:.105;
        for(let y=Math.ceil(top*size);y<size;y++){
          const v=(y+.5)/size,sy=v<=target?split*(v-top)/(target-top):split+(1-split)*(v-target)/(1-target);
          const [,w]=portraitRow66(sy,seated);
          ctx.drawImage(source.source.image,source.cutX,source.cutY+Math.max(0,Math.min(size-1,sy*size-.5)),size,1,(1-w)*size/2,y,size*w,1);
        }
        const t=this.textures.addCanvas(key,canvas);if(t&&source.name!=='__BASE')t.add(source.name,0,0,0,size,size);t?.refresh();return t;
      },72);
      return tex?{asset:key,frame:source.name==='__BASE'?undefined:source.name}:null;
    }
    furniture66(asset){
      const source=this.textures.get(asset)?.get();if(!source?.source?.image||!source.cutWidth||!source.cutHeight)return asset;
      const key='material66-'+asset,tex=this.studioCache66('material',key,()=>{
        const canvas=document.createElement('canvas'),w=canvas.width=source.cutWidth,h=canvas.height=source.cutHeight;
        const ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.drawImage(source.source.image,source.cutX,source.cutY,w,h,0,0,w,h);
        const im=ctx.getImageData(0,0,w,h),d=im.data;
        for(let i=0;i<d.length;i+=4){if(d[i+3]<30)continue;const px=i/4,[r,g,b]=materialPixel66(d[i],d[i+1],d[i+2],px%w,Math.floor(px/w));d[i]=r;d[i+1]=g;d[i+2]=b;}
        ctx.putImageData(im,0,0);return this.textures.addCanvas(key,canvas);
      },32);return tex?key:asset;
    }

    landscape474(mode,asset){
      if(!landscapeModes474.has(mode))return asset;
      const f=this.textures.get(asset)?.get();if(!f?.source?.image||!f.cutWidth||!f.cutHeight)return asset;
      const key='land474-'+mode+'-'+asset;
      const tex=this.studioCache66('land474',key,()=>this.textures.addCanvas(key,studioLandscape474(f.source.image,mode,f.cutX,f.cutY,f.cutWidth,f.cutHeight)),4);
      return tex?key:asset;
    }
    nature474(asset){
      if(!landscapeModes474.has(this.mode)||!['rc4-grove','rc5-pillar','rc4-cottage','rc4-lodge'].includes(asset))return asset;
      const f=this.textures.get(asset)?.get();if(!f?.source?.image||!f.cutWidth||!f.cutHeight)return asset;
      const key='nature474-'+this.mode+'-'+asset;
      const tex=this.studioCache66('nature474',key,()=>this.textures.addCanvas(key,
        asset==='rc4-grove'||asset==='rc5-pillar'?studioNature474(asset==='rc4-grove'?'tree':'rock',this.mode,f.cutWidth,f.cutHeight):studioLandscape474(f.source.image,this.mode,f.cutX,f.cutY,f.cutWidth,f.cutHeight)),16);
      return tex?key:asset;
    }
    sprite(id, asset, x, y, height, pose = {}) {
      asset=this.nature474(legacyIdle(coastalArt(asset)));
      let sprite = this.entities.get(id);
      if (!sprite) {
        sprite = this.add.image(0, 0, asset).setOrigin(.5, .98);
        this.entities.set(id, sprite);
      }
      if (sprite.texture.key !== asset || pose.frame !== undefined && sprite.frame.name !== pose.frame) {
        sprite.setTexture(asset, pose.frame);
      }
      const depth = pose.depth ?? y;
      if (sprite.depth !== depth) sprite.setDepth(depth);
      applySpriteR05(sprite,x+(pose.x||0),y*pitch-(pose.lift||0),pose.width??height*sprite.width/sprite.height,height*(pose.stretch||1),!!pose.flip,pose.angle||0,pose.alpha??1);
    }

    label(id, text, x, y, color = '#fff1d3', size = 12) {
      if(this.viewR03)return;
      let label = this.labels.get(id);
      if (!label) {
        label = this.add.text(0, 0, '', {fontFamily: 'system-ui, sans-serif', fontStyle: 'normal',
          stroke: '#202c28', strokeThickness: 2, resolution: 2}).setDepth(1000).setOrigin(.5, .5);
        this.labels.set(id, label);
      }
      if (label.text !== text) label.setText(text);
      if (label.style.color !== color) label.setColor(color);
      if (label.style.fontSize !== `${size}px`) label.setFontSize(size);
      const scale=labelScaleR03(size,this.cameras.main.zoom,pixelRatio,id.startsWith('rc1-label-'));if(Math.abs(label.scaleX-scale)>1e-6)label.setScale(scale);
      if(!label.visible)label.setVisible(true);if(label.x!==x||label.y!==y)label.setPosition(x,y);
    }

    ambientBubble(id,lines,x,y,now,offset=0,scheduled=false){
      // Quiet mode is on by default; one nearby bubble must still be visible.
      if(this.viewR03||!this.viewer||Math.hypot(this.viewer.x-x,this.viewer.y-y)>220)return;
      const cycle=Math.floor((now+offset)/37),phase=(now+offset)%37;
      if((!scheduled&&phase>3.7)||this.ambientBubbleShown)return;
      this.ambientBubbleShown=true;
      const key='ambient-speech-'+id;
      this.label(key,lines[((cycle%lines.length)+lines.length)%lines.length],x,y*pitch-100,'#3d5045',12);
      const bubble=this.labels.get(key);if(bubble){
        if(!bubble.getData('speech-style')){bubble.setData('speech-style',true);bubble.setStroke('#f9f0d9',0);bubble.setBackgroundColor('#f9f0d9');bubble.setPadding(8,5,8,5);}
        bubble.setDepth(1100);
        // Position in the visible camera rectangle, including rotated mobile HUD.
        const cam=this.cameras.main,cx=cam.midPoint.x,cy=cam.midPoint.y,kx=cam.zoom/cam.width,ky=cam.zoom/cam.height;
        const b=bubble.getBounds(),hw=b.width*kx/2,hh=b.height*ky/2,px=(x-cx)*kx+.5,py=(y*pitch-100-cy)*ky+.5;
        const margin=.012,clamp=(v,h)=>Math.max(h+margin,Math.min(1-h-margin,v));
        const clear=(u,v)=>u-hw>=margin-.0001&&u+hw<=1-margin+.0001&&v-hh>=margin-.0001&&v+hh<=1-margin+.0001&&!(this.speechHud||[]).some(([l,t,r,b])=>u+hw+.008>l&&u-hw-.008<r&&v+hh+.008>t&&v-hh-.008<b);
        const candidates=[[px,py],[px,py+hh*2.6],[px,py+hh*4.2],[px-hw*1.5,py],[px+hw*1.5,py]];
        for(const dy of [0,hh*2.6,hh*4.2,-hh*2.4,hh*6])for(const dx of [-hw*2.6,hw*2.6,-hw*4.2,hw*4.2])candidates.push([px+dx,py+dy]);
        let pos=candidates.map(([u,v])=>[clamp(u,hw),clamp(v,hh)]).filter(([u,v])=>clear(u,v)).sort((a,b)=>Math.hypot((a[0]-px)*cam.width,(a[1]-py)*cam.height)-Math.hypot((b[0]-px)*cam.width,(b[1]-py)*cam.height))[0];
        if(!pos)pos=speechFallbackPosition(px,py,hw,hh,cam.width,cam.height,this.speechHud||[]);
        if(!pos||px<-.05||px>1.05||py<-.15||py>1.05){bubble.setVisible(false);this.ambientBubbleShown=false;return;}
        bubble.setPosition(cx+(pos[0]-.5)/kx,cy+(pos[1]-.5)/ky);
        const box=bubble.getBounds(),g=this.effects,headY=y*pitch-68;
        const tx=Math.max(box.left+7,Math.min(box.right-7,x)),bottom=headY>=box.centerY,ty=bottom?box.bottom:box.top;
        g.fillStyle(0xf9f0d9,1).fillTriangle(tx-5,ty,tx+5,ty,tx+(x<tx?-3:x>tx?3:0),ty+(bottom?7:-7));
      }
    }

    landmark(id, name, x, y, kind, opts = {}) {
      const {size=47, dx=0, dy=0, lift=0, muted=false, sign=false, badge=false, focus=true, labelLift=0}=opts;
      const distance=this.viewer?Math.hypot(this.viewer.x-x,this.viewer.y-y):Infinity;
      const target=this.interaction?.point;
      const active=focus&&!!target&&Math.hypot(x-target[0],y-target[1])<8;
      // Tiny local accent, not a gameplay hitbox; props have no collision or input handlers.
      const opacity=muted?.48:badge&&!active?.72:1;
      const calm=this.quiet64&&!['dungeon','defense','park'].includes(this.mode);
      this.landmarkHits?.push({id,x,y,sx:x+dx,sy:(y+dy)*pitch-lift,size,muted:muted||!focus});
      if(!this.viewR03&&(!calm||active||distance<150))this.sprite('rc1-'+id,'rc1-'+kind,x+dx,y+dy,size,{width:size,depth:y+2,lift:lift+(active&&!this.reducedMotion&&badge?Math.sin(this.markerTime*3)*1.6:0),alpha:opacity});
      if(active&&!this.viewR03){
        const g=this.floor,py=y*pitch;
        g.fillStyle(0xd5f5d3,.13).fillEllipse(x,py,42,17);
        g.lineStyle(2,0xcdf6da,.88).lineBetween(x-10,py+9,x-4,py+12).lineBetween(x-4,py+12,x+4,py+12).lineBetween(x+4,py+12,x+10,py+9);
      }
      if(!this.viewR03&&!this.pairFocus&&(active||(sign&&distance<(calm?105:kind==='npc'?135:175))||(!focus&&distance<90))){
        const labelId='rc1-label-'+id;
        const text=active?this.interaction.label:name;
        this.label(labelId,text,x+dx,y*pitch+dy*pitch-lift-size-7-labelLift,active?'#fff9e9':'#e3f3e8',active?13:11);
        const label=this.labels.get(labelId);
        if(!label.rc1Styled){label.setPadding(7,4,7,4).setStroke('#152b28',0);label.rc1Styled=true;}
        if(kind==='npc'&&!active&&[...this.labels].some(([key,l])=>key.startsWith('traveler-')&&l.visible&&nameplateLift(label.getBounds(),l.getBounds(),3)>0)){label.setVisible(false);return;}
        const w=label.displayWidth,h=label.displayHeight,g=this.markerLabels;g.fillStyle(0x142a32,.22).fillRoundedRect(label.x-w/2+1,label.y-h/2+3,w,h,7);g.fillStyle(active?0x294a4b:0x304b4d,.96).fillRoundedRect(label.x-w/2,label.y-h/2,w,h,7);g.lineStyle(1,active?0xd0eacb:0x9cb9b5,active?.85:.35).strokeRoundedRect(label.x-w/2,label.y-h/2,w,h,7);
      }
    }
    gateKind(to){return ({home:'home',yard60:'plant',coastfarm:'plant',interior:'home',bedroom:'home',kitchen60:'kitchen',town:'town',park:'park',cave:'cave',forest:'trail',mountain:'mountain'})[to]||'flag';}

    shadow(x, y, width) {
      const py=y*pitch;
      const light=this.light475;
      if(width>=38&&light&&!indoor60(this.mode)&&this.mode!=='cave'&&light.sun>.05){
        const distance=width*light.shadowLength*light.shadowDirection;
        for(let i=4;i>=1;i--)this.floor.fillStyle(0x354a43,.035*light.sun).fillEllipse(x+distance,py+width*.10,width*(.85+i*.12+light.shadowLength),width*(.22+i*.08));
      }
      for(let i=4;i>=1;i--)this.floor.fillStyle(0x18271e,.075).fillEllipse(x+3,py,width*(.62+i*.13),width*(.15+i*.06));
    }

    ring(x, y, radius, color, opacity, line = 2) {
      this.floor.lineStyle(line, color, opacity).strokeEllipse(x, y * pitch, radius * 2, radius * 2 * pitch, 48);
    }

    smoothed(key, target, dt, local=false) {
      let v = this.motion.get(key);
      const snap = false;
      if (!v || snap || Math.hypot(target.x - v.x, target.y - v.y) > 210) {
        v = {...target, flip: v?.flip ?? (target.id === 1), moving: false, stride: 0, pace:0, direction:v?.direction||'front'};
        this.motion.set(key, v);
      }
      const dx = target.x - v.x, dy = target.y - v.y;
      const amount = 1 - Math.exp(-dt * (local?28:16));
      const gap = Math.hypot(dx, dy);
      const speed=gap*amount/Math.max(dt,.001);
      v.pace+=(Math.min(1,speed/140)-v.pace)*(1-Math.exp(-dt*13));
      // Use rendered displacement, not the decaying pace or stale input direction.
      v.moving = movementActive63(v.moving,gap,speed);
      if(v.moving){v.stride=(v.stride+gap*amount)%9600;
        v.direction=directionFor(dx,dy,v.direction);if(v.direction==='side'&&Math.abs(dx)>.1)v.flip=dx<0;
      }
      v.x += gap<.65?dx:dx*amount;
      v.y += gap<.65?dy:dy*amount;
      v.shield = target.shield;
      return v;
    }

    ensureLand64(key,ms){
      if(key==='coastfarm-ground'&&!this.textures.exists(key))this.createCoastFarmArt();
      if(['wild-bamboo','wild-lostruins','wild-hiddenbay'].includes(key)&&!this.textures.exists(key))this.createWildArt(key);
      if(!remoteLand64.has(key)||this.textures.exists(key)){options.onSceneLoading?.(false);return true;}
      this.loadingLandKey64=key;
      this.attemptLand64??={};
      const attempts=this.attemptLand64[key]||0,failed=attempts>=3&&!this.pendingLand64;
      options.onSceneLoading?.(true,failed);
      if(failed||this.pendingLand64||ms<(this.retryLand64?.[key]||0))return false;
      this.pendingLand64=key;this.attemptLand64[key]=attempts+1;
      this.load.once('complete',()=>{this.pendingLand64=null;if(!this.textures.exists(key)){this.retryLand64??={};this.retryLand64[key]=ms+3000;}});
      this.load.image(key, `/art/v25/${key}.webp`);this.load.start();return false;
    }

    ensureBattleR14(ms){
      const keys=battleSheetsR14().filter(key=>!this.textures.exists(key));
      if(!keys.length)return true;
      const key='battle-r14';this.loadingLandKey64=key;this.attemptLand64??={};
      const attempts=this.attemptLand64[key]||0,failed=attempts>=3&&!this.pendingLand64;
      options.onSceneLoading?.(true,failed);
      if(failed||this.pendingLand64||ms<(this.retryLand64?.[key]||0))return false;
      this.pendingLand64=key;this.attemptLand64[key]=attempts+1;
      this.load.once('complete',()=>{this.pendingLand64=null;if(battleSheetsR14().some(k=>!this.textures.exists(k))){this.retryLand64??={};this.retryLand64[key]=ms+3000;}});
      for(const asset of keys)this.load.spritesheet(asset,`/art/v25/${asset}.webp`,{frameWidth:224,frameHeight:224});
      this.load.start();return false;
    }

    retryScenic64(){const key=this.loadingLandKey64;if(!key||this.pendingLand64)return;if(this.attemptLand64)this.attemptLand64[key]=0;if(this.retryLand64)this.retryLand64[key]=0;}

    update(ms, elapsed) {
      const {state, id, now, guideGarden, input, snapshotAge, nav, interaction, tap, tapMode, quiet, scenicView, viewZoom, viewAnchor,speechHud,defenseRightInset} = readState();
      if(!state){this.perfR05?.reset();this.retryScenic64();options.onSceneLoading?.(false);return;}this.quiet64=!!quiet;this.viewR03=!!scenicView&&!state.combat&&!state.party;
      let switched=false;
      const battle = state?.combat, mode = battle?.mode || (state?.players.find(p=>p.id===id)?.scene || 'home');
      const t = ms / 1000, dt = Math.min(elapsed / 1000, .05);
      const island=state?.exploration?.voyage?.island||'fern';const partyMode=state?.party?.mode||'park';const sceneKey=mode+':'+(mode==='park'?partyMode:'')+':' +(battle?.adventure?.index??(mode==='island'?island:'classic'));
      const startedR05=performance.now();const land=land64(mode,battle,partyMode,island);if(battle&&!this.ensureBattleR14(ms)){this.perfR05?.reset();return;}if(!this.ensureLand64(land,ms)){this.perfR05?.reset();return;}
      if (sceneKey !== this.sceneKey) {
        switched=true;if(this.perfCountsR05)this.perfCountsR05.sceneChanges++;
        if(this.sceneKey&&!(this.reduceQueryR14?.matches??false)){const transition={interior:[520,105,77,51],forest:[580,36,63,44],mountain:[540,72,85,87],cave:[720,19,29,43],sea:[650,38,91,104],island:[620,46,92,91],town:[510,92,85,62],park:[480,74,102,79]}[mode]||[340,23,40,38];this.cameras.main.resetFX();if(tapMode)transition[0]=Math.min(transition[0],280);this.cameras.main.fadeIn(...transition);}
        this.sceneKey=sceneKey;
        this.mode = mode;
        for(const item of this.entities.values())item.destroy();for(const item of this.labels.values())item.destroy();
        this.entities.clear();
        this.labels.clear();
        this.motion.clear();
        this.occlusion.clear();
        this.traces=[];this.steps.clear();
        this.land.setTexture(!battle?this.landscape474(mode,land):land);
        this.land.clearTint();this.seasonGroundSoul.clear();this.seasonStampSoul=null;
        if (battle) this.land.setPosition(500, 293 * pitch).setDisplaySize(1140, 937 * pitch);
        else if(['interior','bedroom','kitchen60','town','sea','island','park','forest','mountain','cave','yard60','coastfarm','bamboo','lostruins','hiddenbay'].includes(mode))this.land.setPosition(600,300*pitch).setDisplaySize(1000,600*pitch);
        else this.land.setPosition(600, 277 * pitch).setDisplaySize(1370, 1080 * pitch);
        this.drawGroundDetail(mode);this.breezeTickR04=null;this.breezeR04.clear();this.airR04.clear();
        this.ambientShade=0;this.weatherOpacity=0;this.weather475=null;this.light475=null;
      }
      if(indoor60(mode)){const theme=annex60(mode)?state?.world?.house60?.rooms?.[mode]?.theme:state?.world?.home53?.theme;const key=this.room67(mode,this.finishes60(state,mode),theme)||(['sage','rose'].includes(theme)?'v53-room-'+theme:coastalArt('rc2-interior'));if(this.land.texture.key!==key)this.land.setTexture(key).setDisplaySize(1000,600*pitch);}
      if(mode==='yard60'){const key='v60a3-yard-'+(state?.world?.yard60?.season||'spring');if(this.land.texture.key!==key)this.land.setTexture(key).setDisplaySize(1000,600*pitch);}
      this.landmarkHits=[];
      this.floor.clear();
      this.waterSurface.clear();
      this.lifeLayer.clear();
      this.lightLayer.clear();
      this.effects.clear();this.bike64.clear();
      this.markerLabels.clear();
      this.atmosphereLayer.clear();
      for(const item of this.entities.values())if(item.visible)item.setVisible(false);
      for(const item of this.labels.values())if(item.visible)item.setVisible(false);this.ambientBubbleShown=false;
      if(indoor60(mode)&&!this.land.texture.key.startsWith('room67-'))this.drawFinishes60(state,mode);
      const actors = battle ? Object.values(battle.actors) : (state?.players || []).filter(p=>(p.scene||'home')===mode);
      const me = actors.find(actor => actor.id === id);
      const date=!battle&&state?.dates57?.active?.scene===mode&&actors.length===(state.dates57.active.solo?1:2)?state.dates57.active:null;
      const sharedSeat=!battle&&sharedActivity63(actors,mode,now);
      const sharedUmbrella=!battle&&state?.atmosphere?.weather==='rain'&&actors.length===2&&actors.every(a=>a.umbrella)&&Math.hypot(actors[0].x-actors[1].x,actors[0].y-actors[1].y)<=62&&['home','town','forest','mountain','island','park','yard60'].includes(mode);
      this.bedPieces63=indoor60(mode)?(annex60(mode)?state?.world?.house60?.rooms?.[mode]?.furniture:state?.world?.interior)||[]:[];
      this.viewer=me;this.speechHud=speechHud||[];this.worldHour=state?.atmosphere?.hour??12;this.light475=daylight475(this.worldHour,mode);this.interaction=interaction;this.markerTime=t;this.reducedMotion=this.reduceQueryR14?.matches??false;this.motionR04=motionBudgetR04(options.quality,this.reducedMotion);this.weatherR04=state?.atmosphere?.weather||'clear';
      const camera = this.cameras.main;
      this.pairFocus=!battle&&actors.length===2&&(date||socialModes64.slice(1).includes(state?.bond?.mode)&&state.bond.scene===mode)&&!this.reducedMotion&&Math.hypot(actors[0].x-actors[1].x,actors[0].y-actors[1].y)<160;
      const width = camera.width / pixelRatio, height = camera.height / pixelRatio;
      const compact = width < 760;
      const scenicRegion = !battle && ['forest','mountain','cave','coastfarm','bamboo','lostruins','hiddenbay'].includes(mode);
      // Larger, player-following camera in the scenic regions; no change to simulation coordinates.
      let zoom = scenicRegion ? (compact ? Phaser.Math.Clamp(width / 350, .95, 1.35) : Math.max(width / 1000,height / (600*pitch))) : compact ? Phaser.Math.Clamp(width / (battle?440:470), .76, battle?1.13:1.08) :
        mode==='yard60'?Math.min(width/1030,height/470):indoor60(mode) ? Math.min(width / 1010, height / 560) : mode==='town' ? Math.min(width / 1080, height / 600) :
        Math.min(width / (battle ? 1080 : 1230), height / 690);
      let focusX = (compact || scenicRegion) && me ? me.x : battle ? 500 : 600;
      let focusY = ((compact || scenicRegion) && me ? me.y - (battle?32:24) : battle ? 300 : 287) * pitch;
      if(!battle&&!tapMode&&!compact&&indoor60(mode)){const f=indoorFrameR02(width,height);zoom=f.zoom;focusX=f.x;focusY=f.y;}
      if(scenicRegion){const hw=width/zoom/2,hh=height/zoom/2;focusX=hw<500?Phaser.Math.Clamp(focusX,100+hw,1100-hw):600;focusY=hh<300*pitch?Phaser.Math.Clamp(focusY,hh,600*pitch-hh):300*pitch;}
      // A small cinematic close-up for stationary paired actions only. The camera
      // returns to its normal framing on cancel/scene change; no gameplay positions move.
      const manualZoom=!battle&&!state.party&&!state.activity&&!state.race?clampViewZoomR07(viewZoom??1):1;
      const anchoredManual=!battle&&!state.party&&!state.activity&&!state.race&&!!viewAnchor;
      if(manualZoom!==1||anchoredManual)this.pairFocus=false;
      this.pairZoom=switched||manualZoom!==1||anchoredManual?0:(this.pairZoom||0);
      this.pairZoom=this.reducedMotion?0:Phaser.Math.Linear(this.pairZoom,this.pairFocus?1:0,1-Math.exp(-dt*6));
      if(this.pairFocus){const [a,b]=actors;this.cinema476=cinemaFrame476(a,b,width,height,zoom,{x:this.land.x,y:this.land.y,w:this.land.displayWidth,h:this.land.displayHeight});}
      if(switched&&!this.pairFocus)this.cinema476=null;
      if(this.pairZoom>.002&&this.cinema476){const f=this.pairZoom,frame=this.cinema476;zoom=Phaser.Math.Linear(zoom,frame.zoom,f);focusX=Phaser.Math.Linear(focusX,frame.x,f);focusY=Phaser.Math.Linear(focusY,frame.y,f);}
      // Portrait view covers the actual scene rather than leaving opaque bars around a short map.
      // Keep authoritative coordinates unchanged. Touch layouts cover the canvas in either orientation.
      if(tapMode||compact&&height>width){
        const bw=this.land.displayWidth,bh=this.land.displayHeight;
        zoom=Math.max(zoom,width/bw,height/bh);
        const hw=width/zoom/2,hh=height/zoom/2;
        focusX=Phaser.Math.Clamp(focusX,this.land.x-bw/2+hw,this.land.x+bw/2-hw);
        focusY=Phaser.Math.Clamp(focusY,this.land.y-bh/2+hh,this.land.y+bh/2-hh);
      }
      const manual=manualZoom!==1||anchoredManual,landBounds={x:this.land.x,y:this.land.y,w:this.land.displayWidth,h:this.land.displayHeight};
      if(manual){
        zoom=Math.max(.1,zoom*manualZoom);
        if(anchoredManual){const f=anchoredCenterR09(viewAnchor,width,height,zoom);focusX=f.x;focusY=f.y;}
        const f=cameraBoundsR07(focusX,focusY,width,height,zoom,landBounds);focusX=f.x;focusY=f.y;
      }
      // Mobile defense only: frame the actual crystal and actors away from the fixed right-hand HUD.
      // Reserve the expanded 148px facility panel too, so opening it does not jump the camera.
      // All server/world positions and the full-size canvas remain unchanged.
      const defenseFrame=tapMode&&battle?.mode==='defense';
      if(defenseFrame){
        const main=Math.max(60,Math.min(82,height*.20)),side=Math.max(44,Math.min(60,height*.145));
        const pitchPx=Math.max(main,(main+side)/2+8),right=Math.max(8,defenseRightInset||0);
        const panelLeft=width-right-3*pitchPx-6-148;
        const points=actors.filter(a=>Number.isFinite(a.x)&&Number.isFinite(a.y));
        const minX=Math.min(500,...points.map(a=>a.x)),maxX=Math.max(500,...points.map(a=>a.x));
        const minY=Math.min(520*pitch,...points.map(a=>a.y*pitch)),maxY=Math.max(520*pitch,...points.map(a=>a.y*pitch));
        zoom=Math.min(zoom,width/830,height/420,(height*.66)/Math.max(80,maxY-minY+80));
        // The ring reaches 41 world units; 46 includes a conservative visible margin.
        const targetX=Math.max(width*.18,Math.min(width*.43,panelLeft-10-46*zoom));
        zoom=Math.max(.18,Math.min(zoom,(targetX-28)/Math.max(1,500-minX),(width-targetX-28)/Math.max(1,maxX-500)));
        focusX=500+(width/2-targetX)/zoom;
        focusY=(minY+maxY)/2-height*.07/zoom;
      }
      const follow = switched||manual&&viewAnchor||defenseFrame ? 1 : 1 - Math.exp(-dt * 8);
      let cx=Phaser.Math.Linear(camera.midPoint.x,focusX,follow),cy=Phaser.Math.Linear(camera.midPoint.y,focusY,follow);
      if(!defenseFrame&&(manual||tapMode||compact&&height>width)){const f=cameraBoundsR07(cx,cy,width,height,zoom,landBounds);cx=f.x;cy=f.y;}
      camera.setZoom(zoom * pixelRatio).centerOn(cx,cy);

      if (battle) this.drawBattle(battle, now, t, dt, id);
      else if(mode==='interior')this.drawInterior(state,now,t);
      else if(annex60(mode))this.drawAnnex60(state,mode);
      else if(mode==='park')this.drawPark(state,now,t,id);
      else if(mode==='town')this.drawTown(state,now,t);
      else if(mode==='sea')this.drawSea(state,now,t);
      else if(mode==='island')this.drawIsland(state,now,t,island);
      else if(['forest','mountain','cave'].includes(mode))this.drawRegion(state,mode,t);
      else if(mode==='yard60')this.drawYard60(state,now,t);
      else if(mode==='coastfarm')this.drawCoastFarm(state,now,t);
      else if(['bamboo','lostruins','hiddenbay'].includes(mode))this.drawWildJourney(state,mode,t);
      else this.drawHome(state, now, t, guideGarden);
      if(!battle&&!state?.party&&state?.collections58)this.drawCollection58(state,mode);
      if(!battle&&!state?.party&&state?.navigation){this.drawGates(state,mode,t);if(nav?.point&&me)this.drawNavigation(me,nav,t);}
      if(tap?.point&&me){const [x,y]=tap.point,g=this.floor;g.lineStyle(1.5,0xe3f4d4,.8).strokeEllipse(x,y*pitch,23,10);g.fillStyle(0xe3f4d4,.32).fillEllipse(x,y*pitch,10,5);let prev=[me.x,me.y];for(const p of tap.route||[]){const d=Math.hypot(p[0]-prev[0],p[1]-prev[1]);for(let i=18;i<d;i+=24)g.fillStyle(0xe4f4d6,.56).fillCircle(prev[0]+(p[0]-prev[0])*i/d,(prev[1]+(p[1]-prev[1])*i/d)*pitch,1.8);prev=p;}if(tap.label)this.label('tap-target',tap.label,x,y*pitch-28,'#e9f9e6',11);}
      const pairBond=!battle&&socialModes64.includes(state?.bond?.mode)&&state.bond.scene===mode&&actors.length===2?state.bond:null;
      const pairViews=pairBond?actors.map(a=>this.smoothed('traveler-'+a.id,a,dt,false)):null;
      const handBond=pairBond?.mode==='hand'?pairBond:null;
      const handViews=handBond?pairViews:null;
      const handLeader=handBond?Math.max(0,actors.findIndex(a=>a.id===handBond.leader)):0;
      const handMotion=handViews?{moving:handViews.some(v=>v.moving),direction:handViews[handLeader].direction,flip:handViews[handLeader].flip}:null;
      const rideBond=!battle&&state?.bond?.mode==='ride'&&state.bond.scene===mode&&actors.length===(state.bond.solo?1:2)?state.bond:null;
      const rideViews=rideBond?actors.map(a=>this.smoothed('traveler-'+a.id,a,dt,false)):null;
      for (const actor of actors) {
        const profile = state.players.find(player => player.id === actor.id);
        const own=actor.id===id;
        // Bounded visual prediction only; authority and attacks still use the server.
        let shown=own&&battle&&battle.phase==='playing'&&!battle.pausedAt&&actor.hp>0&&actor.dashUntil<=now ? this.predict(actor,battle,input,snapshotAge,now):actor;
        if(own&&!battle&&!state.party&&!state.bond&&!actor.scenic&&!actor.lifePose&&!date&&mode!=='sea'&&state.navigation?.geometry?.[mode]&&!state.navigation.busy)shown=this.predictWalk(actor,state.navigation.geometry[mode],input,snapshotAge);
        const riding=!!rideBond;
        if(mode==='sea'){if(actor.id===state.bond?.leader)this.sprite('boat','boat32',actor.x+11,actor.y+13,82,{width:124,depth:actor.y-1});}
        if(mode==='park'&&state.party?.mode==='race'){this.shadow(actor.x,actor.y,64);this.sprite('kart-'+actor.id,'life-wagon',actor.x,actor.y+8,45,{width:76,depth:actor.y-1});}
        if(mode==='park'&&state.party?.mode==='kitchen'&&state.party.held?.[String(actor.id)]){const held=state.party.held[String(actor.id)];this.sprite('held-'+actor.id,'crop32-'+held.food,actor.x+25,actor.y-18,28,{width:25,depth:actor.y+2});}
        const social=!battle&&socialModes64.includes(state?.bond?.mode)&&state.bond.scene===mode&&actors.length===2?state.bond:null;const other=actors.find(q=>q.id!==actor.id);const otherView=pairViews?.[actors.indexOf(other)]||other;const pose={...shown,...(date?{...(date.key==='kite'?{}:{lifePose:{scene:mode,kind:date.key==='picnic'?'eat':'sit',until:null,item:null}}),datePose:date.key}:{}),social,sharedSeat:sharedSeat||!!date,sharedUmbrella,partnerX:otherView?.x,partnerY:otherView?.y,visualMotion:pairViews?.[actors.indexOf(actor)],handMotion,scenic:!battle&&actor.scenic===mode};this.drawTraveler(mode==='sea'?{...pose,y:pose.y-10,aboard:true}:riding?{...pose,aboard:true,lifePose:{scene:mode,kind:'sit',item:null,until:null},visualMotion:{...rideViews[actors.indexOf(actor)],y:rideViews[actors.indexOf(actor)].y-29/pitch}}:mode==='park'&&state.party?.mode==='race'?{...pose,aboard:true}:pose, profile, own, now, t, dt, !!battle);
      }
      // Only actual text overlap moves the partner name; own name stays anchored.
      const ownLabel=this.labels.get('traveler-'+id);
      if(ownLabel?.visible)for(const actor of actors){
        if(actor.id===id)continue;
        const otherLabel=this.labels.get('traveler-'+actor.id);
        if(!otherLabel?.visible)continue;
        const lift=nameplateLift(otherLabel.getBounds(),ownLabel.getBounds(),4);
        if(lift>0)otherLabel.y-=lift;
      }
      if(rideBond)this.drawBike64(rideBond,rideViews,state.world.bike64,this.reducedMotion);
      if(!battle&&!state?.atmosphere&&mode!=='sea'&&mode!=='park'&&state?.world?.exploration?.pet_follow!=null){const owner=actors.find(p=>p.id===state.world.exploration.pet_follow);if(owner){const v=this.smoothed('pet-follow',{x:owner.x-25,y:owner.y+22},dt);this.sprite('pet-follow','v54-pet-'+(state.world.exploration.pet_species||'cat'),v.x,v.y,39,{width:47,...petMotion63('follow',v.moving,t,0,this.reducedMotion)});this.label('pet-follow',state.world.life?.pet_name||'小橘',v.x,v.y*pitch-40,'#ffe2af',11);}}
      if(sharedSeat&&!state?.bond){const [a,b]=actors.map(q=>this.motion.get('traveler-'+q.id)||q);this.label('shared-seat',actors[0].lifePose.item==='yard_swing'?'一起荡秋千':actors[0].lifePose.item==='yard_bench'?'一起看风景':actors[0].lifePose.kind==='eat'?'一起用餐':actors[0].lifePose.kind==='warm'?'一起围炉':actors.every(q=>q.lifePose.kind==='read')?'一起阅读':actors.every(q=>q.lifePose.kind==='rain')?(state.atmosphere?.weather==='rain'?'一起听雨':'一起休息'):actors.every(q=>q.lifePose.kind==='sleep')?'互道晚安':'一起休息',(a.x+b.x)/2,(a.y+b.y)*pitch/2+(mode==='yard60'?-4:12),'#f9db9f',12);}
      if(!battle&&!state?.party&&state?.dates57)this.drawDates(state,mode,t,actors,date,now);
      if(!battle&&!state?.party&&state?.atmosphere){this.drawAtmosphere(state,mode,t,dt);this.drawUmbrellas(actors,state,mode);const clue=nearbyNatureClue(state,me,mode);if(clue)this.ambientBubble('nature-clue',[clue.line],...clue.point,state.now||0,7);}
      else {this.land.clearTint();this.ambientShade=0;this.weatherOpacity=0;this.weather475=null;this.light475=null;}
      if(mode==='sea'&&me){const leader=actors.find(p=>p.id===state.bond?.leader);if(leader)this.label('boat-label','双人航行 · '+leader.name+' 掌舵',leader.x+11,leader.y*pitch-91,'#ffe5ad',12);}
      this.drawSeasonSoul(mode,state?.atmosphere?.season,!battle&&!state?.party);
      if(!battle&&me)this.applyOcclusion(actors,id,dt);
      this.drawCurtainsR04(state,mode,t);
      this.drawLivingWorld(state,mode,t,dt,!!battle);
      this.pairArms.clear();
      const social=state?.bond;
      if(!battle&&social&&socialModes64.includes(social.mode)&&actors.length===2&&social.scene===mode){
        const [a,b]=actors.map(q=>this.motion.get('traveler-'+q.id)||q),cx=(a.x+b.x)/2,cy=(a.y+b.y)/2;
        const phase=Math.max(0,now-social.started),reduce=this.reduceQueryR14?.matches??false;
        this.floor.fillStyle(0xf1d3a2,.13).fillEllipse(cx,cy*pitch,Math.abs(a.x-b.x)+37,Math.abs(a.y-b.y)*pitch+14);
        this.drawPairContact(actors,a,b,social,phase);
        const label={hand:'牵手同行',hug:phase<.88?'靠近彼此':phase>3.12?'轻轻分开':'拥抱',dance:'共舞',pat:'摸摸头',cuddle:'温柔依偎',goodnight:'晚安拥抱'}[social.mode];
        this.label('social-pair',label,cx,cy*pitch+25,'#ffe4bf',11);
        if(!this.quiet64)this.label('social-names',actors.map(q=>q.name||'旅人').join(' · '),cx,cy*pitch-97,'#f3e7c7',12);
        if(!this.quiet64&&!reduce&&(embrace64(social.mode)||social.mode==='pat')){const u=(phase*.7)%1,yy=cy*pitch-86-u*13,alpha=Math.sin(Math.PI*u)*.8;this.effects.fillStyle(0xffbcae,alpha).fillCircle(cx-3,yy,4).fillCircle(cx+3,yy,4).fillTriangle(cx-7,yy+1,cx+7,yy+1,cx,yy+9);}
        if(!this.quiet64&&!reduce&&social.mode!=='hand')for(let j=0;j<5;j++){const angle=j*Math.PI*2/5+phase*.8,r=23+Math.sin(phase*2+j)*7;this.effects.fillStyle(0xffd8a0,.35+.25*Math.sin(phase*3+j)).fillCircle(cx+Math.cos(angle)*r,cy*pitch-54+Math.sin(angle)*15,1.5);}
      }
      if(ms-this.lastSweepR14>=2000){
        this.lastSweepR14=ms;
        this.perfCountsR05.idleReclaimed+=sweepIdleR14(this.entities,ms,15000,key=>{this.motion.delete(key);this.steps.delete(key);this.occlusion.delete(key);});
        this.perfCountsR05.idleReclaimed+=sweepIdleR14(this.labels,ms);
      }
      this.perfR05?.record(ms,performance.now()-startedR05);
      // The destination is now drawn with its camera, not merely received over WS.
      options.onScenePresented?.(mode);
    }

    drawPairContact(actors,a,b,social,phase){
      // Both sleeves meet the very same screen-space contact point. Draw at the
      // pair's depth (not the HUD layer), so foreground scenery can occlude them.
      const g=this.pairArms,pa=this.entities.get('traveler-'+actors[0].id),pb=this.entities.get('traveler-'+actors[1].id);
      if(!contact63(pa,pb))return;
      if(pa.pair472&&pb.pair472){
        this.drawContact472(a,b,pa,pb,social,phase);
        return;
      }
      const colors=[0x578f89,0xad84a0,0xca8f60,0x84a773,0x739ec0,0xe5b07f,0xc6839d,0xc6839d,0x83b5cc,0x83b5cc];
      const hug=embrace64(social.mode),dance=social.mode==='dance',pat=social.mode==='pat';
      const duration=Math.max(.1,(social.until??social.started+4)-social.started);
      const blend=hug||pat?socialBlend64(phase,duration):1;
      if(blend<.12)return;
      const sign=pb.x>=pa.x?1:-1,ax=pa.x+sign*12,bx=pb.x-sign*12;
      const ay=pa.y-(hug?35:28),by=pb.y-(hug?35:28);
      g.setDepth(Math.max(a.y,b.y)+.5);
      const cx=(ax+bx)/2,cy=(ay+by)/2+(dance?-9:3);
      const sleeve=(x,y,tx,ty,color)=>{g.lineStyle(7,0x5a5149,.65*blend).lineBetween(x,y,tx,ty);g.lineStyle(5,color,blend).lineBetween(x,y,tx,ty);g.fillStyle(0xe9b997,blend).fillCircle(tx,ty,3.4);};
      if(pat){
        const initiator=actors[0].id===social.leader?0:1,source=initiator===0?pa:pb,target=initiator===0?pb:pa,who=actors[initiator];
        const side=target.x>=source.x?1:-1,tx=target.x-side*6,ty=target.y-target.displayHeight*.79+(this.reducedMotion?0:Math.sin(phase*7)*2);
        const sx=source.x+side*13,sy=source.y-40,ex=sx+side*13,ey=Math.min(sy-13,ty+13),color=appearanceSleeve60(who)??colors[who.look%colors.length]??colors[initiator];
        for(const [width,ink,alpha] of [[8,0x5a5149,.65*blend],[6,color,blend]]){g.lineStyle(width,ink,alpha).beginPath().moveTo(sx,sy).lineTo(ex,ey).lineTo(tx,ty).strokePath();g.fillStyle(ink,alpha).fillCircle(ex,ey,width/2);}
        g.fillStyle(0xe9b997,blend).fillEllipse(tx,ty,9,7);
      }else if(hug){sleeve(ax,ay,cx+sign*7,cy,appearanceSleeve60(actors[0])??colors[actors[0].look%colors.length]??colors[0]);sleeve(bx,by,cx-sign*7,cy+5,appearanceSleeve60(actors[1])??colors[actors[1].look%colors.length]??colors[1]);}
      else{sleeve(ax,ay,cx,cy,appearanceSleeve60(actors[0])??colors[actors[0].look%colors.length]??colors[0]);sleeve(bx,by,cx,cy,appearanceSleeve60(actors[1])??colors[actors[1].look%colors.length]??colors[1]);g.fillStyle(0xf2c7a3,1).fillCircle(cx,cy,3.2);}
    }

    drawContact472(a,b,pa,pb,social,phase){
      const g=this.pairArms,blend=pairEase472(social.mode,phase,(social.until??social.started+4)-social.started);
      const sign=pb.x>=pa.x?1:-1,pat=social.mode==='pat',hug=embrace64(social.mode),dance=social.mode==='dance';
      const points=[pa,pb].map(p=>p.pair472.arm?Object.fromEntries(Object.entries(p.pair472.arm).map(([k,v])=>[k,pairPoint472(p,v)])):null);
      if(!points[0]&&!points[1])return;
      g.setDepth(Math.max(a.y,b.y)+.5);
      const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
      const mid=[(pa.x+pb.x)/2,points[0]&&points[1]?(points[0].wrist[1]+points[1].wrist[1])/2:(pa.y+pb.y)/2-34];
      const target=(i,p,other)=>{
        const dir=i===0?sign:-sign;
        if(pat){
          const head=pairPoint472(other,[112,23]);
          return [head[0]-dir*5,head[1]+(this.reducedMotion?0:Math.sin(phase*7)*1.1)];
        }
        if(hug){const shoulder=pairPoint472(other,[112,81]);return [shoulder[0]-dir*4,shoulder[1]+5];}
        return [mid[0]-dir*1.3,mid[1]-(dance?10:0)];
      };
      for(const [i,p,other] of [[0,pa,pb],[1,pb,pa]]){
        const q=points[i];if(!q)continue;
        const dir=i===0?sign:-sign,scale=p.displayHeight/86;
        const end=mix([q.wrist[0],q.wrist[1]+2],target(i,p,other),blend);
        const elbow=mix(q.elbow,[(q.shoulder[0]+end[0])/2-dir*2,(q.shoulder[1]+end[1])/2+(hug||pat?5:4)],blend);
        const width=4.7*scale,color=p.pair472.color;
        const cuff=mix(elbow,end,.84);
        // Tapered sleeve, a soft cuff and a small separate hand. No extra limb sprite.
        for(const [w,col] of [[width+1,0x62564d],[width,color]]){
          g.lineStyle(w,col,1).beginPath().moveTo(...q.shoulder).lineTo(...elbow).lineTo(...cuff).strokePath();
          g.fillStyle(col,1).fillCircle(elbow[0],elbow[1],w/2);
        }
        g.lineStyle(1,0xe9ddc8,.7).lineBetween(cuff[0]-1,cuff[1]-1,cuff[0]+1,cuff[1]+1);
        g.fillStyle(0xc28f78,1).fillEllipse(end[0],end[1],5.2*scale,4.2*scale);
        g.fillStyle(0xe3b99c,1).fillEllipse(end[0]-.35,end[1]-.55,4.5*scale,3.6*scale);
      }
    }

    drawGroundDetail(mode){
      // Static flower/grass clusters on the existing walkable ground; no new obstacles.
      const g=this.groundDetail;g.clear();
      if(!landscapeModes474.has(mode))return;
      if(mode==='home'){
        // Blend four short grass verges and sandy walking paths into the old
        // painted coast. Existing land/pond/buildings remain at their original positions.
        // Extended coast, unchanged legacy anchors.
        // Fill the narrow water seam seen between the original shore and new path.
        g.lineStyle(80,0x97af7e,1).strokeEllipse(600,338*pitch,1080,510*pitch);
        g.lineStyle(14,0xd2c197,.96).strokeEllipse(600,338*pitch,1094,554*pitch);
        g.lineStyle(3,0xe5d5ae,.8).strokeEllipse(600,338*pitch,1094,554*pitch);
        const verges=[[149,338,104,136],[1051,338,104,136],[600,136,230,54],[600,552,210,65]];
        for(const [x,y,w,h] of verges){
          g.fillStyle(0x819b6d,.92).fillEllipse(x,y*pitch,w,h*pitch);
          g.fillStyle(0xa4ae7e,.65).fillEllipse(x,y*pitch,w*.83,h*pitch*.79);
          g.fillStyle(0xc9bf91,.83).fillEllipse(x,y*pitch,w*.57,h*pitch*.28);
          for(let i=0;i<19;i++){const a=i*2.39996,r=.63+(i%4)*.08,px=x+Math.cos(a)*w*.5*r,py=(y+Math.sin(a)*h*.5*r)*pitch;g.lineStyle(1,0x5c805d,.78).lineBetween(px,py,px-2,py-5);if(i%4===0)g.fillStyle(0xe3d49e,.9).fillCircle(px-2,py-5,1.7);}
        }
      }
      const beds={home:[[310,250],[410,242],[806,243],[898,245],[285,397],[550,452],[925,300],[374,463],[487,429]],town:[[300,250],[405,244],[605,243],[705,249],[815,258],[934,370],[315,464]],forest:[[420,259],[462,260],[663,407],[705,401],[775,231],[815,228]],mountain:[[403,257],[448,255],[628,410],[684,410],[775,210]]}[mode];
      for(const [i,[x,y]] of beds.entries()){
        const py=y*pitch;
        g.fillStyle(0x395a4a,.065).fillEllipse(x+5,py+4,67,25);
        g.fillStyle(0x61784d,.12).fillEllipse(x,py,54,20);
        for(let j=0;j<24;j++){
          const p=landscapePlant474(mode,i,j),px=x+p.dx,yy=py+p.dy;
          const leaf=mode==='mountain'?0x859774:mode==='forest'?0x577c61:0x76956a;
          g.lineStyle(.8,leaf,.64).lineBetween(px,yy,px-2,yy-p.h).lineBetween(px,yy-2,px+3,yy-p.h*.6);
          if(p.flower){
            g.fillStyle(p.color,.85).fillEllipse(px-1.3,yy-p.h,2.8,1.7).fillEllipse(px+1.3,yy-p.h,2.8,1.7);
            g.fillStyle(0xc6a66c,.8).fillCircle(px,yy-p.h,.65);
          }
          if(mode==='mountain'&&j%9===0)g.fillStyle(0xb7b7a3,.38).fillEllipse(px,yy,5,2);
          if(mode==='town'&&j%8===0)g.fillStyle(0xc3aa8c,.38).fillEllipse(px,yy,4,2);
        }
      }
    }
    applyOcclusion(actors,ownId,dt){
      // Fade only scenery in front of a genuinely covered traveler. Markers,
      // interaction hitboxes and simulation coordinates remain untouched.
      const travelers=actors.map(a=>({id:a.id,sprite:this.entities.get('traveler-'+a.id)})).filter(a=>a.sprite?.visible).map(a=>({...a,bounds:a.sprite.getBounds()}));
      for(const [key,sprite] of this.entities){
        if(!sprite.visible||!(/^(cottage|lodge|grove(?:-.*)?|park-tree\d+|region-obs-\d+|forge|market|inn|interior-\d+|home44-tree)$/.test(key)))continue;
        if(sprite.depth<0||/(?:^|-)rug(?:-side)?$/.test(sprite.texture.key))continue;
        const bounds=sprite.getBounds();
        const covered=travelers.filter(a=>a.sprite.depth<sprite.depth&&foregroundOverlap(bounds,a.bounds));
        const target=covered.some(a=>a.id===ownId)?.40:covered.length?.64:1;
        const prev=this.occlusion.get(key)??1;
        const alpha=this.reducedMotion?target:prev+(target-prev)*(1-Math.exp(-dt*12));
        this.occlusion.set(key,alpha);sprite.setAlpha(alpha);
      }
    }

    drawResidentActivity(n,v,t,reduce){
      // Small presentation-only work cues in the existing effects layer. No
      // colliders, extra textures, or change to the authoritative NPC position.
      const g=this.effects,x=v.x,y=v.y*pitch;
      if(n.umbrella){
        g.lineStyle(1.7,0x82755d,.9).lineBetween(x+3,y-28,x+3,y-72);
        g.fillStyle(0x527e73,.98).fillEllipse(x,y-71,40,17);
        g.fillStyle(0xa9c3a5,1).fillEllipse(x-2,y-74,30,12);
        g.lineStyle(1,0xe4e0c0,.9).lineBetween(x,y-81,x-10,y-68).lineBetween(x,y-81,x+10,y-68);
        return;
      }
      if(n.routine!=='work'||n.social?.stage==='chat')return;
      const px=x+19,py=y-24,beat=reduce?0:Math.sin(t*5+n.id.length);
      if(n.id==='smith'){
        g.fillStyle(0x697571,1).fillRect(px-5,py+6,12,4).fillRect(px-2,py+9,6,5);
        g.lineStyle(2,0x877353,1).lineBetween(px,py+3,px+3,py-5-beat*3);
        g.fillStyle(0x89918c,1).fillRect(px,py-7-beat*3,8,4);
        if(!reduce&&beat>.88)g.fillStyle(0xe7bf78,.85).fillCircle(px+5,py+1,1.5);
      }else if(n.id==='vendor'){
        g.fillStyle(0x9a7954,1).fillEllipse(px,py+6,16,9);
        g.lineStyle(1.5,0xd9c198,1).strokeEllipse(px,py+1,12,11);
        for(const dx of [-4,0,4])g.fillStyle(dx===0?0xcda473:0x91ad7f,1).fillCircle(px+dx,py+2,2.8);
      }else if(n.id==='fisher'){
        g.lineStyle(1.4,0xa99873,1).strokeEllipse(px,py+3,14,8).strokeEllipse(px,py+3,9,5);
        g.lineBetween(px+6,py+4,px+10,py+7+beat);
      }else{
        g.fillStyle(0xd6c59a,1).fillRect(px-6,py-1,13,9);
        g.lineStyle(1,0x88795b,1).lineBetween(px,py,px,py+7);
        g.lineStyle(.8,0x7b9781,1).lineBetween(px-4,py+2,px-1,py+2).lineBetween(px+2,py+5,px+5,py+3);
        if(n.id==='walker')g.lineStyle(1.4,0x8a7454,1).lineBetween(px+6,py+1,px+2,py+4+beat);
      }
    }

    drawSeasonSoul(mode,season,enabled){
      const plan=seasonScenerySoul(mode,season,enabled),stamp=plan?mode+':'+season:'none';
      if(this.seasonStampSoul===stamp)return;
      this.seasonStampSoul=stamp;const g=this.seasonGroundSoul;g.clear();
      if(!plan){this.land.clearTint();return;}
      this.land.setTint(plan.tint);
      // Static ground detail works in reduced-motion and economy mode, bounded to 8 patches.
      for(const [i,[x,y]] of plan.points.entries()){
        const py=y*pitch;
        if(season==='winter'){
          g.fillStyle(plan.color,.48).fillEllipse(x,py,27,9);
          g.fillStyle(plan.light,.73).fillEllipse(x-5,py-2,12,4);
        }else if(season==='spring'){
          for(let j=0;j<3;j++){
            const px=x+(j-1)*7,yy=py+(j%2)*3;
            g.fillStyle(plan.color,.84).fillEllipse(px,yy,5,3);
            g.fillStyle(plan.light,.9).fillCircle(px,yy,1.1);
          }
        }else if(season==='summer'){
          g.fillStyle(plan.color,.45).fillEllipse(x,py,23,7);
          g.fillStyle(plan.light,.83).fillCircle(x+5,py-2,1.6);
        }else{
          for(let j=0;j<3;j++){
            g.fillStyle(j%2?plan.light:plan.color,.83).fillEllipse(x+(j-1)*8,py+(j%2)*4,6,3);
          }
        }
      }
    }
    drawAtmosphere(state,mode,t,dt){
      const a=state.atmosphere,layer=this.atmosphereLayer,indoor=indoor60(mode)||mode==='cave',reduce=this.reduceQueryR14?.matches??false;
      const light=this.light475||daylight475(a.hour,mode),night=light.night;
      this.weather475=weatherBlend475(this.weather475,a.weather,dt,reduce);
      const {rain,mist}=this.weather475,cloud=Math.max(rain,mist);
      const shade=light.shade+(indoor?0:.045*cloud);
      this.ambientShade=reduce?shade:mix475(this.ambientShade,shade,1-Math.exp(-dt*2.1));
      const view=this.cameras.main.worldView,x=view.x-30,y=view.y-30,w=view.width+60,h=view.height+60;
      layer.fillStyle(light.shadeColor,this.ambientShade).fillRect(x,y,w,h);
      if(light.warm>.003)layer.fillStyle(light.warmColor,light.warm*(1-.65*cloud)).fillRect(x,y,w,h);
      if(!indoor){
        // Local illumination on the ground; no artificial stars over walkable terrain.
        const dawnDusk=Math.max(light.dawn,light.dusk),sun=light.sun*(1-.7*cloud);
        if(dawnDusk>.02){
          const gx=light.shadowDirection>0?300:900;
          for(let j=6;j>=1;j--)this.lightLayer.fillStyle(light.warmColor,.011*dawnDusk*sun).fillEllipse(gx,230,100+j*115,65+j*56);
        }
        if(night>.05){
          const lamps=mode==='yard60'?(state.world.yard60?.pieces||[]).filter(f=>f.item==='lamp').map(f=>[[340,470,730,860][f.cell%4],[235,315,395][Math.floor(f.cell/4)]]):mode==='town'?[[350,220],[650,220],[870,235]]:mode==='home'?[[360,230],[850,225]]:[];
          for(const [lx,ly] of lamps){
            const flicker=reduce?1:.97+.03*Math.sin(t*2+lx*.02);
            this.warmPool(lx,ly+12,68,night*.9*flicker);
            const py=ly*pitch-(mode==='yard60'?45:32);
            for(let j=5;j>=1;j--)layer.fillStyle(0xffd2a0,.027*night*flicker).fillEllipse(lx,py,j*22,j*15);
            if(mode==='yard60')layer.fillStyle(0xffe5b6,.76*night).fillCircle(lx,py,3.5);
            if(rain>.02)for(let j=0;j<5;j++)this.lightLayer.fillStyle(0xffd5a0,.03*night*rain).fillEllipse(lx,ly*pitch+8+j*4,31-j*4,3);
          }
          if(!reduce&&!this.quiet64&&cloud<.8&&['home','forest','yard60'].includes(mode))for(let i=0;i<Math.min(15,(this.motionR04?.air||0)*2);i++){
            const px=230+(i*137%730)+Math.sin(t*.6+i)*10,py=160+(i*83%230)+Math.cos(t*.9+i)*6;
            const alpha=night*(1-cloud)*(.18+.32*Math.pow(Math.sin(t*.9+i),2));
            layer.fillStyle(0xffe5b0,alpha).fillCircle(px,py,1.25);
          }
        }
        if(rain>.008){
          layer.fillStyle(0x748e9c,.075*rain).fillRect(x,y,w,h);
          if(!reduce){
            const count=options.quality==='economy'?24:this.quiet64?36:64;
            for(let i=0;i<count;i++){const p=rainPoint475(i,t,w,h);layer.lineStyle(i%2?.9:.6,0xd7e7ee,(i%2?.23:.14)*rain).lineBetween(x+p.x,y+p.y,x+p.x-3,y+p.y+p.length);}
          }
        }
        if(mist>.008){
          layer.fillStyle(0xc3d5d0,.035*mist).fillRect(x,y,w,h);
          for(let i=0;i<6;i++){const px=x+w*i/5+(reduce?0:Math.sin(t*.09+i)*36);layer.fillStyle(0xd9e4de,.022*mist).fillEllipse(px,y+h*(.24+i%3*.23),w*.52,h*.22);}
        }
        if(mode==='home'){
          // Reflections are confined to the existing pond surface, not the shore.
          const g=this.waterSurface,px=915,py=344;
          for(let i=0;i<5;i++){const shift=reduce?0:Math.sin(t*.7+i)*2;
            g.lineStyle(.9,night>.5?0xb9d4e8:light.warmColor,.13*(1-cloud*.65)).lineBetween(px-14+i*2+shift,py+i*3,px+14-i*2+shift,py+i*3);
          }
          if(rain>.02&&!reduce)for(let i=0;i<3;i++){const u=(t*.7+i/3)%1;g.lineStyle(.7,0xc4dbe5,.24*rain*(1-u)).strokeEllipse(px-13+i*13,py+4+i%2*4,3+u*16,1+u*6);}
        }
      }
      if(indoor60(mode)){
        const sun=light.sun*(1-.72*cloud),g=this.lightLayer,finish=this.finishes60(state,mode);
        if(sun>.02)for(const win of roomWindows473()){
          const beam=windowBeam475(win,light),cx=beam.reduce((v,p)=>v+p.x,0)/4,cy=beam.reduce((v,p)=>v+p.y,0)/4;
          for(let k=0;k<5;k++){const scale=1-k*.08;g.fillStyle(light.warmColor,.023*sun).fillPoints(beam.map(p=>({x:cx+(p.x-cx)*scale,y:cy+(p.y-cy)*scale})),true);}
        }
        if(night>.02&&finish.light!=='off')layer.fillStyle(0xc09064,.065*night).fillRect(x,y,w,h);
        const panes=roomWindows473();
        for(const win of panes)for(const [i,pane] of win.glass.entries()){
          const {x:wx,y:wy,w:ww,h:hh}=pane,glass=this.floor;
          if(light.dawn+light.dusk>.02)glass.fillStyle(light.warmColor,.14*(light.dawn+light.dusk)*(1-cloud)).fillRect(wx,wy,ww,hh);
          if(night>.02)glass.fillStyle(0x263b61,.74*night).fillRect(wx,wy,ww,hh);
          if(mist>.02)glass.fillStyle(0xc2d4d7,.23*mist).fillRect(wx,wy,ww,hh);
          if(rain>.02){
            glass.fillStyle(0x7294a8,.25*rain).fillRect(wx,wy,ww,hh);
            for(let j=0;j<4;j++){const px=wx+5+j*11,py=wy+2+(j*11+(reduce?0:t*13))%(hh-8);glass.lineStyle(.8,0xd8e8ec,.53*rain).lineBetween(px,py,px-1,py+5);}
          }
          if(i<2&&night>.05&&cloud<.98)for(let j=0;j<4;j++){
            const px=wx+5+(j*13+i*7)%38,py=wy+4+(j*7+i*3)%13;
            const alpha=.64*night*(1-cloud)*(reduce?1:.82+.18*Math.sin(t*.9+j));
            glass.fillStyle(0xf7e5bc,alpha).fillCircle(px,py,j===0?1.05:.65);
          }
        }
        if(finish.light!=='off'){
          const pieces=(annex60(mode)?state.world.house60?.rooms?.[mode]?.furniture:state.world.interior)||[];
          if(finish.light==='warm'||finish.light==='soft')this.warmPool(600,320,finish.light==='warm'?190:150,finish.light==='warm'?1.25:.65);
          for(const f of pieces){
            const pos=furniturePos(f);if(!pos)continue;const [lx,ly]=pos;
            if(f.supper60&&night>.05)this.warmPool(lx,ly,85,.45*night);
            if(!['lamp','hearth'].includes(f.item))continue;
            const power=(f.item==='hearth'?.78:.52)*(finish.light==='warm'?1.35:finish.light==='soft'?.65:1)*(reduce?1:.97+.03*Math.sin(t*2+lx));
            this.warmPool(lx,ly,60,power);
            const py=ly*pitch-(f.item==='lamp'?50:30);
            for(let j=4;j>=1;j--)layer.fillStyle(0xffd8a5,.022*power).fillEllipse(lx,py,j*19,j*13);
          }
        }
      }
      const eco=a.ecology;
      for(const v of eco?.resources||[]){if(v.scene!==mode)continue;const [x,y]=v.point,ready=v.readyAt<=(state.now||0);this.shadow(x,y,25);this.sprite('eco-resource-'+v.id,v.id==='cave_ore'?'eco48-ore':ready?'crop32-herb':'sprout',x,y,ready?32:19,{alpha:ready?1:.55});this.landmark('eco-resource-'+v.id,ready?v.name:'恢复中',x,y,v.id==='cave_ore'?'cache':'plant',{size:27,dx:20,badge:true,muted:!ready});}
      for(const v of eco?.wildlife||[]){if(v.scene!==mode||!v.visible)continue;const [x,y]=v.point;this.shadow(x,y,22);this.sprite('eco-wild-'+v.id,'eco48-'+v.id,x,y, v.id==='firefly'?22:32,{lift:reduce?0:Math.sin(t*2+v.id.length)*2});if(!v.seen||this.viewer&&Math.hypot(this.viewer.x-x,this.viewer.y-y)<100)this.landmark('eco-wild-'+v.id,v.seen?'再次观察'+v.name:v.name,x,y,'observe',{size:v.seen?19:25,dx:15,lift:31,badge:true,sign:!v.seen});}
      const residentSpeech=[];
      for(const n of a.npcs||[]){
        if(n.scene!==mode)continue;
        const v=this.smoothed('npc-'+n.id,n,dt),chat=n.social?.stage==='chat';
        const facing=chat?'side':v.direction,flip=chat?n.social.face<0:v.flip;
        const walking=n.routine!=='rest'&&n.moving&&v.moving&&!reduce;
        this.shadow(v.x,v.y,34);
        this.sprite('npc-'+n.id,walking?walkSheet(dailyOutfit(n.asset)):directionSheet(dailyOutfit(n.asset)),v.x,v.y,64,{flip:facing==='side'&&flip,frame:n.routine==='rest'?15:walking?walkFrame(facing,v.stride):directionFrame(facing,false,0)});
        this.drawResidentActivity(n,v,t,reduce);
        const story=state.region_journey?.residents?.find(q=>q.id===n.id),quest=a.ecology?.quests?.find(q=>q.id===n.id),available=quest?.status==='new'||story&&(!story.heard||story.status==='new'||story.status==='active'&&story.ready);
        this.landmark('npc-'+n.id,(available?'! ':'')+n.name,n.x,n.y,'npc',{size:30,dx:v.x-n.x+20,dy:v.y-n.y,lift:51,badge:true,sign:true});
        residentSpeech.push({n,v});
      }
      // Server chooses one speaker. The original one-bubble and HUD limits still apply.
      for(const {n,v} of residentSpeech)if(n.social?.stage==='chat'&&n.social.speaking&&n.social.line)this.ambientBubble('social-'+n.id,[n.social.line],v.x,v.y,state.now||0,0,true);
      for(const {n,v} of residentSpeech)if(n.social?.stage!=='chat')this.ambientBubble(n.id,n.routineLine?[n.routineLine]:['今天的风很舒服。','慢慢走，看看风景。',a.weather==='rain'?'听，雨落下来了。':'又是平静的一天。'],v.x,v.y,state.now||0,n.id.charCodeAt(0)%23);
      const pet=a.pet;if(pet?.scene===mode){const v=this.smoothed('ambient-pet',pet,dt);const growth=state.world.life?.pet_affection||0,scale=growth>=30?1.12:growth>=10?1:growth>=3?.92:.84;this.shadow(v.x,v.y,27);this.sprite('ambient-pet',this.petAsset58(state,pet.mode==='rest'),v.x,v.y,36*scale,{width:44*scale,flip:v.flip,...petMotion63(pet.mode,v.moving,t,0,reduce)});if(pet.mode==='play'){const tx=v.x+26,ty=v.y*pitch-3;this.effects.fillStyle(0x608d7b,.25).fillEllipse(tx,ty+3,12,5);this.effects.fillStyle(0xc7a789,1).fillCircle(tx,ty,5);this.effects.lineStyle(1,0xf8ead3,1).lineBetween(tx-4,ty-2,tx+4,ty+2);}this.label('ambient-pet',`${state.world.life?.pet_name||'小橘'} · ${ {rest:'休息',play:'玩耍',follow:'跟随',wander:'散步',greet:'迎接'}[pet.mode]||''}`,v.x,v.y*pitch-39*scale,'#ffe2af',11);}
      for(const pet of a.pets60||[]){if(pet.scene!==mode)continue;const key='pet60-'+pet.id,v=this.smoothed(key,pet,dt),scale=pet.affection>=30?1.1:pet.affection>=10?1:pet.affection>=3?.92:.85,sleep=pet.mode==='rest'||pet.mode==='sun',suffix=sleep?'-sleep':'',asset='v58-pet-'+pet.accessory+'-'+pet.species+suffix;this.shadow(v.x,v.y,26);if(sleep)this.sprite(key+'-nest','v54-nest-'+pet.nest,v.x,v.y+3,22,{width:48,depth:v.y-3});this.sprite(key,this.textures.exists(asset)?asset:'v54-pet-'+pet.species+suffix,v.x,v.y,36*scale,{width:44*scale,flip:v.flip,...petMotion63(pet.mode,v.moving,t,Number(pet.id)||0,reduce)});if(pet.mode==='play')this.sprite(key+'-toy','v58-toy',v.x+24,v.y+4,17,{width:17});this.label(key,`${pet.gift?'♡ ':''}${pet.name} · ${{rest:'休息',sun:'晒太阳',play:'玩耍',follow:'跟随',wander:'散步',greet:'迎接',social:'一起玩'}[pet.mode]||''}`,v.x,v.y*pitch-39*scale,'#ffe2af',11);}
      const spot=a.scenic?.[mode];if(spot){const {x,y,name}=spot;if(mode==='forest'){this.sprite('scenic-fire','campfire39',x,y+5,44,{width:50,depth:y-4});const glow=reduce ? .58 : .58+.09*Math.sin(t*3);this.warmPool(x,y,57,glow+night*.35);if(!reduce)for(let j=0;j<5;j++){const a=(t*.7+j*.21)%1;layer.fillStyle(0xffd697,(1-a)*.75).fillCircle(x+Math.sin(t*2+j)*7,y*pitch-22-a*22,1.2);}}else{this.sprite('scenic-bench','bench',x,y,32,{width:76,depth:y-5});}if(!state.dates57?.active||state.dates57.active.scene!==mode||Math.hypot(state.dates57.active.point[0]-x,state.dates57.active.point[1]-y)>80)this.landmark('scenic',name,x,y,'seat',{size:41,dx:31,sign:true});}
    }

    drawDates(state,mode,t,actors,date,now){
      for(const spot of state.dates57.spots||[]){if(this.viewR03||spot.scene!==mode||!spot.unlocked)continue;const [x,y]=spot.point;if(this.quiet64&&(date||!this.viewer||Math.hypot(this.viewer.x-x,this.viewer.y-y)>110))continue;this.floor.lineStyle(1,0xf3d5a4,.42).strokeEllipse(x,y*pitch,84,27);if(!date||date.key!==spot.id)this.label('date-spot-'+spot.id,spot.name,x,y*pitch+23,'#fce6bb',12);}
      if(!date)return;const spot=state.dates57.spots.find(s=>s.id===date.key);if(!spot)return;const [x,y]=date.point,g=this.floor,e=this.effects,cy=y*pitch;
      if(date.key==='picnic'){g.fillStyle(0xc99898,.95).fillRoundedRect(x-53,cy-24,106,49,7);g.lineStyle(1,0xf7e4c8,.8);for(let j=-40;j<=40;j+=13)g.lineBetween(x+j,cy-22,x+j,cy+22);for(let j=-17;j<=17;j+=11)g.lineBetween(x-50,cy+j,x+50,cy+j);g.fillStyle(0xf7e2c2,1).fillEllipse(x,cy+13,22,10);g.fillStyle(0xd7ad76,1).fillEllipse(x,cy+12,12,6);}
      if(date.key==='garden'){const ripe=Object.values(state.world.home44?.flowers||{}).filter(f=>f.ready<=state.now);if(ripe.length&&!this.reducedMotion)for(let j=0;j<5;j++){const a=(t*.24+j*.2)%1;e.fillStyle(0xf1b5c0,(1-a)*.7).fillEllipse(x-45+j*20+Math.sin(t+j)*7,cy-60+a*80,5,3);}}
      if(date.key==='fishing'){for(const a of actors){const q=this.motion.get('traveler-'+a.id)||a,px=q.x,py=q.y*pitch;const sign=a.id===0?-1:1;const tx=px+sign*29,ty=py-38;e.lineStyle(3,0xa9855d,1).lineBetween(px+sign*8,py-22,tx,ty);e.lineStyle(1,0xf2e7c8,.85).lineBetween(tx,ty,tx+sign*20,py+27);e.fillStyle(0xe4a7a0,1).fillCircle(tx+sign*20,py+27,3);e.lineStyle(1,0xd4e8d9,.5).strokeEllipse(tx+sign*20,py+29,16+(!this.reducedMotion?Math.sin(t*3)*4:0),6);}}
      if(date.key==='sunset'){this.warmPool(x,y,65,.7);for(let j of [-53,53]){e.fillStyle(0xcfb58b,1).fillRoundedRect(x+j-4,cy-14,8,12,3);e.fillStyle(0xffd79f,.95).fillCircle(x+j,cy-16,3);}}
      if(date.key==='stars'&&state.atmosphere?.phase==='night'&&state.atmosphere?.weather==='clear'){for(let j=0;j<7;j++){const sx=x-92+j*31,sy=cy-96+(j*17%42);e.fillStyle(0xffedbf,this.reducedMotion?.8:.45+.5*Math.pow(Math.sin(t*1.5+j),2)).fillCircle(sx,sy,2);e.lineStyle(1,0xffedbf,.6).lineBetween(sx-5,sy,sx+5,sy).lineBetween(sx,sy-5,sx,sy+5);}}
      if(date.key==='fireworks'||date.key==='kite')this.drawSky64(date,actors,now);
      if(date.key==='cinema'||date.key==='dinner')this.drawHomeDate64(date,now);
      this.label('date-active',spot.action+(date.moment?' · '+date.moment:''),x,cy+34,'#ffe6b6',12);
    }

    drawHomeDate64(date,now){
      const [x,y]=date.point,cy=y*pitch,g=this.effects,f=this.floor,style=date.effect?.style;
      const reduced=this.reducedMotion,t=reduced?0:Math.max(0,now-(date.effect?.at||date.started));
      if(date.key==='cinema'){
        // Original, looping landscape vignettes. No external video or streaming requests.
        const sx=x-80,sy=cy-166,w=160,h=82;
        f.fillStyle(0x927762,.85).fillRoundedRect(x-59,cy-18,118,37,11);f.lineStyle(2,0xe0c6a5,.8).strokeRoundedRect(x-59,cy-18,118,37,11);
        g.fillStyle(0x594c42,.98).fillRoundedRect(sx-5,sy-5,w+10,h+10,6);
        g.fillStyle(style==='stars'?0x30445f:style==='forest'?0xb4cfac:0x9ecad6,1).fillRect(sx,sy,w,h);
        if(style==='stars'){
          g.fillStyle(0xffe2b0,1).fillCircle(sx+125,sy+18,12);g.fillStyle(0x30445f,1).fillCircle(sx+130,sy+14,11);
          for(let j=0;j<22;j++)g.fillStyle(0xffefc9,.55+.35*Math.cos(t*.8+j)).fillCircle(sx+8+j*31%144,sy+6+j*17%45,j%5===0?1.8:1);
          g.fillStyle(0x485c6b,1).fillTriangle(sx,sy+h,sx+48,sy+35,sx+95,sy+h).fillTriangle(sx+65,sy+h,sx+120,sy+38,sx+w,sy+h);
        }else if(style==='forest'){
          g.fillStyle(0xe9deb2,1).fillCircle(sx+120,sy+19,14);
          g.fillStyle(0x91b48b,1).fillRect(sx,sy+47,w,35);
          for(let j=0;j<7;j++){const px=sx+12+j*22,top=sy+24+j%3*8;g.fillStyle(0x806d53,1).fillRect(px-2,top,4,46);g.fillStyle(j%2?0x688e76:0x83a67a,1).fillEllipse(px,top+7,27,32);}
          for(let j=0;j<9;j++)g.fillStyle(0xf3d7a0,.6).fillCircle(sx+7+(j*23+t*3)%146,sy+42+j%4*6,1.8);
        }else{
          g.fillStyle(0xffe2a3,1).fillCircle(sx+119,sy+25,16);g.fillStyle(0x77a9bb,1).fillRect(sx,sy+43,w,39);
          for(let j=0;j<8;j++){const px=sx+5+(j*31+t*6)%124;g.lineStyle(1,0xe4f3eb,.75).lineBetween(px,sy+49+j%4*7,px+20,sy+49+j%4*7);}
          const boat=sx+25+(reduced?0:t*2%95);g.fillStyle(0xe9d3a5,1).fillTriangle(boat,sy+51,boat+12,sy+30,boat+12,sy+51);g.fillStyle(0x8f6f57,1).fillRoundedRect(boat-4,sy+52,24,5,2);
        }
        g.fillStyle(0xf1d9b4,.9).fillCircle(x,sy+h+7,2);
        for(const dx of (date.solo?[0]:[-24,24])){g.fillStyle(0xb77d66,1).fillRoundedRect(x+dx-7,cy+12,14,12,3);g.fillStyle(0xffdf9d,1).fillCircle(x+dx-3,cy+10,4).fillCircle(x+dx+3,cy+10,4);}
        this.warmPool(x,y,72,.45);
      }else{
        // A temporary picnic-style low table: no edits to the player's furniture or pantry.
        g.fillStyle(0x4d382b,.95).fillEllipse(x,cy+21,126,39);g.fillStyle(0x8b654b,1).fillEllipse(x,cy+14,126,39);g.lineStyle(1,0xc5a782,.7).strokeEllipse(x,cy+14,119,34);g.fillStyle(0xc7b69a,1).fillEllipse(x,cy+14,84,26);
        const food=style==='garden'?0x91b97e:style==='dessert'?0xd59caa:0xe3ad7d;
        for(const dx of (date.solo?[0]:[-30,30])){
          g.fillStyle(0xffecd2,1).fillEllipse(x+dx,cy+12,27,17);g.fillStyle(food,1).fillEllipse(x+dx,cy+12,17,10);g.fillStyle(0x76966b,1).fillEllipse(x+dx-5,cy+10,5,4);g.fillStyle(0xf3d79d,1).fillCircle(x+dx+5,cy+13,3);
        }
        for(const dx of [-48,48]){const flame=reduced?1:.85+.13*Math.sin(t*4+dx);g.fillStyle(0xffe9bd,1).fillRoundedRect(x+dx-3,cy-8,6,17,2);g.fillStyle(0xf5b56f,.2).fillCircle(x+dx,cy-10,12);g.fillStyle(0xffda8a,flame).fillEllipse(x+dx,cy-12,6,11);}
        g.fillStyle(0x8fb29a,1).fillEllipse(x,cy-2,12,9);for(let j=0;j<3;j++)g.fillStyle([0xf1c0ca,0xf6d8a0,0xe1c5e6][j],1).fillCircle(x-6+j*6,cy-8-j%2*4,4);
        this.warmPool(x,y,85,.75);
      }
    }

    drawSky64(date,actors,now){
      const g=this.effects,reduce=this.reducedMotion,[x,y]=date.point,cy=y*pitch,style=date.effect?.style;
      if(date.key==='fireworks'){
        if(!date.effect)return;
        const elapsed=now-date.effect.at;if(elapsed<0||elapsed>=6)return;
        const colors={gold:[0xffe2a1,0xf8bd76],rose:[0xffb3c8,0xf4d0e7],blue:[0xb4e2fa,0xbfc3ff]},palette=colors[style]||colors.gold;
        for(let b=0;b<3;b++){
          const age=elapsed-b*.75;if(age<0||age>4.2)continue;
          const px=x+[-108,96,0][b],py=cy-[132,151,177][b],p=reduce?.85:Math.min(1,Math.max(0,(age-.35)/1.8));
          if(age<.35&&!reduce){g.lineStyle(2,palette[0],.8).lineBetween(px,cy-15,px,cy-15+(py-cy+15)*age/.35);continue;}
          const alpha=reduce?.82:Math.max(.05,(1-age/4.2)*.85),r=(42+b*4)*p;
          for(let j=0;j<28;j++){
            const a=j*Math.PI/14;let dx=Math.cos(a),dy=Math.sin(a);
            if(style==='rose'){dx=Math.pow(Math.sin(a),3);dy=-(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a))/17;}
            if(style==='blue'){const u=j/28*10,k=Math.floor(u),f=u-k,v=i=>[Math.cos(i*Math.PI/5-Math.PI/2)*(i%2?.45:1),Math.sin(i*Math.PI/5-Math.PI/2)*(i%2?.45:1)],a0=v(k),a1=v(k+1);dx=a0[0]+(a1[0]-a0[0])*f;dy=a0[1]+(a1[1]-a0[1])*f;}
            const tx=px+dx*r,ty=py+dy*r+(reduce?0:Math.max(0,age-1)*3);
            g.lineStyle(1.2,palette[j%2],alpha*.65).lineBetween(px+dx*r*.76,py+dy*r*.76,tx,ty);g.fillStyle(palette[j%2],alpha).fillCircle(tx,ty,j%3===0?3:2);
          }
          g.fillStyle(palette[0],alpha*.5).fillCircle(px,py,3);
        }
        return;
      }
      const colors={butterfly:0xe6a9bd,star:0xf5d68e,heart:0xe6a1a9,rabbit:0xc4daca},color=colors[style]||colors.butterfly;
      for(const [i,a] of actors.entries()){
        const q=this.motion.get('traveler-'+a.id)||a,px=q.x,py=q.y*pitch,sign=actors.length===1?1:i===0?-1:1;
        const sway=reduce?0:Math.sin(now*.9+i*2)*10,kx=px+sign*(55+sway),ky=py-136+(reduce?0:Math.sin(now*1.2+i)*6);
        g.lineStyle(1.2,0xf4e7c6,.9).lineBetween(px+sign*9,py-34,kx,ky+14);
        g.lineStyle(1.4,0x8a7869,.9).lineBetween(kx,ky+13,kx-8,ky+33);g.lineBetween(kx-8,ky+33,kx+4,ky+49);
        for(let j=0;j<3;j++)g.fillStyle(j%2?0xf7dba8:color,1).fillEllipse(kx-4+j*2,ky+23+j*9,9,4);
        if(style==='butterfly'){g.fillStyle(color,1).fillEllipse(kx-8,ky-3,18,24).fillEllipse(kx+8,ky-3,18,24);g.fillStyle(0xf9e4b4,1).fillEllipse(kx-6,ky+4,9,12).fillEllipse(kx+6,ky+4,9,12);g.fillStyle(0x8c6c72,1).fillEllipse(kx,ky,4,23);}
        else if(style==='star'){const points=Array.from({length:10},(_,j)=>({x:kx+Math.cos(j*Math.PI/5-Math.PI/2)*(j%2?7:17),y:ky+Math.sin(j*Math.PI/5-Math.PI/2)*(j%2?7:17)}));g.fillStyle(color,1).fillPoints(points,true);g.lineStyle(1,0x9b815f,1).strokePoints(points,true);}
        else if(style==='heart'){g.fillStyle(color,1).fillCircle(kx-7,ky-4,9).fillCircle(kx+7,ky-4,9).fillTriangle(kx-15,ky,kx+15,ky,kx,ky+17);}
        else{g.fillStyle(color,1).fillEllipse(kx-10,ky-21,12,30).fillEllipse(kx+10,ky-21,12,30).fillEllipse(kx,ky,36,32);g.fillStyle(0x6c7770,1).fillCircle(kx-5,ky-2,1.7).fillCircle(kx+5,ky-2,1.7);g.fillStyle(0xe9acb2,1).fillCircle(kx,ky+4,2);}
      }
    }

    warmPool(x,y,r,strength){
      const g=this.lightLayer,p=Math.max(0,Math.min(1.6,strength));
      for(let j=9;j>=1;j--)g.fillStyle(j>5?0xc79058:0xffd8a3,.014*p*(10-j)/3).fillEllipse(x,y*pitch,r*j/4,r*j/8);
    }

    drawCurtainsR04(state,mode,t){
      if(!indoor60(mode)||!this.land.texture.key.startsWith('room67-')||!this.land.texture.key.endsWith('-r04'))return;
      const theme=annex60(mode)?state?.world?.house60?.rooms?.[mode]?.theme:state?.world?.home53?.theme;
      const style=roomFinish473(this.finishes60(state,mode),theme).curtain,key='curtain-r04-'+style;
      const tex=this.studioCache66('curtainR04',key,()=>this.textures.addCanvas(key,studioCurtainR04(style)),3);
      if(!tex)return;
      const budget=this.motionR04||motionBudgetR04(options.quality,this.reducedMotion);
      for(const [i,win] of roomWindows473().entries())for(const sign of [-1,1]){
        const x=win.x+(sign<0?-4:116),id='curtain-r04-'+i+'-'+sign;
        const angle=budget.hz?windR04(t,x,this.weatherR04)*sign*.95:0;
        this.sprite(id,key,x,73/pitch,72,{width:32,depth:-1980,flip:sign>0,angle});
        this.entities.get(id).setOrigin(.5,0);
      }
    }
    drawLivingWorld(state,mode,t,dt,battle){
      const g=this.lifeLayer,reduce=this.reducedMotion,weather=this.weatherR04||'clear';
      const budget=this.motionR04||motionBudgetR04(options.quality,reduce);
      // Foot traces still use the ordinary transient layer; environmental graphics persist
      // between low-frequency ticks instead of rebuilding commands every display frame.
      if(reduce){this.traces=[];this.steps.clear();}
      else{
        this.traces=this.traces.filter(p=>t-p.at<.65);
        for(const p of this.traces){const a=1-(t-p.at)/.65;g.fillStyle(0xdee5c2,.26*a).fillEllipse(p.x+p.side*4,p.y*pitch+2,6,3);}
      }
      if(battle||!budget.hz){
        if(this.breezeTickR04!==null){this.breezeR04.clear();this.airR04.clear();this.breezeTickR04=null;}
        return;
      }
      for(const sprite of this.entities.values()){
        if(!sprite.visible)continue;
        if(sprite.texture.key==='rc4-grove'||sprite.texture.key.endsWith('-rc4-grove'))sprite.setAngle(windR04(t,sprite.x,weather)*1.8);
        if(['rc5-bloom','rc5-sprout','crop32-herb','crop32-wheat','crop32-tomato'].includes(sprite.texture.key)||sprite.texture.key.startsWith('v55-flower-'))sprite.setAngle(windR04(t,sprite.x,weather)*3.2);
      }
      const tick=Math.floor(t*budget.hz),phase=state?.atmosphere?.phase||'day',stamp=mode+':'+weather+':'+phase+':'+budget.hz+':'+tick;
      if(this.breezeTickR04===stamp)return;
      this.breezeTickR04=stamp;
      const breeze=this.breezeR04,air=this.airR04,clock=tick/budget.hz;breeze.clear();air.clear();
      const patches={home:[[310,250],[410,242],[806,243],[898,245],[285,397],[550,452],[925,300],[374,463],[487,429]],town:[[300,250],[405,244],[605,243],[705,249],[815,258],[934,370],[315,464]],forest:[[420,259],[462,260],[663,407],[705,401],[775,231],[815,228]],mountain:[[403,257],[448,255],[628,410],[684,410],[775,210]]}[mode]||[];
      for(const [i,[x,y]] of patches.entries())for(let j=0;j<budget.grass;j++){
        const px=x+Math.sin(i*19+j*2.7)*22,py=y*pitch+Math.cos(i*13+j*2.2)*8;
        const sway=windR04(clock,px,weather)*3.5;
        breeze.lineStyle(1.1,0x71945e,.65).lineBetween(px,py,px+sway,py-6-j%3);
        if(j%3===0)breeze.fillStyle(0xf2d8a7,.72).fillCircle(px+sway,py-6-j%3,1.6);
      }
      if(indoor60(mode)&&weather==='clear'&&this.light475?.sun>.18){
        for(const [i,win] of roomWindows473().entries())for(let j=0;j<Math.ceil(budget.air/2);j++){
          const p=airPointR04(i*5+j,clock,win.x+56,218);
          air.fillStyle(0xffecc0,p.alpha*this.light475.sun).fillCircle(p.x,p.y,.75+j%2*.3);
        }
      }else if(weather==='clear'&&phase!=='night'){
        for(const [i,[x,y]] of patches.slice(0,budget.air).entries()){
          const p=airPointR04(i,clock,x,y*pitch),wing=1+Math.abs(Math.sin(clock*7+i))*2;
          air.fillStyle(i%2?0xf4d7a0:0xf2e8c9,p.alpha+.22).fillEllipse(p.x-wing*.7,p.y,wing*1.5,2.4).fillEllipse(p.x+wing*.7,p.y,wing*1.5,2.4);
        }
      }
      if(mode==='sea')for(let i=0;i<budget.water;i++){
        const x=140+(i*127+clock*9)%920,y=(100+i*47%460)*pitch;
        if([[540,265,112],[830,340,94]].some(([cx,cy,r])=>Math.hypot(x-cx,y/pitch-cy)<r))continue;
        const alpha=.12+.09*Math.sin(clock*1.8+i);breeze.lineStyle(1.1,0xd0eee6,alpha).lineBetween(x-13,y,x+13,y-1);
      }
    }

    predictWalk(a,g,input,age){
      if(!input||age>.2||Math.hypot(...input)<.05)return a;
      const lead=Math.min(.075,.025+age)*210;let x=a.x,y=a.y;
      for(let i=0;i<5;i++){const nx=x+input[0]*lead/5,ny=y+input[1]*lead/5;if(segmentClear(g,[x,y],[nx,y]))x=nx;if(segmentClear(g,[x,y],[x,ny]))y=ny;}
      return {...a,x,y};
    }
    predict(a,battle,input,age,now){
      if(!input||age>.25)return a;
      const speed={vanguard:190,ranger:205,arcanist:190,support:195}[a.role]||190;
      const lead=Math.min(.10,.035+age)*speed*(a.buffs?.haste>now?1.25:1);
      let x=a.x,y=a.y;const valid=(x,y)=>x>=65&&x<=935&&y>=85&&y<=555&&!(battle.obstacles||[]).some(o=>Math.hypot(x-o.x,y-o.y)<o.radius+16);
      for(let i=0;i<5;i++){const nx=x+input[0]*lead/5,ny=y+input[1]*lead/5;if(valid(nx,y))x=nx;if(valid(x,ny))y=ny;}
      return {...a,x,y};
    }

    drawPark(state,now,t,id){
      const g=state?.party;
      if(!g){this.landmark('lobby','欢乐广场 · 双人集合',600,365,'park',{size:82,sign:true});if(!state.navigation)this.landmark('exit','返回海岸',245,505,'home',{size:52,sign:true});for(const [i,[x,y]] of [[320,270],[850,275],[345,420],[865,420]].entries()){this.sprite('park-tree'+i,'grove',x,y,105);this.shadow(x,y,78);}return;}
      if(g.mode==='kitchen'){
        for(const [key,x,y,name,asset] of [['tomato',285,245,'番茄','crop32-tomato'],['wheat',430,245,'小麦','crop32-wheat'],['cut',585,245,'切菜台','life-table'],['stove',750,245,'炉灶','life-hearth'],['serve',900,245,'上菜','life-table'],['counter',600,405,'交接台','life-table']]){this.sprite('station-'+key,asset,x,y,key==='counter'?46:50,{width:60});this.landmark('station-'+key,name,x,y,key==='tomato'||key==='wheat'?'plant':'kitchen',{size:33,dx:30,sign:true});}
        if(g.counter)this.sprite('counter-food','crop32-'+g.counter.food,600,390,35,{depth:406});
      }else if(g.mode==='race'){
        const cp=[[850,190],[950,350],[850,505],[350,505],[250,350],[350,190]],c=g.cars[String(id)];for(const [i,[x,y]] of cp.entries()){this.ring(x,y,45,i===c?.checkpoint?0xffdf85:0x93b2ad,i===c?.checkpoint ? .95 : .32,3);this.label('cp-'+i,String(i+1),x,y*pitch-24,i===c?.checkpoint?'#ffe19e':'#b4c9c4');}for(const [i,item] of (g.pickups||[]).entries())if(now>=item.ready){this.ring(item.x,item.y,22,0xffd48a,.9);this.label('pickup-'+i,'加速补给',item.x,item.y*pitch-16,'#ffe0a4');}
      }else if(g.mode==='arena'){
        for(const [i,gem] of g.gems.entries()){const x=gem.x,y=gem.y*pitch+Math.sin(t*5+i)*4;this.effects.fillStyle(0x74e0e4,.2).fillCircle(x,y,15);this.effects.fillStyle(0x9df4f2,1).fillTriangle(x,y-11,x-8,y,x+8,y).fillTriangle(x-8,y,x+8,y,x,y+11);}
        for(const h of g.hazards){this.ring(h.x,h.y,78,0xff8866,.9,4);this.floor.fillStyle(0xe75a44,.25).fillEllipse(h.x,h.y*pitch,156,156*pitch);this.label('bomb-'+h.at,'爆炸预警',h.x,h.y*pitch-15,'#ffd3a4');}
      }else if(g.mode==='puzzle'){
        for(const [i,x] of [360,840].entries()){const pressed=!!g.plates?.includes(i)||state.players.some(p=>Math.hypot(p.x-x,p.y-300)<=45);this.ring(x,300,44,pressed?0x9cf7bd:0xf1ce89,.9,4);this.label('plate-'+i,pressed?'已激活':'踏板 '+(i+1),x,300*pitch+28);}
        this.sprite('crate','cache32',g.crate.x,g.crate.y,55);this.label('crate',g.open?(g.solo?'搬运宝箱':'共同搬运'):'机关锁定',g.crate.x,g.crate.y*pitch-57,'#ffe1ae');this.ring(600,490,42,0xa5e6b3,.9,3);this.label('goal','运送终点',600,490*pitch+26);
      }
    }
    petAsset58(state,sleep=false){const w=state.world,s=w.exploration?.pet_species||'cat',suffix=sleep?'-sleep':'',key='v58-pet-'+w.collection58?.pet+'-'+s+suffix;return this.textures.exists(key)?key:'v54-pet-'+s+suffix;}
    drawCollection58(state,mode){
      const d=state.world.collection58;if(!d)return;const entries=state.collections58.catalog||[];
      for(const q of entries){if(q.category!=='nature'||!q.point||!q.unlocked||q.scene!==mode||d.owned[q.id])continue;const [x,y]=q.point;this.sprite('collection58-'+q.id,q.art,x,y,34,{width:34,depth:y});this.label('collection58-'+q.id,q.name,x,y*pitch-42,'#fbe5b8',11);}
      if(mode!=='interior')return;
      // Wall decor is visually behind walkable furniture and never alters collision.
      const {shelf,photo:frame,cards:card}=wallLayoutR03();
      this.sprite('collection58-shelf','v58-shelf',shelf.x,shelf.y,shelf.height,{width:shelf.width,depth:170,lift:4});
      for(const [i,key] of (d.display||[]).entries()){const q=entries.find(v=>v.id===key);if(q&&this.textures.exists(q.art))this.sprite('collection58-display-'+i,q.art,shelf.x-32+i*32,shelf.y,22,{width:22,depth:171,lift:13});}
      if(d.photo){const photo=d.photo;const py=frame.y*pitch-4,g=this.floor;
        g.fillStyle(0x654d3b,1).fillRoundedRect(frame.x-44,py-45,88,49,3);
        g.fillStyle(0xf4dfb8,1).fillRoundedRect(frame.x-41,py-42,82,43,2);
        this.sprite('collection58-photo',['cinema','dinner'].includes(photo.spot)?'rc7-rc2-interior':'v57-base-'+({fireworks:'sunset',kite:'garden'}[photo.spot]||photo.spot),frame.x,frame.y,frame.height-3,{width:frame.width,depth:172,lift:5});
        for(const [i,p] of photo.players.entries()){const custom=p.appearance60?.active?this.appearanceTexture(p.appearance60.config):null;this.sprite('collection58-photo-'+i,custom||'v57-look-'+p.look,frame.x-13+i*26,frame.y,24,{width:custom?24:17,depth:173,lift:7,...(custom?{frame:24}:{})});}}
      const cards=state.world.together59?.cards;
      if(cards&&state.world.mode!=='solo'){const g=this.floor;g.fillStyle(0x896647,1).fillRoundedRect(card.x,card.y,card.w,card.h,3);g.fillStyle(0xe3c99f,1).fillRoundedRect(card.x+2,card.y+2,card.w-4,card.h-4,2);
        for(const [i,c] of Object.values(cards).entries()){if(i>1||!c.note&&!c.plan)continue;const x=card.x+4+i*14;g.fillStyle(i?0xe8bdc7:0xc6dec0,1).fillRoundedRect(x,card.y+6,12,27,2);g.fillStyle(0x987854,1).fillCircle(x+6,card.y+8,1);g.lineStyle(.7,0x8d7867,.7).lineBetween(x+2,card.y+16,x+10,card.y+16).lineBetween(x+2,card.y+22,x+10,card.y+22);}}
      if(d.toy)this.sprite('collection58-toy','v58-toy',515,480,22,{width:22,depth:480});
    }
    finishes60(state,mode){return (annex60(mode)?state.world.house60?.rooms?.[mode]:state.world.home53)?.finishes||{};}
    drawFinishes60(state,mode){
      const f=this.finishes60(state,mode);
      for(const [i,part] of ['wall','floor','curtain'].entries()){const key='v60-finish-'+part+'-'+f[part];if(this.textures.exists(key))this.sprite('finish60-'+part,key,600,588,432,{width:1000,depth:-1999+i});}
    }
    drawFurniture60(state,mode,f){
      const [x,y]=furniturePos(f),finish=this.finishes60(state,mode),style=finish.style&&finish.style!=='inherit'?finish.style:(state.world.collection58?.style||'classic');
      const side=f.rotation===90,styled='v60-'+style+'-'+f.item+(side?'-side':''),variant='v58-'+style+'-'+f.item,base='rc1-'+f.item;
      const key=this.textures.exists(styled)?styled:this.textures.exists(variant)?variant:this.textures.exists(base)?base:'life-'+f.item;
      const wide=['sofa','doublebed','sideboard'].includes(f.item),rug=f.item==='rug';
      if(!rug){const g=this.floor,py=y*pitch;for(let i=3;i>=1;i--)g.fillStyle(0x372e25,.065).fillEllipse(x,py-2, (wide?104:67)*(1+i*.08),10+i*5);}
      let height=rug?60:wide?100:85,width=rug?100:wide?108:82;
      if(key.startsWith('v60-')){ // New directional props must keep their native aspect ratio.
        width=({rug:side?86:100,bed:side?105:80,doublebed:side?125:110,sofa:108,table:95,nightstand:58,dresser:77,sideboard:108,plant:82,lamp:82,hearth:82,bookshelf:82})[f.item]||82;
        const frame=this.textures.getFrame(key);height=width*frame.height/frame.width;
      }
      this.sprite('interior-'+f.slot,this.prop67(f.item,style,side,key)||this.furniture66(key),x,y,height,{width,depth:rug?-800:y});
      if(f.item==='table'){const served=f.supper60,active=state.players?.find(p=>p.scene===mode&&p.lifePose?.kind==='eat'&&p.lifePose?.slot===f.slot&&p.lifePose?.recipe&&p.lifePose.until>state.now);const meal=served||(active?{recipe:active.lifePose.recipe,eaten:[]}:null);if(meal){const asset='v60a6-'+meal.recipe;if(this.textures.exists(asset)){this.sprite('supper60-'+f.slot,asset,x,y,40,{width:53,depth:y+1,lift:29});this.label('supper60-'+f.slot,served?(meal.eaten.length?'留给伙伴的一份':'两人份料理'):'享用料理中',x,y*pitch-78,'#ffe6bf',11);if(!this.reducedMotion&&meal.recipe!=='herb_salad'){const g=this.effects;for(let j=0;j<3;j++){const f=(this.time.now/1500+j/3)%1;g.lineStyle(1.5,0xfff3da,.45*(1-f)).lineBetween(x-9+j*9+Math.sin(f*6)*3,y*pitch-58-f*12,x-7+j*9,y*pitch-65-f*12);}}}}}

    }
    drawAnnex60(state,mode){
      const q=state.world.house60?.rooms?.[mode];if(!q)return;
      for(const f of q.furniture||[])this.drawFurniture60(state,mode,f);
      if(mode==='kitchen60'){this.sprite('kitchen60-counter','v60-kitchen-counter',805,240,72,{width:150,depth:205,lift:10});this.landmark('kitchen60-cook','共同厨房',805,240,'kitchen',{size:34,dx:75,sign:true});}
      // Bedroom's wall artwork is already painted in the room texture.
    }
    drawInterior(state,now,t){
      const w=state.world;
      for(let i=0;i<interiorSlots.length;i++){
        const f=(w.interior||[]).find(v=>v.slot===i);
        const [x,y]=f?furniturePos(f):interiorSlots[i];
        if(f)this.drawFurniture60(state,'interior',f);
        else if(!(w.interior||[]).some(v=>v.pos)&&this.viewer&&Math.hypot(this.viewer.x-x,this.viewer.y-y)<65){this.floor.lineStyle(1,0xe3dfc8,.24).strokeRoundedRect(x-30,y*pitch-12,60,24,7);this.label('slot-'+i,String(i+1),x,y*pitch,'#e3dfc8',10);}
      }
      if(state.homecoming?.gift){this.sprite('v56-surprise','v56-envelope',650,505,32,{width:46,depth:506});this.label('v56-surprise','给你的心意',650,505*pitch-44,'#f8e6be',11);}
      const bouquet=w.garden55?.display;if(bouquet&&this.textures.exists('v55-vase-'+bouquet)){const table=(w.interior||[]).find(v=>v.item==='table');const [x,y]=table?furniturePos(table):[805,240];this.sprite('v55-bouquet','v55-vase-'+bouquet,x,y,35,{width:34,depth:y+2,lift:table?35:30});}
      const shelf=(w.interior||[]).find(v=>v.item==='bookshelf');const exhibit=w.home44?.display;if(shelf&&exhibit){const [x,y]=furniturePos(shelf);this.sprite('home44-exhibit',exhibit==='cave'?'crystal':exhibit==='fish'?'pond':'boat32',x,y,25,{width:30,depth:y+1,lift:45});this.label('home44-exhibit',({island:'远航纪念',fish:'海钓纪念',cave:'萤石纪念'})[exhibit],x,y*pitch-90,'#ffe1a4',11);}
      const owner=state.players.find(p=>p.id===w.exploration?.pet_follow);if(!state.atmosphere&&(!owner||owner.scene==='sea'))this.sprite('cat','v54-pet-'+(w.exploration?.pet_species||'cat'),480,475,42,{width:48});if(!this.quiet64)this.label('cat',owner?'宠物休息点':w.life?.pet_name||'小橘',480,475*pitch-40,'#ffe0ab',12);
      if(!state.navigation){this.landmark('exit','回到海岸',600,505,'home',{size:52,sign:true});}
      this.landmark('kitchen','厨房',805,240,'kitchen',{size:65,sign:true});this.sprite('pet-nest','v54-nest-'+(w.exploration?.pet54?.nest||'mint'),480,475,29,{width:67,depth:474});this.landmark('pet','宠物小窝',480,475,'seat',{size:28,dx:38,badge:true});
    }
    drawTown(state,now,t){
      const td=state?.world?.town||{};const e=state?.exploration?.event;if(e){this.landmark('event',e.name,760,395,'flag',{size:45,sign:true});if(e.key==='merchant'){this.sprite('event-merchant',dailyOutfit('mystic-alt'),760,395,72);this.label('event',e.name,760,395*pitch-80,'#ffe0a5',12);}else for(let i=0;i<6;i++){const a=i*1.047+t*.5;const x=760+Math.cos(a)*30,y=395*pitch+Math.sin(a)*18;if(e.key==='meteor'){this.effects.lineStyle(2,0xd9e8ff,.7).lineBetween(x-14,y-20,x,y);this.effects.fillStyle(0xe1f0ff,.9).fillCircle(x,y,2);}else{this.effects.fillStyle(0xffce80,.22).fillCircle(x,y,8);this.effects.fillStyle(0xffc077,.85).fillRoundedRect(x-3,y-5,6,10,2);}}}for(const [key,x,y,asset,label] of [['forge',350,220,'lodge','铁匠工坊'],['market',650,220,'cottage','海滨集市'],['inn',870,235,'lodge','海风驿站']]){this.shadow(x,y,115);this.sprite(key,asset,x,y,143);}
      for(const [key,x,y,label] of [['forge-npc',350,300,'锻造'],['market-npc',650,300,'交易'],['dock',870,460,'双人出海'],['exit',240,505,'回家']]){if(key==='exit'&&state.navigation)continue;this.landmark(key,label,x,y,({'forge-npc':'forge','market-npc':'market',dock:'dock',exit:'home'})[key],{size:key==='dock'?79:58,sign:true});if(key.endsWith('npc')&&!state.atmosphere)this.sprite(key,dailyOutfit('warden-alt'),x+32,y,67);}
      for(let i=0;i<6;i++){const x=420+i%3*120,y=400+Math.floor(i/3)*70,f=td.plots?.[i];if(f){const ripe=f.ready<=now;for(let j=0;j<3;j++)this.sprite(`crop-${i}-${j}`,ripe?'crop32-'+f.crop:'sprout',x+(j-1)*23,y-3,ripe?34:23,{width:ripe?26:19});this.landmark('plot-'+i,`${{herb:'香草',tomato:'番茄',wheat:'小麦'}[f.crop]} · ${ripe?'成熟':Math.ceil(f.ready-now)+'秒'}`,x,y,'plant',{size:27,dx:37,badge:true,muted:!ripe});}else this.landmark('plot-'+i,`${i+1}号田 · 空地`,x,y,'plant',{size:29,dx:34,badge:true});}
    }
    drawIsland(state,now,t,kind){const v=state.exploration?.voyage||{},obs={fern:[[440,240,40],[690,345,46]],amber:[[520,245,45],[690,410,44]],moon:[[475,245,45],[760,370,42]]}[kind];for(const [i,[x,y,r]] of obs.entries()){this.shadow(x,y,r*2);this.sprite('grove-'+i,'grove',x,y,110,{width:r*2.3});}this.landmark('island-exit','共同登船',290,480,'dock',{size:65,sign:true});if(!v.herbs)this.sprite('island-herb','crop32-herb',465,365,54);this.landmark('island-herb',v.herbs?'已采集':'海岛香草',465,365,'plant',{size:35,dx:22,muted:v.herbs});const ready=!v.collected&&!(state.world.exploration?.islands?.[kind]?.cache_at>now);if(ready)this.sprite('island-chest','cache32',820,260,57);this.landmark('island-chest',ready?'遗迹宝箱 · 双人':'宝箱已取走',820,260,'cache',{size:42,dx:31,muted:!ready,sign:true});}
    drawSea(state,now,t){for(const [i,[x,y]] of [[540,395],[830,445]].entries()){this.landmark('landing-'+i,(({fern:'蕨语岛',amber:'琥珀湾',moon:'月影礁'})[state.exploration?.voyage?.destinations?.[i]]||'岛屿')+' · 登陆',x,y,'dock',{size:61,sign:true});}this.landmark('fishing','双人海钓',710,450,'fish',{size:53,sign:true});for(const [slot,f] of Object.entries(state.exploration?.fishing||{})){const p=state.players.find(q=>String(q.id)===slot);if(p&&p.scene==='sea'&&now<f.expires){const x=p.x+38,y=p.y+32;this.effects.lineStyle(1,0xe0e3cc,.8).lineBetween(p.x,p.y*pitch-34,x,y*pitch);this.effects.fillStyle(now>=f.bite?0xffce7d:0xffffff,.95).fillCircle(x,y*pitch+Math.sin(t*7)*2,4);}}const td=state?.world?.town||{};this.landmark('port','港口 · 返航',260,475,'dock',{size:65,sign:true});if(!(td.cache_at>now)){this.sprite('cache','cache32',735,175,39,{width:35});this.landmark('cache','漂流宝箱',735,175,'cache',{size:38,dx:25,sign:true});}else this.landmark('cache','宝箱已取走',735,175,'cache',{size:31,muted:true,sign:true});}
    drawRegion(state,mode,t){
      for(const [i,[x,y,r]] of (state.navigation?.obstacles?.[mode]||[]).entries()){this.shadow(x,y,r*2);this.sprite('region-obs-'+i,mode==='forest'?'grove':'pillar',x,y,mode==='forest'?130:105,{width:r*2.2});}
      if(mode!=='cave'){this.sprite('survey-stone','waystone',600,300,78);this.landmark('survey-stone','调查路标',600,300,'trail',{size:40,dx:34,sign:true});}
      for(const q of state.secrets?.points||[]){if(q.scene!==mode)continue;const [x,y]=q.point;
        if(q.id==='falls'){this.floor.fillStyle(0x73b7c1,.55).fillEllipse(x,y*pitch,82,36);for(let i=0;i<8;i++){const u=(t*.65+i/8)%1;this.effects.fillStyle(0xd2f0ed,.7*(1-u)).fillEllipse(x-25+i*7,y*pitch-52+u*58,3,15);} }
        else if(q.id==='clue')this.sprite('secret-clue','grove',x,y,100,{width:70});else if(!q.found)this.sprite('secret-cache','cache32',x,y,62);
        this.landmark('secret-'+q.id,q.name+(q.found?' · 已发现':q.id==='cache'?' · 双人':''),x,y,q.id==='cache'?'cache':'observe',{size:33,dx:32,muted:q.found,sign:true});
      }
      const event=state.secrets?.event;if(event?.scene===mode&&!event.claimed){const [x,y]=event.point;this.landmark('secret-event',event.name,x,y,'flag',{size:50,sign:true});}

    }
    drawGates(state,mode,t){for(const e of state.navigation.edges||[]){if(e.from!==mode||e.kind!=='walk')continue;const [x,y]=e.point;this.landmark('gate-'+e.to,state.navigation.names[e.to]+(e.locked?' · 未解锁':''),x,y,this.gateKind(e.to),{size:e.to==='cave'?82:e.to==='park'?75:56,dx:e.to==='interior'?36:0,muted:e.locked,sign:true});}}
    drawNavigation(me,nav,t){
      const path=nav.route||[ [me.x,me.y], nav.point ];let total=0;
      if(!nav.unrouted)for(let j=1;j<path.length;j++){const [ax,ay]=path[j-1],[bx,by]=path[j],len=Math.hypot(bx-ax,by-ay);if(len<1)continue;
        for(let i=24-((total-t*22)%24+24)%24;i<len&&total+i<320;i+=24){if(total+i<18)continue;const x=ax+(bx-ax)*i/len,y=(ay+(by-ay)*i/len)*pitch,ux=(bx-ax)/len,uy=(by-ay)/len*pitch;this.floor.lineStyle(2,0xd8f1c9,.72).lineBetween(x-ux*5-uy*4,y-uy*5+ux*4,x,y).lineBetween(x,y,x-ux*5+uy*4,y-uy*5-ux*4);}total+=len;if(total>320)break;}
      const [x,y]=nav.point;this.landmark('nav',nav.label||'目的地',x,y,'flag',{size:34,dx:25,focus:false,sign:true});
    }
    drawYard60(state,now,t){
      const yard=state.world.yard60||{},pieces=yard.pieces||[],sizes={bed:40,path:28,fence:45,bench:52,swing:105,lamp:70,shell:30,stone:29};
      const weather=state.atmosphere?.weather||'clear',night=state.atmosphere?.phase==='night';
      for(const f of pieces){const x=[340,470,730,860][f.cell%4],y=[235,315,395][Math.floor(f.cell/4)],base='yard-'+f.id;
        this.sprite(base,'v60a3-'+(f.item==='swing'?'swing-frame':f.item),x,y,sizes[f.item],{depth:f.item==='path'?-620:y});
        if(f.item==='swing'){const active=state.players.some(p=>p.scene==='yard60'&&p.lifePose?.yardId===f.id);const sway=active&&!this.reducedMotion?Math.sin(now*2.3)*4:0;this.sprite(base+'-seat','v60a3-swing-seat',x,y,105,{depth:y+1,lift:sway});}
        if(f.item==='bed'&&f.flower){const ripe=f.flower.ready<=now;for(let j=0;j<3;j++)this.sprite(base+'-flower-'+j,ripe?'v55-flower-'+f.flower.kind:'sprout',x-19+j*19,y-8+(j%2)*5,ripe?32:17,{width:ripe?30:19,depth:y+1,lift:6});}
        if(f.item==='lamp'&&night)this.warmPool(x,y+10,65,.65);
        if(f.item==='bed'&&f.flower?.ready<=now&&weather==='clear'&&!night&&yard.season!=='winter'&&!this.reducedMotion){const px=x+Math.sin(t*.9+f.id)*32,py=y*pitch-38+Math.cos(t*1.3+f.id)*13,wing=2+Math.abs(Math.sin(t*11))*4;this.effects.fillStyle(0xffdfad,.9).fillEllipse(px-wing*.6,py,wing*1.5,5).fillEllipse(px+wing*.6,py,wing*1.5,5);}
      }
      if(!this.reducedMotion&&weather==='clear'&&!night){for(let i=0;i<18;i++){const x=240+(i*137+t*10)%720,y=100+(i*31+t*5)%265;const color=yard.season==='winter'?0xf9f7ed:yard.season==='autumn'?0xd69e65:0xf4c1c9;this.effects.fillStyle(color,.48).fillEllipse(x,y,4,2.4);}}
      this.label('yard-name',({spring:'春日花信',summer:'夏日绿荫',autumn:'秋日暖阳',winter:'冬日静雪'})[yard.season]||'四季小院',600,94,'#fff3d9',15);
    }
    createWildArt(key){
      // World-to-texture transform: x-100, y*0.72. Cached once per district.
      const mode=key.slice(5),bay=mode==='hiddenbay',ruins=mode==='lostruins';
      const tex=this.textures.createCanvas(key,1000,432),ctx=tex.context;
      const path=(d,fill,stroke,width=1)=>{const p=new Path2D(d);if(fill){ctx.fillStyle=fill;ctx.fill(p);}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke(p);}};
      const oval=(x,y,rx,ry,fill)=>{ctx.fillStyle=fill;ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);ctx.fill();};
      const grad=ctx.createLinearGradient(0,0,0,432);grad.addColorStop(0,bay?'#658f98':ruins?'#4c635d':'#456b58');grad.addColorStop(1,bay?'#3c7681':ruins?'#82917a':'#96ad7e');ctx.fillStyle=grad;ctx.fillRect(0,0,1000,432);
      path('M32 52Q180 2 472 35Q775 0 964 54L985 333Q934 415 720 402Q463 439 227 410L20 370Z',bay?'#dfd0a9':'#a4ad8b',bay?'#f1dfb6':'#647967',5);
      path('M50 62Q220 20 450 53Q730 26 940 67L955 318Q893 388 716 378Q465 420 230 390L43 355Z',bay?'#96af8c':ruins?'#8e9d87':'#829d75');
      path('M145 364Q320 330 380 250Q475 205 600 260Q690 300 850 290M380 250Q360 175 440 165M600 260Q770 206 890 225M380 250Q420 340 650 341',null,ruins?'#b5b5a0':'#d8c8a5',18);
      let seed=bay?217:ruins?391:93;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
      for(let i=0;i<320;i++){const x=60+rand()*890,y=60+rand()*315;oval(x,y,1+rand()*3,1,i%8===0?'#e0cf9e':'#718b71');}
      const obstacles=bay?[[350,230,35],[680,330,62],[870,235,32]]:ruins?[[355,235,42],[620,325,48],[875,240,40]]:[[340,240,34],[690,350,42],[865,210,34]];
      for(const [wx,wy,rad] of obstacles){
       const x=wx-100,y=wy*.72;oval(x,y,rad+10,rad*.7+7,'#526f61');
       if(bay&&rad>50){oval(x,y,rad+4,rad*.7,'#bac9b2');oval(x,y,rad,rad*.65,'#518d99');for(let i=0;i<6;i++)path('M'+(x-38+i*13)+' '+(y-12+i%2*18)+'q9 -4 18 0',null,'#adcebf',1);}
       else if(ruins||bay){path('M'+(x-rad)+' '+y+'l12 -36 22 -12 28 10 15 39 -20 12Z','#a0a99a','#65786e',2);path('M'+(x-20)+' '+(y-15)+'l20 -10 13 13',null,'#d1c8ad',2);}
       else{for(let i=0;i<7;i++){const px=x-rad*.65+i*rad*.22,py=y+Math.sin(i)*6;path('M'+px+' '+py+'q-4 -28 5 -58',null,'#3e6850',5);for(let b=0;b<3;b++)path('M'+(px+2)+' '+(py-16-b*13)+'l'+(i%2?16:-16)+' -7',null,'#a9c58c',3);}}
      }
      for(let i=0;i<18;i++){const x=75+i*50,y=55+Math.sin(i*1.3)*9;oval(x,y,18,8,'#66896b');}
      // FINAL: atmospheric detail is baked into the same ground texture, not new live sprites.
      // Keep solid silhouettes inside existing obstacle footprints or outside walking bounds;
      // all interior meadow marks, paving and sand ripples are low, passable details.
      const tree=(x,y,h,w,tone)=>{
        oval(x+5,y+2,w*.64,7,'#36594c55');
        path('M'+(x-2)+' '+y+'L'+(x-4)+' '+(y-h*.7)+'L'+(x+3)+' '+(y-h*.7)+'L'+(x+4)+' '+y+'Z','#6b7453');
        const colors=tone?['#426c59','#5b8466','#8da77b']:['#385c50','#557861','#77956a'];
        for(let i=0;i<5;i++){const a=i*2.4;oval(x+Math.cos(a)*w*.28,y-h*.62+Math.sin(a)*h*.16,w*.43,h*.23,colors[i%3]);}
        oval(x-w*.14,y-h*.77,w*.25,h*.12,'#a5b88a77');
      };
      // Soft ground variation and wild grass tufts break up the uniform green.
      for(let i=0;i<95;i++){
        const x=62+rand()*890,y=66+rand()*310;
        const rr=8+rand()*22;oval(x,y,rr,rr*.28,i%3===0?'#c2bd8a32':'#557d6240');
        if(i%4===0){for(let k=0;k<4;k++){const px=x+k*3-5;path('M'+px+' '+y+'q'+(k-2)*2+' -5 '+(k-1)+' -10',null,'#52765b99',1);}}
      }
      if(!bay){
       // A layered grove beyond the upper walkable edge, with depth and varied silhouettes.
       for(let i=0;i<24;i++){const x=45+i*40,y=77+Math.sin(i*.85)*10;tree(x,y,38+rand()*37,22+rand()*17,i%2);}
       if(!ruins){
        for(const [wx,wy,rad] of obstacles){const x=wx-100,y=wy*.72;for(let i=0;i<10;i++){const px=x-rad*.67+i*rad*.15,py=y+Math.sin(i*2)*5,h=52+rand()*40;path('M'+px+' '+py+'q-5 -'+(h*.58)+' 2 -'+h,null,i%2?'#526e4e':'#39644f',4);for(let k=1;k<5;k++){const yy=py-h*k/5;path('M'+px+' '+yy+'l'+(i%2?13:-13)+' -5',null,'#88aa79',2);}}}
       }else{
        // Worn flagstones and carved stone remains; standing pieces occupy collision circles.
        for(let i=0;i<21;i++){const x=170+i*31,y=355-55*Math.sin(i*.21);path('M'+x+' '+y+'l13 -7 23 4 2 8 -29 3Z','#b5b9a2','#859285',1);}
        for(const [wx,wy,rad] of obstacles){const x=wx-100,y=wy*.72;for(let i=0;i<3;i++){const px=x-18+i*18,h=32+i%2*19;path('M'+(px-8)+' '+y+'v-'+h+'l5 -4 12 3v'+(h+1)+'Z','#929e95','#566f66',2);path('M'+(px-5)+' '+(y-h+11)+'h13',null,'#c0c2a9',2);oval(px,y+1,10,4,'#536e5b55');}}
       }
      }else{
       // Transparent surf, tide lines, weathered sand, reeds and coastal stones.
       for(let k=0;k<4;k++)path('M34 '+(381+k*8)+'Q208 '+(422+k*8)+' 420 '+(407+k*7)+'T785 '+(406+k*6)+'Q910 '+(396+k*6)+' 978 '+(351+k*8),null,k%2?'#b8dbcb66':'#dbe8cd99',1.8);
       for(let i=0;i<28;i++){const x=55+i*32,y=376+Math.sin(i*.6)*9;oval(x,y,8+rand()*7,3+rand()*2,'#8e9c8b');oval(x-2,y-1,5,2,'#c4c4a8');}
       for(let i=0;i<16;i++){const a=i*.7,x=580+Math.cos(a)*64,y=237+Math.sin(a)*43;path('M'+x+' '+y+'q-3 -9 0 -14M'+(x+3)+' '+y+'q4 -10 2 -15',null,'#657e56',1.5);}
       for(let i=0;i<13;i++)tree(65+i*67,77+Math.sin(i)*8,29+rand()*24,19+rand()*13,i%2);
      }
      // Near-entry ground details stay in the first mobile camera viewport.
      for(let i=0;i<18;i++){const x=120+rand()*230,y=306+rand()*64;oval(x,y,5+rand()*6,2,'#c2bba17a');if(i%3===0)path('M'+x+' '+y+'q-4 -5 -3 -10M'+x+' '+y+'q4 -7 5 -11',null,bay?'#7a9369':'#557d5b',1.4);}
      // The pilot is baked once into the existing canvas, not an extra texture.
      if(paintMiniatureGround474(ctx,mode))gradeLandscape474(ctx,1000,432,mode);
      tex.refresh();
      // Tiny reusable sprites for wildlife and treasure, allocated only on first entry.
      const make=(id,w,h,draw)=>{if(this.textures.exists(id))return;const v=this.textures.createCanvas(id,w,h);draw(v.context);v.refresh();};
      make('wild-deer',84,72,g=>{g.fillStyle='#b6a28b';g.beginPath();g.ellipse(36,42,26,13,0,0,7);g.fill();g.beginPath();g.ellipse(65,24,9,13,-.4,0,7);g.fill();g.strokeStyle='#86795f';g.lineWidth=4;g.beginPath();g.moveTo(52,40);g.lineTo(63,25);for(const x of [23,42,53]){g.moveTo(x,48);g.lineTo(x-2,68);}g.stroke();g.fillStyle='#f3e8d0';for(const [x,y] of [[25,36],[36,42],[44,34]]){g.beginPath();g.arc(x,y,3,0,7);g.fill();}g.fillStyle='#3c4b43';g.fillRect(68,20,3,3);});
      make('wild-moth',54,42,g=>{g.fillStyle='#b7cbd1';for(const x of [15,39]){g.beginPath();g.ellipse(x,17,13,11,x<27?-.6:.6,0,7);g.fill();}g.fillStyle='#e7ddae';g.fillRect(25,10,4,22);});
      make('wild-bird',62,42,g=>{g.fillStyle='#548fa5';g.beginPath();g.ellipse(28,25,17,10,-.2,0,7);g.fill();g.beginPath();g.arc(44,17,9,0,7);g.fill();g.fillStyle='#d5ae75';g.beginPath();g.moveTo(51,17);g.lineTo(61,20);g.lineTo(51,24);g.fill();g.fillStyle='#e0c6a0';g.beginPath();g.ellipse(29,29,9,5,0,0,7);g.fill();});
      make('wild-chest',68,48,g=>{g.fillStyle='#6b5c48';g.fillRect(5,19,58,25);g.fillStyle='#b79765';g.beginPath();g.roundRect(5,5,58,24,8);g.fill();g.fillStyle='#ded0a1';g.fillRect(29,22,10,12);g.strokeStyle='#806e52';g.lineWidth=3;g.strokeRect(5,19,58,25);});
      make('wild-pavilion',142,116,g=>{
       const p=(d,fill,stroke)=>{const s=new Path2D(d);g.fillStyle=fill;g.fill(s);if(stroke){g.strokeStyle=stroke;g.lineWidth=2;g.lineJoin='round';g.stroke(s);}};
       p('M12 98L118 98L136 111L27 115Z','#919780','#586c5d');
       for(const x of [29,103])p('M'+x+' 47h9v52h-9Z','#8d765b','#5d5948');
       p('M7 49L39 21L69 5L104 23L135 49L112 54L70 30L29 54Z','#4f675c','#3b5047');
       p('M16 47L70 18L125 47L111 47L70 31L31 48Z','#768873');
       p('M62 40h14v9H62Z','#c7ac70');p('M67 49h4v13h-4Z','#bca56e');p('M61 62h16l-4 9H65Z','#c3ac73','#887d56');
       p('M25 97h85v6H25Z','#b3a687','#6f7663');
      });
      make('wild-arch',144,126,g=>{
       const p=(d,fill,stroke)=>{const s=new Path2D(d);g.fillStyle=fill;g.fill(s);if(stroke){g.strokeStyle=stroke;g.lineWidth=2;g.lineJoin='round';g.stroke(s);}};
       p('M10 117L18 61L32 28L57 12L94 16L121 43L136 115L106 120L97 75L84 55L67 52L50 66L39 118Z','#80968e','#506d68');
       p('M18 61L32 28L57 12L94 16L115 36L98 35L68 29L44 43L34 66Z','#b4b5a0','#73877b');
       p('M11 116L19 84L30 80L24 112L39 118Z','#667e76');p('M102 82L118 61L129 101L135 115L106 120Z','#6c857c');
       p('M38 35L57 27L84 29L94 38L77 42L54 44Z','#7d9a73');
      });
      make('wild-stone',72,74,g=>{g.fillStyle='#a0aaa0';g.beginPath();g.moveTo(12,67);g.lineTo(19,12);g.lineTo(52,5);g.lineTo(62,67);g.closePath();g.fill();g.strokeStyle='#d4cfaf';g.lineWidth=3;for(let i=0;i<4;i++){g.beginPath();g.moveTo(27,23+i*10);g.lineTo(46,23+i*10);g.stroke();}});
    }
    drawWildJourney(state,mode,t){
      const f=state.wildjourney;if(!f)return;
      const assets={bamboo_deer:'wild-deer',ruins_moth:'wild-moth',bay_kingfisher:'wild-bird'};
      for(const q of f.targets){if(q.scene!==mode||!q.visible)continue;const [x,y]=q.point,phase=this.reducedMotion?0:Math.sin(t*.8);
        if(q.kind==='animal')this.sprite(q.id,assets[q.id],x+phase*9,y+phase*3,q.id==='bamboo_deer'?54:29,{width:q.id==='bamboo_deer'?63:37});
        else {const special=q.id==='bamboo_bell'?'wild-pavilion':q.id==='bay_arch'?'wild-arch':null;this.sprite(q.id,special||(q.kind==='treasure'?'wild-chest':'wild-stone'),x,y,special?94:q.kind==='treasure'?42:64,{width:special?118:q.kind==='treasure'?58:54,alpha:q.found?.78:1});}
        const repeat=q.kind==='animal'&&q.found;this.landmark(q.id,q.kind==='treasure'&&!q.found?'隐秘线索':q.name+(repeat?' · 再次观察':q.found?' · 已发现':''),x,y,q.kind==='treasure'?'flag':q.kind==='animal'?'observe':'trail',{size:repeat?23:33,sign:!repeat,muted:q.found&&!repeat});
      }
      const event=f.event;if(event?.scene===mode&&!event.claimed){const [x,y]=event.point;this.landmark('wild-event-'+event.id,event.name,x,y,'flag',{size:43,sign:true});if(event.id==='merchant')this.sprite('wild-merchant',dailyOutfit('mystic-alt'),x,y,64);}
    }
    createCoastFarmArt(){
      // Original, small cached canvases: no new first-screen requests and no per-frame texture generation.
      const make=(key,w,h,paint)=>{const texture=this.textures.createCanvas(key,w,h);paint(texture.context,w,h);texture.refresh();};
      const path=(ctx,d,fill,stroke,width=1)=>{const p=new Path2D(d);if(fill){ctx.fillStyle=fill;ctx.fill(p);}if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke(p);}};
      const oval=(ctx,x,y,rx,ry,fill)=>{ctx.fillStyle=fill;ctx.beginPath();ctx.ellipse(x,y,rx,ry,0,0,Math.PI*2);ctx.fill();};
      make('coastfarm-ground',1000,432,(ctx)=>{
        const sea=ctx.createLinearGradient(0,0,1000,432);sea.addColorStop(0,'#86b7ae');sea.addColorStop(1,'#416f77');ctx.fillStyle=sea;ctx.fillRect(0,0,1000,432);
        path(ctx,'M44 24 Q280 -6 492 19 Q710 1 959 38 L983 329 Q941 397 765 405 Q584 432 427 408 Q224 429 36 377Z','#e2d4a9','#eff1cb',5);
        const grass=ctx.createLinearGradient(0,0,0,432);grass.addColorStop(0,'#9fb687');grass.addColorStop(.6,'#8ca87b');grass.addColorStop(1,'#789a76');
        path(ctx,'M60 43 Q280 12 492 37 Q710 20 943 55 L959 322 Q915 375 761 384 Q584 411 427 386 Q224 408 57 360Z',grass);
        // Deliberate shore and walking corridors; ponds align with authoritative circles.
        path(ctx,'M500 377 Q490 337 500 286 Q482 247 440 232 Q390 211 264 232 M500 286 Q557 259 675 274 L830 277 M500 286 Q449 301 150 309 M500 234 Q490 170 384 157 Q464 136 550 139 Q685 125 794 192',null,'#d0bf97',24);
        path(ctx,'M500 377 Q490 337 500 286 Q482 247 440 232 Q390 211 264 232 M500 286 Q557 259 675 274 L830 277 M500 286 Q449 301 150 309 M500 234 Q490 170 384 157 Q464 136 550 139 Q685 125 794 192',null,'#e4d4b1',17);
        for(const [x,y,rx,ry] of [[550,187,90,64],[775,274,77,55]]){
          oval(ctx,x,y,rx+8,ry+6,'#698b75');oval(ctx,x,y,rx,ry,'#b9c9ae');oval(ctx,x,y,rx-5,ry-4,'#689a9a');oval(ctx,x,y+8,rx-12,ry-14,'#53868d');
          for(let i=0;i<8;i++){const a=i*1.37,px=x+Math.cos(a)*(rx-9),py=y+Math.sin(a)*(ry-5);oval(ctx,px,py,6,3,'#a0bc81');if(i%2===0)oval(ctx,px,py-1,2,2,'#e4d1a1');}
          for(let i=0;i<5;i++){const px=x-30+i*14,py=y-12+i%2*13;path(ctx,'M'+px+' '+py+'q10 -5 20 0',null,'#b4d5c6',1);}
        }
        // Stable seeded texture, reeds, clover and scattered stones.
        let seed=381;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
        for(let i=0;i<410;i++){const x=70+rand()*855,y=56+rand()*289;if(Math.hypot((x-550)/90,(y-187)/64)<1.13||Math.hypot((x-775)/77,(y-274)/55)<1.1)continue;oval(ctx,x,y,1+rand()*3,1, i%7===0?'#e4d1ab':'#78966e');}
        for(let i=0;i<24;i++){const x=65+i*36,y=52+Math.sin(i*1.6)*8;oval(ctx,x,y,15,7,'#688969');oval(ctx,x-5,y-4,12,9,'#759768');}
        for(let i=0;i<18;i++){const x=65+i*50,y=361+Math.sin(i)*10;oval(ctx,x,y,11,5,'#b2ad90');}
        // Same pigment, contact shadows and quiet flora as the bamboo pilot.
        if(paintMiniatureGround474(ctx,'coastfarm'))gradeLandscape474(ctx,1000,432,'coastfarm');
      });
      make('coastfarm-coop',160,132,ctx=>{
        oval(ctx,81,120,65,9,'#526a53');path(ctx,'M25 52H132V116H25Z','#c5ab80','#776d55',3);
        for(let y=65;y<115;y+=12)path(ctx,'M28 '+y+'H129',null,'#9d8968',2);
        path(ctx,'M11 55L78 9L146 55L132 63L78 27L24 63Z','#9b6951','#654f40',3);
        for(let i=0;i<5;i++)path(ctx,'M'+(78-i*10)+' '+(16+i*7)+'L'+(140-i*10)+' '+(57-i*1.3),null,'#c08a65',2);
        path(ctx,'M63 117V81Q78 61 95 81V117Z','#5c5546','#e0c197',3);
        path(ctx,'M63 115L51 130H98L94 115Z','#a88d68','#73604e',2);
        path(ctx,'M35 76H52V91H35Z','#719a9a','#e0c59c',3);
        path(ctx,'M108 76H121V91H108Z','#719a9a','#e0c59c',3);
      });
      make('coastfarm-lighthouse',88,150,ctx=>{
        oval(ctx,44,143,34,6,'#526a53');path(ctx,'M24 141L31 51H57L64 141Z','#e2d6b8','#6e827b',3);
        path(ctx,'M29 75H59L61 95H27Z','#b17c61');
        path(ctx,'M24 48H64V60H24Z','#777a67','#5c655d',2);
        path(ctx,'M31 23H57V48H31Z','#8eb8b7','#4d706c',3);path(ctx,'M44 24V47',null,'#4d706c',2);
        path(ctx,'M23 24L44 6L65 24Z','#9d6954','#645749',2);
        path(ctx,'M38 140V122Q44 115 50 122V140Z','#655d4a');
      });
      make('coastfarm-board',96,91,ctx=>{
        oval(ctx,48,86,35,5,'#516d55');path(ctx,'M17 40V86H24V40M72 40V86H79V40','#8c7554','#675b48',2);
        path(ctx,'M9 20H87V64H9Z','#795f47','#514b3b',2);
        path(ctx,'M14 24H82V60H14Z','#b49a72');
        path(ctx,'M23 28H50V54H23Z M56 32H76V54H56Z','#e2d2a4');
        for(let i=0;i<3;i++)path(ctx,'M27 '+(34+i*6)+'H45',null,'#9d8b70',1);
        path(ctx,'M5 20L48 6L91 20Z','#a47759','#6c5746',2);
      });
      for(const kind of ['chicken','duck'])make('coastfarm-'+kind,58,52,ctx=>{
        const duck=kind==='duck',base=duck?'#c8ad78':'#f2e7cc',shade=duck?'#a88b59':'#d3c6a6';
        oval(ctx,27,46,21,4,'#567057');
        if(!duck){path(ctx,'M13 30L5 17L15 21L19 14L25 28Z','#a18a65','#7d7055',1);}
        oval(ctx,27,32,17,12,base);oval(ctx,25,32,10,7,shade);oval(ctx,39,22,9,10,base);
        if(!duck)path(ctx,'M34 14L34 7L39 11L44 7L45 15Z','#ad6452');
        path(ctx,duck?'M46 22L55 24L47 28Z':'M46 21L53 24L46 27Z','#c18d51');oval(ctx,42,20,1.8,1.8,'#3a4740');
        if(!duck){path(ctx,'M23 42V47M32 42V47M20 47H26M29 47H35',null,'#b78850',2);}
      });
      make('coastfarm-fish',56,28,ctx=>{path(ctx,'M10 14Q26 0 43 14Q27 28 10 14L2 5V23Z','#d8b77e','#997c57',1.5);oval(ctx,37,12,2,2,'#465451');path(ctx,'M23 7Q28 14 23 21',null,'#b49564',1.5);});
    }
    drawCoastFarm(state,now,t){
      const f=state.coastfarm;if(!f)return;
      this.sprite('coastfarm-coop','coastfarm-coop',350,235,132,{width:160});
      this.sprite('coastfarm-lighthouse','coastfarm-lighthouse',920,205,145,{width:86});
      this.sprite('coastfarm-board','coastfarm-board',575,405,86,{width:91});
      // Stable per-member IDs; bounded to 6 chickens, 6 ducks and 7 fish.
      // Reuse three base textures, tint rare varieties and scale juveniles.
      for(const key of ['chicken','duck','fish']){
        const members=f.animals[key]?.members||[];
        for(const [i,a] of members.entries()){
          const phase=this.reducedMotion?i*2:t*(key==='duck'?.5:.65)+i*2.7,juvenile=a.adult?1:.65;
          const x=key==='chicken'?305+(i%3)*34+Math.sin(phase)*10:key==='duck'?650+Math.cos(phase)*37:875+Math.cos(phase)*35;
          const y=key==='chicken'?277+Math.floor(i/3)*22+Math.cos(phase)*5:key==='duck'?260+Math.sin(phase)*34:380+Math.sin(phase)*26;
          const id='farm-'+key+'-'+a.id,fish=key==='fish';
          this.sprite(id,'coastfarm-'+key,x,y,(fish?16:36)*juvenile,{width:(fish?30:40)*juvenile,flip:Math.cos(phase)<0,alpha:fish?.8:1});
          const sprite=this.entities.get(id);
          const tint=a.variety==='gold'?0xffd58a:a.variety==='brown'?0xb98a68:a.variety==='red'?0xf2a29b:a.variety==='silver'&&key==='duck'?0xc3d5dc:null;
          if(tint!==null){if(sprite.tintTopLeft!==tint)sprite.setTint(tint);}else if(sprite.isTinted)sprite.clearTint();
        }
      }
      this.sprite('farm-shell','v58-shell',250,430,27,{width:31});
      for(let i=0;i<4;i++)this.sprite('farm-meadow-'+i,'crop32-herb',468+i*11,211+i%2*14,29,{width:23});
      for(const q of f.targets){const [x,y]=q.point,v=f.animals[q.id],ready=v?.ready_at&&v.ready_at<=now,found=f.found.includes(q.id);
       this.landmark(q.id,q.name+(ready?' · 可收获':found?' · 已发现':''),x,y,q.kind==='board'?'flag':q.id==='fish'?'fish':q.kind==='animal'?'plant':'observe',{size:35,sign:true,muted:found});
      }
    }
    drawHome(state, now, t, guideGarden) {
      const world = state?.world;
      const h=world?.home44||{},tree=h.tree||{contributors:[],planted_at:null};
      const tx=570,ty=200;const planted=tree.planted_at!=null,progress=planted?Math.max(0,Math.min(1,(now-tree.planted_at+60*(tree.watered_by?.length||0))/600)):0;
      this.shadow(tx,ty,planted?32+progress*48:22);this.sprite('home44-tree',planted?(progress<.18?'sprout':'grove'):'empty-plot',tx,ty,planted?23+progress*96:18,{width:planted?25+progress*68:32});this.landmark('memory-tree',planted?(progress>=1?'共同纪念树':'纪念树生长中'):`${world?.mode==='solo'?'我的纪念树':'共同纪念树'} · ${tree.contributors.length}/${world?.mode==='solo'?1:2}`,tx,ty,'plant',{size:34,dx:32,sign:true});
      for(let i=0;i<3;i++){const x=530+i*40,y=270,f=h.flowers?.[i],ripe=f&&f.ready<=now;this.sprite('home44-bed-'+i,f?(ripe&&this.textures.exists('v55-flower-'+f.kind)?'v55-flower-'+f.kind:ripe?'bloom':'sprout'):'empty-plot',x,y,ripe?28:18,{width:33,depth:-640});if(this.interaction?.key==='garden44'&&this.interaction?.point?.[0]===x&&this.interaction?.point?.[1]===y)this.landmark('memory-bed-'+i,world?.mode==='solo'?'我的花园':'共同纪念花园',x,y,'plant',{size:29,dx:19,badge:true});}

      if(!state?.navigation){this.landmark('party-entry','欢乐游乐园',850,200,'park',{size:75,sign:true});this.landmark('town-entry','海滨小镇',910,335,'town',{size:56,sign:true});}
      this.shadow(360, 230, 133);
      this.shadow(850, 225, 108);
      this.sprite('cottage', 'cottage', 360, 230, 171 + (world?.decor || 0) * 4);
      this.sprite('lodge', 'lodge', 850, 225, 140);
      this.sprite('merchant',dailyOutfit('warden-alt'),780,260,70);this.landmark('home-merchant','海滨商人',780,260,'market',{size:48,dx:-34,sign:true});this.ambientBubble('home-merchant',['今天的海风真舒服。','花圃是不是又开花了？','慢慢生活，也挺好。'],780,260,now,13);
      const [gx, gy] = spots.garden;
      if (guideGarden) this.landmark('garden-guide','共育花圃',gx,gy,'flag',{size:38,dx:-53,sign:true,focus:false});
      for (let index = 0; index < 6; index++) {
        const x = gx + (index % 3 - 1) * 36, y = gy + Math.floor(index / 3) * 30 - 8;
        const planted = world?.plants[index];
        const art = planted ? (planted <= now ? 'bloom' : 'sprout') : 'empty-plot';
        this.sprite(`plot-${index}`, art, x, y, planted ? 23 : 18, {width:32, depth:-650});
      }
      for (const [index, piece] of (world?.furniture || []).entries()) {
        if (furniture.includes(piece.item)) this.sprite(`furniture-${index}`, piece.item, piece.x, piece.y, 38);
      }
      const [bx, by] = spots.bridge;
      this.sprite('bridge', world?.bridge ? 'bridge-fixed' : 'bridge-broken', bx, by + 50, 73, {width:100, depth:-640});
      const [fx, fy] = spots.fish;
      this.sprite('pond', 'pond', fx + 52, fy + 57, 90, {width:164, depth:-641});
      // Compatibility renderer: subtle animated glints inside the existing painted pond.
      if(!(this.reduceQueryR14?.matches??false)){
        const px=fx+65,py=(fy+57)*pitch-43,g=this.waterSurface;
        for(let i=0;i<3;i++){const phase=(t*.30+i/3)%1;g.lineStyle(.7,0xc1eddd,.28*Math.sin(phase*Math.PI));g.strokeEllipse(px,py,7+phase*41,3+phase*19,32);}
        for(let i=0;i<4;i++){const u=t*.7+i*1.7,x=px-18+i*10+Math.sin(u)*3,y=py+Math.cos(u*1.3)*7;g.lineStyle(.8,0xcde7d1,.12+.10*Math.sin(u));g.lineBetween(x-3,y,x+3,y-.6);}
      }
      for (const [key, [x, y, name]] of Object.entries(spots)) {
        if(key==='home'&&state?.navigation)continue;
        this.landmark('spot-'+key,name,x,y,({home:'home',garden:'plant',fish:'fish',bridge:'trail'})[key],{size:key==='fish'?60:45,dx:key==='garden'?-43:key==='bridge'?-33:0,sign:true});
      }
      this.sprite('grove', 'grove', 544, 437, 74);
      this.sprite('grove-west', 'grove', 244, 395, 88);
      this.sprite('grove-east', 'grove', 937, 277, 104);
      this.sprite('home-verge-west','grove',151,280,72,{width:68});
      this.sprite('home-verge-east','grove',1040,390,77,{width:73});
      this.sprite('home-verge-north','grove',685,122,57,{width:59});
      this.sprite('home-verge-south','grove',535,555,65,{width:65});
       this.sprite('feedback-coast-west','grove',82,330,66,{width:62});
       this.sprite('feedback-coast-east','grove',1113,334,68,{width:66});
       this.sprite('feedback-coast-north','grove',600,70,54,{width:54});
       this.sprite('feedback-coast-south','grove',660,599,58,{width:58});
       if(this.viewer&&!this.viewR03){
         for(const [key,label,x,y] of [['walk','海岸散步道',95,338],['garden','花圃与小屋',360,463],['rest','长椅休憩区',460,346],['fish','垂钓海岸',850,525],['east','海滨生活区',1040,333]]){
           if(Math.hypot(this.viewer.x-x,this.viewer.y-y)<85){this.label('home-zone-'+key,label,x,y*pitch+18,'#e9e4c3',11);break;}
         }
       }
      for (const [key, [x, y, label]] of Object.entries(regions)) {
        if (!world?.unlocked?.includes(key)||key==='forest'&&state?.navigation) continue;
        this.landmark('region-'+key,label,x,y,key==='coast'?'flag':'trail',{size:42,sign:true});
      }
      if (world) {
        const step = world.trail?.step || 0;
        const [x, y] = trailPoints[step];
        this.landmark('trail',`路标 ${step + 1}`,x,y,'flag',{size:41,dx:21,focus:false,sign:true});
      }
    }

    drawUmbrellas(actors,state,mode){
      if(state.atmosphere?.weather!=='rain'||!['home','town','forest','mountain','island','park','yard60'].includes(mode))return;
      const wearers=actors.filter(a=>a.umbrella);if(!wearers.length)return;
      const pts=wearers.map(a=>this.motion.get('traveler-'+a.id)||a),shared=pts.length===2&&Math.hypot(pts[0].x-pts[1].x,pts[0].y-pts[1].y)<=62;
      const groups=shared?[{x:(pts[0].x+pts[1].x)/2,y:(pts[0].y+pts[1].y)/2,w:114}]:pts.map(p=>({...p,w:76}));
      for(const p of groups){const g=this.effects,x=p.x,y=p.y*pitch-92,w=p.w;g.lineStyle(3,0x82755d,.95).lineBetween(x,y+2,x,y+46);g.fillStyle(0x526d68,.22).fillEllipse(x,y+3,w+6,27);g.fillStyle(0x759f92,1).fillEllipse(x,y-4,w,34);g.fillStyle(0xbcd5b2,1).fillEllipse(x,y-9,w*.72,24);g.lineStyle(1.4,0xe1e7c6,.85).lineBetween(x,y-20,x-w*.25,y+7).lineBetween(x,y-20,x+w*.25,y+7);g.lineStyle(1.5,0x4f786d,.9).strokeEllipse(x,y-4,w,34);g.fillStyle(0xf2dca7,1).fillCircle(x,y-21,2.4);if(shared&&!state.bond)this.label('umbrella-pair','一起撑伞',x,y-28,'#e9f3d8',11);}
    }

    closedEyes63(asset,frame,direction){
      if(!['front','side'].includes(direction))return null;
      const key='closed63-'+asset+'-'+frame;
      if(this.textures.exists(key))return key;
      const source=this.textures.get(asset)?.get(frame);
      if(!source||String(source.name)!==String(frame)||!source.source?.image)return null;
      const cache=this.closedEyesCache63||(this.closedEyesCache63=new Set());
      if(cache.size>=16){const used=new Set([...this.entities.values()].map(s=>s.texture.key));for(const old of cache){if(!used.has(old)){this.textures.remove(old);cache.delete(old);break;}}}
      if(cache.size>=16)return null;
      const canvas=document.createElement('canvas'),size=source.cutWidth;
      if(!size||size!==source.cutHeight)return null;
      canvas.width=canvas.height=size;const ctx=canvas.getContext('2d',{willReadFrequently:true});
      ctx.drawImage(source.source.image,source.cutX,source.cutY,size,size,0,0,size,size);
      const scale=size/224,eyes=direction==='side'?[147.5]:[101,132],im=ctx.getImageData(0,0,size,size),data=im.data;
      const pixel=(x,y)=>(Math.round(y)*size+Math.round(x))*4;
      for(const eye of eyes){
        const center=Math.round(eye*scale),left=Math.round((eye-5)*scale),right=Math.round((eye+5)*scale),top=Math.floor((direction==='side'?77:79)*scale),bottom=Math.ceil((direction==='side'?89:90)*scale);
        for(let y=top;y<=bottom;y++){
          const a=pixel((eye-7)*scale,y),b=pixel((eye+7)*scale,y);
          if([a,b].some(i=>data[i+3]<220||data[i]<125||data[i]<data[i+1]||data[i+1]<data[i+2]))return null;
          for(let x=left;x<=right;x++){const i=pixel(x,y),u=(x-left)/Math.max(1,right-left);for(let k=0;k<3;k++)data[i+k]=Math.round(data[a+k]*(1-u)+data[b+k]*u);}
        }
      }
      ctx.putImageData(im,0,0);ctx.strokeStyle='#59483f';ctx.lineWidth=Math.max(1,1.8*scale);ctx.lineCap='round';
      for(const eye of eyes){const y=(direction==='side'?83:84)*scale;ctx.beginPath();ctx.moveTo((eye-3.8)*scale,y);ctx.quadraticCurveTo(eye*scale,y+2.6*scale,(eye+3.8)*scale,y);ctx.stroke();}
      if(!this.textures.addCanvas(key,canvas))return null;cache.add(key);return key;
    }

    drawSleep63(actor,profile,outfit,own,reduce,t){
      const pose=actor.lifePose;
      if(!pose||pose.kind!=='sleep'||!['bed','doublebed'].includes(pose.item)||!indoor60(this.mode))return false;
      const bed=this.bedPieces63?.find(f=>f.slot===pose.slot&&f.item===pose.item);
      const image=bed&&this.entities.get('interior-'+bed.slot);
      if(!image?.visible)return false;
      const [bx,by]=furniturePos(bed),side=bed.rotation===90,seat=(side?actor.y<by:actor.x<bx)?0:1;
      const p=pillow63(bed.item,side,seat),x=image.x+(p.u-.5)*image.displayWidth,py=image.y+(p.v-.98)*image.displayHeight;
      const config=this.personConfig472(profile,outfit),textureKey='sleep476-'+Object.values(config).join('-');
      const texture=this.studioCache66('sleep476',textureKey,()=>{
        const source=studioPerson67(config,'front',null,false,true);
        const canvas=document.createElement('canvas');canvas.width=80;canvas.height=68;
        canvas.getContext('2d').drawImage(source,72,0,80,68,0,0,80,68);
        return this.textures.addCanvas(textureKey,canvas);
      },12);
      if(!texture)return false;
      const stretch=idleBreath63(t,actor.id,reduce),key='sleep63-'+actor.id,headSize=p.size*.76;
      this.sprite(key,textureKey,x,(py+headSize*.48*stretch)/pitch,headSize,{width:headSize*80/68,stretch,depth:image.depth+.5});
      this.entities.get(key).setCrop();
      this.steps.delete('traveler-'+actor.id);
      if(!actor.sharedSeat)this.label('living-'+actor.id,'晚安休息',x,py-p.size*.42,own?'#ffe4ad':'#c6f9e9',11);
      if(!reduce){const g=this.effects,drift=Math.sin(t*1.7+actor.id)*2;g.fillStyle(0xf5e5ba,.85).fillCircle(x+p.size*.30,py-13+drift,2.5);g.fillStyle(0xf5e5ba,.55).fillCircle(x+p.size*.40,py-20+drift,1.5);}
      return true;
    }

    drawBike64(bond,views,style,reduce){
      const g=this.bike64,leader=views.find(q=>q.id===bond.leader);if(!leader)return;
      const two=views.length===2,cx=views.reduce((n,q)=>n+q.x,0)/views.length,cy=leader.y*pitch;
      const dir=two?(bond.offset>0?-1:1):(leader.flip?-1:1),half=two?45:29;
      const x=u=>cx+dir*u,y=v=>cy+v;
      const line=(a,b,c,d,w,color)=>g.lineStyle(w,color,1).lineBetween(x(a),y(b),x(c),y(d));
      g.setDepth(leader.y+2);this.shadow(cx,leader.y,two?112:78);
      for(const u of [-half,half]){g.lineStyle(5,0x544e48,1).strokeCircle(x(u),y(-13),13);g.lineStyle(2,0xece5d1,1).strokeCircle(x(u),y(-13),10);const spin=reduce?0:bond.distance/13;for(let j=0;j<6;j++){const a=spin+j*Math.PI/3;g.lineStyle(1,0x9bada5,1).lineBetween(x(u),y(-13),x(u)+Math.cos(a)*10,y(-13)+Math.sin(a)*10);}g.fillStyle(0xcab79d,1).fillCircle(x(u),y(-13),3);}
      const color=({mint:0x80bca5,rose:0xd49ba6,cream:0xe5d3ac,ocean:0x89acc5})[style?.color]||0x80bca5;
      const saddle=two?22:0,back=two?-22:0;
      for(const [a,b,c,d] of [[-half,-13,back,-34],[back,-34,saddle,-34],[back,-34,0,-13],[0,-13,half-4,-33],[half-4,-33,half,-13],[-half,-13,0,-13],[saddle,-34,half-4,-33]]){line(a,b,c,d,5,0x5b6054);line(a,b,c,d,3,color);}
      for(const u of new Set([back,saddle])){line(u,-33,u,-41,3,0x796958);line(u-7,-41,u+7,-41,5,0x806b56);}
      line(half-4,-33,half-4,-47,3,0x82766a);line(half-10,-47,half+2,-47,4,0x796958);
      g.lineStyle(2,0x9f917a,1).strokeCircle(x(0),y(-13),5);const phase=reduce?0:bond.distance/7;line(0,-13,Math.cos(phase)*7,-13+Math.sin(phase)*7,2,0x74685c);
      if(style?.basket!==false){g.fillStyle(0x9c7855,1).fillRoundedRect(x(half+3)-8,y(-42),16,13,3);for(let i=0;i<3;i++)g.lineStyle(1,0xe0b884,1).lineBetween(x(half+3)-6,y(-39+i*4),x(half+3)+6,y(-39+i*4));for(let i=0;i<3;i++){g.fillStyle(0x71985e,1).fillCircle(x(half+3)+i*4-4,y(-44),4);g.fillStyle([0xf3c5cb,0xf9e3ab,0xd9c1e5][i],1).fillCircle(x(half+3)+i*5-5,y(-47-(i%2)*3),4);}}
      this.label('bike64',two?'一起骑行':'自在骑行',cx,cy-112,'#ffe5b8',12);
    }

    drawTraveler(actor, profile, own, now, t, dt, battle) {
      const key = `traveler-${actor.id}`;
      const v = actor.visualMotion||this.smoothed(key, actor, dt, own&&!actor.social);
      const height = battle?86:82;
      const social=actor.social,paired=!!social,facePartner=paired&&social.mode!=='hand';
      const phase=paired?Math.max(0,now-social.started):0;
      if(facePartner&&Math.abs(actor.partnerX-v.x)>3)v.flip=actor.partnerX<v.x;
      else if(!v.moving&&actor.facing&&Math.abs(actor.facing[0])>.15)v.flip=actor.facing[0]<0;
      const reduce=this.reduceQueryR14?.matches??false;
      const gesture=paired&&embrace64(social.mode)?(reduce?.55:Math.sin(Math.PI*Math.min(1,phase/Math.max(.1,(social.until??social.started+4)-social.started)))):0;
      const dance=paired&&social.mode==='dance'&&!reduce?Math.sin(phase*Math.PI*2/1.4):0;
      const dash = actor.dashUntil > now;
      const activePose=actor.pose?.until>now;
      const attack=activePose&&actor.pose.kind==='attack'?Math.sin(Math.PI*(1-(actor.pose.until-now)/actor.pose.duration))*.4:0;
      const casting=activePose&&actor.pose.kind==='cast';
      const alive = !battle || actor.hp > 0;
      const living=!battle&&actor.lifePose?.scene===this.mode&&(actor.lifePose.until==null||actor.lifePose.until>now)?actor.lifePose:null;
      const seated=!!living&&(['sit','eat','warm'].includes(living.kind)||(['read','rain','sleep'].includes(living.kind)&&living.slot!=null&&living.item!=='bookshelf'));
      const moving = alive && (actor.handMotion?.moving??v.moving)&&!living && !dash && !actor.aboard && !actor.scenic && (!facePartner||social.mode==='dance');
      if(battle && (!moving||activePose) && actor.dir && Math.abs(actor.dir[0])>.15)v.flip=actor.dir[0]<0;
      const idleLift = 0;
      const roleOutfits={vanguard:'warden',ranger:'ranger30',arcanist:'mystic',support:'mystic-alt'};
      const outfit = battle?roleOutfits[actor.role]||outfits[actor.id]:outfits[profile?.look % outfits.length] || outfits[actor.id];
      if(living?.kind==='sleep'&&this.drawSleep63(actor,profile,outfit,own,reduce,t))return;
      if(!actor.aboard){if(!(seated&&['sofa','bed','doublebed','yard_swing','yard_bench'].includes(living.item)))this.shadow(v.x, v.y, 48);if(!paired&&battle)this.ring(v.x,v.y,24,own?0xffdc91:0xa2f4dd,own?1:.75);else if(!paired&&own)this.floor.fillStyle(0xd4f6d8,.23).fillEllipse(v.x,v.y*pitch,29,9);}
      if (actor.barrier>0 && battle) this.ring(v.x,v.y,35,0x8ce9ed,.9,3);
      if (dash || casting) {
        this.ring(v.x, v.y, 31, casting && actor.role === 'vanguard' ? 0xffc378 : 0xa7f9e0, .8, 3);
      }
      const facing=battle&&actor.dir?actor.dir:actor.facing;
      if((!v.moving||battle&&activePose)&&facing&&Math.hypot(...facing)>.1)v.direction=directionFor(facing[0],facing[1],v.direction);
      if(facePartner&&Number.isFinite(actor.partnerX)&&Number.isFinite(actor.partnerY))v.direction=directionFor(actor.partnerX-v.x,actor.partnerY-v.y,v.direction);
      if(actor.handMotion?.moving){v.direction=actor.handMotion.direction;v.flip=actor.handMotion.flip;}
      if(battle){
        const moveDir=moving&&Math.hypot(actor.dx||0,actor.dy||0)>.15?[actor.dx,actor.dy]:null;
        const dir=activePose||dash?actor.dir:moveDir;
        const old=v.battleFacing;
        const desired=dir&&Math.hypot(...dir)>.1?{direction:directionFor(dir[0],dir[1],old?.direction||v.direction),flip:dir[0]<0}:{direction:v.direction,flip:v.flip};
        v.battleFacing=battleFacingR16(old,desired,activePose?actor.pose.kind+':'+actor.pose.until:dash?'dash:'+actor.dashUntil:null,dt);
        v.direction=v.battleFacing.direction;v.flip=v.battleFacing.flip;
      }
      const gestureFrame=!battle?(living&&!seated?16:actor.scenic?15:paired&&embrace64(social.mode)?18:paired&&social.mode==='dance'?16:paired&&social.mode==='hand'&&!moving?16:profile?.fishUntil>now?16:profile?.emote==='👋'&&profile?.emoteUntil>now?17:null):null;
      const handWalk=!battle&&paired&&social.mode==='hand'&&moving;
      const handFacing=paired&&social.mode==='hand'&&Number.isFinite(actor.partnerX)&&Math.abs(actor.partnerX-v.x)>3?actor.partnerX<v.x:v.flip;
      const pairArt=!battle&&(paired||actor.scenic||seated);
      const sharedStride=paired?social.distance||0:v.stride;
      const pairFrame=seated?12:actor.scenic?(this.mode==='forest'?13:12):embrace64(social?.mode)?10:social?.mode==='dance'?11:(v.direction==='back'?5:0)+(handWalk&&!reduce?1+Math.floor(sharedStride/18)%4:0);
      const walkingArt=moving&&!reduce&&(!pairArt||handWalk)&&gestureFrame==null&&!activePose;
      const frame=walkingArt?walkFrame(v.direction,handWalk?sharedStride:v.stride):pairArt?pairFrame:gestureFrame??directionFrame(v.direction,false,0);
      const seatLift=seated&&living.item==='sofa'?28:seated&&['bed','doublebed'].includes(living.item)?16:seated&&living.item==='yard_swing'?32+(reduce?0:Math.sin(now*2.3)*4):seated&&living.item==='yard_bench'?19:0;
      const artHeight=seated&&living.item==='sofa'?78:height,artWidth=artHeight;
      const footX=0,footY=artHeight*.035;
      const costume=battle?battleOutfit(outfit):dailyOutfit(outfit);
      const blink=!moving&&!living&&!activePose&&v.direction!=='back'&&blink63(t,actor.id,reduce);
      const artSeated=seated||!!actor.scenic;
      const artDirection=artSeated?'front':v.direction;
      const artStep=walkingArt?Math.floor((handWalk?sharedStride:v.stride)%96/12):null;
      const artFlip=artDirection==='side'&&v.flip;
      const contactSide=paired&&!artSeated?pairSide472(actor.id,social.leader,social.mode,actor.partnerX-v.x,actor.partnerY-v.y,artFlip):0;
      const action476=paired?'idle':dailyPose476(actor,living,profile,now);
      const configR04=!battle&&!actor.aboard?this.personConfig472(profile,outfit):null;
      const flutter=clothFrameR04(t,v.x,this.weatherR04,this.motionR04,!!configR04&&!reduce&&!moving&&!paired&&!living&&!artSeated&&action476==='idle'&&!indoor60(this.mode)&&(configR04.hair==='long'||configR04.bottom!=='pants'));
      const original=!battle&&!actor.aboard&&this.person67(profile,outfit,artDirection,artStep,artSeated,blink,contactSide,action476,flutter);
      const custom=!original&&!battle&&profile?.appearance60?.active?this.appearanceTexture(profile.appearance60.config):null;
      const customFrame=walkingArt?frame:pairArt?43+frame:24+frame;
      const asset=custom||(walkingArt?walkSheet(costume):pairArt?'v51-pair-'+outfit:directionSheet(costume)),sourceFrame=custom?customFrame:frame;
      const closed=!original&&!battle&&!moving&&!paired&&!living&&!activePose&&!actor.aboard&&gestureFrame==null&&blink63(t,actor.id,reduce)?this.closedEyes63(asset,sourceFrame,v.direction):null;
      const portrait=!original&&!battle&&!actor.aboard&&!paired&&!actor.scenic&&(!living||seated)&&gestureFrame==null?this.portrait66(closed||asset,closed?undefined:sourceFrame,seated):null;
      this.sprite(key, original||portrait?.asset||closed||asset, v.x, v.y, artHeight, {
        frame:original?undefined:portrait?portrait.frame:closed?undefined:sourceFrame, width:artWidth,
        flip: original?artFlip:walkingArt?v.direction==='side'&&v.flip:pairArt?(actor.scenic||seated?false:social.mode==='hand'?handFacing:v.flip):gestureFrame===16||gestureFrame===18||v.direction==='side'?v.flip:false, lift: idleLift - footY + seatLift + (paired&&social.mode==='dance'&&!reduce?Math.abs(dance)*3:0),
        x: footX + attack * (v.flip ? -1 : 1) * (actor.role==='vanguard'?32:8) + (facePartner?(v.flip?-1:1)*(-gesture*3+dance*2):0), angle: (v.flip ? -1 : 1) * (dash ? 14 : attack * (actor.role==='vanguard'?23:7))+(facePartner?(v.flip?-1:1)*(gesture*3+dance*4):0),
        stretch: casting ? 1.09 : dash ? .87 : !alive ? .7 : (!battle&&!moving&&!paired&&!actor.aboard&&!activePose&&(!living||seated)?idleBreath63(t,actor.id,reduce):1), alpha: alive ? 1 : .48,
      });
      const traveler=this.entities.get(key);
      traveler.pair472=original&&paired?{arm:contactSide?personArm472(artDirection,artStep,artSeated,contactSide):null,color:parseInt(appearanceColors60.topColor[this.personConfig472(profile,outfit).topColor].slice(1),16)}:null;
      traveler.setTint(battle&&actor.hurtUntil>now?0xffa99a:0xffffff);
      if(moving&&!reduce&&!actor.aboard&&this.mode!=='sea'&&!indoor60(this.mode)){
        const last=this.steps.get(key);if(!last||Math.hypot(v.x-last.x,v.y-last.y)>25){this.steps.set(key,{x:v.x,y:v.y});this.traces.push({x:v.x,y:v.y,at:t,side:Math.floor(v.stride/18)%2?1:-1});if(this.traces.length>28)this.traces.shift();}
      }else this.steps.delete(key);
      if(battle&&activePose&&alive&&casting){
        const progress=Phaser.Math.Clamp(1-(actor.pose.until-now)/actor.pose.duration,0,1),alpha=Math.sin(progress*Math.PI),g=this.effects,py=v.y*pitch;
        const color={vanguard:0xffca80,ranger:0xbfe99e,arcanist:0xb2b5ff,support:0x8df3c7}[actor.role]||0xffffff;
        g.lineStyle(2,color,alpha*.8).strokeEllipse(v.x,py,54+progress*42,(54+progress*42)*pitch);
        if(!reduce){
          for(let i=0;i<6;i++){
            const a=i*Math.PI/3+progress*1.2,px=v.x+Math.cos(a)*32,sy=py-12-Math.sin(a)*20;
            if(actor.role==='vanguard')g.fillStyle(color,alpha*.9).fillTriangle(px-3,sy+4,px+3,sy+4,px,sy-6);
            else if(actor.role==='ranger')g.lineStyle(2,color,alpha).lineBetween(px-4,sy+4,px+5,sy-5).lineBetween(px+5,sy-5,px+1,sy-5).lineBetween(px+5,sy-5,px+5,sy-1);
            else if(actor.role==='arcanist')g.lineStyle(2,color,alpha).strokeRect(px-3,sy-3,6,6).lineBetween(px-5,sy,px+5,sy);
            else g.lineStyle(2,color,alpha).lineBetween(px-4,sy,px+4,sy).lineBetween(px,sy-4,px,sy+4);
          }
        }
      }
      if(battle){const roleColor={vanguard:0xe7b36d,ranger:0xadd18b,arcanist:0x9fb0ff,support:0x82ddc0}[actor.role]||0xffffff;this.ring(v.x,v.y,19,roleColor,.8,2);}
      if(!actor.aboard&&!paired&&!actor.sharedSeat&&!actor.sharedUmbrella)this.label(key, profile?.name || '旅人', v.x+(paired?(actor.id===0?-15:15):0), v.y * pitch - height - 10, own ? '#ffe4ad' : '#c6f9e9', 13);
      if(living&&!actor.aboard){const g=this.effects,px=v.x+11,py=v.y*pitch-(seated?27:33),u=reduce?0:Math.sin((now-living.started)*7)*2;
        if(living.kind==='read'){g.fillStyle(0xece0ba,1).fillRoundedRect(px-15,py-6,26,14,3);g.lineStyle(1,0x8a785d,1).lineBetween(px-2,py-6,px-2,py+8);}
        if(living.kind==='eat'||living.kind==='cook'){g.fillStyle(0xa6b4a2,1).fillEllipse(px,py,25,13);g.fillStyle(0xcfa476,1).fillEllipse(px,py-1,18,8);g.lineStyle(2,0xebddc2,1).lineBetween(px+4,py-2,px+12+u,py-17);}
        if(living.kind==='wash'){g.fillStyle(0x91babf,.9).fillEllipse(px,py+3,27,14);for(let j=0;j<3;j++)g.fillStyle(0xc4e7ea,.8).fillCircle(px-7+j*8,py-7+u,2);}
        if(living.kind==='cut'){g.fillStyle(0xc59d73,1).fillRoundedRect(px-14,py-3,28,12,3);g.fillStyle(0xa5bb82,1).fillCircle(px-4,py,4);g.lineStyle(3,0xece4d3,1).lineBetween(px+3,py-10+u,px+12,py-2+u);}
        if(living.kind==='serve'){g.fillStyle(0xf3e5c8,1).fillEllipse(px,py,27,13);g.fillStyle(0xd7a16d,1).fillEllipse(px,py-1,17,8);}
        if(living.kind==='sleep'){g.fillStyle(0xf5e5ba,.9).fillCircle(v.x+23,v.y*pitch-55,3);g.fillStyle(0xf5e5ba,.6).fillCircle(v.x+29,v.y*pitch-63,2);}
        if(living.kind==='water'){g.fillStyle(0x8cb2b3,1).fillRoundedRect(px-9,py-6,17,15,4);g.lineStyle(4,0x8cb2b3,1).lineBetween(px+7,py,px+20,py+6);for(let j=0;j<3;j++)g.fillStyle(0xbce6e2,.8).fillCircle(px+21+j*3,py+10+j*4+u,1.7);}
        if(living.kind==='gather'||living.kind==='tend'){g.fillStyle(0x8dab76,1).fillEllipse(px,py,13,7);g.fillStyle(0xd3cc87,1).fillEllipse(px+6,py-5,7,11);}
        if(living.kind==='warm')g.fillStyle(0xf2c38f,.65).fillEllipse(px-11,py+1,22,7);
        if(!actor.sharedSeat)this.label('living-'+actor.id,({sit:'休息中',eat:'共享晚餐',warm:'围炉',read:'阅读',rain:'静静休息',sleep:'晚安休息',wash:'准备食材',cut:'切配',serve:'端上料理',cook:'烹饪',water:'浇水',gather:'采集',tend:'照料'})[living.kind]||'',v.x,v.y*pitch+18,'#f9db9f',11);
      }
      if(actor.scenic)this.label('rest-'+actor.id,'休息中',v.x,v.y*pitch+19,'#f9db9f',11);
      if (battle) this.health(v.x, v.y * pitch - height + 2, actor.hp, actor.max || 100, 0x99ded0);
      if (!battle && profile?.fishUntil <= now && profile?.fishUntil > now - 2.5) {
        this.sprite('fish-ready-'+actor.id,'rc1-fish',v.x+27,v.y,28,{width:28,lift:height-2,depth:1001});this.label(`${key}-fish`, '现在收杆', v.x, v.y*pitch-height-29, '#fff4ce',11);
      } else if (!battle&&profile?.fishUntil>now&&this.mode==='home'){const sign=v.flip?-1:1,handX=v.x+sign*13,handY=v.y*pitch-height*.28,tipX=handX+sign*32,tipY=handY-25;this.effects.lineStyle(3,0x9a7650,.95).lineBetween(handX,handY,tipX,tipY);this.effects.lineStyle(1,0xf1ead1,.8).lineBetween(tipX,tipY,tipX+sign*18,v.y*pitch+9);this.effects.fillStyle(0xe9ac80,.95).fillCircle(tipX+sign*18,v.y*pitch+9+Math.sin(t*4),3);this.sprite('fish-wait-'+actor.id,'rc1-fish',v.x+27,v.y,23,{width:23,lift:height-2,depth:1001,alpha:.65});} else if (!battle && profile?.emoteUntil > now) {
        this.label(`${key}-emote`, profile.emote, v.x+22, v.y*pitch-height, '#ffddaf', 22);
      }
    }

    health(x, y, current, maximum, color) {
      this.effects.fillStyle(0x17201f, .94).fillRoundedRect(x - 23, y - 3, 46, 6, 3);
      this.effects.fillStyle(color).fillRect(x - 21, y - 1.5, 42 * Math.max(0, current) / maximum, 3);
    }

    drawCombatEffect(effect, now, index) {
      const remaining = Phaser.Math.Clamp((effect.until - now) / (effect.duration || .35), 0, 1);
      if (remaining === 0) return;
      const progress = 1 - remaining;
      const x = effect.x, y = effect.y * pitch;
      const graphics = this.effects;
      switch (effect.kind) {
        case 'slash': {
          const heading = Math.atan2((effect.toY - effect.y) * pitch, effect.toX - x);
          const center = heading - .6 + 1.2 * progress;
          graphics.lineStyle(8, 0xffa451, remaining * .65).beginPath()
            .arc(x, y - 18, 36 + progress * 24, center - .85, center + .85).strokePath();
          graphics.lineStyle(3, 0xffebba, remaining).beginPath()
            .arc(x, y - 18, 38 + progress * 24, center - .85, center + .85).strokePath();
          break;
        }
        case 'bolt': {
          const flight = Math.min(1, progress * 1.6);
          const tail = Math.max(0, flight - .34);
          const targetY = effect.toY * pitch - 23;
          const headX = Phaser.Math.Linear(x, effect.toX, flight);
          const headY = Phaser.Math.Linear(y - 37, targetY, flight);
          graphics.lineStyle(6, 0x53d8e7, remaining * .75).lineBetween(
            Phaser.Math.Linear(x, effect.toX, tail), Phaser.Math.Linear(y - 37, targetY, tail), headX, headY);
          graphics.fillStyle(0xdafcff, remaining).fillCircle(headX, headY, 4);
          break;
        }
        case 'cleave': {
          const radius = effect.radius * (.3 + progress * .7);
          graphics.lineStyle(9, 0xc76633, remaining * .62).strokeEllipse(x, y, radius * 2, radius * 2 * pitch, 48);
          graphics.lineStyle(3, 0xffcf81, remaining).strokeEllipse(x, y, radius * 2, radius * 2 * pitch, 48);
          break;
        }
        case 'link': {
          const r=(effect.radius||45)*(.65+progress*.55);this.ring(x,effect.y,r,0x9cf9de,remaining,3);this.label(`link-${index}`,'连携！',x,y-65-progress*20,'#a8ffe3',18);break;
        }
        case 'heal': {
          const radius = effect.radius * (.58 + progress * .42);
          this.floor.fillStyle(0x5fdca0, remaining * .12).fillEllipse(x, y, radius * 2, radius * 2 * pitch);
          this.ring(x, effect.y, radius, 0x96f4b7, remaining * .85, 3);
          if(!this.reducedMotion)for(let j=0;j<6;j++){const a=j*Math.PI/3+progress*.8,px=x+Math.cos(a)*radius*.72,py=y+Math.sin(a)*radius*pitch*.72-progress*18;graphics.fillStyle(0xdaf6c0,remaining*.82).fillCircle(px,py,2.3);graphics.lineStyle(1.2,0xb9e9b7,remaining*.5).lineBetween(px,py,px,py+5);}
          break;
        }
        case 'heal_gain': {
          const height = y - 35 - progress * 28;
          graphics.lineStyle(3, 0x94efac, remaining).lineBetween(x - 24, height, x - 14, height)
            .lineBetween(x - 19, height - 5, x - 19, height + 5);
          this.label(`heal-${index}`, `+${effect.amount}`, x + 3, height, '#baffc8', 17);
          break;
        }
        default: {
          const radius = (effect.radius || 30) * (.74 + progress * .26);
          const color = {dash:0xb5e8fe, hurt:0xfa7254, blast:0xfca259}[effect.kind] ?? 0xffd08d;
          graphics.lineStyle(3, color, remaining).strokeEllipse(x, y, radius * 2, radius * 2 * pitch, 40);
          if (effect.damage) this.label(`damage-${index}`, `−${effect.damage}`, x, y - 37 - progress * 25, '#ffe0a1', 17);
        }
      }
    }

    drawBattle(battle, now, t, dt, id) {
      if(battle.adventure&&battle.adventure.routeMode!=='endless'){const a=battle.adventure;const {x,y,radius}=a.gate;if(a.gateOpen){this.sprite('rc1-battle-exit','rc1-cave',x,y,95,{width:95,depth:y-4,alpha:.85});this.floor.fillStyle(0x75dec0,.2).fillEllipse(x,y*pitch,radius*2,radius*2*pitch);this.ring(x,y,radius,0x98f4d0,.85,3);this.ring(x,y,30+Math.sin(t*3)*7,0xc4ffdf,.9,2);this.label('gate',Object.keys(battle.actors).length===1?'走入光圈 · 下一房间':'集合 · '+a.ready.length+'/'+Object.keys(battle.actors).length,x,y*pitch-112,'#d3ffdd',18);}else if(a.index<(a.route?.length||4)-1){this.ring(x,y,35,0xc8ab7a,.55,2);this.label('gate','出口封锁',x,y*pitch-32,'#e2ceaa',16);}} 
      const cache=battle.adventure?.cache;if(battle.adventure?.gateOpen&&cache&&!cache.taken){const {x,y,radius}=cache;this.floor.fillStyle(0xf5ce77,.15).fillEllipse(x,y*pitch,radius*2,radius*2*pitch);this.ring(x,y,radius,0xffdc8a,.8,2);this.sprite('treasure-cache','crystal',x,y,46,{width:46});this.label('treasure-cache','宝匣 · '+(battle.solo?'靠近收集':'双方集合'),x,y*pitch-53,'#ffe8a6',15);}
      for(const [i,p] of (battle.sigils?.pads||[]).entries()){const ready=!!battle.sigils.ready?.[i]?.length;this.floor.fillStyle(ready?0x7eefd0:0x58bcbf,.23).fillEllipse(p.x,p.y*pitch,p.radius*2,p.radius*2*pitch);this.ring(p.x,p.y,p.radius,ready?0xbaffd6:0x80d8e6,.95,3);this.label(`sigil-${i}`,ready?'符印已激活':'站入符印',p.x,p.y*pitch+26,'#bdf8e5',15);}
      for(const [i,o] of (battle.obstacles||[]).entries()){
        this.shadow(o.x,o.y,o.radius*2.2);this.ring(o.x,o.y,o.radius,0xbeb6a0,.6,2);
        this.sprite(`pillar-${i}`,'pillar',o.x,o.y,90,{width:72});
      }
      if (battle.mode === 'defense'||battle.adventure?.routeMode==='endless') {
        this.shadow(500, 520, 67);
        this.ring(500, 520, 38 + Math.sin(t*3)*3, 0x69e9df, .85, 3);
        this.sprite('crystal', 'crystal', 500, 520, 77);
      }
      for (const [index, tower] of battle.towers.entries()) {
        const kind=tower.kind||'arrow', colors={arrow:0xe1c58c,cannon:0xe9966a,frost:0x8fdfff,life:0x9be7a0},ranges={arrow:180,cannon:205,frost:165,life:170}, names={arrow:'箭塔',cannon:'炮塔',frost:'冰霜塔',life:'生命塔'};
        this.ring(tower.x, tower.y, ranges[kind], colors[kind], .38, 1);
        this.ring(tower.x,tower.y,30,colors[kind],.9,3);
        this.shadow(tower.x, tower.y, 62);
        this.sprite(`tower-${index}`, 'turret', tower.x, tower.y, 65 + tower.level*5);
        this.label(`tower-${index}`, `${names[kind]} Lv.${tower.level || 1}`, tower.x - 28, tower.y*pitch + 12, '#ffe0a5');
      }
      const enemyKeys = new Set();
      for (const enemy of battle.enemies) {
        const key = `enemy-${enemy.id}`;
        enemyKeys.add(key);
        const p = this.smoothed(key, enemy, dt), height = enemy.boss ? 115 : 56;
        if (battle.phase === 'playing' && enemy.cast) {
          const {x,y,radius,until} = enemy.cast;
          const progress = Phaser.Math.Clamp(1 - (until-now)/(enemy.cast.duration||1.1), 0, 1);
          if(enemy.cast.kind==='volley'){
            const angle=Math.atan2(enemy.cast.dy,enemy.cast.dx);
            this.effects.lineStyle(3,0xff916a,.35+progress*.55);
            for(const spread of [-.48,-.24,0,.24,.48])this.effects.lineBetween(x,y*pitch,x+Math.cos(angle+spread)*650,(y+Math.sin(angle+spread)*650)*pitch);
            this.label(`warning-${enemy.id}`,'躲避扇形弹幕',x,y*pitch+36,'#ffc19e',17);
          }else{
          this.floor.fillStyle(0xe03436, .25 + progress*.33).fillEllipse(x, y*pitch, radius*2, radius*2*pitch);
          this.ring(x, y, radius, 0xff916a, .95, 3);
          this.ring(x, y, Math.max(8, radius*progress), 0xffc39a, .55);
          if(enemy.cast.kind==='charge')this.effects.lineStyle(3,0xffae80,.65).lineBetween(p.x,p.y*pitch,x,y*pitch);
          this.label(`warning-${enemy.id}`, enemy.cast.kind==='charge'?'冲锋预警':'离开红圈', x, y*pitch + radius*pitch + 13, '#ffc19e', 17);
          }
        }
        if(enemy.link?.until>now)this.ring(p.x,p.y,enemy.boss?52:33,0x8adcc7,.8,2);
        if(enemy.boss&&(battle.sigils?.boss===enemy.id||battle.enemies.some(v=>v.summonedBy===enemy.id&&v.hp>0)))this.ring(p.x,p.y,65,0x9ce3ff,.9,4);
        if(battle.actors[String(id)]?.locked===enemy.id)this.ring(p.x,p.y,enemy.boss?48:34,0xffdf8b,1,3);
        this.shadow(p.x, p.y, enemy.boss ? 115 : 60);
        const hit=(battle.fx||[]).some(f=>f.kind==='hit'&&f.until>now&&Math.hypot(f.x-enemy.x,f.y-enemy.y)<18);
        const hop=this.reducedMotion?0:p.moving?Math.abs(Math.sin(p.stride*.20))*3.5:Math.sin(t*2.4+enemy.x)*.65;
        const windup=enemy.cast&&!this.reducedMotion ? .94 : 1;
        this.sprite(key, enemy.boss ? 'golem' : (['grunt','runner','guard','caster'].includes(enemy.breed)?enemy.breed:'grunt'), p.x, p.y, height,
          {flip:p.flip,lift:hop,stretch:windup,angle:this.reducedMotion?0:p.moving?Math.sin(p.stride*.18)*2:0,alpha:enemy.hp>0?1:.48});
        this.entities.get(key).setTint(hit?0xffc4ad:0xffffff);
        this.health(p.x, p.y*pitch - height - 5, enemy.hp, enemy.max, 0xf38966);
      }
      for (const key of this.motion.keys()) {
        if (key.startsWith('enemy-') && !enemyKeys.has(key)) {
          this.motion.delete(key);
          this.entities.get(key)?.destroy();
          this.entities.delete(key);
        }
      }
      const shotKeys=new Set();
      for (const shot of battle.shots || []) {
        const key=`shot-${shot.id}`;shotKeys.add(key);const pos=this.smoothed(key,shot,dt);const color=shot.enemy?0xff8a60:({ranger:0xf1db9b,arcanist:0xa9b3ff,support:0x9df5be}[shot.role]||0x8beaff);
        const g=this.effects,x=pos.x,y=pos.y*pitch-22,dx=shot.dx*10,dy=shot.dy*10*pitch,r=Math.max(3,shot.radius*.36);
        g.lineStyle(5,color,.48).lineBetween(x-dx*2.2,y-dy*2.2,x,y);
        if(shot.role==='ranger'&&!shot.enemy){g.lineStyle(2,0xfff4d6,1).lineBetween(x-dx,y-dy,x+dx,y+dy);g.fillStyle(color,1).fillTriangle(x+dx*1.4,y+dy*1.4,x-dy*.4,y+dx*.4,x+dy*.4,y-dx*.4);}
        else if(shot.role==='arcanist'&&!shot.enemy){g.fillStyle(color,.22).fillCircle(x,y,r*1.9);g.fillStyle(color,.95).fillTriangle(x-r,y,x,y-r*1.4,x+r,y).fillTriangle(x-r,y,x,y+r*1.4,x+r,y);g.fillStyle(0xf0eaff,1).fillCircle(x,y,r*.42);}
        else if(shot.role==='support'&&!shot.enemy){g.fillStyle(color,.25).fillCircle(x,y,r*1.8);g.fillStyle(color,.9).fillCircle(x,y,r);g.lineStyle(2,0xeaffda,.95).lineBetween(x-r*.7,y,x+r*.7,y).lineBetween(x,y-r*.7,x,y+r*.7);}
        else {g.fillStyle(color,.3).fillCircle(x,y,r*1.5);g.fillStyle(color,1).fillCircle(x,y,r);}

      }
      for(const key of this.motion.keys())if(key.startsWith('shot-')&&!shotKeys.has(key))this.motion.delete(key);
      for (const [index, effect] of battle.fx.entries()) {
        this.drawCombatEffect(effect, now, index);
      }
    }
  }

  const game=new Phaser.Game({type: rendererType, fps:{target:frameLimitR05(options.quality),limit:options.quality==='economy'?30:0}, antialias: true, roundPixels: false, parent: 'world', transparent: true,
    input: {keyboard: false, mouse: false, touch: false}, audio: {noAudio: true},
    scale: {mode: Phaser.Scale.NONE, width: Math.round((globalThis.document?.getElementById('world')?.clientWidth||window.innerWidth) * pixelRatio),
      height: Math.round((globalThis.document?.getElementById('world')?.clientHeight||window.innerHeight) * pixelRatio)},
    scene: [Isle], banner: false});
  game.pixelRatio476=pixelRatio;return game;
}

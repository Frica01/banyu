export const furniturePos=f=>Array.isArray(f?.pos)?f.pos:interiorSlots[f?.slot];
export const interiorSlots = [...[270,350,430].flatMap(y=>[420,600,780].map(x=>[x,y])), ...[270,350,430].flatMap(y=>[510,690].map(x=>[x,y]))];
export const trailPoints = [[360,310], [480,210], [720,258], [850,240], [850,480]];
export const spots = {
  home: [360,210,'旅人小屋'], garden: [360,420,'共育花圃'],
  fish: [850,480,'垂钓码头'], bridge: [600,340,'同行之桥'],
};
export const regions = {
  forest: [490,410,'神秘森林'], mountain: [690,210,'冒险山脉'], coast: [690,480,'海岸公路'],
};

export function farm(plants, now) {
  if (!plants.length) return '花圃空闲 · 走近播种';
  const remaining = Math.max(0, Math.ceil(Math.min(...plants) - now));
  if (remaining === 0) return '花圃可收获 · 每朵 5 金币';
  return `花圃生长中 · ${remaining} 秒 · ${plants.length}/6 株`;
}

// Route planning and visual prediction share the server's read-only collision geometry.
export function terrainValid(g,x,y,boat=false){
  if(!g)return false;
  const valid=(x,y)=>{
    const [l,t,r,b]=g.bounds;if(x<l||x>r||y<t||y>b)return false;
    if(g.ellipse){const [cx,cy,rx,ry]=g.ellipse;if(((x-cx)/rx)**2+((y-cy)/ry)**2>1)return false;}
    if(g.pond){const [cx,cy,rx,ry,limit]=g.pond;if(x>limit&&((x-cx)/rx)**2+((y-cy)/ry)**2<1)return false;}
    if(g.polygon){let inside=false;for(let i=0,j=g.polygon.length-1;i<g.polygon.length;j=i++){const [ax,ay]=g.polygon[j],[bx,by]=g.polygon[i];if((ay>y)!==(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)inside=!inside;}if(!inside)return false;}
    return !(g.circles||[]).some(([cx,cy,r])=>Math.hypot(x-cx,y-cy)<=r)&&!(g.rects||[]).some(([l,t,r,b])=>x>l&&x<r&&y>t&&y<b);
  };
  return valid(x,y)&&(!boat||valid(x+(typeof boat==='number'?boat:22),y));
}
export function segmentClear(g,a,b,boat=false){
  const n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/3));
  for(let i=0;i<=n;i++)if(!terrainValid(g,a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,boat))return false;
  return true;
}
export function terrainRoute(g,start,end,boat=false){
  if(!g||!terrainValid(g,...start,boat)||!terrainValid(g,...end,boat))return null;
  if(segmentClear(g,start,end,boat))return [start,end];
  const [l,t,r,b]=g.bounds,step=20,cols=Math.floor((r-l)/step)+1,rows=Math.floor((b-t)/step)+1;
  const nodes=[];for(let y=0;y<rows;y++)for(let x=0;x<cols;x++)nodes.push([l+x*step,t+y*step]);
  const startId=nodes.length,endId=startId+1;nodes.push(start,end);
  const good=nodes.map(p=>terrainValid(g,...p,boat));const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
  const near=(p)=>nodes.slice(0,startId).map((q,i)=>[q,i]).filter(([q,i])=>good[i]&&dist(p,q)<=step*2.2&&segmentClear(g,p,q,boat)).map(([,i])=>i);
  const startLinks=near(start),endLinks=new Set(near(end));
  const open=new Set([startId]),cost=new Map([[startId,0]]),prev=new Map();
  while(open.size){let id,best=Infinity;for(const i of open){const f=cost.get(i)+dist(nodes[i],end);if(f<best){best=f;id=i;}}open.delete(id);
    if(id===endId){const path=[end];while(prev.has(id)){id=prev.get(id);path.unshift(nodes[id]);}const smooth=[path[0]];let i=0;while(i<path.length-1){let j=path.length-1;while(j>i+1&&!segmentClear(g,path[i],path[j],boat))j--;smooth.push(path[j]);i=j;}return smooth;}
    let neighbors=[];if(id===startId)neighbors=startLinks;else{const x=id%cols,y=Math.floor(id/cols);for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){const nx=x+dx,ny=y+dy;if((dx||dy)&&nx>=0&&nx<cols&&ny>=0&&ny<rows){const i=ny*cols+nx;if(good[i]&&segmentClear(g,nodes[id],nodes[i],boat))neighbors.push(i);}}if(endLinks.has(id))neighbors.push(endId);}
    for(const i of neighbors){const c=cost.get(id)+dist(nodes[id],nodes[i]);if(c<(cost.get(i)??Infinity)){cost.set(i,c);prev.set(i,id);open.add(i);}}
  }return null;
}

// BUGFIX 03: do not cut an obstacle corner just because an intermediate
// waypoint is within its tolerance. The server remains collision authority.
export function advanceTapR12(g,path,index,pos,boat=false){
  while(index<path.length){
    const p=path[index],last=index===path.length-1,d=Math.hypot(p[0]-pos[0],p[1]-pos[1]);
    if(d>(last?7:9))break;
    if(!last&&!segmentClear(g,pos,path[index+1],boat)&&d>1.5)break;
    index++;
  }
  return index;
}
export function tapVectorR12(point,pos,final){
  const dx=point[0]-pos[0],dy=point[1]-pos[1],d=Math.hypot(dx,dy);
  const scale=Math.max(final?24:18,d);
  return [dx/scale,dy/scale];
}
// RELEASE 02: optional ideas derived only from the current authoritative snapshot.
// HEART I: use only the viewer's actual private inbox and current room presence.
export function homecomingGreetingR02(state,id){
  if(!state?.players?.some(p=>p.id===id)||state.combat||state.party||state.activity||state.race||state.invite||state.bond)return null;
  const solo=state.world?.mode==='solo',hc=state.homecoming||{};
  if(!solo&&hc.gift)return '欢迎回来，小屋有一份心意等你。';
  if(hc.pending?.length)return '欢迎回来，家里有些新消息，随时可以慢慢看。';
  if(solo)return '欢迎回来，今天也按自己的节奏生活吧。';
  if(state.players.some(p=>p.id!==id))return '欢迎回来，伙伴也在岛上。';
  return '欢迎回来，慢慢享受岛上的时光吧。';
}
// HEART II: ephemeral companionship derived from authoritative public room poses.
const hearthRoomsR02=['interior','bedroom','kitchen60'];
const hearthActionsR02={wash:'准备食材',cut:'切配食材',cook:'做饭',serve:'端料理',eat:'用餐',sit:'坐着休息',read:'阅读',rain:'静静休息',sleep:'休息',warm:'围炉休息'};
function hearthPoseR02(state,player){
  const p=player?.lifePose;
  return p&&p.scene===player.scene&&Object.hasOwn(hearthActionsR02,p.kind)&&(p.until==null||p.until>state.now)?p:null;
}
export function hearthPresenceR02(state,id){
  const own=state?.players?.find(p=>p.id===id);
  if(!own||!hearthRoomsR02.includes(own.scene)||state.combat||state.party||state.race||state.activity||state.invite||state.bond||state.dates57?.active)return null;
  if(state.world?.mode==='solo')return {text:'自己的小屋时光，按喜欢的节奏生活。',tab:null};
  const peer=state.players.find(p=>p.id!==id);
  if(!peer)return {text:'伙伴暂时不在岛上。可以先享受自己的时光，留一份料理给对方。',tab:null};
  if(peer.scene!==own.scene)return {text:'伙伴在岛上的其他地方，各自慢慢生活也很好。',tab:null};
  const pose=hearthPoseR02(state,peer);
  if(!pose)return {text:'伙伴也在这个房间。想做什么都可以，不需要同步行动。',tab:null};
  const tab=['wash','cut','cook'].includes(pose.kind)?'food':['serve','eat'].includes(pose.kind)?'table':'rest';
  return {text:'伙伴正在'+hearthActionsR02[pose.kind]+'。想陪在旁边，或做自己的事，都可以。',tab};
}
export function hearthSeatR02(state,id,furniture){
  const presence=hearthPresenceR02(state,id);
  if(!presence||state.world?.mode==='solo'||!Number.isInteger(furniture?.slot))return '';
  const own=state.players.find(p=>p.id===id),peer=state.players.find(p=>p.id!==id);
  const pose=peer?.scene===own.scene?hearthPoseR02(state,peer):null;
  if(pose?.slot!==furniture.slot||pose.item!==furniture.item)return '';
  if(!['sit','read','rain','sleep','warm','eat'].includes(pose.kind))return '';
  const my=hearthPoseR02(state,own);
  return my?.slot===pose.slot&&my.item===pose.item&&['sit','read','rain','sleep','warm','eat'].includes(my.kind)
    ?'两人都在这里，各自享受片刻。':'伙伴在这里'+hearthActionsR02[pose.kind]+'。';
}
export function hearthPortionR02(state,id,meal){
  if(state?.world?.mode==='solo'||!Array.isArray(meal?.eaten))return '';
  return meal.eaten.includes(1-id)?'伙伴已经享用了自己的那份。':'伙伴的那份仍在餐桌上，不必同时用餐。';
}
// HEART III: suggestions only, derived from live unlocks, weather and actual positions.
export function dateSuggestionR02(state,id){
  const own=state?.players?.find(p=>p.id===id),d=state?.dates57;
  if(!own||!d||d.active||state.combat||state.party||state.activity||state.race||state.invite||state.bond)return null;
  const solo=state.world?.mode==='solo',peer=state.players.find(p=>p.id!==id);
  if(!solo&&!peer)return null;
  const weather=state.atmosphere?.weather,phase=state.atmosphere?.phase;
  const near=(p,s)=>!!p&&p.scene===s.scene&&Array.isArray(s.point)&&Math.hypot(p.x-s.point[0],p.y-s.point[1])<=66;
  const mood=weather==='rain'||weather==='mist'?['cinema','dinner']:phase==='night'&&weather==='clear'?['stars','fireworks']:phase==='dusk'&&weather==='clear'?['sunset','fireworks']:['garden','kite','picnic','fishing','sunset'];
  const choices=(d.spots||[]).filter(s=>s.unlocked&&Array.isArray(s.point));
  const score=s=>(near(own,s)&&(solo||near(peer,s))?100:0)+(mood.includes(s.id)?20-mood.indexOf(s.id):0)+(own.scene===s.scene?6:0)+(!solo&&peer?.scene===s.scene?3:0);
  const spot=choices.slice().sort((a,b)=>score(b)-score(a))[0];if(!spot)return null;
  const arrived=near(own,spot)&&(solo||near(peer,spot));
  const reason=arrived?(solo?'你已在附近，想坐一会儿就开始。':'两人已经抵达附近，可以自愿发起约会。'):mood.includes(spot.id)?(weather==='rain'?'下雨了，室内也有温暖的时光。':weather==='mist'?'薄雾天气，室内也很惬意。':phase==='night'?'夜色正好，不妨欣赏岛上的夜景。':phase==='dusk'?'黄昏时分，随心看看风景。':'不赶时间，挑一个喜欢的地方走走。'):'按目前已解锁的地点自由选择。';
  return {id:spot.id,name:spot.name,reason};
}
export function todayIdeasR02(state,id){
  const own=state?.players?.find(p=>p.id===id);
  if(!own||state.combat||state.party||state.activity||state.race||state.invite)return [];
  const solo=state.world?.mode==='solo',partner=!solo&&state.players.some(p=>p.id!==id);
  const inside=['interior','bedroom','kitchen60'].includes(own.scene);
  const rain=state.atmosphere?.weather==='rain';
  const pending=state.homecoming?.pending?.length||0;
  const active=!!state.dates57?.active,ideas=[];
  const add=(key,title,desc)=>{if(!ideas.some(q=>q.key===key))ideas.push({key,title,desc});};
  if(active)add('date','继续这一刻','不赶时间，回到正在进行的赏景或约会。');
  if(!solo&&state.homecoming?.gift)add('welcome','小屋有一份心意','伙伴留下的心意仍在小屋，想看的时候再打开。');
  else if(pending)add('welcome','回家看看',`有 ${pending} 条家园近况，随时查看，不必赶时间。`);
  const presence=hearthPresenceR02(state,id);
  if(!active&&presence?.tab)add('hearth','在小屋陪陪伙伴',presence.text);
  if(!active&&state.dates57&&(solo||partner)){const pick=dateSuggestionR02(state,id);add('date',solo?'去喜欢的地方坐坐':'挑个地方约会',pick?pick.name+' · '+pick.reason:rain?'下雨了，试试室内影院或晚餐。':'海边、花园、影院、晚餐，按今天的心情选择。');}
  if(!solo&&!partner)add('welcome','给伙伴留点心意','伙伴暂时不在线，可以先看看家园或留下心意。');
  if(inside)add('hearth',rain?'在家听雨':'享受小屋时光','泡茶、阅读、休息，或准备一顿家常饭。');
  else if(!active)add('garden',solo?'看看自己的花园':'看看共同花园','照顾鲜花，或只是走一走；没有每日任务。');
  add('memory',solo?'翻翻个人手账':'翻翻共同手账','回忆、纪念卡与日常记录，没有连续签到要求。');
  if(ideas.length<3)add('journey','随心探索','查看可自由前往的生活与探索地点。');
  return ideas.slice(0,3);
}
// HEART IV: a review is an index into existing shared records, not an achievement.
export function memoryReviewSeasonsR02(view){
  if(view?.tab!=='review'||!Number.isInteger(view.year)||view.year<1900||view.year>9999)return [];
  const seasons={spring:'春日',summer:'夏日',autumn:'秋日',winter:'冬日',unknown:'未记录季节'};
  return Object.entries(seasons).flatMap(([season,label])=>{
    const count=view.seasonCounts?.[season];
    return Number.isInteger(count)&&count>0?[{season,label,count,year:view.year}]:[];
  });
}
export function indoorFrameR02(width,height){
  // Painted room footprint x=240..960, y=66..399; keep a margin for interaction labels.
  return {zoom:Math.min(width/820,height/433,1.85),x:600,y:232};
}

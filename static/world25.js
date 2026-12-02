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

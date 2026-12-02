// Experimental home renderer. All interaction coordinates are the server's original x/y.
// Three r180 is loaded from local vendor files by renderer40.js, never from a public CDN.
import {spots, trailPoints, segmentClear} from './world25.js';
const scale=.01, clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const X=x=>(x-600)*scale,Z=y=>(y-338)*scale;
const skins=['warden','mystic','warden-alt','mystic-alt'];
// Measured from the alpha masks of the bundled daily art, not guessed frame centers.
const feet={warden:[[.652,.003,369],[.511,.022,205],[.44,.022,209],[.491,.022,206],[.444,.022,209]],mystic:[[.498,0,356],[.509,.022,200],[.458,.022,198],[.496,.022,201],[.451,.022,198]]};
export async function createThreeHome(T,host,detail,onLost){
  const canvas=document.createElement('canvas');canvas.className='three-world';canvas.style.display='none';canvas.setAttribute('aria-label','伴屿 Three.js 海岸家园');
  const gl=canvas.getContext('webgl2',{antialias:true,alpha:false,powerPreference:'default'});
  if(!gl)throw new Error('WebGL2 unavailable');
  const renderer=new T.WebGLRenderer({canvas,context:gl,antialias:true,alpha:false});
  renderer.setPixelRatio(Math.min(devicePixelRatio||1,detail==='high'?1.75:1.1));renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
  const scene=new T.Scene();scene.background=new T.Color('#7ca7ac');scene.fog=new T.FogExp2('#a4c2bb',.022);
  const camera=new T.OrthographicCamera(-6,6,4,-4,.1,100),focus=new T.Vector3(),projection=new T.Vector3();
  const hemi=new T.HemisphereLight('#dcebf4','#777b53',2.0);scene.add(hemi);
  const sun=new T.DirectionalLight('#fff0d2',2.1);sun.castShadow=true;sun.shadow.mapSize.set(detail==='high'?2048:1024,detail==='high'?2048:1024);Object.assign(sun.shadow.camera,{left:-7,right:7,top:6,bottom:-6,near:.5,far:25});sun.shadow.normalBias=.035;sun.shadow.bias=-.0004;sun.shadow.radius=3;sun.position.set(-5,9,5);scene.add(sun,sun.target);
  const root=new T.Group();scene.add(root);const dynamic=new T.Group();scene.add(dynamic);
  const mats=new Map(),geo=new Map(),textures=new Map(),objects=new Map(),labels=new Map();let disposed=false,visible=false,lastW=0,lastH=0;
  const labelLayer=document.createElement('div');labelLayer.id='threeLabels';labelLayer.style.display='none';host.append(canvas,labelLayer);
  const lost=e=>{e.preventDefault();onLost?.();};canvas.addEventListener('webglcontextlost',lost);
  const mat=(color,extra={})=>{const k=color+JSON.stringify(extra);if(!mats.has(k))mats.set(k,new T.MeshStandardMaterial({color,roughness:.87,...extra}));return mats.get(k);};
  const geometry=(key,fn)=>{if(!geo.has(key))geo.set(key,fn());return geo.get(key);};
  const boxGeo=geometry('box',()=>new T.BoxGeometry(1,1,1)),sphereGeo=geometry('sphere',()=>new T.SphereGeometry(1,16,12)),coneGeo=geometry('cone',()=>new T.ConeGeometry(1,1,9)),cylGeo=geometry('cyl',()=>new T.CylinderGeometry(1,1,1,72));
  const mesh=(g,m,parent,x,y,z,sx=1,sy=1,sz=1)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);o.castShadow=true;o.receiveShadow=true;parent.add(o);return o;};
  const box=(parent,color,x,y,z,w,h,d,extra={})=>mesh(boxGeo,mat(color,extra),parent,x,y,z,w,h,d);
  const ball=(parent,color,x,y,z,w,h,d)=>mesh(sphereGeo,mat(color),parent,x,y,z,w,h,d);
  // Hand-painted procedural terrain texture with small grain and softly edged paths.
  let seed=40;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  const tc=document.createElement('canvas');tc.width=1024;tc.height=768;const ctx=tc.getContext('2d');
  ctx.fillStyle='#91a568';ctx.fillRect(0,0,1024,768);
  for(let i=0;i<18000;i++){ctx.fillStyle=['#a8b87a30','#647f4822','#d0c78b30','#45693d18'][i%4];ctx.beginPath();ctx.ellipse(rand()*1024,rand()*768,2+rand()*18,1+rand()*7,rand()*Math.PI,0,Math.PI*2);ctx.fill();}
  const uv=(x,y)=>[(x-145)/910*1024,(y-95)/486*768];
  const path=(pts)=>{for(const [width,color] of [[58,'#bcbd873c'],[46,'#c6bf874d'],[34,'#d4c39388'],[24,'#d8c59a99']]){ctx.strokeStyle=color;ctx.lineWidth=width;ctx.lineJoin=ctx.lineCap='round';ctx.beginPath();pts.forEach(([x,y],i)=>{const p=uv(x,y);i?ctx.lineTo(...p):ctx.moveTo(...p);});ctx.stroke();}};
  path([[360,245],[360,310],[420,350],[490,410],[565,380],[600,340],[680,340],[810,330],[910,335]]);path([[360,310],[360,420]]);path([[810,330],[850,200]]);path([[810,330],[850,480]]);
  const groundTexture=new T.CanvasTexture(tc);groundTexture.colorSpace=T.SRGBColorSpace;groundTexture.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());
  mesh(cylGeo,mat('#c4af83'),root,0,-.26,0,4.72,.48,2.60);
  mesh(cylGeo,mat('#89765a'),root,0,-.49,0,4.48,.22,2.42);
  const land=mesh(geometry('ground',()=>new T.CircleGeometry(1,96)),new T.MeshStandardMaterial({map:groundTexture,roughness:.96}),root,0,.005,0,4.55,2.43,1);land.rotation.x=-Math.PI/2;land.castShadow=false;
  const waterMat=new T.ShaderMaterial({uniforms:{time:{value:0},night:{value:0}},vertexShader:`varying vec3 p; void main(){vec4 w=modelMatrix*vec4(position,1.0);p=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,fragmentShader:`varying vec3 p; uniform float time; uniform float night; void main(){vec2 v=p.xz;float d=length(v/vec2(4.72,2.60));float w=sin(v.x*3.7+v.y*1.6+time*.85)*.5+sin(v.y*5.1-v.x*1.9-time*.62)*.5;float deep=smoothstep(1.0,1.5,d);vec3 col=mix(vec3(.22,.60,.55),vec3(.08,.31,.41),deep);col+=w*.025;float foam=1.-smoothstep(.007,.036,abs(d-1.025-.012*sin(time*1.5+v.x*3.)));col=mix(col,vec3(.82,.93,.84),foam*.60);float shine=pow(max(0.,sin(v.x*9.+v.y*8.+time*1.2)),28.)*.045;col+=shine;col*=mix(vec3(1.),vec3(.37,.53,.68),night);gl_FragColor=vec4(col,1.);\n#include <colorspace_fragment>\n}`});
  const water=mesh(geometry('water',()=>new T.PlaneGeometry(70,70)),waterMat,root,0,-.36,0);water.rotation.x=-Math.PI/2;water.castShadow=false;water.receiveShadow=false;
  // True volumetric buildings with pitched roofs; positions use existing interaction anchors.
  const windows=[];const roofGeometry=geometry('roof',()=>{const shape=new T.Shape();shape.moveTo(-.5,0);shape.lineTo(0,.44);shape.lineTo(.5,0);shape.closePath();const g=new T.ExtrudeGeometry(shape,{depth:1,bevelEnabled:false});g.translate(0,0,-.5);return g;});
  function cottage(x,y,w,d,roofColor){const group=new T.Group();group.position.set(X(x),0,Z(y));root.add(group);
    box(group,'#a18c70',0,.055,0,w*1.05,.11,d*1.06);box(group,'#e2cba6',0,.43,0,w,.72,d);
    const roof=mesh(roofGeometry,mat(roofColor),group,0,.79,0,w*1.17,1.15,d*1.16);roof.castShadow=true;
    // roof ridges, timber braces and chimney
    box(group,'#486b68',0,1.3,0,.08,.065,d*1.18);box(group,'#b18b71',w*.24,1.18,-d*.18,.17,.47,.19);box(group,'#8a6853',w*.24,1.43,-d*.18,.23,.07,.24);
    for(const a of [-1,1]){box(group,'#755b42',a*w*.46,.46,d*.505,.06,.68,.05);box(group,'#755b42',a*w*.46,.46,-d*.505,.06,.68,.05);}
    box(group,'#755b42',0,.78,d*.52,w,.07,.06);box(group,'#477a76',0,.28,d*.51,.27,.48,.05);box(group,'#d4b478',.095,.27,d*.55,.035,.035,.025);
    for(const a of [-1,1]){const xx=a*w*.30;box(group,'#806246',xx,.48,d*.512,.25,.29,.07);const wm=new T.MeshStandardMaterial({color:'#c8dfdb',roughness:.4,emissive:'#ffb75e',emissiveIntensity:0});windows.push(wm);mesh(boxGeo,wm,group,xx,.48,d*.555,.19,.23,.025);box(group,'#8a6849',xx,.48,d*.58,.021,.24,.027);box(group,'#8a6849',xx,.48,d*.58,.21,.021,.027);box(group,'#896b4c',xx,.31,d*.60,.30,.08,.12);for(let j=0;j<3;j++)ball(group,j%2?'#f2c29b':'#d9978f',xx+(j-1)*.07,.39,d*.61,.042,.05,.04);}
  }
  cottage(360,186,1.4,.76,'#477c83');cottage(850,184,.92,.62,'#bc855b');
  const trees=[];function tree(x,y,size){const g=new T.Group();g.position.set(X(x),0,Z(y));root.add(g);box(g,'#85644a',0,.30*size,0,.11*size,.62*size,.12*size);const crown=new T.Group();crown.position.y=.28*size;g.add(crown);for(let i=0;i<3;i++){const r=(.38-i*.085)*size,h=.61*size;mesh(coneGeo,mat(['#4e7954','#648f5b','#85a66a'][i]),crown,0,(.27+i*.24)*size,0,r,h,r);}trees.push(crown);}
  // Mostly edge vegetation, so the unchanged collision geometry does not become misleading.
  for(let i=0;i<23;i++){const a=i/23*Math.PI*2;const x=600+430*Math.cos(a),y=338+222*Math.sin(a);if(y<190||x<240||x>960)tree(x,y,.66+rand()*.5);}
  for(const [x,y] of [[244,395],[544,437],[937,277]])tree(x,y,.78);
  const rocks=[];for(let i=0;i<46;i++){const a=i/46*Math.PI*2, x=600+463*Math.cos(a),y=338+252*Math.sin(a);const r=ball(root,i%2?'#9b9e88':'#b8b29a',X(x),-.04,Z(y),.10+rand()*.12,.09+rand()*.13,.09+rand()*.12);r.rotation.y=rand()*6;rocks.push(r);}
  // Ponds and bridge remain at the original server coordinates; collision rules are not replaced.
  const pond=mesh(geometry('pond',()=>new T.CircleGeometry(1,48)),new T.MeshStandardMaterial({color:'#518d91',roughness:.27,metalness:.07}),root,X(902),.018,Z(480),.79,.50,1);pond.rotation.x=-Math.PI/2;pond.castShadow=false;
  for(let i=0;i<20;i++){const a=i/20*Math.PI*2;ball(root,'#a9ae92',X(902)+Math.cos(a)*.79,.045,Z(480)+Math.sin(a)*.50,.12,.07,.09);}
  const dock=new T.Group();dock.position.set(X(850),.06,Z(480));root.add(dock);for(let i=0;i<5;i++)box(dock,'#b69b72',i*.065,0,0,.06,.055,.32);
  const bridge=new T.Group();bridge.position.set(X(600),.03,Z(340));root.add(bridge);const bridgeBoards=[];for(let i=0;i<8;i++)bridgeBoards.push(box(bridge,'#aa8053',0,.08,(i-3.5)*.075,.65,.055,.07));
  // Small flowers are decorative, not new collision obstacles.
  const flowerMesh=new T.InstancedMesh(sphereGeo,mat('#edc88b'),55),dummy=new T.Object3D();for(let i=0;i<55;i++){const a=rand()*Math.PI*2,r=.90+rand()*.035;dummy.position.set(4.55*r*Math.cos(a),.035,2.43*r*Math.sin(a));dummy.scale.set(.028,.036,.028);dummy.updateMatrix();flowerMesh.setMatrixAt(i,dummy.matrix);}root.add(flowerMesh);
  const loader=new T.TextureLoader();const assets=[...skins.flatMap(s=>[`daily39-${s}`,`daily39-${s}-walk`]),'sprout','bloom','empty-plot','waystone','life-cat','fox33','flowers','bench','lamp'];
  try{await Promise.all(assets.map(async key=>{const url=['flowers','bench','lamp'].includes(key)?`/art/${key}.svg`:`/art/v25/${key}.webp`;const tx=await loader.loadAsync(url);tx.colorSpace=T.SRGBColorSpace;textures.set(key,tx);}));}catch(e){dispose();throw e;}
  // Each walking actor owns a cloned atlas texture; UV frame updates don't affect the partner.
  const seen=new Set(),seenLabels=new Set();
  function sprite(id,key,x,y,h,frame=null,flip=false){seen.add(id);let v=objects.get(id);const source=textures.get(key);if(!source)return;
    if(!v){const material=new T.SpriteMaterial({map:source,transparent:true,alphaTest:.12,depthTest:true,depthWrite:false});const o=new T.Sprite(material);o.center.set(.5,0);dynamic.add(o);v={o,key:null,tx:null,x,y};objects.set(id,v);}
    if(v.key!==key){v.tx?.dispose();v.tx=source.clone();v.tx.needsUpdate=true;v.o.material.map=v.tx;v.o.material.needsUpdate=true;v.key=key;v.frame=undefined;v.flip=undefined;}if(v.frame!==frame||v.flip!==flip){const walking=frame!==null;v.tx.repeat.set((flip?-1:1)*(walking?.25:1),1);v.tx.offset.set(walking?(frame+(flip?1:0))*.25:flip?1:0,0);v.frame=frame;v.flip=flip;}
    const im=source.image,ratio=frame===null?im.width/im.height:(im.width/4)/im.height;const anchor=key.startsWith('daily39-')?feet[key.includes('mystic')?'mystic':'warden'][(frame??-1)+1]:null;const hh=anchor?h*im.height/anchor[2]:h;v.o.center.set(anchor?(flip?1-anchor[0]:anchor[0]):.5,anchor?.[1]||0);v.o.scale.set(hh*ratio,hh,1);v.o.position.set(X(x),.025,Z(y));v.o.visible=true;return v;
  }
  function text(id,name,x,y,height){seenLabels.add(id);let e=labels.get(id);if(!e){e=document.createElement('span');labelLayer.append(e);labels.set(id,e);}if(e.textContent!==name)e.textContent=name;projection.set(X(x),height,Z(y)).project(camera);e.style.left=`${(projection.x*.5+.5)*lastW}px`;e.style.top=`${(-projection.y*.5+.5)*lastH}px`;e.style.display=Math.abs(projection.x)>1||Math.abs(projection.y)>1?'none':'';}
  const rings=new Map();function ring(id,x,y,r,color){seen.add(id);let o=rings.get(id);if(!o){o=new T.Mesh(geometry('ring',()=>new T.RingGeometry(.88,1,40)),new T.MeshBasicMaterial({color,transparent:true,opacity:.75,side:T.DoubleSide,depthWrite:false}));o.rotation.x=-Math.PI/2;dynamic.add(o);rings.set(id,o);}o.position.set(X(x),.035,Z(y));o.scale.setScalar(r*scale);o.material.color.set(color);o.visible=true;}
  function resize(){const w=host.clientWidth||innerWidth,h=host.clientHeight||innerHeight;if(w===lastW&&h===lastH)return;lastW=w;lastH=h;renderer.setSize(w,h,false);const span=w<760?5.6:11.8,vertical=span*h/w;camera.left=-span/2;camera.right=span/2;camera.top=vertical/2;camera.bottom=-vertical/2;camera.updateProjectionMatrix();}
  let sunNight=0;
  function render(data,ms,dt,snap=false){if(disposed)return;resize();const {state,id,now,input,snapshotAge,nav}=data,t=ms/1000,w=state?.world||{},players=(state?.players||[]).filter(p=>(p.scene||'home')==='home'),me=players.find(p=>p.id===id);seen.clear();seenLabels.clear();
    const hour=state?.atmosphere?.hour??12,night=hour<5||hour>=20?1:hour<8?(8-hour)/3:hour>=17?(hour-17)/3:0;sunNight+=(night-sunNight)*(snap?1:1-Math.exp(-dt*2));const warm=Math.max(0,1-Math.abs(hour-18.5)/2.5);hemi.intensity=2.0-1.25*sunNight;hemi.color.set('#dcebf4').lerp(new T.Color('#7894bf'),sunNight);sun.intensity=2.0-1.82*sunNight;sun.color.set('#fff0d2').lerp(new T.Color('#ffba83'),warm);sun.position.set(Math.cos(hour/24*Math.PI*2)*5,7,Math.sin(hour/24*Math.PI*2)*5);for(const m of windows)m.emissiveIntensity=1.7*sunNight;waterMat.uniforms.time.value=t;waterMat.uniforms.night.value=sunNight;scene.fog.color.set('#a4c2bb').lerp(new T.Color('#23354e'),sunNight);scene.fog.density=state?.atmosphere?.weather==='mist'?.07:.022;
    const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;for(let i=0;i<trees.length;i++)trees[i].rotation.z=reduced?0:Math.sin(t*.8+i)*.027;
    for(let i=0;i<bridgeBoards.length;i++)bridgeBoards[i].visible=!!w.bridge||i<3||i>5;
    const target=new T.Vector3(lastW<760&&me?X(me.x):0,0,lastW<760&&me?Z(me.y):0);focus.lerp(target,snap?1:1-Math.exp(-dt*7));camera.position.set(focus.x,8.7,focus.z+8.3);camera.lookAt(focus);camera.updateMatrixWorld();
    for(const p of players){const key='p'+p.id,prior=objects.get(key);let x=p.x,y=p.y;if(p.id===id&&input&&snapshotAge<.2&&!p.scenic&&Math.hypot(...input)>.05){const lead=Math.min(.075,.025+snapshotAge)*210,g=state.navigation?.geometry?.home,nx=x+input[0]*lead,ny=y+input[1]*lead;if(g&&segmentClear(g,[x,y],[nx,y])){x=nx;y=ny;}}
      const dx=x-(prior?.x??x),dy=y-(prior?.y??y),distance=Math.hypot(dx,dy),blend=snap||distance>210?1:1-Math.exp(-dt*18),px=(prior?.x??x)+dx*blend,py=(prior?.y??y)+dy*blend,walk=distance>2.5,step=(prior?.stride||0)+distance*blend;const skin='daily39-'+skins[p.look%4||0],v=sprite(key,skin+(walk?'-walk':''),px,py,.87,walk?Math.floor(step/17)%4:null,Math.abs(dx)>1?dx<0:prior?.flip||false);if(v){v.x=px;v.y=py;v.stride=step;}
      ring('player'+p.id,px,py,18,p.id===id?'#f2d7a0':'#a7e6cb');text(key,p.name,px,py,.98);if(p.fishUntil<=now&&p.fishUntil>now-2.5)text(key+'fish','现在收杆',px,py,1.23);else if(p.emoteUntil>now)text(key+'emote',p.emote,px+20,py,1.23);}
    for(let i=0;i<6;i++){const x=360+(i%3-1)*36,y=420+Math.floor(i/3)*30-8,pl=w.plants?.[i];sprite('plot'+i,pl?(pl<=now?'bloom':'sprout'):'empty-plot',x,y,pl ? .30 : .20);}
    for(const [i,f] of (w.furniture||[]).entries())if(['flowers','bench','lamp'].includes(f.item))sprite('f'+i,f.item,f.x,f.y,.42);
    sprite('merchant','daily39-warden-alt',780,260,.78);text('merchant','海滨商人',780,260,.88);
    for(const [k,[x,y,name]] of Object.entries(spots))text('spot'+k,name,x,y,.12);
    const spot=state?.atmosphere?.scenic?.home;if(spot){sprite('scenic','bench',spot.x,spot.y,.36);text('scenic',spot.name,spot.x,spot.y,.48);}
    const pet=state?.atmosphere?.pet;if(pet?.scene==='home'){sprite('pet',w.exploration?.pet_species==='fox'?'fox33':'life-cat',pet.x,pet.y,.38);text('pet',w.life?.pet_name||'小橘',pet.x,pet.y,.48);}
    for(const e of state?.navigation?.edges||[])if(e.from==='home'&&e.kind==='walk'){ring('gate'+e.to,...e.point,26,e.locked?'#9ca59b':'#e4d6a5');text('gate'+e.to,(e.locked?'未解锁 · ':'→ ')+state.navigation.names[e.to],...e.point,.20);}
    const [tx,ty]=trailPoints[clamp(w.trail?.step||0,0,trailPoints.length-1)];sprite('trail','waystone',tx,ty-10,.40);ring('trail',tx,ty,22,'#ffdf9a');text('trail','路标 '+((w.trail?.step||0)+1),tx,ty,.45);
    if(nav?.point&&me){ring('nav',...nav.point,32,'#ffe5a0');const route=nav.route||[[me.x,me.y],nav.point];let n=0;for(let i=1;i<route.length&&n<18;i++){const [ax,ay]=route[i-1],[bx,by]=route[i],d=Math.hypot(bx-ax,by-ay);for(let j=20;j<d&&n<18;j+=24)ring('nav'+n++,ax+(bx-ax)*j/d,ay+(by-ay)*j/d,3,'#ffefb0');}}
    for(const [k,v] of objects)if(!seen.has(k))v.o.visible=false;for(const [k,o] of rings)if(!seen.has(k))o.visible=false;for(const [k,e] of labels)if(!seenLabels.has(k))e.style.display='none';renderer.render(scene,camera);
  }
  function dispose(){if(disposed)return;disposed=true;canvas.removeEventListener('webglcontextlost',lost);const allGeo=new Set(),allMats=new Set(),allTextures=new Set(textures.values());scene.traverse(o=>{if(o.geometry)allGeo.add(o.geometry);if(o.material){for(const m of [].concat(o.material)){allMats.add(m);if(m.map)allTextures.add(m.map);}}});for(const v of objects.values())if(v.tx)allTextures.add(v.tx);allTextures.add(groundTexture);for(const o of allGeo)o.dispose();for(const m of allMats)m.dispose();for(const t of allTextures)t.dispose();renderer.dispose();canvas.remove();labelLayer.remove();}
  return {render,show(){visible=true;canvas.style.display='';labelLayer.style.display='';},hide(){visible=false;canvas.style.display='none';labelLayer.style.display='none';},dispose};
}

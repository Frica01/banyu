// Presentation only. Server snapshots, actions, collisions and HUD remain unchanged.
const KEY='banyu-render-mode-v40', DETAIL='banyu-render-detail-v40', QUALITY476='banyu-quality476';
const load=(key,fallback)=>{try{return localStorage.getItem(key)||fallback;}catch{return fallback;}};
const save=(key,value)=>{try{localStorage.setItem(key,value);}catch{}};
export const baseQuality476=()=>{const v=load(QUALITY476,'balanced');return ['economy','balanced','high'].includes(v)?v:'balanced';};
export const baseRendererPreference=()=>load(KEY,'gpu')==='canvas'?'canvas':'gpu';
export const canUseThree=({state,id,tapMode})=>!tapMode&&!!state?.players?.some(p=>p.id===id&&(p.scene||'home')==='home'&&!p.scenic)&&!state.combat&&!state.party&&!state.activity&&!state.race&&!state.bond&&!state.invite;
async function loadHome(host,detail,onLost){const {createThreeHome}=await import('./three-home40.js?v=40.0');const T=await import('./vendor/three/three.module.js');return createThreeHome(T,host,detail,onLost);}
export function setupRenderModes(game,readState,loadPreview=loadHome){
  const $=id=>document.getElementById(id), world=$('world'), status=$('graphicsStatus');
  let mode=load(KEY,'gpu'),detail=load(DETAIL,'balanced'),three=null,pending=false,error='',active=false,last=0,dead=false,queued=false,statsTimer=null;
  const phaserName=()=>game.renderer?.type===globalThis.Phaser.WEBGL?'Phaser WebGL':game.renderer?.type===globalThis.Phaser.CANVAS?'Phaser Canvas':'Phaser 初始化中';
  const report=()=>{status.textContent=(active?'Three.js · WebGL2 · 海岸家园':phaserName())+(error?' · '+error:mode==='three'&&!active?' · 实验模式仅在桌面空闲家园启用，触屏沿用兼容渲染':'');};
  function leave(){if(!active)return;active=false;three?.hide();if(game.canvas)game.canvas.style.display='';delete world.dataset.renderer;if(!world.hidden)game.loop.wake();report();}
  function fail(reason){error=reason;leave();three?.dispose();three=null;report();}
  function eligible(){return canUseThree(readState());}
  async function prepare(){if(pending||three||error||dead)return;pending=true;try{
    const requestedDetail=detail;
    three=await loadPreview(world,requestedDetail,()=>fail('WebGL2 上下文丢失，已返回兼容模式'));
    if(requestedDetail!==detail){three.dispose();three=null;return;}
    if(dead){three.dispose();three=null;}
  }catch(e){console.warn('Three.js preview unavailable',e);error='Three.js 未就绪，已保留原渲染（见 README）';}finally{pending=false;report();}}
  function queueTick(){if(!dead&&!queued&&mode==='three'){queued=true;requestAnimationFrame(tick);}}
  function tick(ms){queued=false;if(dead||mode!=='three')return;queueTick();const use=eligible()&&!!game.canvas&&!!game.scene.getScenes(true).length;
    if(!use){leave();return;}
    if(!three){prepare();return;}
    try{if(!active){three.show();three.render(readState(),ms,.016,true);game.loop.sleep();game.canvas.style.display='none';world.dataset.renderer='three';active=true;last=ms;report();}else if(ms-last>= (detail==='high'?15:30)){three.render(readState(),ms,Math.min(.1,(ms-last)/1000),false);last=ms;}}catch(e){console.warn(e);fail('实验场景渲染失败，已返回兼容模式');}}
  function updateStats(){
    const el=$('graphicsPerfR05');if(!el)return;
    const p=game.scene.getScenes(true)[0]?.performanceR05?.();
    if(active){el.textContent='Three.js 实验模式：2D 性能采样暂停';return;}
    if(!p){el.textContent='进入场景后开始采样';return;}
    const timing=p.samples>=15?`FPS ${p.fps.toFixed(1)} · P95 帧间隔 ${p.p95Ms.toFixed(1)} ms · 场景更新 ${p.updateMs.toFixed(1)} ms · >50ms ${p.slowFrames}/${p.samples} 帧`:'采样中…';
    el.textContent=`${timing}｜目标 ${p.target} FPS${p.limit?' · 限制 '+p.limit:' · 跟随刷新率'} · ${p.width}×${p.height} · 生成纹理 ${p.generated} · 纹理源 ${p.textureSources} · RGBA估算 ${(p.textureRGBABytes/1048576).toFixed(1)} MiB · 闲置回收 ${p.idleReclaimed||0} · 缓存命中/未命中 ${p.hits||0}/${p.misses||0} · 驱逐 ${p.evictions||0} · 首次预载至就绪 ${Math.round(p.startupMs)} ms`;
  }
  function stopStats(){if(statsTimer!==null){clearInterval(statsTimer);statsTimer=null;}}
  $('graphicsDialog').addEventListener?.('close',stopStats);
  $('graphicsOpen').onclick=()=>{$('graphicsMode').value=mode;$('graphicsDetail').value=detail;$('graphicsQuality476').value=baseQuality476();report();$('graphicsDialog').showModal();updateStats();stopStats();statsTimer=setInterval(updateStats,1000);};
  $('graphicsApply').onclick=()=>{const next=$('graphicsMode').value,q=$('graphicsDetail').value,quality=$('graphicsQuality476').value;const {state}=readState();
    if((next==='canvas')!==(mode==='canvas')||quality!==baseQuality476()){if(state?.combat||state?.party||state?.activity||state?.race||state?.bond||state?.invite||['sea','island'].includes(state?.players?.find(p=>p.id===readState().id)?.scene)){status.textContent='请先结束当前挑战、同行或出海，再切换基础渲染器。';return;}if(!confirm('切换基础渲染器或 2D 画质需要刷新网页并重新进入房间。继续？'))return;save(KEY,next);save(DETAIL,q);save(QUALITY476,quality);location.reload();return;}
    leave();if(three&&q!==detail){three.dispose();three=null;}mode=next;detail=q;error='';save(KEY,mode);save(DETAIL,detail);report();if(mode==='three'){prepare();queueTick();}};
  game.events.once('destroy',()=>{dead=true;stopStats();leave();three?.dispose();});queueTick();return {get active(){return active;}};
}

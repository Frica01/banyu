import {setupApkDownload} from './apk-download.js';
import {createGame, clampViewZoomR07, wheelZoomR07, createPinchR07, natureAnimalAction, wildCanInteract, natureActionLabel, natureStatus} from './engine.js?v=60.8-rebirth-final&ui=soul4';
import {setupRenderModes, baseRendererPreference, baseQuality476} from './renderer40.js?v=60.8-bugfix06';
import {furniturePos, interiorSlots, farm, regions, spots, trailPoints, terrainRoute, terrainValid, segmentClear, todayIdeasR02, homecomingGreetingR02, hearthPresenceR02, hearthSeatR02, hearthPortionR02, dateSuggestionR02, memoryReviewSeasonsR02, advanceTapR12, tapVectorR12} from './world25.js?v=60.8-bugfix06&ui=heart4';

const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const modeButtons = all('[data-mode]');
const skillButtons = all('[data-act]');
const keys = new Set();
const direction = {ArrowLeft:'a', ArrowRight:'d', ArrowUp:'w', ArrowDown:'s'};
const action = {k:'skill', e:'skill2', q:'skill3', r:'ultimate', ' ':'dash'};
const samples = {fire:'attack',slash:'attack', bolt:'dash', cleave:'blast', heal:'skill', hit:'hit', dash:'dash', blast:'blast'};
const roles = {
 vanguard:{name:'剑卫',attack:'斩击',skill:'旋刃',skill2:'冲锋',skill3:'嘲讽',ultimate:'不屈',skillHint:'范围伤害'},
 ranger:{name:'游侠',attack:'射箭',skill:'多重箭',skill2:'后撤射击',skill3:'强力箭',ultimate:'箭雨',skillHint:'三发远程箭'},
 arcanist:{name:'元素师',attack:'魔法弹',skill:'火球',skill2:'冰霜领域',skill3:'雷击',ultimate:'元素风暴',skillHint:'远程火球'},
 support:{name:'灵愈师',attack:'灵光弹',skill:'回春',skill2:'守护',skill3:'鼓舞',ultimate:'复苏',skillHint:'治疗与持续恢复'},
};
const buffNames={regen:'回春',barrier:'护盾',guard:'减伤',power:'鼓舞',haste:'迅捷',taunt:'嘲讽'};
const partyNames={kitchen:'双人餐厅',race:'环岛竞速',arena:'宝石竞技',puzzle:'默契遗迹'};
const inviteNames={date_sunset:"去海边看日落",date_garden:"去花园赏花",date_stars:"去山顶观星",date_picnic:"一起林间野餐",date_fishing:"一起湖边垂钓",date_fireworks:"一起看烟花",date_kite:"一起放风筝",date_cinema:"一起看电影",date_dinner:"一起烛光晚餐",party_kitchen:'双人餐厅',party_race:'环岛竞速',party_arena:'宝石竞技',party_puzzle:'默契遗迹',hug:'拥抱',hand:'牵手',dance:'共舞',pat:'摸摸头',cuddle:'温柔依偎',goodnight:'晚安拥抱',ride:'一起骑自行车',sail:'双人出海',dungeon:'地下遗迹',defense:'守卫水晶',leave:'结束远征'};
const audio = new Map();
let ambientEnabled=localStorage.getItem('banyu-ambient')==='on',ambientTrack=null,ambientKey='',ambientBlocked='',ambientFades=new Map();
let musicEnabled=localStorage.getItem('banyu-bgm')!=='off',musicContext=null,musicBuffer=null,musicSource=null,musicGain=null;
const guidePreference = 'banyu-guide-seen';
const touchControls = matchMedia('(any-pointer: coarse), (pointer: coarse), (max-width: 760px)');
const landscapeTouch = matchMedia('(orientation: landscape)');
const wechatAndroid=/Android/i.test(navigator.userAgent)&&/MicroMessenger/i.test(navigator.userAgent);
document.documentElement.classList.toggle('wechat-android',wechatAndroid);
// UA is a layout hint only; it grants no authentication or native permissions.
const androidShell=/\bBanyuAndroid\/\d+\b/.test(navigator.userAgent);
setupApkDownload(androidShell);
const hybridControls=()=>androidShell||touchControls.matches||(navigator.maxTouchPoints>0&&Math.min(innerWidth,innerHeight)<=600);
let entryMode='duo',roomMode='duo';
const soloPlay=()=>state?.world?.mode==='solo';
const soloKey='banyu-solo-room-v1';
const randomHex=()=>Array.from(crypto.getRandomValues(new Uint8Array(16)),x=>x.toString(16).padStart(2,'0')).join('');
// A soft keyboard can change the viewport aspect ratio without rotating the phone.
let editingLandscape=null,editingHeight=0,keyboardRaised=false;
function textEditor(el){return el instanceof HTMLElement&&!el.matches('[disabled],[readonly]')&&el.matches('textarea,[contenteditable=true],input:not([type]),input[type=text],input[type=search],input[type=email],input[type=tel],input[type=url],input[type=password],input[type=number]');}
function virtualLandscape(){return !androidShell&&hybridControls()&&(editingLandscape??!landscapeTouch.matches);}
function logicalPoint(e,rect){return virtualLandscape()?[(e.clientY-rect.top)/rect.height,1-(e.clientX-rect.left)/rect.width]:[(e.clientX-rect.left)/rect.width,(e.clientY-rect.top)/rect.height];}
function logicalDelta(dx,dy){return virtualLandscape()?[dy,-dx]:[dx,dy];}
function syncVirtualLandscape(){
 const rotated=virtualLandscape();document.documentElement.classList.toggle('virtual-landscape',rotated);
 let style=$('#virtualLandscapeCSS');
 if(rotated&&!style){
  const source=[...document.styleSheets].find(s=>s.href?.includes('/diorama.css'))||[...document.styleSheets].find(s=>s.ownerNode?.tagName==='STYLE');
  if(source){
   const units=s=>s.replace(/url\([^)]*\)|(\d*\.?\d+)(d?v[wh])\b|safe-area-inset-(top|right|bottom|left)/g,(match,n,u,v)=>n?n+u.slice(0,-1)+(u.endsWith('w')?'h':'w'):v?'safe-area-inset-'+({top:'right',right:'bottom',bottom:'left',left:'top'}[v]):match);
   const swap=s=>s.replace(/\b(width|height|landscape|portrait)\b/g,k=>({width:'height',height:'width',landscape:'portrait',portrait:'landscape'}[k]));
   const rules=[...source.cssRules].map(r=>r.type===CSSRule.MEDIA_RULE?'@media '+swap(r.conditionText)+'{'+[...r.cssRules].map(q=>units(q.cssText)).join('\n')+'}':r.cssText.includes('html.virtual-landscape')?r.cssText:units(r.cssText));
   style=document.createElement('style');style.id='virtualLandscapeCSS';style.textContent=rules.join('\n');document.head.append(style);
   source.disabled=true;style._source=source;
  }
 }else if(!rotated&&style){style._source.disabled=false;style.remove();}
}
syncVirtualLandscape();
function syncViewportR08(){
 const vv=window.visualViewport,normal=!vv||Math.abs(vv.scale-1)<.025;
 const w=Math.max(1,Math.floor(normal&&vv?Math.min(innerWidth,vv.width):innerWidth));
 const h=Math.max(1,Math.floor(normal&&vv?Math.min(innerHeight,vv.height):innerHeight));
 const rotated=virtualLandscape(),root=document.documentElement;
 root.style.setProperty('--r08-vtop',(normal&&vv?Math.max(0,vv.offsetTop||0):0)+'px');
 root.style.setProperty('--r08-vleft',(normal&&vv?Math.max(0,vv.offsetLeft||0):0)+'px');
 root.style.setProperty('--r08-pw',w+'px');root.style.setProperty('--r08-ph',h+'px');
 root.style.setProperty('--r08-lw',(rotated?h:w)+'px');root.style.setProperty('--r08-lh',(rotated?w:h)+'px');
 root.classList.toggle('lobby-tight-r08',(rotated?w:h)<340);
 keyboardRaised=editingLandscape!==null&&editingHeight-h>80;
 root.classList.toggle('immersive-keyboard',keyboardRaised);
 if(keyboardRaised&&textEditor(document.activeElement))document.activeElement.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
}
syncViewportR08();
window.visualViewport?.addEventListener('resize',syncViewportR08);
window.visualViewport?.addEventListener('scroll',syncViewportR08);
window.addEventListener('resize',syncViewportR08);
let state, id, socket, room, stateAt, retry, noticeTimer, lastEvent;
let guideMode = localStorage.getItem(guidePreference) ? null : 'move';
let guideOrigin, gardenAttempt;
let sound = localStorage.getItem('banyu-sound') !== 'off';
let connected = false;
let home56Draft='',home56Kind='note';
let immersiveFallback=false, orientationBlocked=false, immersivePending=false;
let retryCount=0, lastPacket=0, attemptTimer, joining=false;
const netTraceR13={attempts:0,reconnects:0,closeCode:null};
const connectionPanel=()=>$('#connectionPanel');
function connectionStatus(text, visible=true){$('#connectionText').textContent=text;connectionPanel().hidden=!visible;}
function closeDialogs(){for(const d of all('dialog[open]'))d.close();}
function returnToLobby(){
  clearTimeout(retry);clearTimeout(attemptTimer);joining=false;connected=false;
  const old=socket;socket=null;if(old&&old.readyState<WebSocket.CLOSING)old.close();
  resetInput();closeDialogs();clearArrival();notice('');setView476(false);setZoomR07(1);state=null;id=null;navGoal=null;lastEvent=undefined;guideOrigin=null;gardenAttempt=null;mailPending=null;home56Draft='';home56Kind='note';
  retryCount=0;document.body.classList.remove('solo-play','more-open','battle-mobile','battle-finished');$('#expeditions').classList.remove('open');$('#menu').setAttribute('aria-expanded','false');$('#companionPanel').hidden=true;$('#companionToggle').setAttribute('aria-expanded','false');$('#moreToggle').setAttribute('aria-expanded','false');selectEntryMode(roomMode);$('#world').hidden=true;if(gameReady64&&game?.loop)game.loop.sleep();$('#assetLoading64').hidden=true;$('#sceneLoading64').hidden=true;sceneLoading64=false;$('#lobby').hidden=false;$('#hud').hidden=true;$('#join').disabled=false;$('#error').textContent='';connectionStatus('',false);syncOrientationGate();updateAmbientAudio();updateMusic();
}
let tapGoal=null, tapFlash=null;
let viewZoomR07=1,viewAnchorR09=null,pinchAnchorR09=null;const pinchR07=createPinchR07();let touchSceneR07=null,gestureBaseR07=1,sceneDragMobile=null,scenePressMobile=null,lastTapMobile=null;
let navAuto=null;
let navGoal=null, arrivalTimer, pendingArrival=null, mapSignature="", routeCache=null, navMemo=null;
let heard = new Set();

const now = () => state ? state.now + (performance.now() - stateAt) / 1000 : Date.now() / 1000;
const me = () => state?.players.find(player => player.id === id);
// Cache the real HUD layout; do not force DOM layout for every rendered frame.
const speechHudSelectors='#storyTracker,#lifeMiniMap,.topbar,#expeditions,#moreActions,#ambientStatus,#navigationStrip,#arrivalBanner,#zoomControlsR08,#interact,#guide,#messageStack,.hud-panel';
let speechHudAt=-Infinity,speechHudCache=[];
function speechHudBounds(force=false){
 const stamp=performance.now();if(!force&&stamp-speechHudAt<150)return speechHudCache;
 speechHudAt=stamp;const rect=game?.canvas?.getBoundingClientRect();if(!rect?.width||!rect.height)return speechHudCache=[];
 speechHudCache=[...document.querySelectorAll(speechHudSelectors)].filter(el=>el.getClientRects().length&&getComputedStyle(el).visibility==='visible'&&getComputedStyle(el).opacity!=='0').map(el=>{
  const b=el.getBoundingClientRect(),a=logicalPoint({clientX:b.left,clientY:b.top},rect),c=logicalPoint({clientX:b.right,clientY:b.bottom},rect);
  return [Math.min(a[0],c[0]),Math.min(a[1],c[1]),Math.max(a[0],c[0]),Math.max(a[1],c[1])];
 }).filter(b=>b[2]>b[0]&&b[3]>b[1]);return speechHudCache;
}
const readRenderState = () => ({state, id, now: now(), speechHud:state&&!state.combat&&!view476?speechHudBounds():[], nav: navStep(), guideGarden: guideMode === 'garden', input:movementInput(), tapMode:hybridControls(), defenseRightInset:state?.combat?.mode==='defense'?Math.max(0,parseFloat(document.documentElement.style.getPropertyValue('--banyu-native-right'))||0):0, tap:tapGoal?{point:tapGoal.end,route:tapGoal.path.slice(tapGoal.index),label:tapGoal.target?.label}:tapFlash&&performance.now()-tapFlash.at<600?tapFlash:null, interaction: connected?visualInteraction():null, quiet:quiet64||view476,scenicView:view476,viewZoom:viewZoomR07,viewAnchor:viewAnchorR09,snapshotAge: Math.max(0,(performance.now()-(stateAt||performance.now()))/1000)});
let game=null,gameReady64=false,sceneLoading64=false,sceneLoadingFailed64=false;
let quiet64=localStorage.getItem('banyu-quiet64')!=='off',view476=false;
function setView476(value){
 view476=!!value;document.body.classList.toggle('view476',view476);
 const button=$('#view476');button.setAttribute('aria-pressed',String(view476));button.textContent=view476?'退出观景':'观景';
 if(view476){document.body.classList.remove('more-open');$('#moreToggle').setAttribute('aria-expanded','false');}
}
$('#view476').onclick=()=>setView476(!view476);
function applyQuiet64(){document.body.classList.toggle('quiet64',quiet64);$('#quiet64').setAttribute('aria-pressed',String(quiet64));$('#quiet64').textContent=quiet64?'静享：开':'静享：关';}
$('#quiet64').onclick=()=>{quiet64=!quiet64;localStorage.setItem('banyu-quiet64',quiet64?'on':'off');applyQuiet64();if(state){areaScene='';renderStatus();}};applyQuiet64();
// Keep the lobby independent of the full texture atlas. A valid state starts the engine once.
function ensureGame64(){
 const host=$('#world'),loading=$('#assetLoading64'),wasHidden=host.hidden;host.hidden=false;
 if(game){if(gameReady64&&wasHidden&&game.loop&&!game.loop.running&&host.dataset.renderer!=='three')game.loop.wake();loading.hidden=gameReady64;if(wasHidden&&gameReady64&&host.clientWidth&&host.clientHeight){const scene=game.scene.getScenes(true)[0];scene?.scale?.refresh();window.dispatchEvent(new Event('resize'));}return game;}
 loading.hidden=false;
 game=createGame(readRenderState,{quality:typeof baseQuality476==='function'?baseQuality476():'balanced',renderer:typeof baseRendererPreference==='function'?baseRendererPreference():'canvas',onProgress:v=>{$('#assetProgress64').value=v;$('#assetPercent64').textContent=Math.round(v*100)+'%';},onReady:()=>{gameReady64=true;loading.hidden=true;if(host.hidden)game?.loop?.sleep();},onScenePresented:presentArrival,onSceneLoading:(value,failed=false)=>{if(sceneLoading64===value&&sceneLoadingFailed64===failed)return;const changed=sceneLoading64!==value;sceneLoading64=value;sceneLoadingFailed64=failed;$('#sceneLoading64').hidden=!value;$('#sceneLoading64 p').textContent=failed?'暂时无法加载地图，请重试或返回首页。':'正在准备下一处风景…';$('#sceneLoadingRetry64').hidden=!failed;if(value&&changed)resetInput(!failed&&!!navAuto);}});
 if(typeof setupRenderModes==='function')setupRenderModes(game,readRenderState);return game;
}

function send(message) {
  if (!connected || socket?.readyState !== WebSocket.OPEN) return false;
  if(sceneLoading64&&((['move','combat_move'].includes(message.type)&&(message.dx||message.dy))||(message.type==='combat_aim'&&message.hold)||['combat_attack','combat_skill','combat_skill2','combat_skill3','combat_ultimate','combat_dash','combat_lock'].includes(message.type)))return false;
  if(orientationBlocked && !(message.type==='ping'||(['move','combat_move'].includes(message.type)&&!message.dx&&!message.dy)||(message.type==='combat_aim'&&!message.hold)))return false;
  if (['move','combat_move','combat_aim'].includes(message.type) && socket.bufferedAmount>16384) return false;
  try{socket.send(JSON.stringify(message));return true;}catch{return false;}
}

function clearArrival(){pendingArrival=null;clearTimeout(arrivalTimer);$('#arrivalBanner').hidden=true;}
function queueArrival(dest){clearArrival();pendingArrival=dest;}
function presentArrival(mode){
  if(!pendingArrival||pendingArrival!==mode||!connected||state?.combat)return;
  const banner=$('#arrivalBanner');banner.dataset.kind=mode;banner.textContent=placeName(mode);banner.hidden=false;
  pendingArrival=null;clearTimeout(arrivalTimer);arrivalTimer=setTimeout(()=>banner.hidden=true,1500);
}
function notice(text) {
  const box = $('#notice');
  // Repeated snapshots/results must not restart the same visible animation or timer.
  if(text&&!box.hidden&&box.textContent===text)return;
  clearTimeout(noticeTimer);
  box.textContent = text;
  box.hidden = !text;
  if(text&&!matchMedia('(prefers-reduced-motion: reduce)').matches){box.getAnimations?.().forEach(a=>a.cancel());box.animate?.([{opacity:0,transform:'translateY(-5px)'},{opacity:1,transform:'translateY(0)'}],{duration:180,easing:'ease-out'});}
  if (text) noticeTimer = setTimeout(() => { box.hidden = true; }, state?.combat?2400:4500);
}

function setGuide(mode) {
  guideMode = mode;
  if (!mode || mode === 'partner' || mode === 'leisure') localStorage.setItem(guidePreference, '1');
  renderGuide();
}

function renderGuide() {
  const combat = state?.combat;
  const visible = connected && !!guideMode && (guideMode==='help' || (!combat && (me()?.scene||'home')==='home'));
  $('#guide').hidden = !visible;
  $('#guideToggle').setAttribute('aria-expanded', String(visible));
  if (!visible) return;
  $('#guideMap').hidden=!!combat||hybridControls();$('#guideJourney').hidden=!!combat||!!state?.party||hybridControls();
  const mobile = touchControls.matches;
  const movement = mobile ? (combat?'左侧摇杆移动':'轻点地面行走，拖动空地看风景，双指缩放') : '用 WASD 或方向键移动';
  const interaction = mobile ? '直接点击场景物件，自动走近并互动' : '按 E 或点右下角的交互按钮';
  const role = roles[combat?.actors[String(id)]?.role];
  const fighting = mobile ? '左侧摇杆移动，右侧长按普攻、核心技能、终极技能及闪避；清场后走入出口光圈，双人须集合' : '长按 J 自动攻击，鼠标左键瞄准，Tab 切换锁定，K/E/Q/R 放技能，空格闪避';
  const roleHelp = role ? `你的${role.skill}可${role.skillHint}。` : '';
  const steps = {
    move: ['初来小岛 · 随心走走', `${movement}。你操控的是带浅色脚环的旅人。点「任务」开启海岛的故事，也可以自由探索。`],
    leisure: ['今天想做什么？','去海边走走、回小屋休息，或者打开「今天」挑一个喜欢的活动。也可以直接收起提示。'],
    garden: ['第 2 步 · 播下第一朵花', `走到发光的共育花圃旁，${interaction}播种。`],
    partner: ['第 3 步 · 邀请伙伴', '花成熟后可以收获。点上方「邀请伙伴」分享房间链接，两人上线后从手册开启远征。'],
    help: combat ? ['远征操作', `${movement}，${fighting}。${roleHelp}${combat.mode === 'defense' ? '在场内建塔，靠近防御塔可以升级。' : '看到首领红圈时，及时离开或闪避。'}`] :
      ['玩法速查', `${movement}，靠近地标后${interaction}。地图可导航或找伙伴；海岛需双人回码头登船。手册内有信箱、纪念册、装备和远征。`],
  };
  const [title, text] = steps[guideMode];
  if ($('#guideTitle').textContent !== title) $('#guideTitle').textContent = title;
  if ($('#guideText').textContent !== text) $('#guideText').textContent = text;
}

function advanceGuide() {
  const own = me();
  if (!own || state.combat || (own.scene||'home')!=='home') return;
  if(state.story_rebirth&&guideMode==='move'){setGuide(null);return;}
  if (guideMode === 'move') {
    guideOrigin ??= {x: own.x, y: own.y};
    if (Math.hypot(own.x - guideOrigin.x, own.y - guideOrigin.y) >= 32) setGuide('leisure');
  } else if (guideMode === 'garden' && gardenAttempt && now() <= gardenAttempt.expires &&
      state.world.plants.join() !== gardenAttempt.plants) {
    gardenAttempt = null;
    setGuide(soloPlay()?null:'partner');
  }
}

function connect(reconnecting=false) {
  const mode=reconnecting?roomMode:entryMode;
  let requested=reconnecting?room:$('#room').value.trim().toUpperCase();
  if(!reconnecting&&mode==='solo'){requested=localStorage.getItem(soloKey);if(!/^S-[A-F0-9]{32}$/.test(requested||'')){requested='S-'+randomHex().toUpperCase();localStorage.setItem(soloKey,requested);}if(!localStorage.getItem(`banyu:${requested}`))localStorage.setItem(`banyu:${requested}`,randomHex());}
  if (mode==='duo'&&!/^[A-Z0-9]{6,12}$/.test(requested)) {
    $('#error').textContent = '请输入 6–12 位字母或数字的房间码。';
    return;
  }
  if (socket && socket.readyState < WebSocket.CLOSING) return;
  clearTimeout(retry);clearTimeout(attemptTimer);
  // Persist the proposed owner token before sending hello. A lost welcome
  // cannot turn a retry into a second owner in a two-seat room.
  const tokenKey=`banyu:${requested}`;let helloToken=localStorage.getItem(tokenKey);
  if(!/^[a-f0-9]{32}$/.test(helloToken||'')){helloToken=randomHex();localStorage.setItem(tokenKey,helloToken);}
  if(!reconnecting){retryCount=0;state=null;id=null;lastEvent=undefined;guideOrigin=null;gardenAttempt=null;navGoal=null;}
  joining=true;connected=false;room = requested;roomMode=mode;
  $('#error').textContent = '';
  $('#join').disabled = true;
  let rejected = false, welcomed=false, rejectionText='', returning=false;
  netTraceR13.attempts++;if(reconnecting)netTraceR13.reconnects++;
  const protocol = location.protocol === 'https:' ? 'wss' : 'ws';
  const connection = socket = new WebSocket(`${protocol}://${location.host}/ws/${room}`);
  lastPacket=performance.now();
  connectionStatus(reconnecting?'正在恢复与伙伴的连接…':'正在连接家园…');
  attemptTimer=setTimeout(()=>{if(socket===connection&&!connected)retireConnection(connection);},10000);
  connection.onopen = () => {if(socket===connection)connection.send(JSON.stringify({token:helloToken,name:$('#name').value,mode}));};
  connection.onmessage = event => {
    if(socket!==connection)return;
    let message;try{message=JSON.parse(event.data);}catch{return;}
    if(!message||typeof message!=='object')return;
    lastPacket=performance.now();
    if(message.type==='pong')return;
    if(message.type==='memory60_page'||message.type==='memory60_result'||message.type==='memory60_export'){receiveMemory60(message);return;}
    if(message.type==='atmosphere_repeat'){if(message.message)notice(message.message);return;}
    if(message.type==='hearth60_result'){if(message.message)notice(message.message);return;}
    if(message.type==='pets60_result'){if(message.message)notice(message.message);return;}
    if(message.type==='appearance60_result'){if(!message.ok){wardrobeWaiting60=false;renderWardrobeCustom60();}if(message.message)notice(message.message);return;}
    if(message.type==='yard60_result'){if(message.message)notice(message.message);$('#yard60Feedback')?.replaceChildren(document.createTextNode(message.message||''));return;}
    if(message.type==='decor60_result'){if(message.message)notice(message.message);$('#decor60Feedback')?.replaceChildren(document.createTextNode(message.message||''));return;}
    if(message.type==='house60_result'){if(message.message)notice(message.message);$('#house60Feedback')?.replaceChildren(document.createTextNode(message.message||''));return;}
    if(message.type==='together59_result'){if(message.ok){togetherDraft59=null;togetherPlanDraft59=null;}if($('#collectionDialog').open)$('#collectionFeedback').textContent=message.message||'';else notice(message.message||'');return;}
    if(message.type==='collection58_result'){const el=$('#collectionFeedback');el.textContent=message.message||'';if(!$('#collectionDialog').open){if($('#npcDialog').open){writeConversationLine(message.message||'');}else notice(message.message||'');}return;}
    if(message.type==='home56_result'){if(message.ok&&message.action==='leave'){home56Draft='';home56Kind='note';lifeSignature='';}if(message.message)notice(message.message);return;}
    if(message.type==='npc_dialogue'){receiveConversation(message);return;}
    if (message.type === 'error') {
      rejected = true;rejectionText=String(message.message||'登录被拒绝');
      $('#error').textContent = rejectionText;
    } else if (message.type === 'welcome') {
      if(welcomed||![0,1].includes(message.id)||!(/^[a-f0-9]{32}$/.test(message.token||'')))return;
      welcomed=true;id = message.id;returning=message.returning===true;
      localStorage.setItem(`banyu:${room}`, message.token);
      localStorage.setItem('banyu-name', $('#name').value);
      roomMode=message.mode||roomMode;localStorage.setItem('banyu-last-mode',roomMode);
      if(roomMode==='duo')localStorage.setItem('banyu-last-duo',room);
      history.replaceState(history.state, '', roomMode==='solo'?location.pathname:`?room=${room}`);
      $('#legacy').href = roomMode==='solo'?'#':`/legacy.html?room=${room}`;
      $('#hud').hidden = false;
      $('#lobby').hidden = true;
      // No gameplay input until the first authoritative snapshot arrives.
    } else if(message.type==='story_rebirth_result'||message.type==='coastfarm_result'||message.type==='region_journey_result'||message.type==='wildjourney_result'||message.type==='prosperity_result'){notice(message.message);}
    else if (message.type === 'state' && welcomed && Array.isArray(message.players) && message.players.some(p=>p.id===id) && message.world) {
      const fresh=!connected;
      if(fresh){connected=true;joining=false;retryCount=0;clearTimeout(attemptTimer);connectionStatus('',false);$('#error').textContent='';resetInput();}
      const previous = state?.combat;
      const sceneChanged = state?.party?.id !== message.party?.id || previous?.mode !== message.combat?.mode || previous?.adventure?.index !== message.combat?.adventure?.index || (me()?.scene||'home')!==(message.players.find(p=>p.id===id)?.scene||'home');
      const settled = previous?.phase === 'playing' && message.combat?.returnAt;
      if (sceneChanged || settled) {const keep=!!navAuto&&navAuto.expected===message.players.find(p=>p.id===id)?.scene&&!message.combat&&!message.party&&!message.activity;if(keep){navAuto.expected=null;navAuto.deadline=0;}resetInput(keep);setZoomR07(1);for(const d of all('dialog[open]'))if(d.id!=='inviteDialog')d.close();}
      if (sceneChanged){clearArrival();notice('');}
      state = message;
      stateAt = performance.now();
      if(sceneChanged&&!message.combat){const dest=me()?.scene||'home';queueArrival(dest);if($('#world').dataset.renderer==='three')presentArrival(dest);}
      const eventLog = message.world.events || [];
      const latest = eventLog.join('\n');
      if (latest !== lastEvent) {
        if (lastEvent !== undefined && eventLog.length) notice(eventLog.at(-1));
        lastEvent = latest;
      }
      if (settled) notice(message.combat.phase === 'won' ? '远征胜利 · 奖励已到账' : '远征结束 · 可以回家整备');
      else if (previous && !message.combat) notice(previous.phase === 'won' ? '已返回家园 · 远征奖励已到账' : '已返回家园。');
      advanceGuide();
      if (sceneChanged || fresh) renderGuide();
      renderStatus();
      playEffects(message.combat);
      // Only an explicit returning owner gets a quiet greeting, never auto reconnect or a modal.
      if(fresh&&!reconnecting&&returning&&!guideMode){const greeting=homecomingGreetingR02(state,id);if(greeting)notice(greeting);}
    }
  };
  connection.onclose = event => {
    if (socket !== connection) return;
    socket=null;clearTimeout(attemptTimer);joining=false;netTraceR13.closeCode=event.code;
    $('#join').disabled = false;
    connected = false;
    resetInput();closeDialogs();clearArrival();notice('');syncOrientationGate();renderGuide();updateAmbientAudio();updateMusic();
    if (event.code === 4001 || event.code === 1008 || rejected) {
      const reason=event.code===4001?'此角色已在另一个窗口登录。':rejectionText||'服务器拒绝连接，请检查房间或访问地址。';
      returnToLobby();$('#error').textContent=reason;
    } else {
      const delay=Math.min(8000,1000*2**Math.min(retryCount++,3));
      const offline=navigator.onLine===false;
      const text=offline?'网络不可用，等待恢复…':`连接中断，${delay/1000} 秒后重连`;
      $('#error').textContent=text;connectionStatus(text);
      if(!offline)retry=setTimeout(()=>{if(!connected&&!joining&&!connectionPanel().hidden)connect(true);},delay);
    }
    renderStatus();
  };
}

// Retire a stalled socket immediately, without waiting for its closing handshake.
function retireConnection(connection){if(socket!==connection)return;connection.onclose?.({code:1006});try{connection.close();}catch{}}
$('#connectionRetry').onclick=()=>{if(joining||connected||!room)return;if(navigator.onLine===false){connectionStatus('网络不可用，等待恢复…');return;}clearTimeout(retry);connect(true);};
$('#connectionExit').onclick=returnToLobby;
addEventListener('online',()=>{if(room&&!connected&&!joining&&!connectionPanel().hidden){clearTimeout(retry);connect(true);}});
addEventListener('offline',()=>{if(socket&&(connected||joining))retireConnection(socket);else if(room&&!connectionPanel().hidden){clearTimeout(retry);connectionStatus('网络不可用，等待恢复…');}});
setInterval(()=>{if(!connected||document.hidden)return;if(performance.now()-lastPacket>15000){if(socket)retireConnection(socket);return;}send({type:'ping'});},5000);

function petNear54(){const p=me(),v=state?.atmosphere?.pet;return !!(p&&v&&v.scene===(p.scene||'home')&&nearLife(v.x,v.y,90));}
function petHome54(){return me()?.scene==='interior'&&nearLife(480,475,95);}
function nearby() {
  const own = me();
  if (!own || !state || state.combat) return;
  if(state.dates57?.active)return {key:'date57',type:'date',label:soloPlay()?'赏景 · 收藏与结束':'约会 · 收藏与结束',point:state.dates57.active.point};
  if(own.scene==='interior'&&state.homecoming?.gift&&nearLife(650,505,85))return {key:'welcome53',label:'打开伙伴的心意',type:'life',point:[650,505]};
  const gate=(state.navigation?.edges||[]).filter(e=>e.from===(own.scene||'home')&&e.kind==='walk'&&!e.locked&&Math.hypot(own.x-e.point[0],own.y-e.point[1])<=55).sort((a,b)=>Math.hypot(own.x-a.point[0],own.y-a.point[1])-Math.hypot(own.x-b.point[0],own.y-b.point[1]))[0];
  if(gate&&!state.navigation?.busy)return {key:gate.to,label:'前往'+placeName(gate.to),type:'navigation',point:gate.point};
  const secret=(state.secrets?.points||[]).find(q=>q.scene===own.scene&&!q.found&&Math.hypot(own.x-q.point[0],own.y-q.point[1])<=70);
  if(secret&&!state.navigation?.busy)return {key:secret.id,label:secret.name+(secret.id==='cache'?' · 双人':''),type:'secret',point:secret.point};
  const event=state.secrets?.event;if(event&&!event.claimed&&event.scene===own.scene&&Math.hypot(own.x-event.point[0],own.y-event.point[1])<=70)return {key:'encounter',label:event.name,type:'secret',point:event.point};
  const eco=state.atmosphere?.ecology;
  const collectible=state.collections58?.catalog?.find(q=>q.category==='nature'&&q.scene===own.scene&&q.point&&q.unlocked&&!state.world.collection58?.owned?.[q.id]&&Math.hypot(own.x-q.point[0],own.y-q.point[1])<=65);if(collectible&&!state.navigation?.busy)return {key:collectible.id,label:'收录'+collectible.name,type:'collection58',point:collectible.point};
  const nature=[...(eco?.resources||[]).filter(q=>q.readyAt<=state.now).map(q=>({...q,action:'gather',label:'采集'+q.name})),...(eco?.wildlife||[]).filter(natureAnimalAction).map(q=>({...q,action:'observe',label:natureActionLabel(q)}))].filter(q=>q.scene===own.scene&&Math.hypot(own.x-q.point[0],own.y-q.point[1])<=65).sort((a,b)=>Math.hypot(own.x-a.point[0],own.y-a.point[1])-Math.hypot(own.x-b.point[0],own.y-b.point[1]))[0];
  if(nature&&!state.navigation?.busy)return {key:nature.id,label:nature.label,type:'ecology',action:nature.action,point:nature.point};
  const newPet=(state.atmosphere?.pets60||[]).find(v=>v.scene===own.scene&&nearLife(v.x,v.y,90));if(newPet&&!state.navigation?.busy)return {key:'pets60',label:'陪伴'+newPet.name,type:'pet60',point:[newPet.x,newPet.y],slot:newPet.id};
  if(petNear54()&&!state.navigation?.busy){const v=state.atmosphere.pet;return {key:'pet',label:'陪伴'+(state.world.life?.pet_name||'小伙伴'),type:'life',point:[v.x,v.y]};}
  if(own.scene==='yard60'){if(own.lifePose?.yardId)return {key:'yard-stand',label:'起身',type:'yard60',action:'stand',point:[own.x,own.y]};return tapTargets().filter(q=>q.type==='yard60'&&nearLife(...q.point,q.range)).sort((a,b)=>Math.hypot(own.x-a.point[0],own.y-a.point[1])-Math.hypot(own.x-b.point[0],own.y-b.point[1]))[0];}
  if(state.wildjourney?.names?.[own.scene])return tapTargets().filter(q=>q.type==='wildjourney'&&nearLife(...q.point,q.range)).sort((a,b)=>Math.hypot(own.x-a.point[0],own.y-a.point[1])-Math.hypot(own.x-b.point[0],own.y-b.point[1]))[0];
  if(own.scene==='coastfarm')return tapTargets().filter(q=>q.type==='coastfarm'&&nearLife(...q.point,q.range)).sort((a,b)=>Math.hypot(own.x-a.point[0],own.y-a.point[1])-Math.hypot(own.x-b.point[0],own.y-b.point[1]))[0];
  if(own.scene==='cave')return;
  const memoryGarden=own.scene==='home'&&[[570,200],[530,270],[570,270],[610,270]].filter(([x,y])=>Math.hypot(own.x-x,own.y-y)<=55).sort((a,b)=>Math.hypot(own.x-a[0],own.y-a[1])-Math.hypot(own.x-b[0],own.y-b[1]))[0];if(memoryGarden)return {key:'garden44',label:soloPlay()?'我的花园':'共同纪念花园',type:'life',point:memoryGarden};
  const spot=state.atmosphere?.scenic?.[own.scene];
  if(own.scenic===own.scene||spot&&Math.hypot(own.x-spot.x,own.y-spot.y)<=65)return {key:'scenic',label:own.scenic?'继续旅行':spot.name+' · 休息',type:'atmosphere',point:spot?[spot.x,spot.y]:[own.x,own.y]};
  const npc=(state.atmosphere?.npcs||[]).filter(n=>n.scene===own.scene&&Math.hypot(own.x-n.x,own.y-n.y)<=65).sort((a,b)=>Math.hypot(own.x-a.x,own.y-a.y)-Math.hypot(own.x-b.x,own.y-b.y))[0];
  if(npc&&!state.navigation?.busy)return {key:npc.id,label:'与'+npc.name+'交谈',type:'npc',point:[npc.x,npc.y]};
  if(['forest','mountain'].includes(own.scene))return Math.hypot(own.x-600,own.y-300)<=75?{key:'survey',label:'调查路标',type:'navigation',point:[600,300]}:undefined;
  if(own.scene==='park'){const g=state.party;if(g?.phase==='playing')return {key:'partyAction',label:({kitchen:'操作台',race:'加速',arena:'推开',puzzle:'共同搬运'})[g.mode],type:'party'};if(!g&&Math.hypot(own.x-245,own.y-505)<=85)return {key:'parkExit',label:'返回海岸',type:'party',point:[245,505]};return;}
  if(own.scene==='kitchen60'&&nearLife(805,240,85))return {key:'kitchen',label:'共同厨房',type:'life',point:[805,240]};
  if(['bedroom','kitchen60'].includes(own.scene)){const f=(state.world.house60?.rooms?.[own.scene]?.furniture||[]).find(f=>nearLife(...furniturePos(f),65));return f?{key:'annexFurniture',label:f.item==='table'?'餐桌时光':['sofa','bed','doublebed'].includes(f.item)?'闲暇时光':'使用'+(lifeFurniture[f.item]?.[0]||'家具'),type:['table','sofa','bed','doublebed'].includes(f.item)?'hearth60':'house60',point:furniturePos(f),slot:f.slot,action:f.item==='table'?'table':'rest'}:undefined;}
  if(own.scene==='interior'){const targets=[['exit',600,505,'离开小屋'],['kitchen',805,240,'厨房'],['pet',480,475,'宠物小窝']];const nearest=targets.filter(v=>Math.hypot(own.x-v[1],own.y-v[2])<=85).sort((a,b)=>Math.hypot(own.x-a[1],own.y-a[2])-Math.hypot(own.x-b[1],own.y-b[2]))[0];return nearest?{key:nearest[0],label:nearest[3],type:'life',point:nearest.slice(1,3)}:undefined;}
  if(['town','sea','island'].includes(own.scene)){
    const targets=own.scene==='sea'?[['seaDock',260,475,'港口返航'],['seaCache',735,175,'漂流宝箱'],['islandLand',540,395,'登陆探索'],['islandLand',830,445,'登陆探索'],['seaFish',710,450,'海钓']]:own.scene==='island'?[['islandReturn',290,480,'共同登船'],['islandCache',820,260,'遗迹宝箱'],['islandHerbs',465,365,'海岛香草']]:[['townExit',240,505,'回家'],['forge',350,300,'铁匠工坊'],['market',650,300,'集市'],['townSail',870,460,'邀请出海'],['worldEvent',760,395,'世界事件'],...farmPlots.map(([x,y])=>['farm',x,y,'农场'])];const target=targets.filter(v=>Math.hypot(own.x-v[1],own.y-v[2])<=85).sort((a,b)=>Math.hypot(own.x-a[1],own.y-a[2])-Math.hypot(own.x-b[1],own.y-b[2]))[0];return target?{key:target[0],label:target[3],type:'town',point:target.slice(1,3)}:undefined;
  }
  const places = [
    ['parkEnter',[850,200,'欢乐游乐园'],'party',100],
    ['townEnter',[910,335,'前往小镇'],'town',85],
    ['merchant',[780,260,'海滨商人'],'life',85],
    ...Object.entries(spots).map(([key, spot]) => [key, spot, 'action', 110]),
    ...Object.entries(regions).filter(([key]) => state.world.unlocked.includes(key))
      .map(([key, spot]) => [key, spot, 'explore', 100]),
  ];
  let closest = Infinity, place;
  for (const [key, [x, y, label], type, limit] of places) {
    const distance = Math.hypot(own.x - x, own.y - y);
    if (distance < limit && distance < closest) {
      closest = distance;
      place = {key, label, type, point:[x,y]};
    }
  }
  return place;
}

// One label source for the world marker and the existing action button.
function actionLabel(place,world,own,t){
  if(!place)return '交互';
  if(place.key==='home'&&place.type==='action')return '进入小屋';
  if(place.key==='garden')return world.plants.some(ready=>ready<=t)?'收获':'播种';
  if(place.key==='fish'&&place.type==='action')return own?.fishUntil?(t<own.fishUntil?'等待咬钩':t<own.fishUntil+2.5?'收竿！':'重新抛竿'):'抛竿';
  return place.type==='explore'?`探索${place.label}`:place.label;
}
let visualMemoR05=null;
function visualInteraction(){
 const stamp=performance.now();
 if(visualMemoR05?.state===state&&visualMemoR05.id===id&&stamp-visualMemoR05.at<100)return visualMemoR05.value;
 const place=nearby(),value=place?{...place,label:actionLabel(place,state.world,me(),now())}:null;
 visualMemoR05={state,id,at:stamp,value};return value;
}
function townInteractionHint(key){
  const both=soloPlay()||state?.players.length===2;
  const hints={townSail:'请两人一起到小镇码头再邀请出海',islandLand:'请让船靠近岛屿登陆点',islandReturn:'请两人一起回到岛屿码头',islandCache:'宝箱可能已开启，未开启时需要两人一起到达',islandHerbs:'本次航行的香草可能已采集',seaCache:'宝箱尚未刷新或船只不够靠近',worldEvent:'需要两人到场，且本次事件尚未领取',seaFish:'请靠近海钓水域',seaDock:'请将船驶回港口'};
  if(!both&&['townSail','islandLand','islandReturn','islandCache','worldEvent'].includes(key))return '等待伙伴上线后再进行双人互动';
  return hints[key]||'请靠近对应地点后再试';
}
function interact(selected=null) {
  if (!connected || state?.combat) return;
  clearTap();
  const place = selected || nearby();
  if(place?.type==='date'){openDates();return;}
  if(place?.type==='companion'){if(!$('#companionToggle').hidden)$('#companionToggle').click();else notice('暂时不能与伙伴互动');return;}
  if(place?.type==='trail'){ $('#trailCheck').click();return;}
  if(place?.key==='fish'&&place.type==='action'&&me()?.fishUntil>now()){notice('等鱼儿咬钩后再收竿。');return;}
  if (place) {
    if(place.type==='wildjourney'){send({type:'wildjourney',action:place.action,target:place.key,cycle:place.cycle});return;}
    if(place.type==='coastfarm'){openCoastFarm(place.key==='board'?'quests':place.action==='discover'?'discover':'animals',place.key);return;}
    if(place.type==='pet60'){petPick60=place.slot;openLife('pets60');return;}
    if(place.type==='yard60'){if(place.action==='stand')send({type:'yard60',action:'leave_seat'});else if(place.action==='seat')send({type:'yard60',action:'seat',id:place.slot,revision:state.world.yard60?.revision});else openLife('yard60',place.slot);return;}
    if(place.type==='hearth60'){hearthTab60=place.action;openLife('hearth60');return;}
    if(place.type==='house60'){send({type:'house60',action:'use',room:me()?.scene,slot:place.slot});return;}
    if(place.type==='collection58'){send({type:'collection58',action:'discover',item:place.key});return;}
    if(place.type==='ecology'){send({type:'atmosphere',action:place.action,target:place.key});return;}
    if(place.type==='npc'){openConversation(place.key);return;}
    if(place.type==='atmosphere'){send({type:'atmosphere',action:place.key==='scenic'?'scenic':'talk',npc:place.key});return;}
    if(place.type==='secret'){send({type:'navigation',action:'discover',target:place.key});return;}
    if(place.type==='navigation'){send({type:'navigation',action:place.key==='survey'?'survey':'enter',destination:place.key});return;}
    if(place.type==='party'){if(place.key==='partyAction')partyAction();else $('#'+place.key).click();return;}
    if(place.key==='park'){partySend('enter');return;}
    if(place.type==='town'){if(['farm','forge','market'].includes(place.key))openLife(place.key,place.slot);else {const button=$('#'+place.key);if(button?.disabled){notice(townInteractionHint(place.key));return;}button?.click();}return;}
    if(place.key==='home'){send({type:'life',action:'enter'});return;}
    if(place.type==='life'){if(place.key==='kitchen'){hearthTab60='food';openLife('hearth60');return;}if(place.key==='exit')send({type:'life',action:'exit'});else openLife(place.key,place.slot);return;}
    if (guideMode === 'garden' && place.key === 'garden') {
      gardenAttempt = {plants: state.world.plants.join(), expires: now() + 2};
    }
    send({type: place.type, action: place.key});
  }
  else notice('走近地点后即可交互。');
}

let battleExpanded=false;
$('#battleDetails').onclick=()=>{battleExpanded=!battleExpanded;$('#battle').dataset.expanded=String(battleExpanded);$('#battleDetails').setAttribute('aria-expanded',String(battleExpanded));$('#battleDetails').textContent=battleExpanded?'收起':'详情';};
function wardHint(ward,actor,t){if(!actor)return '';const own=ward.ready?.findIndex(ids=>ids.includes(actor.id))??-1;if(own>=0)return '保持站位，等待伙伴';const pad=ward.pads.filter((p,i)=>!ward.ready?.[i]?.length).sort((a,b)=>Math.hypot(a.x-actor.x,a.y-actor.y)-Math.hypot(b.x-actor.x,b.y-actor.y))[0];if(!pad)return '等待伙伴';const dx=pad.x-actor.x,dy=pad.y-actor.y,dir=['→','↘','↓','↙','←','↖','↑','↗'][(Math.round(Math.atan2(dy,dx)/(Math.PI/4))+8)%8];return `${dir} 空闲符印 ${Math.round(Math.hypot(dx,dy))}m`;}
function renderBattleStatus(fight, actor, time) {
  if (fight.pausedAt && fight.phase === 'playing') { $('#battleStatus').textContent = `伙伴掉线 · ${Math.max(0,Math.ceil(30-(time-fight.pausedAt)))} 秒内可重连`; return; }
  if (fight.phase === 'playing') {
    $('#battleStatus').textContent = `${Math.max(0, Math.ceil(fight.end - time))} 秒 · 装备 +${actor?.gear ?? 0}`;
    return;
  }
  const seconds = Math.max(0, Math.ceil((fight.returnAt ?? time) - time));
  const result = fight.adventure?.routeMode==='endless'?`守护结束 · ${fight.adventure.cleared} 波 · ${fight.reward?.coins||0} 金币、${fight.reward?.materials||0} 材料`:fight.phase === 'won' ? `胜利 · ${fight.reward?.coins??35} 金币、${fight.reward?.materials??5} 材料` : '挑战失败';
  $('#battleStatus').textContent = `${result} · ${seconds} 秒后自动回家`;
}

// The radar uses authoritative world coordinates rather than screen pixels.
function drawRadar(fight, ownId){
 const c=$('#radar'),ctx=c.getContext('2d'),w=c.width,h=c.height;
 const sx=x=>x*w/1000,sy=y=>y*h/600;
 ctx.clearRect(0,0,w,h);ctx.fillStyle='#14292c';ctx.fillRect(0,0,w,h);ctx.strokeStyle='#83998b44';ctx.strokeRect(sx(65),sy(85),sx(870),sy(470));
 function dot(x,y,r,color){ctx.beginPath();ctx.arc(sx(x),sy(y),r,0,Math.PI*2);ctx.fillStyle=color;ctx.fill();}
 for(const o of fight.obstacles||[])dot(o.x,o.y,o.radius*w/1000,'#879492');
 if(fight.mode==='defense'||fight.adventure?.routeMode==='endless'){dot(500,520,5,'#82dbdd');for(const tower of fight.towers||[])dot(tower.x,tower.y,4,'#dec68b');}
 if(fight.adventure?.gateOpen)dot(fight.adventure.gate.x,fight.adventure.gate.y,5,'#91f1c3');
 const cache=fight.adventure?.cache;if(fight.adventure?.gateOpen&&cache&&!cache.taken)dot(cache.x,cache.y,5,'#f5c76e');
 for(const p of fight.sigils?.pads||[])dot(p.x,p.y,5,'#92e7db');
 for(const e of fight.enemies||[])if(e.hp>0)dot(e.x,e.y,e.boss?6:3,'#f18c76');
 for(const a of Object.values(fight.actors||{}))dot(a.x,a.y,5,a.hp<=0?'#888b88':a.id===ownId?'#ffe1a2':'#9de6d5');
}

// Small local map derives all geometry and player positions from the server.
let miniMapPaintAt=0,miniMapScene='';
function drawLifeMiniMap(){
 const button=$('#lifeMiniMap'),own=me(),scene=own?.scene||'home',g=state?.navigation?.geometry?.[scene];
 const visible=!!(connected&&own&&g&&!state.combat&&!state.party&&!state.activity&&!state.race);
 button.hidden=!visible;if(!visible){miniMapScene='';return;}
 const stamp=performance.now();if(miniMapScene===scene&&stamp-miniMapPaintAt<220)return;
 miniMapScene=scene;miniMapPaintAt=stamp;
 const canvas=$('#lifeMapCanvas'),ctx=canvas.getContext('2d'),w=canvas.width,h=canvas.height;
 const [l,t,r,b]=g.bounds,scale=Math.min((w-16)/(r-l),(h-16)/(b-t)),ox=(w-(r-l)*scale)/2,oy=(h-(b-t)*scale)/2;
 const x=v=>ox+(v-l)*scale,y=v=>oy+(v-t)*scale;
 const dot=(px,py,rad,fill)=>{ctx.beginPath();ctx.arc(x(px),y(py),rad,0,Math.PI*2);ctx.fillStyle=fill;ctx.fill();};
 ctx.fillStyle='#355b61';ctx.fillRect(0,0,w,h);ctx.fillStyle='#819b72';ctx.beginPath();
 if(g.ellipse){const [cx,cy,rx,ry]=g.ellipse;ctx.ellipse(x(cx),y(cy),rx*scale,ry*scale,0,0,Math.PI*2);}
 else if(g.polygon?.length){for(const [i,p] of g.polygon.entries())i?ctx.lineTo(x(p[0]),y(p[1])):ctx.moveTo(x(p[0]),y(p[1]));ctx.closePath();}
 else ctx.rect(x(l),y(t),x(r)-x(l),y(b)-y(t));
 ctx.fill();
 for(const [a,b,c,d] of g.rects||[]){ctx.fillStyle='#526452';ctx.fillRect(x(a),y(b),(c-a)*scale,(d-b)*scale);}
 for(const [px,py,rad] of g.circles||[])dot(px,py,Math.max(2,rad*scale),'#526452');
 if(g.pond){const [cx,cy,rx,ry]=g.pond;ctx.beginPath();ctx.ellipse(x(cx),y(cy),rx*scale,ry*scale,0,0,Math.PI*2);ctx.fillStyle='#577d86';ctx.fill();}
 for(const q of tapTargets()){if(q.type==='navigation')dot(...q.point,3.5,'#f0d28d');else if(q.type==='npc')dot(...q.point,2.8,'#b7dcff');else if(['action','life','town'].includes(q.type))dot(...q.point,2,'#d9e4b3');}
 const step=navStep();if(navGoal&&step?.point){ctx.strokeStyle='#ffe2a1';ctx.lineWidth=2;ctx.setLineDash([4,3]);ctx.beginPath();ctx.moveTo(x(own.x),y(own.y));for(const p of step.route?.slice(1)||[step.point])ctx.lineTo(x(p[0]),y(p[1]));ctx.stroke();ctx.setLineDash([]);dot(...step.point,4,'#ffdc84');}
 for(const p of state.players)if((p.scene||'home')===scene){dot(p.x,p.y,5,'#223931');dot(p.x,p.y,3.8,p.id===id?'#fff4bb':'#efa9c2');}
 $('#lifeMapName').textContent=placeName(scene);
}
$('#lifeMiniMap').onclick=()=>openMap();
function renderStatus() {
  updateZoomControlsR08();
  if (!state) return;
  ensureGame64();
  const {world, players, combat, bond} = state;
  const viewBlocked=!!(combat||state.party||state.activity||state.race||state.invite);if(viewBlocked&&view476)setView476(false);$('#view476').hidden=viewBlocked;
  const two = connected && players.length === 2;
  const solo=soloPlay(),explorers=two||solo&&connected;
  document.body.classList.toggle('solo-play',solo);
  document.body.classList.toggle('newcomer-rf',!combat&&!state.party&&!!state.story_rebirth&&state.story_rebirth.done<3);
  $('#invite').hidden=$('#legacy').hidden=$('#mapPartner').hidden=$('#memory60Dates').hidden=solo;
  $('#homeTogether59').hidden=$('#indoorTogether59').hidden=solo;
  $('#garden44Open').textContent=solo?'我的花园':'共同花园';
  for(const key of ['house60Home','house60Open'])$('#'+key).textContent=solo?'我的小屋':'我们的新家';
  $('#interiorStatus h2').textContent=solo?'我的客厅':'共同客厅';
  $('#collectionTitle').textContent=solo?'收藏我的小世界':'收藏我们的小世界';
  $('#collectionOpen').textContent=solo?'收藏':'收藏·相伴';
  $('#mapHelp').textContent=solo?'点击地图地点查看路线，旅行不会自动传送；靠近码头可独自出海。':'点击地图地点或下方目的地，查看路线。旅行不会自动传送；出海与登船需要两人确认。';
  $('#townSail').textContent=solo?'独自出海':'邀请出海';
  $('#journeyTitle').textContent=solo?'今天想做什么？':'今天想一起做什么？';
  syncOrientationGate();renderInvite();renderDates();renderCollections58();
  $('#look').disabled=wardrobeBusy60();$('#wardrobeOpen60').disabled=$('#look').disabled;renderWardrobe();
  const t = now();
  const current=me()?.scene||'home',inside=current==='interior',inTown=current==='town',atSea=current==='sea',onIsland=current==='island';
  document.body.dataset.scene = combat?.mode || current;
  $('#homeIndex').hidden=!!(combat||state.party||state.activity||state.race)||current==='home';
  $('#homeIndex').disabled=!!state.invite||!!state.navigation?.busy;
  $('#battleHome').hidden=!(combat&&hybridControls()&&combat.phase==='playing');
  $('#battleHome').disabled=!!state.invite;
  $('#battleHome').textContent=state.invite?.kind==='leave'?'等待确认':'回家';
  document.body.classList.toggle('battle-mobile',!!combat);
  const terminal=!!combat&&['won','lost'].includes(combat.phase);
  const wasTerminal=document.body.classList.contains('battle-finished');
  document.body.classList.toggle('battle-finished',terminal);
  if(terminal&&!wasTerminal)resetInput();
  if((!combat||terminal||combat.pausedAt||!(combat.actors[String(id)]?.hp>0))&&pointer!==null)stopStick();
  if(tapGoal?.autoGate&&(!combat||terminal||combat.pausedAt||tapGoal.scene!==tapScene()))clearTap();
  syncAutoGate();
  if(combat&&hybridControls()&&$('#expeditions').classList.contains('open')){$('#expeditions').classList.remove('open');$('#menu').setAttribute('aria-expanded','false');}
  renderAmbient();
  renderCompanion();
  renderAreaPanel(current);
  $('#interiorStatus').hidden=!!combat||!inside;
  const annex=['bedroom','kitchen60'].includes(current);$('#annex60Status').hidden=!!combat||!annex;$('#annex60Title').textContent=placeName(current);$('#annex60Info').textContent=`${world.house60?.rooms?.[current]?.furniture?.length||0}/15 件家具 · ${players.find(q=>q.id!==id)?.scene===current?'伙伴在身边':'属于我们的房间'}`;$('#annex60Cook').hidden=current!=='kitchen60';$('#annex60Cook').disabled=!connected||!nearLife(805,240,95);$('#annex60Back').disabled=!connected;$('#annex60Decor').disabled=!connected;
  const newHome=state.homecoming?.pending?.length||0;const today=$('#todayR02');today.textContent=newHome?'今天 · '+newHome:!solo&&state.homecoming?.gift?'今天 · 心意':'今天';today.disabled=memoryBusy();for(const el of [$('#homeChanges'),$('#indoorChanges')]){el.textContent='回家看看'+(newHome?' · '+newHome:!solo&&state.homecoming?.gift?' · 心意':'');el.disabled=!connected||!!combat||!!state.invite;}
  const d=world.life||{};const partner=players.find(p=>p.id!==id);const partnerPlace=solo?'独自生活':partner?('伙伴在'+placeName(partner.scene||'home')):'伙伴离线';
  $('#lifeResources').textContent=`鲜鱼 ${d.fish||0} · 香草 ${d.herbs||0} · ${partnerPlace}`;
  $('#indoorHug').disabled=$('#indoorHand').disabled=!connected||partner?.scene!=='interior';$('#indoorStop').hidden=!bond?.mode;
  $('#interiorInfo').textContent=`${partnerPlace} · ${world.interior?.length||0}/${interiorSlots.length} 件家具 · ${d.next_meal?'远征餐盒已准备':'温馨小屋'} · ${world.home53?.changes?.at(-1)?.by===id?'你':world.home53?.changes?.length?'伙伴':'共同'}${world.home53?.changes?.at(-1)?.title?'：'+world.home53.changes.at(-1).title:''}`;
  $('#garden44Open').disabled=!connected||!!combat;$('#homeDoor').disabled=!connected||!nearLife(360,245);$('#homeUpgrade').disabled=!connected||!nearLife(360,210,110)||world.decor>=3||world.coins<10;$('#merchantOpen').disabled=!connected||!nearLife(780,260);$('#leaveHome').disabled=!connected||!nearLife(600,505);$('#kitchenOpen').disabled=!connected||!nearLife(805,240,95);$('#petOpen').disabled=!connected||!(petHome54()||petNear54());$('#decorateRoom').disabled=!connected;
  if($('#lifeDialog').open)renderLife();if($('#npcDialog').open)renderConversationQuest();renderMailbox();renderMemories();if($('#journeyDialog').open)renderJourney();
  $('#coins').textContent = world.coins;
  $('#materials').textContent = world.materials || 0;
  $('#online').textContent = connected ? `${players.length}/${solo?1:2}` : '断线';
  for (const button of modeButtons) button.disabled = !explorers || players.some(p=>(p.scene||'home')!=='home') || !!combat || !!state.activity || !!state.race || !!state.invite;
  $('#soloRoleRow').hidden=!solo;
  $('#expeditionHint').textContent = solo?'个人远征 · 难度已适配，可随时结束':two ? (state.activity || state.race ? '先结束当前挑战' : '') : '等待另一位旅人上线';
  $('#expeditionHint').hidden = !$('#expeditionHint').textContent;renderExpeditionRecord();
  for (const button of all('[data-home]')) button.disabled = !two || !!combat || partner?.scene!==me()?.scene || ((atSea||onIsland)||button.dataset.home==='ride'&&current!=='home');
  const riding=bond?.mode==='ride',bikeArea=['home','town','forest','mountain'].includes(current);
  $('#bikeOpen').hidden=!bikeArea||!!combat;$('#bikeTitle').textContent=solo?'自在骑行':'与你骑行';
  $('#bikeStart').disabled=!connected||!bikeArea||!!combat||!!state.party||!!state.invite||!!state.dates57?.active||!!bond||(!solo&&(!partner||partner.scene!==current||Math.hypot(partner.x-me().x,partner.y-me().y)>85));
  $('#bikeStart').textContent=solo?'独自骑行':'邀请骑行';$('#bikeHUD').hidden=!riding;$('#bikeSwap').hidden=!riding||solo||bond.leader!==id;
  $('#bikeInfo').textContent=riding?(solo?'自在骑行':bond.leader===id?'你在骑行':'伙伴骑行'):'';
  $('#bikeSave').disabled=!connected||!!combat||!!state.invite||!!state.party||!!state.dates57?.active||!!bond&&(!riding||bond.leader!==id);
  const bikeKey=JSON.stringify([room,world.bike64]);if($('#bikeStyle').dataset.key!==bikeKey){$('#bikeStyle').dataset.key=bikeKey;$('#bikeColor').value=world.bike64?.color||'mint';$('#bikeBasket').checked=world.bike64?.basket??true;}
  $('#stopBond').hidden = !bond?.mode;
  for (const button of all('[data-home]:not(#stopBond)')) {
    const verb = {hug:'拥抱',hand:'牵手',ride:'乘车'}[button.dataset.home];
    button.textContent = bond?.request === button.dataset.home && bond.by !== id ? `接受${verb}` : verb;
  }

  $('#yard60Status').hidden=!!combat||current!=='yard60';const yard=world.yard60||{};$('#yard60Info').textContent=`${yard.pieces?.length||0}/12 件布置 · ${(yard.pieces||[]).filter(f=>f.flower?.ready<=t).length} 处盛开`;$('#yard60Stand').hidden=!me()?.lifePose?.yardId;
  $('#homeStatus').hidden = !!combat||current!=='home';
  const td=world.town||{};$('#townStatus').hidden=!!combat||!(inTown||atSea||onIsland);const ex=state.exploration||{},vx=ex.voyage;$('#townTitle').textContent=onIsland?(islandNames[vx?.island]||'神秘岛屿'):atSea?(solo?'个人海上旅行':'双人海上旅行'):'海滨小镇';$('#townLandTools').hidden=!inTown;$('#seaTools').hidden=!atSea;$('#islandTools').hidden=!onIsland;$('#travelJournal').disabled=!connected||!!combat;const bothNear=(x,y,r=85)=>explorers&&players.every(p=>p.scene===current&&Math.hypot(p.x-x,p.y-y)<=r);$('#islandLand').disabled=!atSea||!([[540,395],[830,445]].some(([x,y])=>bothNear(x,y,68)));$('#islandReturn').disabled=!onIsland||!bothNear(290,480);$('#islandCache').disabled=!onIsland||!bothNear(820,260)||!!vx?.collected||(world.exploration?.islands?.[vx?.island]?.cache_at||0)>t;$('#islandHerbs').disabled=!onIsland||!nearLife(465,365)||!!vx?.herbs;$('#seaFish').disabled=!atSea||!nearLife(710,450,95);$('#worldEvent').disabled=!inTown||!bothNear(760,395)||!ex.event||world.exploration?.event_claim>=ex.event.cycle;
  $('#townInfo').textContent=onIsland?(solo?'离岛：回到西南登陆点，点击登船':'离岛：双方回到西南登陆点，点击共同登船'):atSea?`${bond?.leader===id?'你负责掌舵':'伙伴掌舵'} · ${td.cache_at>t?'宝箱正在刷新':'寻找东北方漂流宝箱'}`:`番茄 ${td.tomatoes||0} · 小麦 ${td.wheat||0} · ${partnerPlace} · ${ex.event?.name||'世界事件'}`;
  $('#townEnter').disabled=!connected||!nearLife(910,335);$('#townExit').disabled=!connected||!nearLife(240,505);$('#townFarm').disabled=!connected||!farmPlots.some(([x,y])=>nearLife(x,y,100));$('#townForge').disabled=!connected||!nearLife(350,300);$('#townMarket').disabled=!connected||!nearLife(650,300);$('#townSail').disabled=!explorers||!nearLife(870,460)||(!solo&&(partner?.scene!=='town'||Math.hypot(partner.x-870,partner.y-460)>85))||!!state.invite;$('#seaDock').disabled=!nearLife(260,475);$('#seaCache').disabled=!nearLife(735,175)||td.cache_at>t;
  renderPark();renderNavigation();renderStoryRebirth();renderCoastFarm();renderRegionJourney();
  $('#battle').hidden = !combat;
  $('#battleMap').hidden = !combat;
  if(combat)drawRadar(combat, id);
  drawLifeMiniMap();
  $('#interact').hidden = !!combat;
  const actor = combat?.actors[String(id)];
  const role = roles[actor?.role];
  const canFight = connected && combat?.phase === 'playing' && !combat.pausedAt && actor?.hp > 0;
  $('#aimPad').hidden = true;
  const defense = combat?.mode === 'defense';
  $('#towerTools').hidden=!defense;
  if(!defense||terminal)setTowerTools(false);
  $('#build').hidden = $('#upgradeTower').hidden = $('#towerPicker').hidden = $('#sellTower').hidden = !defense;
  if (defense) {
    const cost=$('#towerKind').value==='cannon'?3:2;
    $('#build small').textContent=`${cost} 物资`;
    $('#build').disabled = !canFight || combat.supply < cost || combat.towers.length >= 3;
    $('#sellTower').disabled=!canFight || !combat.towers.some(v=>Math.hypot(actor.x-v.x,actor.y-v.y)<90);
    $('#upgradeTower').disabled = !canFight || combat.supply < 2 || !combat.towers.some(tower =>
      Math.hypot((actor?.x ?? 0) - tower.x, (actor?.y ?? 0) - tower.y) < 90 && tower.level < 3);
  }
  for (const button of skillButtons) {
    const ability = button.dataset.act;
    const left = canFight ? Math.max(0, (actor?.[ability] || 0) - t) : 0;
    button.hidden = !combat;
    button.disabled = !canFight || (ability !== 'attack' && left > 0);
    if (actor && roles[actor.role]) {const icon=button.querySelector('.ability-icon'), asset=`/art/v25/rc9-skill-${actor.role}-${ability}.webp`;if(icon.getAttribute('src')!==asset)icon.src=asset;}
    button.classList.toggle('cooling',left>0);
    const total=ability==='attack'?({vanguard:.55,ranger:.42,arcanist:.72,support:.6}[actor?.role]||1):({skill:6,skill2:9,skill3:13,ultimate:30,dash:2}[ability]||1);
    button.style.setProperty('--cool-progress',`${Math.min(1,left/total)*100}%`);
    button.setAttribute('aria-label',`${role?.[ability]||'闪避'}${left>0?' · 冷却 '+left.toFixed(1)+' 秒':''}`);
    if (role?.[ability]) {
      button.querySelector('.ability-name').textContent = role[ability];
      button.title = role[`${ability}Hint`] || role[ability];
    }
    const cooldown = button.querySelector('.ability-cooldown');
    button.querySelector('.ability-meta').hidden = left > 0;
    cooldown.hidden = left === 0;
    if (left > 0) cooldown.textContent = `${left.toFixed(1)} 秒`;
  }

  if (combat) {
    $('#battle').dataset.phase = combat.phase;
    $('#battle').dataset.paused=String(!!combat.pausedAt);
    $('#battle').dataset.expanded=String(battleExpanded);
    $('#battle').dataset.role = actor?.role || '';
    $('.skills').dataset.role = actor?.role || '';
    const adv=combat.adventure,routeMode=adv?.routeMode||'standard',endless=routeMode==='endless';
    const route=$('#roomRoute');route.hidden=!adv||endless;const routeKey=adv?JSON.stringify([adv.index,adv.route]):'';if(route.dataset.key!==routeKey){route.dataset.key=routeKey;route.replaceChildren();if(adv&&!endless)for(const [i,name] of (adv.route||['入口','回廊','营地','圣殿']).entries()){const step=document.createElement('span');step.textContent=name;step.className=i===adv.index?'active':i<adv.index?'done':'';if(i===adv.index)step.setAttribute('aria-current','step');route.append(step);}}
    $('#battleTitle').textContent = endless?`无尽守护 · 第${combat.wave}波`:adv?`${adv.name} · ${adv.index+1}/${adv.route?.length||4} · ${({casual:'休闲',normal:'普通',hard:'困难'}[adv.difficulty]||'普通')}`:`${defense ? '守卫水晶' : '地下遗迹'} · ${combat.wave}/3 波`;
    const modeStatus=$('#expeditionModeStatus');modeStatus.hidden=!['endless','trial','treasure'].includes(routeMode);modeStatus.textContent=endless?`水晶 ${combat.base}% · 已守 ${adv.cleared} 波${adv.betweenWaves?' · 下一波即将到来':''}`:routeMode==='treasure'?`宝匣 ${adv.cachesFound||0}/${(adv.route?.length||4)-1}${adv.gateOpen&&adv.cache&&!adv.cache.taken?' · '+(solo?'靠近宝匣':'共同靠近宝匣'):''}`:routeMode==='trial'?`首领试炼 · ${Math.min(3,Math.floor(adv.index/2)+1)}/3` : '';
    const gate=$('#roomGate');gate.hidden=true;gate.disabled=true; // Passage is now authoritative on arrival, not a second tap.
    const loot=combat.reward?.loot?.[String(id)];$('#adventureLoot').hidden=!loot;const lootBox=$('#adventureLoot');const lootKey=loot?.id||'';if(lootBox.dataset.key!==lootKey){lootBox.dataset.key=lootKey;lootBox.replaceChildren();if(loot){lootBox.className='reward-loot '+loot.rarity;const icon=document.createElement('img');icon.src=`/art/v25/item-${loot.slot}.webp`;icon.alt='';const label=document.createElement('span');label.textContent=`个人掉落：${itemText(loot)}${loot.overflow?' · 背包已满，转为3材料':''}`;lootBox.append(icon,label);}}
    $('#battleRole').textContent = role?.name || '';
    const party = $('#partyBars');
    const partyKey=JSON.stringify(Object.values(combat.actors).map(m=>[m.id,m.role,players.find(p=>p.id===m.id)?.name]));
    if(party.dataset.key!==partyKey){party.replaceChildren();party.dataset.key=partyKey;for(const member of Object.values(combat.actors)){const box=document.createElement('div');box.className='party-member';box.dataset.id=member.id;const avatar=document.createElement('img');avatar.src=`/art/v25/rc8-portrait-${member.role}.webp`;avatar.alt='';const label=document.createElement('span'),bar=document.createElement('progress'),buffs=document.createElement('small');label.className='member-line';for(const cls of ['member-name','member-role','member-hp']){const el=document.createElement('b');el.className=cls;label.append(el);}box.append(avatar,label,bar,buffs);party.append(box);}}
    for (const member of Object.values(combat.actors)) {
      const box=party.querySelector(`[data-id="${member.id}"]`);const label=box.querySelector('.member-line');const name=players.find(p=>p.id===member.id)?.name||'离线旅人',roleName=roles[member.role]?.name||'',hp=`${member.hp}/${member.max}${member.barrier?' +'+Math.ceil(member.barrier)+'盾':''}`;label.querySelector('.member-name').textContent=name;label.querySelector('.member-role').textContent=roleName;label.querySelector('.member-hp').textContent=hp;label.title=`${name} · ${roleName} · ${hp}`;
      const bar=box.querySelector('progress');bar.max=member.max;bar.value=member.hp;
      const buffs=box.querySelector('small');buffs.textContent=Object.entries(member.buffs||{}).filter(([,until])=>until>t).map(([key,until])=>`${buffNames[key]||key} ${Math.ceil(until-t)}s`).join(' · ');
    }
    const boss=combat.enemies.find(e=>e.boss&&e.hp>0);$('#bossBar').hidden=!boss;$('#bossBar').textContent=boss?`${routeMode==='trial'?adv.name:routeMode==='treasure'?'宝库守卫':'遗迹领主'} · ${['','苏醒','守卫','狂暴'][boss.stage||1]} · ${boss.hp}/${boss.max}${combat.sigils?.boss===boss.id?' · 符印护盾':combat.enemies.some(e=>e.summonedBy===boss.id&&e.hp>0)?' · 护卫减伤':''}`:'';
    const bossHealth=$('#bossHealth');bossHealth.hidden=!boss;if(boss){bossHealth.max=boss.max;bossHealth.value=boss.hp;}
    $('#battleStats').textContent = endless?'保护水晶 · 每3波达成奖励里程碑，可回家结算':defense ? `水晶 ${combat.base} · 物资 ${combat.supply}` : adv?.gateOpen?(solo?'出口已开放 · 走入光圈自动前往下一房间':`出口已开放 · 两人集合 ${adv.ready.length}/2 后自动前往`):adv?(adv.kind==='boss'?'击败领主与护卫':'清除敌人，解锁下一房间'):'石柱可阻挡移动及弹道';
    $('#battleStats').classList.toggle('gate-open',!!adv?.gateOpen);
    const link=$('#linkStatus');link.hidden=!adv;const ward=combat.sigils;link.textContent=solo?(ward?'站入青色符印即可破阵':`成功破阵 ${combat.wardsBroken||0} 次`):ward?`双人破阵 · 分别站入青色符印 ${ward.ready?.filter(v=>v.length).length||0}/2 · ${Math.max(0,Math.ceil(ward.until-t))}秒 · ${wardHint(ward,actor,t)}`:combat.phase==='playing'?`连携 ${combat.combos||0}次 · 3秒内交替命中同一敌人`:`连携 ${combat.combos||0}次 · 成功破阵 ${combat.wardsBroken||0}次`;link.classList.toggle('ward-active',!!ward);
    const score=$('#combatScore');score.hidden=combat.phase==='playing'||!combat.stats;score.textContent=Object.entries(combat.stats||{}).map(([slot,s])=>`${players.find(p=>String(p.id)===slot)?.name||'旅人'+slot}：${statText(s)}`).join('\n');
    $('#leave').textContent = combat.returnAt ? '立即回家' : '返回家园';
    renderBattleStatus(combat, actor, t);
  } else {
    battleExpanded=false;$('#battleDetails').setAttribute('aria-expanded','false');$('#battleDetails').textContent='详情';
    const trail = world.trail || {step:0, completed:0};
    const [x,y] = trailPoints[trail.step];
    const own = me();
    const distance = own ? ` · ${Math.round(Math.hypot(own.x-x, own.y-y))} 米` : '';
    $('#trailStatus').textContent = `海岸徒步 ${trail.step + 1}/5${distance}${trail.completed ? ` · 完成 ${trail.completed} 次` : ''}`;
    $('#trailCheck').disabled = !explorers || !players.every(player => (player.scene||'home')==='home' && Math.hypot(player.x - x, player.y - y) <= 65);
    $('#gardenStatus').textContent = farm(world.plants, t);
    const place = nearby();
    const label=actionLabel(place,world,own,t);
    $('#interact').firstChild.nodeValue = `${label} `;
    $('#interact').disabled = !connected || !place || (place.key==='fish'&&place.type==='action'&&own?.fishUntil>t);
    $('#interact').title=place?'交互：'+label:'走近可交互的地点';
    $('#interact').dataset.kind=place?({fish:'fish',seaFish:'fish',home:'home',interior:'home',garden:'plant',garden44:'plant',farm:'plant',forge:'forge',market:'market',merchant:'market',townSail:'dock',seaDock:'dock',islandLand:'dock',islandReturn:'dock',islandCache:'cache',seaCache:'cache',kitchen:'kitchen',scenic:'seat',pet:'seat'}[place.key]||({navigation:'trail',npc:'npc',ecology:place.action==='gather'?'plant':'observe',secret:'cache',party:'park',explore:'flag'}[place.type]||'flag')):'none';
  }

  if ($('#modal').open) {
    const level = world.gear?.[String(id)] || 0;
    const coins = 15 * (level + 1), materials = 2 * (level + 1);
    $('#lastCombat').textContent=world.lastCombat?`上次远征 · ${world.lastCombat.routeMode==='endless'?`无尽守护 ${world.lastCombat.waves||0} 波`:world.lastCombat.result==='won'?'胜利':'失败'} · ${world.lastCombat.seconds}秒${world.lastCombat.combos!=null?' · 连携 '+world.lastCombat.combos+'次 · 破阵 '+world.lastCombat.wardsBroken+'次':''}\n${Object.entries(world.lastCombat.stats).map(([slot,s])=>`${players.find(p=>String(p.id)===slot)?.name||'旅人'+slot}：${statText(s)}`).join('\n')}`:'暂无远征战报';
    $('#inventory').textContent = `金币 ${world.coins} · 材料 ${world.materials || 0}\n收藏 ${world.discoveries?.join('、') || '暂无'}`;
    $('#gear').textContent = level >= 5 ? '装备 +5 · 已满级' : `装备 +${level}/5 · 强化需 ${coins} 金币、${materials} 材料`;
    $('#upgradeGear').disabled = !connected || !!combat || level >= 5 || world.coins < coins || world.materials < materials;
    renderEquipment(world,!!combat||!!state.invite||!!state.activity||!!state.race||!!state.party||!connected);
  }
  syncExpeditionChoices();
}

function playEffects(combat) {
  const active = new Set();
  if (combat && sound) for (const effect of combat.fx) {
    const name = samples[effect.kind];
    if (!name) continue;
    const key = `${name}:${effect.x}:${effect.y}:${effect.until}`;
    active.add(key);
    if (heard.has(key)) continue;
    if (!audio.has(name)) {
      const clip = new Audio(`/art/v25/${name}.ogg`);
      clip.volume = name === 'blast' ? .36 : .26;
      audio.set(name, clip);
    }
    const clip = audio.get(name);
    if (clip.currentTime > 0) clip.currentTime = 0;
    clip.play().catch(() => {});
  }
  heard = active;
}

const pad = $('#joystick'), stick = $('#stick'), padZone=$('#joystickZone');
let pointer = null, stickX = 0, stickY = 0, stickOrigin=null;
function moveStick(event) {
  const rect = pad.getBoundingClientRect(), radius = Math.max(12,(Math.min(rect.width,rect.height)-stick.offsetWidth)/2-4);
  const [dx,dy]=logicalDelta((event.clientX-stickOrigin.x)/radius,(event.clientY-stickOrigin.y)/radius);
  const length = Math.hypot(dx, dy), scale = Math.max(1, length);
  stickX = length < .14 ? 0 : dx / scale;
  stickY = length < .14 ? 0 : dy / scale;
  stick.style.transform = `translate(${stickX * radius}px,${stickY * radius}px)`;
}
function stopStick() {
  const old = pointer;
  pointer = null;
  if (old !== null && padZone.hasPointerCapture(old)) padZone.releasePointerCapture(old);
  stickOrigin=null;padZone.classList.remove('active');
  stickX = stickY = 0;
  stick.style.transform = '';
}
let aimPointer=null, aimX=0, aimY=0, mouseHeld=false, autoHeld=false, buttonHeld=false, mouseAim=null, attackPointer=null;
function blockingInvite(){return $('#inviteDialog').open && state?.invite?.kind!=='leave';}
function blockingDialogR10(){return blockingInvite()||all('dialog[open]').some(d=>d.id!=='inviteDialog');}
function holdAutoForDialog(){if(!navAuto||state?.invite||state?.combat||state?.party||state?.activity||state?.race||state?.dates57?.active)return false;if(navAuto.pausedAt==null)navAuto.pausedAt=performance.now();return true;}
function resetForDialog(event){if(event?.type==='close'&&!blockingDialogR10()&&navAuto&&!navAuto.pausedAt)return;resetInput(holdAutoForDialog());}
function resetInput(keepAuto=false) { sceneDragMobile=null;scenePressMobile=null;pinchR07.reset();activeTouchesR08.clear();touchSceneR07=null;pinchAnchorR09=null;clearTap(keepAuto===true); keys.clear(); stopStick(); const old=aimPointer;aimPointer=null;if(old!==null&&aimPad.hasPointerCapture(old))aimPad.releasePointerCapture(old); aimX=aimY=0; mouseAim=null;mouseHeld=autoHeld=buttonHeld=false; const attackOld=attackPointer;attackPointer=null;const attackEl=$('[data-act="attack"]');if(attackOld!==null&&attackEl.hasPointerCapture(attackOld))attackEl.releasePointerCapture(attackOld); $('#aimStick').style.transform=''; if(state?.combat){send({type:'combat_aim',hold:false});send({type:'combat_move',dx:0,dy:0});} }
function aimMessage() {
  const manual=aimPointer!==null || mouseHeld;
  const [ax,ay]=aimPointer!==null?[aimX,aimY/.72]:(mouseAim||[0,0]);
  return {manual,ax,ay};
}
const aimPad=$('#aimPad');
function aimMove(e){const r=aimPad.getBoundingClientRect();const [dx,dy]=logicalDelta((e.clientX-r.x-r.width/2)/30,(e.clientY-r.y-r.height/2)/30);const n=Math.max(1,Math.hypot(dx,dy));aimX=dx/n;aimY=dy/n;$('#aimStick').style.transform=`translate(${aimX*30}px,${aimY*30}px)`;}
aimPad.addEventListener('pointerdown',e=>{if(!connected||document.hidden||aimPointer!==null||blockingInvite())return;aimPointer=e.pointerId;aimPad.setPointerCapture(e.pointerId);aimMove(e);});
aimPad.addEventListener('pointermove',e=>{if(e.pointerId===aimPointer)aimMove(e);});
for(const type of ['pointerup','pointercancel','lostpointercapture'])aimPad.addEventListener(type,e=>{if(e.pointerId===aimPointer){aimPointer=null;aimX=aimY=0;$('#aimStick').style.transform='';send({type:'combat_aim',hold:false});}});
function worldPoint(e){const scene=game?.scene?.getScenes(true)[0];if(!scene||!game.canvas||$('#world').dataset.renderer==='three')return null;const rect=game.canvas.getBoundingClientRect();if(!rect.width||!rect.height)return null;const [u,v]=logicalPoint(e,rect);const pt=scene.cameras.main.getWorldPoint(u*game.canvas.width,v*game.canvas.height);return {x:pt.x,y:pt.y/.72};}
function mouseDirection(e){const pt=worldPoint(e),actor=state?.combat?.actors[String(id)];if(pt&&actor)mouseAim=[pt.x-actor.x,pt.y-actor.y];}
// Tap-to-walk uses the same authoritative movement messages as keyboard controls.
// No teleport or client-side reward decisions. Explicit targets are revalidated on arrival.
const sameTarget=(a,b)=>a.type===b.type&&a.key===b.key&&(a.slot??-1)===(b.slot??-1)&&(a.type==='npc'||a.type==='companion'||a.type==='pet60'||a.key==='pet'&&a.type==='life'||Math.hypot(a.point[0]-b.point[0],a.point[1]-b.point[1])<3);
function tapTargets(){
  const own=me();if(!own||!state||state.combat)return [];
  const scene=own.scene||'home',out=[],add=(key,label,type,point,range=65,extra={})=>out.push({key,label,type,point,range,...extra});
  if(state.party?.phase==='playing'){
    if(state.party.mode==='kitchen')for(const [name,x,y] of [['番茄',285,245],['小麦',430,245],['切菜台',585,245],['炉灶',750,245],['上菜',900,245],['交接台',600,405]])add('partyAction',name,'party',[x,y],55);
    return out;
  }
  if(state.navigation?.busy)return out;
  for(const e of state.navigation?.edges||[])if(e.from===scene&&e.kind==='walk'&&!e.locked)add(e.to,'前往'+placeName(e.to),'navigation',e.point,55);
  for(const q of state.secrets?.points||[])if(q.scene===scene&&!q.found)add(q.id,q.name,'secret',q.point,70);
  const ev=state.secrets?.event;if(ev?.scene===scene&&!ev.claimed)add('encounter',ev.name,'secret',ev.point,70);
  const eco=state.atmosphere?.ecology;
  for(const q of eco?.resources||[])if(q.scene===scene&&q.readyAt<=state.now)add(q.id,'采集'+q.name,'ecology',q.point,65,{action:'gather'});
  for(const q of eco?.wildlife||[])if(q.scene===scene&&natureAnimalAction(q))add(q.id,natureActionLabel(q),'ecology',q.point,65,{action:'observe'});
  for(const q of state.atmosphere?.npcs||[])if(q.scene===scene)add(q.id,'与'+q.name+'交谈','npc',[q.x,q.y],65);
  const scenic=state.atmosphere?.scenic?.[scene];if(scenic)add('scenic',scenic.name,'atmosphere',[scenic.x,scenic.y],65);
  for(const pet of state.atmosphere?.pets60||[])if(pet.scene===scene)add('pet60-'+pet.id,'陪伴'+pet.name,'pet60',[pet.x,pet.y],90,{slot:pet.id});
  const pet=state.atmosphere?.pet;if(pet?.scene===scene)add('pet','陪伴宠物','life',[pet.x,pet.y],85);
  const partner=state.players.find(p=>p.id!==id&&(p.scene||'home')===scene);
  if(partner&&!state.bond&&['home','interior','bedroom','kitchen60','town','forest','mountain','island','cave','yard60','coastfarm','bamboo','lostruins','hiddenbay'].includes(scene))add('partner','伙伴互动','companion',[partner.x,partner.y],85,{player:partner.id});
  for(const q of state.wildjourney?.targets||[])if(q.scene===scene&&wildCanInteract(q))add(q.id,natureActionLabel(q),'wildjourney',q.point,65,{action:'discover'});
  const wildEvent=state.wildjourney?.event;if(wildEvent?.scene===scene&&!wildEvent.claimed)add(wildEvent.id,wildEvent.name,'wildjourney',wildEvent.point,65,{action:'event',cycle:wildEvent.cycle});
  if(scene==='coastfarm'){for(const q of state.coastfarm?.targets||[])add(q.id,q.name,'coastfarm',q.point,65,{action:q.kind==='discovery'?'discover':q.kind});}
  if(scene==='home'){
    for(const [k,p] of Object.entries(spots))if(k!=='home'||!out.some(t=>t.key==='interior'))add(k,p[2],'action',p.slice(0,2),105);
    for(const [k,p] of Object.entries(regions))if(state.world.unlocked.includes(k))add(k,p[2],'explore',p.slice(0,2),95);
    for(const p of [[570,200],[530,270],[570,270],[610,270]])add('garden44',soloPlay()?'我的花园':'共同纪念花园','life',p,55);
    add('merchant','海滨商人','life',[780,260],85);add('trail','确认路标','trail',trailPoints[state.world.trail?.step||0],45);
  }else if(scene==='yard60'){for(const f of state.world.yard60?.pieces||[]){const x=[340,470,730,860][f.cell%4],y=[235,315,395][Math.floor(f.cell/4)];if(['swing','bench','bed'].includes(f.item))add('yard-'+f.id,f.item==='bed'?'照顾花坛':f.item==='swing'?'坐秋千':'坐长椅','yard60',[x,y],72,{slot:f.id,action:f.item==='bed'?'garden':'seat'});}}else if(scene==='interior'){
    if(state.homecoming?.gift)add('welcome53','打开伙伴的心意','life',[650,505],85);
    add('kitchen','厨房','life',[805,240],85);add('pet','宠物小窝','life',[480,475],85);
    for(const f of state.world.interior||[])if(interiorSlots[f.slot])add('furniture',f.item==='table'?'餐桌时光':['sofa','bed','doublebed'].includes(f.item)?'闲暇时光':'使用家具',['table','sofa','bed','doublebed'].includes(f.item)?'hearth60':'life',furniturePos(f),65,{slot:f.slot,action:f.item==='table'?'table':'rest'});
  }else if(['bedroom','kitchen60'].includes(scene)){if(scene==='kitchen60')add('kitchen','共同厨房','life',[805,240],85);for(const f of state.world.house60?.rooms?.[scene]?.furniture||[])add('annexFurniture',f.item==='table'?'餐桌时光':['sofa','bed','doublebed'].includes(f.item)?'闲暇时光':'使用'+(lifeFurniture[f.item]?.[0]||'家具'),['table','sofa','bed','doublebed'].includes(f.item)?'hearth60':'house60',furniturePos(f),65,{slot:f.slot,action:f.item==='table'?'table':'rest'});
  }else if(scene==='forest'||scene==='mountain')add('survey','调查路标','navigation',[600,300],75);
  else if(scene==='town'){
    for(const [k,x,y,l] of [['forge',350,300,'铁匠工坊'],['market',650,300,'集市'],['townSail',870,460,'邀请出海'],['worldEvent',760,395,'世界事件']])add(k,l,'town',[x,y],85);
    farmPlots.forEach((p,slot)=>add('farm','农场','town',p,75,{slot}));
  }else if(scene==='sea')for(const [k,x,y,l] of [['seaDock',260,475,'返航'],['seaCache',735,175,'漂流宝箱'],['islandLand',540,395,'登陆'],['islandLand',830,445,'登陆'],['seaFish',710,450,'海钓']])add(k,l,'town',[x,y],75);
  else if(scene==='island')for(const [k,x,y,l] of [['islandReturn',290,480,'共同登船'],['islandCache',820,260,'遗迹宝箱'],['islandHerbs',465,365,'海岛香草']])add(k,l,'town',[x,y],75);
  return out;
}
function tapActor(){return state?.combat?.actors?.[String(id)]||me();}
function tapScene(){return state?.combat?`${state.combat.mode}:${state.combat.adventure?.index??0}`:me()?.scene||'home';}
function bikeRouteOffset(){return state?.bond?.mode==='ride'?(state.bond.offset||false):state?.bond?.mode==='sail';}
function tapGeometry(){if(state?.combat)return {bounds:[65,85,935,555],circles:(state.combat.obstacles||[]).map(o=>[o.x,o.y,o.radius+17])};return state?.navigation?.geometry?.[me()?.scene||'home'];}
function tapHit(pt){
  const targets=tapTargets(),sc=game?.scene?.getScenes(true)[0],py=pt.y*.72;
  // Prefer visible, rendered objects, including their raised icon/label, over the ground underneath.
  const hits=[];
  // Visible object body takes precedence over an adjacent broad sign hotspot.
  const bodies=[];
  for(const q of targets){
    let key=null;
    if(q.key==='garden'&&q.type==='action'){
      for(let i=0;i<6;i++){const pot=sc?.entities?.get('plot-'+i);if(!pot?.visible||!pot.active)continue;const b=pot.getBounds();if(pt.x>=b.x-5&&pt.x<=b.right+5&&py>=b.y-5&&py<=b.bottom+5)bodies.push([q,0]);}
      continue;
    }
    if(q.key==='garden44')key=q.point[1]===200?'home44-tree':'home44-bed-'+Math.round((q.point[0]-530)/40);
    else if(q.key==='merchant'&&me()?.scene==='home')key='merchant';
    else if(q.key==='interior'&&me()?.scene==='home')key='cottage';
    else if(q.key==='park'&&me()?.scene==='home')key='lodge';
    else if(q.key==='fish'&&q.type==='action')key='pond';
    else if(q.key==='bridge'&&q.type==='action')key='bridge';
    else if(q.type==='npc')key='npc-'+q.key;
    else if(q.key==='scenic')key=me()?.scene==='forest'?'scenic-fire':'scenic-bench';
    else if(q.type==='pet60')key=q.key;
    else if(q.key==='pet'&&q.point[0]===state.atmosphere?.pet?.x)key='ambient-pet';
    else if(q.key==='furniture')key='interior-'+q.slot;
    const sprite=key&&sc?.entities?.get(key);if(!sprite?.visible||!sprite.active||sprite.alpha<=0)continue;
    const b=sprite.getBounds(),pad=5;
    if(pt.x>=b.x-pad&&pt.x<=b.right+pad&&py>=b.y-pad&&py<=b.bottom+pad)bodies.push([q,Math.hypot((pt.x-b.centerX)/Math.max(8,b.width),(py-b.centerY)/Math.max(8,b.height))]);
  }
  if(bodies.length)return bodies.sort((a,b)=>a[1]-b[1])[0][0];
  // An actual resident body or name tag wins over overlapping shop landmarks.
  const people=[];
  for(const q of targets.filter(t=>t.type==='npc')){
    const h=sc?.landmarkHits?.find(v=>v.id==='npc-'+q.key),x=h?h.sx-20:q.point[0],y=h?h.sy+51:q.point[1]*.72;
    if((Math.abs(pt.x-x)<=30&&py>=y-70&&py<=y+10)||(h&&Math.abs(pt.x-h.sx)<=20&&Math.abs(py-h.sy+10)<=23))people.push([q,Math.hypot(pt.x-x,py-y+30)]);
  }
  if(people.length)return people.sort((a,b)=>a[1]-b[1])[0][0];
  for(const h of sc?.landmarkHits||[]){if(h.muted)continue;const candidates=targets.filter(q=>Math.hypot(q.point[0]-h.x,q.point[1]-h.y)<3);const t=candidates.find(q=>h.id==='npc-'+q.key||h.id.startsWith('memory-')&&q.key==='garden44'||h.id==='spot-'+q.key&&q.type==='action'||h.id==='home-merchant'&&q.key==='merchant'||h.id===q.key)||candidates[0];if(!t)continue;const label=sc.labels?.get('rc1-label-'+h.id),marker=sc.entities?.get('rc1-'+h.id);if(label?.visible&&label.active){const b=label.getBounds();if(pt.x>=b.x&&pt.x<=b.right&&py>=b.y&&py<=b.bottom)hits.push([t,1]);}if(!marker?.visible||!marker.active)continue;const x=h.sx,y=h.sy;if(Math.abs(pt.x-x)<=h.size*.58+7&&py>=y-h.size-8&&py<=y+8)hits.push([t,Math.hypot(pt.x-x,py-(y-h.size*.45))]);}
  for(const q of targets){let height=16,w=23;if(q.type==='companion'||q.type==='npc'){height=75;w=27;}else if(q.key==='interior'||q.key==='forge'||q.key==='market'){height=110;w=45;}else if(q.key==='furniture'||q.key==='annexFurniture'){height=82;w=37;}else if(q.type==='pet60'||q.key==='pet'){height=44;w=30;}else if(q.key==='welcome53'){height=40;w=25;}else if(q.key==='garden44'||q.key==='farm'||q.key==='garden'||q.key==='trail'){height=38;w=25;}
    if(Math.abs(pt.x-q.point[0])<=w&&py>=q.point[1]*.72-height&&py<=q.point[1]*.72+12)hits.push([q,Math.hypot(pt.x-q.point[0],py-(q.point[1]*.72-height/2))+9]);}
  return hits.sort((a,b)=>a[1]-b[1])[0]?.[0];
}
function clearTap(keepAuto=false){if(keepAuto!==true)stopAutoNavigation();tapGoal=null;tapFlash=null;$('#tapStop').hidden=true;syncAutoGate();}
function chooseTapPath(g,start,point,target,boat){
  if(!g)return null;const candidates=[];const put=p=>{if(terrainValid(g,...p,boat))candidates.push(p);};
  if(!target)put(point);
  else {const d=Math.hypot(start[0]-point[0],start[1]-point[1]);if(d<=target.range-7)put(start);else {const r=Math.max(10,target.range-24);put([point[0]+(start[0]-point[0])*r/d,point[1]+(start[1]-point[1])*r/d]);for(let i=0;i<16;i++){const a=i*Math.PI/8;put([point[0]+Math.cos(a)*r,point[1]+Math.sin(a)*r]);}put(point);}}
  if(!target&&!candidates.length)for(const r of [12,24,36,52])for(let i=0;i<16;i++){const a=i*Math.PI/8;put([point[0]+Math.cos(a)*r,point[1]+Math.sin(a)*r]);}
  const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);candidates.sort((a,b)=>target?distance(start,a)-distance(start,b):distance(point,a)-distance(point,b));
  for(const end of candidates.slice(0,10)){const path=terrainRoute(g,start,end,boat);if(path)return {path,end};}return null;
}
function startTap(pt,target=null){
  if(pinchR07.gesture||blockingDialogR10())return;
  stopStick();
  clearTap();const a=tapActor();if(!a)return;
  if(['sail','ride'].includes(state.bond?.mode)&&state.bond.leader!==id){if(target&&Math.hypot(a.x-target.point[0],a.y-target.point[1])<=target.range){interact(target);return;}notice('当前由伙伴带路');return;}
  const g=tapGeometry(),boat=bikeRouteOffset(),start=[a.x,a.y],point=target?.point||[pt.x,pt.y];
  if(target&&Math.hypot(a.x-point[0],a.y-point[1])<=target.range-4){interact(target);return;}
  const route=chooseTapPath(g,start,point,target,boat);if(!route){notice('这里暂时无法到达');return;}
  const t=performance.now();tapGoal={...route,target,scene:tapScene(),index:1,last:[a.x,a.y],progress:t,created:t,replan:t,geometry:JSON.stringify(g)};$('#tapStop').hidden=false;
}
function tapMovement(){
  if(!tapGoal)return [0,0];let goal=tapGoal;const a=tapActor(),t=performance.now();
  if(!a||goal.scene!==tapScene()||state.combat&&a.hp<=0||pinchR07.gesture){clearTap();return [0,0];}
  if(goal.autoGate){const fight=state.combat,gate=fight?.adventure?.gate;if(fight?.phase!=='playing'||fight.pausedAt||!fight.adventure?.gateOpen||!gate||(fight.enemies||[]).some(e=>e.hp>0)||Math.hypot(a.x-gate.x,a.y-gate.y)<=gate.radius-5){clearTap();return [0,0];}}
  if(t-goal.created>25000){clearTap();notice('行走超时，请重新选择目的地');return [0,0];}
  if(goal.target){const target=tapTargets().find(q=>sameTarget(q,goal.target)||(q.type==='companion'&&q.player===goal.target.player));if(!target){clearTap();notice('交互目标已变化');return [0,0];}
    if(Math.hypot(a.x-target.point[0],a.y-target.point[1])<=target.range-4){clearTap();interact(target);return [0,0];}
    if(Math.hypot(target.point[0]-goal.target.point[0],target.point[1]-goal.target.point[1])>30&&t-goal.replan>550){
      const geometry=tapGeometry(),route=chooseTapPath(geometry,[a.x,a.y],target.point,target,bikeRouteOffset());
      if(!route){clearTap();notice('交互目标暂时无法到达');return [0,0];}
      Object.assign(goal,route,{target,index:1,replan:t,geometry:JSON.stringify(geometry)});
    }}
  const g=tapGeometry(),boat=bikeRouteOffset(),pos=[a.x,a.y];if(!g){clearTap();return [0,0];}
  const geometry=JSON.stringify(g);
  if(Math.hypot(a.x-goal.last[0],a.y-goal.last[1])>3){goal.last=pos;goal.progress=t;}
  // Replan if the shared geometry changes or authoritative movement has stopped.
  if(t-goal.replan>600&&(goal.geometry!==geometry||t-goal.progress>1000)){
    if(t-goal.progress>2300){clearTap();notice('道路暂时被阻挡，请重新点击');return [0,0];}
    const route=chooseTapPath(g,pos,goal.target?.point||goal.end,goal.target,boat);goal.replan=t;if(!route){clearTap();notice('这里暂时无法到达');return [0,0];}Object.assign(goal,route,{index:1,geometry});
  }
  goal.index=advanceTapR12(g,goal.path,goal.index,pos,boat);
  if(goal.index>=goal.path.length){
    if(goal.target){const target=tapTargets().find(q=>sameTarget(q,goal.target));if(target&&Math.hypot(a.x-target.point[0],a.y-target.point[1])<=target.range-2){clearTap();interact(target);}else if(target&&t-goal.replan>350){const route=chooseTapPath(g,pos,target.point,target,boat);if(route&&route.path.length>1){Object.assign(goal,route,{target,index:1,replan:t,geometry});return [0,0];}clearTap();notice('目标暂时无法到达');}else if(!target){clearTap();notice('目标已移动，请重新点击');}}
    else{tapFlash={point:goal.end,at:t};tapGoal=null;$('#tapStop').hidden=true;}
    return [0,0];
  }
  return tapVectorR12(goal.path[goal.index],pos,goal.index===goal.path.length-1);
}
function canZoomR07(){return !!(connected&&state&&gameReady64&&!sceneLoading64&&!document.hidden&&!orientationBlocked&&!state.combat&&!state.party&&!state.activity&&!state.race&&!all('dialog[open]').length&&$('#world').dataset.renderer!=='three');}
function updateZoomControlsR08(){
  const allowed=canZoomR07(),group=$('#zoomControlsR08');
  group.hidden=!allowed;$('#zoomResetR07').textContent=viewAnchorR09?'跟随 '+Math.round(viewZoomR07*100)+'%':Math.round(viewZoomR07*100)+'%';$('#zoomResetR07').title=viewAnchorR09?'恢复默认跟随镜头':'默认跟随镜头';
  $('#zoomMinusR08').disabled=viewZoomR07<=.75;$('#zoomPlusR08').disabled=viewZoomR07>=3;
}
function cameraAnchorR09(point){
 const scene=game?.scene?.getScenes(true)[0],canvas=game?.canvas;
 if(!scene||!canvas)return null;
 const rect=canvas.getBoundingClientRect();if(!rect.width||!rect.height)return null;
 const [u,v]=point?logicalPoint(point,rect):[.5,.5],p=scene.cameras.main.getWorldPoint(u*canvas.width,v*canvas.height);
 return {x:p.x,y:p.y,u,v};
}
function setZoomR07(v,point=null,fixed=null){
 const next=clampViewZoomR07(v);
 if(next===1&&!point&&!fixed){viewAnchorR09=null;}
 else if(fixed&&point&&game?.canvas){const [u,v]=logicalPoint(point,game.canvas.getBoundingClientRect());viewAnchorR09={x:fixed.x,y:fixed.y,u,v};}
 else if(next!==viewZoomR07){viewAnchorR09=cameraAnchorR09(point);}
 viewZoomR07=next;updateZoomControlsR08();
}
function startPinchR09(){sceneDragMobile=null;scenePressMobile=null;pinchAnchorR09=cameraAnchorR09(pinchR07.midpoint);}
function applyPinchR09(z){if(z!==null&&canZoomR07()){const point=pinchR07.midpoint;if(point)setZoomR07(z,point,pinchAnchorR09);}}
$('#zoomResetR07').onclick=()=>setZoomR07(1);
$('#zoomMinusR08').onclick=()=>{if(canZoomR07())setZoomR07(viewZoomR07-.15);};
$('#zoomPlusR08').onclick=()=>{if(canZoomR07())setZoomR07(viewZoomR07+.15);};
// Read-only build and camera status, without room code, user identity or token.
window.banyuDiagnostics=()=>({build:'bugfix15',ready:gameReady64,renderRunning:game?.loop?.running??false,connection:{connected,joining,attempts:netTraceR13.attempts,reconnects:netTraceR13.reconnects,closeCode:netTraceR13.closeCode},zoom:viewZoomR07,cameraZoom:game?.scene?.getScenes(true)[0]?.cameras?.main?.zoom??null,cameraCenter:(()=>{const p=game?.scene?.getScenes(true)[0]?.cameras?.main?.midPoint;return p?[p.x,p.y]:null;})(),player:(()=>{const p=tapActor();return p?{x:p.x,y:p.y,scene:tapScene()}:null;})(),zoomAllowed:canZoomR07(),anchor:viewAnchorR09,input:{...inputTraceR10,recent:inputEventsR11.slice(),lastTap:lastTapMobile},fullscreen:fullscreenActive()||standaloneActive(),renderer:$('#world').dataset.renderer||'phaser',rotated:virtualLandscape(),arrivalPending:pendingArrival!==null,navigationRunning:!!navAuto,navigationHeld:!!navAuto&&navAuto.pausedAt!=null,navigationTarget:typeof navGoal==='string'?navGoal:navGoal?.label||null,musicPlaying:!!musicSource&&musicContext?.state==='running',musicDuration:musicBuffer?.duration||0,lobbyWidth:$('#lobby').clientWidth,lobbyHeight:$('#lobby').clientHeight,visualWidth:window.visualViewport?.width||innerWidth,visualHeight:window.visualViewport?.height||innerHeight});
// Opt-in, read-only performance summary; do not calculate texture totals in the ordinary input diagnostics.
// Read-only actual screen hit test; no state mutation or action API.
window.banyuMobileHit=(x,y)=>{const el=document.elementFromPoint(x,y);if(!el||!sceneEventR08({target:el})||!worldInputR07())return null;const pt=worldPoint({clientX:x,clientY:y}),a=tapActor();if(!pt||!a)return null;const q=tapHit(pt),g=tapGeometry();return {point:[pt.x,pt.y],distance:Math.hypot(pt.x-a.x,pt.y-a.y),target:q?{key:q.key,type:q.type,range:q.range,point:q.point}:null,walkable:!!g&&terrainValid(g,pt.x,pt.y,bikeRouteOffset())};};
// Read-only renderer evidence for native browser regression; no state mutation.
window.banyuAmbientSpeech=()=>{
 const sc=game?.scene?.getScenes(true)[0],cam=sc?.cameras?.main;if(!cam)return [];
 const hud=speechHudBounds(true);
 return [...sc.labels].filter(([k,v])=>k.startsWith('ambient-speech-')&&v.visible).map(([key,v])=>{
  const b=v.getBounds(),kx=cam.zoom/cam.width,ky=cam.zoom/cam.height,l=(b.left-cam.midPoint.x)*kx+.5,r=(b.right-cam.midPoint.x)*kx+.5,t=(b.top-cam.midPoint.y)*ky+.5,bot=(b.bottom-cam.midPoint.y)*ky+.5;
  return {key,text:v.text,width:v.width,height:v.height,readable:l>=0&&r<=1&&t>=0&&bot<=1&&!hud.some(([hl,ht,hr,hb])=>r>hl&&l<hr&&bot>ht&&t<hb),bounds:[l,t,r,bot]};
 });
};
// Read-only projected sprite + maximum ring bounds, from the actual Phaser camera and canvas.
window.banyuDefenseCrystalBounds=()=>{
 if(state?.combat?.mode!=='defense')return null;
 const sc=game?.scene?.getScenes(true)[0],cam=sc?.cameras?.main,sprite=sc?.entities?.get('crystal');
 if(!cam||!sprite?.visible||!game.canvas)return null;
 const b=sprite.getBounds(),r=game.canvas.getBoundingClientRect(),kx=cam.zoom/cam.width,ky=cam.zoom/cam.height;
 const l=(Math.min(b.left,459)-cam.midPoint.x)*kx+.5,rr=(Math.max(b.right,541)-cam.midPoint.x)*kx+.5;
 const t=(Math.min(b.top,520*.72-41*.72)-cam.midPoint.y)*ky+.5,bb=(Math.max(b.bottom,520*.72+41*.72)-cam.midPoint.y)*ky+.5;
 return virtualLandscape()?{left:r.left+(1-bb)*r.width,right:r.left+(1-t)*r.width,top:r.top+l*r.height,bottom:r.top+rr*r.height}:{left:r.left+l*r.width,right:r.left+rr*r.width,top:r.top+t*r.height,bottom:r.top+bb*r.height};
};
window.banyuNameplates=()=>{const scene=game?.scene?.getScenes(true)[0];return [...(scene?.labels??[])].filter(([k,v])=>k.startsWith('traveler-')&&v.visible).map(([key,v])=>{const b=v.getBounds();return {key,text:v.text,left:b.left,right:b.right,top:b.top,bottom:b.bottom};});};
window.banyuPerformance=()=>game?.scene?.getScenes(true)[0]?.performanceR05?.()??null;
// A single contact either taps or pans; once it crosses the tap threshold
// it can never trigger movement or interaction on release. Camera only.
function beginSceneDragMobile(e,key){
 if(!hybridControls()||!canZoomR07()||pointer!==null)return;
 const fixed=cameraAnchorR09(e);if(fixed)sceneDragMobile={key,x:e.clientX,y:e.clientY,fixed,scene:tapScene(),drag:false};
}
function moveSceneDragMobile(e,key){
 const d=sceneDragMobile;if(!d||d.key!==key||pinchR07.gesture||!canZoomR07()||d.scene!==tapScene())return;
 if(!d.drag&&Math.hypot(e.clientX-d.x,e.clientY-d.y)<=12)return;
 if(!d.drag){d.drag=true;clearTap();keys.clear();stopStick();send({type:'move',dx:0,dy:0,autoPortal:false});}
 setZoomR07(viewZoomR07,e,d.fixed);
 inputTraceR10.pan=(inputTraceR10.pan||0)+1;
}
function rememberScenePressMobile(e,key){if(hybridControls()&&document.body.classList.contains('more-open')){document.body.classList.remove('more-open');$('#moreToggle').setAttribute('aria-expanded','false');}const point=worldPoint(e);scenePressMobile=point?{key,point,target:state?.combat?null:tapHit(point),scene:tapScene(),at:performance.now()}:null;}
function touchTapR07(e,press=null){
  const pt=press?.point||worldPoint(e);if(!pt)return;e.preventDefault();
  if(state?.combat&&(pointer!==null||attackPointer!==null))return;
  if(state?.combat){const actor=tapActor();if(!actor||actor.hp<=0||state.combat.pausedAt||state.combat.phase!=='playing')return;const enemy=state.combat.enemies.filter(v=>v.hp>0&&Math.abs(v.x-pt.x)<42&&pt.y<=v.y+15&&pt.y>=v.y-112).sort((a,b)=>Math.hypot(a.x-pt.x,a.y-pt.y-35)-Math.hypot(b.x-pt.x,b.y-pt.y-35))[0];if(enemy){clearTap();send({type:'combat_lock',target:enemy.id});send({type:'combat_attack'});return;}startTap(pt);return;}
  const picked=press?press.target:tapHit(pt);
  const target=picked?tapTargets().find(q=>sameTarget(q,picked)):null;
  lastTapMobile={sequence:(lastTapMobile?.sequence||0)+1,point:[pt.x,pt.y],target:picked?{key:picked.key,type:picked.type,point:picked.point}:null,valid:!picked||!!target,pressMs:press?Math.round(performance.now()-press.at):null,at:performance.now()};
  if(picked&&!target){clearTap();notice('交互目标已变化，请重新点击');return;}
  // Preserve panned camera when interacting with a local object.
   if(!target)viewAnchorR09=null;else{navGoal=null;navMemo=null;}updateZoomControlsR08();startTap(pt,target);
}
const worldR07=$('#world');
const pointerTouchR10=typeof window.PointerEvent==='function';
const inputTraceR10={down:0,move:0,up:0,cancel:0,accepted:0,zoom:0,layoutReset:0};
const inputEventsR11=[];
function traceDownR11(e,reason){if(e.pointerType!=='touch')return;inputEventsR11.push({reason,button:e.button,primary:e.isPrimary,target:e.target?.id||e.target?.tagName||'',x:Math.round(e.clientX),y:Math.round(e.clientY)});if(inputEventsR11.length>12)inputEventsR11.shift();}
function sceneEventR08(e){const target=e.target;return !!(target instanceof Element&&!target.closest('button,input,select,textarea,a,dialog,#joystick,#joystickZone,#aimPad,#towerTools,#connectionPanel,#sceneLoading64,#assetLoading64,.hud-panel,#ambientStatus,#menuBody,#moreActions,#navigationStrip,#storyTracker,#messageStack,#arrivalBanner,#zoomControlsR08,.topbar')&&(target.closest('#world')||target.closest('#hud')));}
function worldInputR07(){return connected&&!orientationBlocked&&!document.hidden&&!sceneLoading64&&!all('dialog[open]').length;}
document.addEventListener('pointerdown',e=>{
  if(e.pointerType==='touch')inputTraceR10.down++;
  if(!worldInputR07()||state?.combat&&(pointer!==null||attackPointer!==null)){traceDownR11(e,'blocked');return;}
  // Only mouse/pen use mouse-button semantics. Some touch implementations
  // report a non-primary button value for the second simultaneous contact.
  if(e.pointerType!=='touch'&&e.button!==0){return;}
  const sceneHit=sceneEventR08(e),target=e.target;
  const rect=game?.canvas?.getBoundingClientRect(),inside=rect&&e.clientX>=rect.left&&e.clientX<=rect.right&&e.clientY>=rect.top&&e.clientY<=rect.bottom;
  // Once a scene gesture has started, accept a second touch over the canvas
  // even if the browser retargets it to a noninteractive overlay. Never steal
  // a joystick, explicit button, input or modal.
  const additional=e.pointerType==='touch'&&pinchR07.active&&inside&&target instanceof Element&&!target.closest('button,input,select,textarea,a,dialog,#joystick,#joystickZone,#aimPad,#towerTools,#connectionPanel,#sceneLoading64,#assetLoading64,.hud-panel,#menuBody,#moreActions,#navigationStrip,#storyTracker,#messageStack,#arrivalBanner,#zoomControlsR08,.topbar');
  if(!sceneHit&&!additional){traceDownR11(e,'hit-rejected');return;}
  if(e.pointerType==='touch'){inputTraceR10.accepted++;traceDownR11(e,sceneHit?'scene':'additional');}
  if(e.pointerType==='mouse'&&!hybridControls()){if(state?.combat){mouseHeld=true;mouseDirection(e);send({type:'combat_attack',...aimMessage()});}else if(navAuto)touchTapR07(e);return;}
  if(e.pointerType==='mouse'){touchTapR07(e);return;}
  if(!worldPoint(e)){traceDownR11(e,'no-camera');return;}
  e.preventDefault();
  if(!pinchR07.active){touchSceneR07=tapScene();rememberScenePressMobile(e,e.pointerId);beginSceneDragMobile(e,e.pointerId);}
  if(pinchR07.down(e.pointerId,e.clientX,e.clientY,viewZoomR07)){
    startPinchR09();clearTap();keys.clear();stopStick();send({type:state?.combat?'combat_move':'move',dx:0,dy:0,autoPortal:false});
  }
  // Capture on the actual hit element; document capture also receives pointer
  // moves without transfer of ownership from the browser's implicit capture.
},{capture:true,passive:false});
document.addEventListener('pointermove',e=>{
  if(e.pointerType==='touch')inputTraceR10.move++;
  if(e.pointerType==='mouse')return;
  const zoom=pinchR07.move(e.pointerId,e.clientX,e.clientY);
  if(zoom!==null&&canZoomR07()){e.preventDefault();inputTraceR10.zoom++;applyPinchR09(zoom);}
  else if(!pinchR07.gesture)moveSceneDragMobile(e,e.pointerId);
},{capture:true,passive:false});
function finishTouchR07(e,cancel=false){
  if(e.pointerType==='mouse')return;
  if(e.pointerType==='touch')inputTraceR10[cancel?'cancel':'up']++;
  const same=touchSceneR07===tapScene();
  const dragged=sceneDragMobile?.key===e.pointerId&&sceneDragMobile.drag;
  const press=scenePressMobile?.key===e.pointerId?scenePressMobile:null;
  if(press)scenePressMobile=null;
  const tap=pinchR07.up(e.pointerId,e.clientX,e.clientY,cancel);
  if(sceneDragMobile?.key===e.pointerId)sceneDragMobile=null;
  if(!pinchR07.active){touchSceneR07=null;pinchAnchorR09=null;}
  if(tap&&!dragged&&same&&worldInputR07())touchTapR07(e,press);
}
document.addEventListener('pointerup',e=>finishTouchR07(e),true);
document.addEventListener('pointercancel',e=>finishTouchR07(e,true),true);
// One input path per browser. TouchEvent is only a fallback for engines
// without PointerEvent; never mix pointer IDs and touch identifiers.
const activeTouchesR08=new Set();
document.addEventListener('touchstart',e=>{
 if(pointerTouchR10||!worldInputR07())return;
 const contacts=[...e.changedTouches].filter(t=>sceneEventR08({target:t.target}));if(!contacts.length)return;
 if(!activeTouchesR08.size){touchSceneR07=tapScene();rememberScenePressMobile(contacts[0],contacts[0].identifier);beginSceneDragMobile(contacts[0],contacts[0].identifier);}
 for(const t of contacts){
  activeTouchesR08.add(t.identifier);
  if(pinchR07.down(t.identifier,t.clientX,t.clientY,viewZoomR07)){startPinchR09();clearTap();keys.clear();stopStick();send({type:state?.combat?'combat_move':'move',dx:0,dy:0,autoPortal:false});}
 }
 if(e.cancelable)e.preventDefault();
},{capture:true,passive:false});
document.addEventListener('touchmove',e=>{
 if(pointerTouchR10||!activeTouchesR08.size||!worldInputR07())return;
 let z=null;for(const t of e.changedTouches){if(!activeTouchesR08.has(t.identifier))continue;z=pinchR07.move(t.identifier,t.clientX,t.clientY);if(z===null&&!pinchR07.gesture)moveSceneDragMobile(t,t.identifier);}
 applyPinchR09(z);
 if(e.cancelable)e.preventDefault();
},{capture:true,passive:false});
function finishNativeR08(e,cancel){
 if(pointerTouchR10||!activeTouchesR08.size)return;
 for(const t of e.changedTouches){
  if(!activeTouchesR08.delete(t.identifier))continue;
  const dragged=sceneDragMobile?.key===t.identifier&&sceneDragMobile.drag;
  const press=scenePressMobile?.key===t.identifier?scenePressMobile:null;if(press)scenePressMobile=null;
  const tap=pinchR07.up(t.identifier,t.clientX,t.clientY,cancel);
  if(sceneDragMobile?.key===t.identifier)sceneDragMobile=null;
  if(tap&&!dragged&&touchSceneR07===tapScene()&&worldInputR07())touchTapR07({clientX:t.clientX,clientY:t.clientY,preventDefault(){}},press);
 }
 if(!activeTouchesR08.size){pinchR07.reset();touchSceneR07=null;pinchAnchorR09=null;}
 if(e.cancelable)e.preventDefault();
}
document.addEventListener('touchend',e=>finishNativeR08(e,false),{capture:true,passive:false});
document.addEventListener('touchcancel',e=>finishNativeR08(e,true),{capture:true,passive:false});
// Document capture handles the actual hit target even when a transparent HUD
// layer sits over the canvas. Never hijack UI controls or modal scrolling.
document.addEventListener('wheel',e=>{
  if(!canZoomR07()||!sceneEventR08(e))return;
  e.preventDefault();setZoomR07(wheelZoomR07(viewZoomR07,e.deltaY,e.deltaMode),e);
},{capture:true,passive:false});
// Safari trackpad pinch (nonstandard gesture events); touch pinch uses Pointer Events.
worldR07.addEventListener('gesturestart',e=>{if(!canZoomR07()||pinchR07.active)return;e.preventDefault();gestureBaseR07=viewZoomR07;pinchAnchorR09=cameraAnchorR09(e);},{passive:false});
worldR07.addEventListener('gesturechange',e=>{if(!canZoomR07()||pinchR07.active)return;e.preventDefault();setZoomR07(gestureBaseR07*e.scale,e,pinchAnchorR09);},{passive:false});
worldR07.addEventListener('gestureend',e=>{if(canZoomR07())e.preventDefault();},{passive:false});
addEventListener('pointermove',e=>{if(mouseHeld)mouseDirection(e);});
function releaseAttack(e){if(e.pointerType==='mouse')mouseHeld=false;if(e.pointerId===attackPointer){buttonHeld=false;attackPointer=null;}}
addEventListener('pointerup',releaseAttack);
addEventListener('pointercancel',releaseAttack);

padZone.addEventListener('pointerdown', event => {
  const fight=state?.combat,actor=fight?.actors[String(id)];
  if(!hybridControls()||fight?.phase!=='playing'||fight.pausedAt||!(actor?.hp>0))return;
  if(!connected||orientationBlocked||document.hidden||sceneLoading64||pointer!==null||all('dialog[open]').length||(event.pointerType!=='touch'&&event.button!==0))return;
  event.preventDefault();
  clearTap();pinchR07.reset();activeTouchesR08.clear();scenePressMobile=null;sceneDragMobile=null;touchSceneR07=null;
  const [u,v]=logicalPoint(event,padZone.getBoundingClientRect()),r=pad.offsetWidth/2;
  const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n));
  pad.style.left=clamp(u*padZone.clientWidth-r,0,Math.max(0,padZone.clientWidth-2*r))+'px';
  pad.style.top=clamp(v*padZone.clientHeight-r,0,Math.max(0,padZone.clientHeight-2*r))+'px';
  stickOrigin={x:event.clientX,y:event.clientY};
  pointer=event.pointerId;padZone.classList.add('active');padZone.setPointerCapture(pointer);moveStick(event);
});
padZone.addEventListener('pointermove',event=>{if(event.pointerId===pointer)moveStick(event);});
for(const type of ['pointerup','pointercancel','lostpointercapture'])padZone.addEventListener(type,event=>{if(event.pointerId===pointer)stopStick();});
addEventListener('blur', resetInput);
addEventListener('pagehide', resetInput);
document.addEventListener('focusin',e=>{if(e.target.closest?.('dialog'))resetForDialog();else if(e.target.matches?.('input,select,textarea'))resetInput();});
function resumeGameConnection(){if(document.hidden)return;if(connected){lastPacket=performance.now();send({type:'ping'});}else if(room&&!joining&&!connectionPanel().hidden&&navigator.onLine!==false){clearTimeout(retry);connect(true);}}
document.addEventListener('visibilitychange', () => {if(document.hidden){resetInput();return;}resumeGameConnection();});
addEventListener('keydown', event => {
  if(event.key==='Escape'&&view476&&!all('dialog[open]').length){setView476(false);return;}
  if(connected && event.key.toLowerCase()==='m'&&!event.repeat&&!event.target.matches('input,select,textarea')){event.preventDefault();if(all('dialog[open]').some(d=>d.id!=='mapDialog'))return;if($('#mapDialog').open)$('#mapDialog').close();else openMap();return;}
  if (!connected || blockingDialogR10() || event.target.matches('input,select,textarea,[contenteditable=true]')) return;
  const key = direction[event.key] || event.key.toLowerCase();
  if(key==='tab' && state?.combat && !event.repeat){
    event.preventDefault();const a=state.combat.actors[String(id)],targets=state.combat.enemies.filter(e=>e.hp>0).sort((x,y)=>Math.hypot(x.x-a.x,x.y-a.y)-Math.hypot(y.x-a.x,y.y-a.y));const next=targets.findIndex(e=>e.id===a.locked)+1;send({type:'combat_lock',target:targets[next]?.id||null});
  } else if (['w','a','s','d'].includes(key)) {
    event.preventDefault();
    clearTap(); keys.add(key);
  } else if (key==='j' && state?.combat) { event.preventDefault(); autoHeld=true; if(!event.repeat)send({type:'combat_attack'});
  } else if (!event.repeat && action[key] && state?.combat) {
    event.preventDefault();
    $(`[data-act="${action[key]}"]`).click();
  } else if (!event.repeat && key === ' ' && me()?.scene==='park') {event.preventDefault();partyAction();}
  else if (!event.repeat && key === 'b' && state?.party?.mode==='race') partySend('brake');
  else if (!event.repeat && key === 'h' && !state?.combat) {event.preventDefault();if(!$('#companionToggle').hidden)$('#companionToggle').click();}
  else if (!event.repeat && key === 'e') interact();
  else if (!event.repeat && key === 'q') $('#trailCheck').click();
});
addEventListener('keyup', event => {keys.delete(direction[event.key] || event.key.toLowerCase());if(event.key.toLowerCase()==='j')autoHeld=false;});
function movementInput(){
  if(!connected || document.hidden || !state || pinchR07.gesture || blockingDialogR10() || state.combat?.pausedAt || state.combat?.returnAt)return [0,0];
  if(tapGoal)return tapGoal.input||[0,0];
  const x=Number(keys.has('d'))-Number(keys.has('a'))+stickX,y=Number(keys.has('s'))-Number(keys.has('w'))+stickY,n=Math.max(1,Math.hypot(x,y));return [x/n,y/n];
}
function statText(s){return `伤害 ${s.damage} · 治疗 ${s.healing} · 承伤 ${s.taken} · 吸收 ${Math.round(s.absorbed)} · 击败 ${s.kills}`;}
setInterval(() => {
  if (!connected || document.hidden || !state) return;
  if (state.combat?.returnAt) {
    renderBattleStatus(state.combat, null, now());
    return;
  }
  const blocked=orientationBlocked||pinchR07.gesture||blockingDialogR10();
  if(navAuto&&!blocked)tickAutoNavigation();
  const wasTap=!!tapGoal||!!navAuto;
  if(blocked||state.combat?.pausedAt||sceneLoading64&&tapGoal?.autoGate){clearTap(!orientationBlocked&&!pinchR07.gesture&&blockingDialogR10()&&holdAutoForDialog());}
  const [x,y]=blocked||state.combat?.pausedAt?[0,0]:tapGoal?tapMovement():movementInput();
  if(tapGoal)tapGoal.input=[x,y];
  send({type:state.combat ? 'combat_move' : 'move', dx:x, dy:y, autoPortal:!state.combat&&!wasTap&&!blocked});
  if(state.combat)send({type:'combat_aim',hold:!blocked&&(autoHeld||buttonHeld||mouseHeld||aimPointer!==null&&Math.hypot(aimX,aimY)>.15),...aimMessage()});
}, 75);

const invitedRoom=new URLSearchParams(location.search).get('room');
$('#room').value = invitedRoom || localStorage.getItem('banyu-last-duo') || '';
function selectEntryMode(mode){entryMode=mode;$('#soloMode').setAttribute('aria-pressed',String(mode==='solo'));$('#duoMode').setAttribute('aria-pressed',String(mode==='duo'));$('#duoFields').hidden=mode==='solo';$('#soloHint').hidden=mode!=='solo';$('#join').textContent=mode==='solo'?(localStorage.getItem(soloKey)?'继续我的小岛':'开启我的小岛'):'进入双人家园';}
$('#soloMode').onclick=()=>selectEntryMode('solo');$('#duoMode').onclick=()=>selectEntryMode('duo');selectEntryMode(!invitedRoom&&localStorage.getItem('banyu-last-mode')==='solo'?'solo':'duo');
$('#name').value = localStorage.getItem('banyu-name') || '';
$('#random').onclick = () => {
  $('#room').value = Array.from(crypto.getRandomValues(new Uint8Array(8)), n => 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'[n % 32]).join('');
};
$('#entryForm').onsubmit = event => { event.preventDefault(); if(entryMode==='duo'&&!$('#room').value.trim())$('#random').click();if(hybridControls()){if(textEditor(document.activeElement))document.activeElement.blur();armMobileBack();requestImmersiveR09();}connect(); };
$('#returnLobby').onclick=()=>returnToLobby();$('#sceneLoadingExit64').onclick=returnToLobby;$('#sceneLoadingRetry64').onclick=()=>game?.scene?.getScenes(true)[0]?.retryScenic64();
$('#invite').onclick = async () => {
  try { await navigator.clipboard.writeText(location.href); notice('邀请链接已复制。'); }
  catch { openActionDialog('复制邀请链接','长按下方链接复制，或使用复制按钮。',null,location.href); }
};
$('#guideToggle').onclick = () => setGuide(guideMode === 'help' ? null : 'help');
$('#guideClose').onclick = () => setGuide(null);
$('#guideMap').onclick=()=>openMap();
$('#guideJourney').onclick=()=>openJourney();
$('#journeyOpen').onclick=()=>openJourney();
// In-game prompts follow the same logical landscape as every other panel.
let actionPending=null;
function openActionDialog(title,message,callback=null,link=''){
 const d=$('#actionDialog');if(d.open)return;
 resetForDialog();actionPending={callback,room};d.returnValue='';
 $('#actionTitle').textContent=title;$('#actionMessage').textContent=message;
 $('#actionLink').hidden=!link;$('#actionLink').value=link;
 $('#actionConfirm').textContent=link?'复制':'确认';$('#actionCancel').textContent=link?'关闭':'取消';
 d.showModal();
}
function confirmGame(message,callback){openActionDialog('请确认',message,callback);}
$('#actionConfirm').onclick=async()=>{
 const d=$('#actionDialog'),link=$('#actionLink');
 if(!link.hidden){try{await navigator.clipboard.writeText(link.value);d.close();notice('邀请链接已复制。');}catch{link.focus();link.select();}return;}
 // Consume this opening's callback synchronously. A queued close event from
 // an earlier cancel must not consume the callback of a newly opened dialog.
 if(!d.open)return;
 const pending=actionPending;actionPending=null;
 d.close('confirm');
 if(pending?.room===room&&connected)pending.callback?.();
};
$('#actionCancel').onclick=()=>{actionPending=null;$('#actionDialog').close('cancel');};
$('#actionDialog').addEventListener('close',()=>{if(!$('#actionDialog').open)actionPending=null;});
let layoutKeyR10=null;
 // Keep one stable row on mobile. Move secondary life actions into the existing
 // More menu without cloning buttons or losing event handlers; restore desktop order.
const secondaryTopMobile=['quiet64','todayR02','dateOpen','collectionOpen','ambientAudio'].map(id=>{
 const el=$('#'+id),anchor=document.createComment('mobile-top-'+id);el.before(anchor);return {el,anchor};
});
function syncSecondaryTopMobile(){
 const mobile=hybridControls();
 for(const {el,anchor} of secondaryTopMobile){
   if(mobile&&el.parentElement!==$('#moreActions'))$('#moreActions').append(el);
   else if(!mobile&&el.parentElement=== $('#moreActions'))anchor.after(el);
 }
}
function syncTouchLayout(){
 const key=hybridControls()+':'+virtualLandscape();
 if(layoutKeyR10!==key){layoutKeyR10=key;inputTraceR10.layoutReset++;resetInput();}
 document.body.classList.toggle('touch-layout',hybridControls());document.body.classList.toggle('hybrid-layout',hybridControls());syncSecondaryTopMobile();syncOrientationGate();syncViewportR08();renderGuide();
}
const topbarMobile=$('.topbar');function syncTopbarMobile(){document.documentElement.style.setProperty('--mobile-top-edge',Math.ceil(topbarMobile.offsetTop+topbarMobile.offsetHeight+2)+'px');}
if(typeof ResizeObserver==='function')new ResizeObserver(syncTopbarMobile).observe(topbarMobile);
addEventListener('resize',syncTopbarMobile);window.visualViewport?.addEventListener('resize',syncTopbarMobile);syncTopbarMobile();
touchControls.addEventListener('change',syncTouchLayout);landscapeTouch.addEventListener('change',syncTouchLayout);window.addEventListener('resize',syncTouchLayout);syncTouchLayout();
$('#moreToggle').onclick=()=>{const open=$('#moreToggle').getAttribute('aria-expanded')!=='true';$('#moreToggle').setAttribute('aria-expanded',String(open));document.body.classList.toggle('more-open',open);};
$('#moreActions').addEventListener('click',e=>{if(!e.target.closest('button'))return;document.body.classList.remove('more-open');$('#moreToggle').setAttribute('aria-expanded','false');});
renderGuide();
$('#menu').onclick = () => {
  const open = $('#expeditions').classList.toggle('open');
  $('#menu').setAttribute('aria-expanded', String(open));
};
$('#bag').onclick = () => { resetForDialog(); $('#modal').showModal(); renderStatus(); };
const wardrobeLabels60={hair:['发型',{short:'清爽短发',bob:'齐肩波波',long:'柔顺长发',bun:'俏皮丸子头'}],hairColor:['发色',{chestnut:'栗棕',ink:'墨黑',honey:'蜜糖',rose:'玫瑰棕',silver:'银灰'}],top:['上衣',{cardigan:'日常开衫',sailor:'海盐条纹',sweater:'柔软针织'}],topColor:['上衣颜色',{rose:'蔷薇粉',cream:'奶油白',mint:'薄荷绿',ocean:'海盐蓝',lavender:'紫藤',ochre:'暖杏'}],bottom:['下装',{pants:'休闲长裤',skirt:'小裙子',dress:'同色连衣裙'}],bottomColor:['下装颜色',{denim:'牛仔蓝',cream:'奶油',rose:'藕粉',sage:'鼠尾草绿',walnut:'胡桃棕'}],head:['帽子 / 发饰',{none:'不戴',bow:'蝴蝶结',beret:'贝雷帽',sunhat:'花园草帽'}],accessory:['随身配饰',{none:'不戴',glasses:'圆框眼镜',scarf:'暖暖围巾'}]};
const wardrobePreset60={spring:{top:'cardigan',topColor:'rose',bottomColor:'cream',head:'bow',accessory:'none'},summer:{top:'sailor',topColor:'ocean',bottomColor:'cream',head:'sunhat',accessory:'none'},autumn:{top:'sweater',topColor:'ochre',bottomColor:'walnut',head:'beret',accessory:'glasses'},winter:{top:'sweater',topColor:'cream',bottomColor:'denim',head:'beret',accessory:'scarf'},pair:{top:'cardigan',topColor:'lavender',bottomColor:'cream',head:'none',accessory:'none'}};
let wardrobeDraft60=null,wardrobeRevision60=null,wardrobePose60=24,wardrobePreviewSig60='',wardrobeWaiting60=false;
function wardrobeBusy60(){return !connected||!state||['combat','party','activity','race','bond','invite'].some(k=>!!state[k])||!!state.dates57?.active;}
function wardrobeScene60(){return game?.scene?.getScenes(true)[0];}
function wardrobePhoto60(img,p){const c=p.appearance60?.active&&wardrobeScene60()?.appearanceCanvas(p.appearance60.config,24);img.src=c?c.toDataURL():'/art/v25/v57-look-'+p.look+'.webp';img.alt=p.name;if(c)img.classList.add('custom60-photo');}
function wardrobeTab60(custom){$('#wardrobeCustom').hidden=!custom;$('#wardrobeGrid').hidden=custom;$('#wardrobeCustomTab').setAttribute('aria-pressed',String(custom));$('#wardrobeClassicTab').setAttribute('aria-pressed',String(!custom));if(custom)renderWardrobeCustom60();}
function wardrobeReset60(){const p=me()?.appearance60;wardrobeDraft60=p?.config?{...p.config}:null;wardrobeRevision60=p?.revision??null;wardrobePose60=24;wardrobePreviewSig60='';wardrobeWaiting60=false;renderWardrobeCustom60();}
function renderWardrobeCustom60(){
 if(!$('#wardrobeDialog').open||$('#wardrobeCustom').hidden)return;
 const p=me()?.appearance60,controls=$('#wardrobeControls60');
 if(!wardrobeDraft60){$('#wardrobeApply60').disabled=true;$('#wardrobeStatus').textContent='自由搭配需要新版服务端';return;}
 if(!controls.children.length){for(const [key,[name,values]] of Object.entries(wardrobeLabels60)){const label=document.createElement('label');label.textContent=name;const select=document.createElement('select');select.dataset.appearance=key;select.setAttribute('aria-label',name);for(const [v,n] of Object.entries(values))select.add(new Option(n,v));select.onchange=()=>{wardrobeDraft60[key]=select.value;renderWardrobeCustom60();};label.append(select);controls.append(label);}}
 for(const select of all('[data-appearance]')){select.value=wardrobeDraft60[select.dataset.appearance];select.disabled=select.dataset.appearance==='bottomColor'&&wardrobeDraft60.bottom==='dress';}
 for(const b of all('[data-wardrobe-pose]'))b.setAttribute('aria-pressed',String(+b.dataset.wardrobePose===wardrobePose60));
 const sig=JSON.stringify([wardrobeDraft60,wardrobePose60]);if(sig!==wardrobePreviewSig60){const img=wardrobeScene60()?.wardrobe67(wardrobeDraft60,wardrobePose60);if(img){const preview=$('#wardrobePreview60'),ctx=preview.getContext('2d');ctx.clearRect(0,0,preview.width,preview.height);ctx.drawImage(img,0,0,preview.width,preview.height);wardrobePreviewSig60=sig;}}
 if(!connected)wardrobeWaiting60=false;const stale=wardrobeRevision60!==p?.revision, busy=wardrobeBusy60();$('#wardrobeApply60').disabled=busy||stale||wardrobeWaiting60;$('#wardrobeReset60').disabled=!p||wardrobeWaiting60;
 $('#wardrobeStatus').textContent=wardrobeWaiting60?'正在同步搭配…':stale?'衣橱已变化，点击恢复当前再编辑':busy?'结束当前互动后即可保存':p?.active?'当前为自由搭配 · 试穿仅自己可见':'当前为经典造型 · 保存后才会换装';
}
$('#wardrobeCustomTab').onclick=()=>wardrobeTab60(true);$('#wardrobeClassicTab').onclick=()=>wardrobeTab60(false);$('#wardrobeReset60').onclick=wardrobeReset60;
for(const b of all('[data-wardrobe-preset]'))b.onclick=()=>{if(!wardrobeDraft60)return;Object.assign(wardrobeDraft60,wardrobePreset60[b.dataset.wardrobePreset]);renderWardrobeCustom60();};
for(const b of all('[data-wardrobe-pose]'))b.onclick=()=>{wardrobePose60=+b.dataset.wardrobePose;renderWardrobeCustom60();};
$('#wardrobeApply60').onclick=()=>{if(wardrobeBusy60()||wardrobeWaiting60||wardrobeRevision60!==me()?.appearance60?.revision||!wardrobeDraft60)return;wardrobeWaiting60=send({type:'appearance60',action:'apply',revision:wardrobeRevision60,config:{...wardrobeDraft60}});renderWardrobeCustom60();};

function renderWardrobe(){const dialog=$('#wardrobeDialog');if(!dialog.open)return;const current=me()?.look;ensureWardrobe58();for(const b of all('[data-outfit]')){const selected=!me()?.appearance60?.active&&+b.dataset.outfit===current;b.setAttribute('aria-pressed',String(selected));const entry=state?.collections58?.catalog?.find(q=>q.look===+b.dataset.outfit),locked=!!entry&&!state.world.collection58?.owned?.[entry.id];b.querySelector('small').textContent=locked?entry.source:selected?'当前造型':'选择';b.disabled=locked||!connected||!!state?.combat||!!state?.party;}if($('#wardrobeCustom').hidden)$('#wardrobeStatus').textContent=connected?'选择后立即同步给伙伴':'连接已断开';else {if(wardrobeWaiting60&&me()?.appearance60?.active&&JSON.stringify(me().appearance60.config)===JSON.stringify(wardrobeDraft60)){wardrobeWaiting60=false;wardrobeRevision60=me().appearance60.revision;}renderWardrobeCustom60();}}
$('#wardrobeOpen60').onclick=()=>$('#look').click();
$('#look').onclick = () => {if(wardrobeBusy60())return;resetForDialog();$('#wardrobeDialog').showModal();wardrobeReset60();wardrobeTab60(!!me()?.appearance60);renderWardrobe();};
for(const b of all('[data-outfit]'))b.onclick=()=>{if(!b.disabled)send({type:'look',index:+b.dataset.outfit});};
$('#wardrobeDialog').addEventListener('close',()=>{wardrobeDraft60=null;wardrobeWaiting60=false;resetForDialog();});
$('#interact').onclick = ()=>interact();
function pauseWalking(){clearTap();if(state?.combat)send({type:'combat_move',dx:0,dy:0});else send({type:'move',dx:0,dy:0,autoPortal:false});}
$('#tapStop').onclick=pauseWalking;
$('#trailCheck').onclick = () => send({type:'trail_check'});
function leaveExpedition(){if(!connected||!state?.combat||state.invite)return;resetInput();send({type:'combat_leave'});}
$('#leave').onclick = $('#battleHome').onclick = leaveExpedition;
$('#homeIndex').onclick=()=>{if(!connected||!state||state.combat||state.invite)return;setNavigation('home');beginAutoNavigation();};
function setTowerTools(open){
 const toggle=$('#towerToggle');if(toggle.getAttribute('aria-expanded')===String(open))return;toggle.setAttribute('aria-expanded',String(open));
 toggle.textContent=open?'收起设施 ▾':'防御设施 ▴';
 $('#towerTools').classList.toggle('open',open);
}
$('#towerToggle').onclick=()=>setTowerTools($('#towerToggle').getAttribute('aria-expanded')!=='true');
$('#towerKind').onchange=()=>renderStatus();
$('#build').onclick = () => send({type:'combat_build',kind:$('#towerKind').value});
$('#sellTower').onclick=()=>send({type:'combat_sell_tower'});
$('#upgradeTower').onclick = () => send({type:'combat_upgrade_tower'});
$('#upgradeGear').onclick = () => send({type:'combat_upgrade_gear'});
// One logical-landscape picker for all mobile options, including late-created controls.
// Native fields remain the sole form values and retain their existing event handlers.
const expeditionChoices=['soloRole','difficulty','expeditionRoute'];
const choiceSelector='select:not([multiple]),input[type=date],input[type=datetime-local],input[type=time]';
const expeditionTriggers=new Map();
let choiceSource=null,choiceOwner=null,choiceTrigger=null,choiceSerial=0;
const choiceDialog=$('#expeditionChoiceDialog'),choiceOptions=$('#expeditionChoiceOptions');
const isDateChoice=el=>el.tagName==='INPUT';
function choiceLabel(el){
 const label=el.labels?.[0];
 const copy=label?[...label.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim():'';
 return el.getAttribute('aria-label')||copy||el.title||el.previousElementSibling?.matches('label,span,strong')&&el.previousElementSibling.textContent.trim()||'选择选项';
}
function choiceText(el){return isDateChoice(el)?el.value.replace('T',' ')||'选择日期 / 时间':el.selectedOptions[0]?.textContent||'请选择';}
function closeLandscapeChoice(){if(choiceDialog.open)choiceDialog.close();}
function syncExpeditionChoices(){
 for(const [source,button] of expeditionTriggers){
  if(!source.isConnected){button.remove();expeditionTriggers.delete(source);}
 }
 for(const source of all(choiceSelector)){
  if(choiceDialog.contains(source))continue;
  let button=expeditionTriggers.get(source);
  if(!button){
   button=document.createElement('button');button.type='button';button.className='landscape-choice-trigger';
   if(expeditionChoices.includes(source.id))button.classList.add('expedition-choice-trigger');
   button.id=source.id?source.id+'Choice':'landscapeChoice'+(++choiceSerial);
   button.setAttribute('aria-haspopup','dialog');button.setAttribute('aria-controls','expeditionChoiceDialog');
   source.dataset.landscapeSource='true';source.after(button);expeditionTriggers.set(source,button);
   button.onclick=()=>openLandscapeChoice(source,button);
  }
  if(button.previousElementSibling!==source)source.after(button);
  const text=choiceText(source),label=choiceLabel(source);
  if(button.textContent!==text)button.textContent=text;
  if(button.getAttribute('aria-label')!==label+'：'+text)button.setAttribute('aria-label',label+'：'+text);
  const disabled=source.matches(':disabled'),hidden=source.hidden;
  if(button.disabled!==disabled)button.disabled=disabled;
  if(button.hidden!==hidden)button.hidden=hidden;
 }
 if(choiceDialog.open&&(!hybridControls()||!choiceSource?.isConnected||choiceSource.matches(':disabled')||!choiceTrigger?.getClientRects().length||choiceOwner&&!choiceOwner.open))closeLandscapeChoice();
}
function commitLandscapeChoice(source,value){
 if(source!==choiceSource||!source.isConnected||source.matches(':disabled')||choiceOwner&&!choiceOwner.open){closeLandscapeChoice();return;}
 if(!isDateChoice(source)&&![...source.options].some(o=>o.value===value&&!o.disabled&&!o.closest('optgroup[disabled]')))return;
 const previous=source.value;source.value=value;
 if(isDateChoice(source)&&((value&&source.value!==value)||!source.validity.valid)){
  source.value=previous;const error=$('#landscapeChoiceError');error.textContent='日期或时间无效，请检查填写范围。';error.hidden=false;return;
 }
 closeLandscapeChoice();
 if(source.value!==previous){
  source.dispatchEvent(new Event('input',{bubbles:true}));
  source.dispatchEvent(new Event('change',{bubbles:true}));
 }
 syncExpeditionChoices();
}
function renderDateChoice(source){
 const date=source.type!=='time',time=source.type!=='date',now=new Date();
 const pad=n=>String(n).padStart(2,'0');
 const local=now.getFullYear()+'-'+pad(now.getMonth()+1)+'-'+pad(now.getDate())+'T'+pad(now.getHours())+':'+pad(now.getMinutes());
 const raw=source.value||(date?(time?local:local.slice(0,10)):local.slice(11));
 const parts=raw.split(/[-T:]/),fields=[];
 const row=document.createElement('div');row.className='landscape-date-fields';
 const field=(label,value,min,max,digits)=>{
  const wrap=document.createElement('label');wrap.textContent=label;
  const input=document.createElement('input');input.type='text';input.inputMode='numeric';input.maxLength=digits;input.value=value||'';input.setAttribute('aria-label',label);
  wrap.append(input);row.append(wrap);fields.push({input,min,max,digits});
 };
 if(date){field('年',parts[0],1,9999,4);field('月',parts[1],1,12,2);field('日',parts[2],1,31,2);}
 if(time){const i=date?3:0;field('时',parts[i],0,23,2);field('分',parts[i+1],0,59,2);}
 choiceOptions.append(row);
 const apply=document.createElement('button');apply.type='button';apply.id='landscapeDateApply';apply.textContent='确认日期 / 时间';
 apply.onclick=()=>{
  const valid=fields.every(({input,min,max})=>/^\d+$/.test(input.value)&&+input.value>=min&&+input.value<=max);
  const error=$('#landscapeChoiceError');
  if(!valid){error.textContent='请输入有效的数字日期和时间。';error.hidden=false;return;}
  const values=fields.map(({input,digits})=>String(+input.value).padStart(digits,'0'));
  const value=date?values.slice(0,3).join('-')+(time?'T'+values.slice(3).join(':'):''):values.join(':');
  commitLandscapeChoice(source,value);
 };
 choiceOptions.append(apply);
 if(!source.required){const clear=document.createElement('button');clear.type='button';clear.textContent='清空';clear.onclick=()=>commitLandscapeChoice(source,'');choiceOptions.append(clear);}
}
function openLandscapeChoice(source,button){
 if(!hybridControls()||!source.isConnected||source.matches(':disabled')||!button.getClientRects().length||choiceDialog.open)return;
 const owner=source.closest('dialog');
 if(owner&&!owner.open||all('dialog[open]').some(d=>d!==owner))return;
 resetForDialog();choiceSource=source;choiceOwner=owner;choiceTrigger=button;
 $('#expeditionChoiceTitle').textContent=choiceLabel(source);
 $('#landscapeChoiceError').hidden=true;choiceOptions.replaceChildren();
 if(isDateChoice(source))renderDateChoice(source);
 else for(const opt of source.options){
  const choice=document.createElement('button');choice.type='button';choice.textContent=opt.textContent;choice.dataset.value=opt.value;choice.disabled=opt.disabled||!!opt.closest('optgroup[disabled]');choice.setAttribute('aria-pressed',String(opt.selected));
  choice.onclick=()=>commitLandscapeChoice(source,opt.value);choiceOptions.append(choice);
 }
 choiceDialog.showModal();
}
choiceDialog.addEventListener('close',()=>{
 if(choiceDialog.open)return;
 const button=choiceTrigger;choiceSource=choiceOwner=choiceTrigger=null;
 if(button?.isConnected&&button.getClientRects().length&&!button.disabled)button.focus({preventScroll:true});
});
// Explicit labels must not invoke the hidden native picker on phones.
document.addEventListener('click',e=>{
 if(!hybridControls()||e.target.closest('button,input,select,textarea,a'))return;
 const source=e.target.closest('label')?.control,button=expeditionTriggers.get(source);
 if(button){e.preventDefault();openLandscapeChoice(source,button);}
},true);
document.addEventListener('invalid',e=>{
 const button=expeditionTriggers.get(e.target);
 if(hybridControls()&&button?.getClientRects().length){e.preventDefault();openLandscapeChoice(e.target,button);}
},true);
document.addEventListener('change',e=>{if(expeditionTriggers.has(e.target))syncExpeditionChoices();});
syncExpeditionChoices();
const expeditionModes={standard:['地下遗迹','四室探索 · 装备掉落'],random:['随机远征','随机四室 · 装备掉落'],endless:['无尽守护','保护水晶 · 无尽怪潮 · 每3波结算奖励，上限9波奖励，单局最多12分钟，可随时回家结算。'],trial:['首领试炼','铁壁、风暴、星陨三位领主 · 两处休整营地 · 终局结算装备。'],treasure:['秘境寻宝','随机四室 · 清场后共同靠近宝匣收集 · 每匣2金币、1材料 · 击败最终守卫后结算。']};
function renderRoutePreview(){const classic=$('#difficulty').value==='classic',mode=$('#expeditionRoute').value,random=mode==='random',special=!classic&&['endless','trial','treasure'].includes(mode);$('#expeditionRoute').disabled=classic;$('#routeClassic').hidden=!classic;$('#routeRooms').hidden=classic||special;$('#routeVariant').hidden=classic||!random;$('#routeSpecial').hidden=!special;$('#routeSpecialTitle').textContent=expeditionModes[mode]?.[0]||'';$('#routeSpecialText').textContent=expeditionModes[mode]?.[1]||'';$('#expeditionStartName').textContent=classic?'经典地下遗迹':expeditionModes[mode]?.[0]||'地下遗迹';$('#expeditionStartHint').textContent=classic?'三波挑战':special?'开始挑战':expeditionModes[mode]?.[1]||'';renderExpeditionRecord();syncExpeditionChoices();}
function renderExpeditionRecord(){const mode=$('#expeditionRoute').value,key=$('#difficulty').value+(soloPlay()?'Solo':'Duo');$('#routeSpecialRecord').textContent=mode==='endless'?'历史最高：'+(state?.world?.expeditionRecords?.endless?.[key]||0)+' 波':'';}
$('#difficulty').addEventListener('change',renderRoutePreview);$('#expeditionRoute').addEventListener('change',renderRoutePreview);renderRoutePreview();
for (const button of modeButtons) button.onclick = () => {if(hybridControls()){$('#expeditions').classList.remove('open');$('#menu').setAttribute('aria-expanded','false');}const difficulty=$('#difficulty').value;send({type:'combat_start', mode:button.dataset.mode,...(soloPlay()?{role:$('#soloRole').value}:{}),...(button.dataset.mode==='dungeon'&&difficulty!=='classic'?{difficulty,route:$('#expeditionRoute').value}:{})});};
$('#roomGate').onclick=()=>{if(state?.combat?.adventure)send({type:'combat_gate',room:state.combat.adventure.index});};
function autoGateAvailable(){
 const f=state?.combat,a=f?.adventure,own=f?.actors?.[String(id)];
 return !!(connected&&hybridControls()&&f?.phase==='playing'&&!f.pausedAt&&a?.gateOpen&&a.gate&&a.index<(a.route?.length||4)-1&&own?.hp>0&&!(f.enemies||[]).some(e=>e.hp>0));
}
function syncAutoGate(){
 const b=$('#autoGate'),available=autoGateAvailable(),active=!!tapGoal?.autoGate;
 b.hidden=!available;b.disabled=!available;b.textContent=active?'取消前往':'自动前往出口';b.setAttribute('aria-pressed',String(active));
}
$('#autoGate').onclick=()=>{
 if(tapGoal?.autoGate){clearTap();send({type:'combat_move',dx:0,dy:0});return;}
 if(!autoGateAvailable()||sceneLoading64||blockingDialogR10())return;
 const gate=state.combat.adventure.gate,a=tapActor();
 if(Math.hypot(a.x-gate.x,a.y-gate.y)<=gate.radius-5)return;
 // Plan against authoritative obstacle geometry. Existing movement ticks and
 // server collision / dual-player gate checks remain the only way to advance.
 startTap({x:gate.x,y:gate.y});
 if(tapGoal){tapGoal.autoGate=true;$('#tapStop').hidden=true;}
 syncAutoGate();
};
for (const button of skillButtons) button.onclick = e => {if(button.dataset.act==='attack'&&e.detail>0)return;send({type:`combat_${button.dataset.act}`,...aimMessage()});};
const attackButton=$('[data-act="attack"]');attackButton.addEventListener('pointerdown',e=>{if(!connected||attackPointer!==null||attackButton.disabled)return;attackPointer=e.pointerId;buttonHeld=true;attackButton.setPointerCapture(e.pointerId);send({type:'combat_attack',...aimMessage()});send({type:'combat_aim',hold:true,...aimMessage()});});attackButton.addEventListener('lostpointercapture',releaseAttack);
let shownInvite=null;
function renderInvite(){
  const inv=state?.invite, dialog=$('#inviteDialog');
  if(!connected||orientationBlocked||!inv){if(dialog.open)dialog.close();shownInvite=null;return;}
  if(shownInvite!==inv.id){resetInput();shownInvite=inv.id;if(sound&&inv.by!==id)new Audio('/art/v25/skill.ogg').play().catch(()=>{});}
  if(!dialog.open){closeLandscapeChoice();if($('#actionDialog').open)$('#actionDialog').close();if($('#dateDialog').open)$('#dateDialog').close();if($('#npcDialog').open)$('#npcDialog').close();if($('#memoryDialog').open)$('#memoryDialog').close();if($('#mailDialog').open)$('#mailDialog').close();if($('#graphicsDialog').open)$('#graphicsDialog').close();if($('#mapDialog').open)$('#mapDialog').close();if($('#modal').open)$('#modal').close();if($('#lifeDialog').open)$('#lifeDialog').close();if(inv.kind==='leave')dialog.show();else dialog.showModal();}
  const seconds=Math.max(0,Math.ceil(inv.until-now())), own=inv.by===id, ready=inv.phase==='ready', pending=inv.phase==='pending', countdown=inv.phase==='countdown';
  $('#inviteTitle').textContent=countdown?`远征即将开始 · ${seconds}`:ready?'远征准备':inviteNames[inv.kind]||'双人邀请';
  $('#inviteText').textContent=pending?(own?`等待伙伴确认 · ${seconds} 秒`:`${inv.name} 邀请你${inviteNames[inv.kind]} · ${seconds} 秒`):ready?`选择职业，双方准备后开始 · ${seconds} 秒`:'双方已准备，准备出发！';
  if(inv.destination)$('#inviteText').textContent+=' · 目的地 '+placeName(inv.destination);
  if(inv.route&&inv.route!=='standard')$('#inviteText').textContent+=' · '+(expeditionModes[inv.route]?.[0]||'远征');
  if(inv.difficulty)$('#inviteText').textContent+=` · ${inv.route==='trial'?'三首领':inv.route==='endless'?'持续怪潮':'四室探索'} / ${({casual:'休闲',normal:'普通',hard:'困难'}[inv.difficulty]||'普通')}`;
  $('#inviteProgress i').style.width=`${Math.max(0,Math.min(100,seconds/(pending?15:ready?60:3)*100))}%`;
  $('#roleSelect').hidden=!ready; if(document.activeElement!==$('#roleChoice'))$('#roleChoice').value=inv.roles[String(id)];
  $('#readyStatus').hidden=!ready;$('#readyStatus').textContent=Object.entries(inv.ready).map(([slot,ok])=>`${Number(slot)===id?'你':'伙伴'} · ${roles[inv.roles[slot]]?.name} · ${ok?'已准备':'未准备'}`).join('　');
  $('#inviteAccept').hidden=!pending||own;$('#inviteReject').hidden=!pending||own;$('#inviteCancel').hidden=pending&&!own;$('#inviteReady').hidden=!ready;$('#inviteReady').textContent=inv.ready[String(id)]?'取消准备':'确认准备';
}
function inviteCommand(type,extra={}){if(state?.invite)send({type,id:state.invite.id,...extra});}
$('#inviteDialog').addEventListener('cancel',e=>e.preventDefault());
$('#inviteAccept').onclick=()=>inviteCommand('invite_accept');$('#inviteReject').onclick=()=>inviteCommand('invite_reject');$('#inviteCancel').onclick=()=>inviteCommand('invite_cancel');$('#inviteReady').onclick=()=>inviteCommand('invite_ready');$('#roleChoice').onchange=e=>inviteCommand('invite_role',{role:e.target.value});

$('#bikeOpen').onclick=()=>{resetForDialog();$('#bikeDialog').showModal();};$('#bikeStart').onclick=()=>{if(send({type:'interaction',action:'ride'}))$('#bikeDialog').close();};$('#bikeStop').onclick=()=>{clearTap();stopStick();send({type:'interaction',action:'stop'});};$('#bikeSwap').onclick=()=>{clearTap();stopStick();send({type:'interaction',action:'ride_swap'});};$('#bikeSave').onclick=()=>send({type:'interaction',action:'ride_style',color:$('#bikeColor').value,basket:$('#bikeBasket').checked});
for (const button of all('[data-home]')) button.onclick = () => send({type:'interaction', action:button.dataset.home});
$('#sound').setAttribute('aria-pressed', String(sound));
$('#sound').onclick = () => {
  sound = !sound;
  if (!sound) for (const clip of audio.values()) clip.pause();
  updateAmbientAudio();updateMusic();if(sound)unlockMusic();
  localStorage.setItem('banyu-sound', sound ? 'on' : 'off');
  $('#sound').setAttribute('aria-pressed', String(sound));
};

const slotNames={weapon:'武器',armor:'防具',charm:'饰品'}, rarityNames={common:'普通',rare:'稀有',epic:'史诗'}, statNames={attack:'攻击',hp:'生命',heal:'治疗'};
const talentOptions={vanguard:[['assault','破阵 · 攻击+5'],['guardian','铁壁 · 生命+22']],ranger:[['marksman','鹰眼 · 攻击+5'],['scout','巡风 · 生命+16']],arcanist:[['flame','烈焰 · 攻击+6'],['frost','霜甲 · 生命+18']],support:[['mercy','慈悲 · 治疗+8'],['inspire','战歌 · 攻击+5']]};
const gearSets=[['遗迹',['遗迹兵器','遗迹护甲','遗迹护符'],'攻击+3','生命+12'],['星旅',['晨星兵器','旅人护甲','星辉护符'],'生命+12','治疗+5'],['海潮',['海滨锻刃','潮纹护甲','海晶护符'],'治疗+4','攻击+3']];
function itemText(item){return `${rarityNames[item.rarity]} ${item.name} · ${slotNames[item.slot]} · ${gearSets.find(s=>s[1].includes(item.name))?.[0]||'散件'} · ${Object.entries(item.stats).map(([k,v])=>`${statNames[k]}+${v}`).join('、')}`;}
let lastEquipment='';
function renderEquipment(w,disabled){
 const pr=w.adventureProfiles?.[String(id)]||{items:[],equipped:{},talents:{}};const signature=JSON.stringify([id,pr,disabled]);if(signature===lastEquipment)return;lastEquipment=signature;
 $('#equipmentSummary').textContent=`${pr.items.length}/24 件 · `+Object.entries(slotNames).map(([key,label])=>`${label}：${pr.items.find(i=>i.id===pr.equipped[key])?.name||'空'}`).join(' / ');
 const slots=$('#gearSlots');slots.replaceChildren();for(const [key,name] of Object.entries(slotNames)){const item=pr.items.find(i=>i.id===pr.equipped[key]);const slot=document.createElement('div');slot.className='gear-slot '+(item?.rarity||'empty');const image=document.createElement('img');image.src=`/art/v25/item-${key}.webp`;image.alt='';const label=document.createElement('strong');label.textContent=name;const caption=document.createElement('small');caption.textContent=item?.name||'未装备';slot.append(image,label,caption);slots.append(slot);}
 const setList=$('#equipmentSets');setList.replaceChildren();for(const [name,names,two,three] of gearSets){const count=new Set(pr.items.filter(i=>pr.equipped[i.slot]===i.id&&names.includes(i.name)).map(i=>i.slot)).size;const el=document.createElement('div');el.className='set-row'+(count>=2?' active':'');el.textContent=`${name} ${count}/3 · 2件 ${two}${count>=2?' ✓':''} · 3件 ${three}${count>=3?' ✓':''}`;setList.append(el);}
 const list=$('#equipmentList');list.replaceChildren();
 const makeButton=(text,fn)=>{const b=document.createElement('button');b.type='button';b.textContent=text;b.disabled=disabled;b.onclick=fn;return b;};
 for(const item of pr.items){const row=document.createElement('div');row.className='loot-row '+item.rarity;const title=document.createElement('span');title.textContent=itemText(item);const equipped=pr.equipped[item.slot]===item.id;const actions=document.createElement('div');actions.append(makeButton(equipped?'卸下':'穿戴',()=>send({type:equipped?'combat_unequip':'combat_equip',item:item.id})));if(!equipped)actions.append(makeButton('分解',()=>{confirmGame('确认分解 '+item.name+'？',()=>send({type:'combat_salvage',item:item.id}));}));const icon=document.createElement('img');icon.src=`/art/v25/item-${item.slot}.webp`;icon.alt='';row.append(icon,title,actions);list.append(row);}
 if(!pr.items.length)list.textContent='完成四室远征即可获得个人装备。';
 const talents=$('#talentList');talents.replaceChildren();for(const [role,options] of Object.entries(talentOptions)){const row=document.createElement('div');row.className='talent-row';const title=document.createElement('span');title.textContent=roles[role].name;row.append(title);for(const [key,label] of options){const b=makeButton(label,()=>send({type:'combat_talent',role,talent:key}));b.setAttribute('aria-pressed',String(pr.talents[role]===key));row.append(b);}talents.append(row);}
}

// Shared living UI. All mutations are validated by the server.
const islandNames={fern:'蕨语岛',amber:'琥珀湾',moon:'月影礁'};const fishNames={silver:'银鳞鱼',coral:'珊瑚鲈',star:'星光鳐'};function exploreSend(action,extra={}){send({type:'exploration',action,...extra});}
const farmPlots=[[420,400],[540,400],[660,400],[420,470],[540,470],[660,470]];const cropNames={herb:'香草',tomato:'番茄',wheat:'小麦'};const forgeRecipes={weapon:['海滨锻刃',18,5,'攻击 +6'],armor:['潮纹护甲',18,5,'生命 +12'],charm:['海晶护符',16,4,'治疗 +6']};
function townSend(action,extra={}){send({type:'town',action,...extra});}
const lifeFurniture={rug:['地毯',3,1],sofa:['沙发',3,1],plant:['绿植',3,1],bed:['床铺',3,1],table:['餐桌',3,1],lamp:['台灯',3,1],hearth:['遗迹壁炉',12,3],bookshelf:['藏书柜',8,2],doublebed:['双人床',8,3],nightstand:['床头柜',3,1],dresser:['梳妆台',6,2],sideboard:['餐边柜',6,2]};
const hearthRecipes60={fish_stew:['海鲜汤','鲜鱼1 · 香草1'],herb_salad:['香草沙拉','香草2'],garden_stew:['田园炖菜','番茄1 · 香草1'],wheat_bread:['麦香面包','小麦2'],tea:['暖暖花茶','免费'],toast:['烤麦香吐司','小麦1'],coffee:['暖香咖啡','免费'],cookie:['麦香小饼干','小麦1']};
const hearthSteps60=['wash','cut','cook'],hearthStepNames60=['准备食材','切配','烹饪'];
let hearthTab60='food';
function hearthSend60(action,extra={}){send({type:'hearth60',action,revision:state.world.hearth60?.revision||0,...extra});}
let designDraft=null;
let lifeMode='',lifeSlot=0,lifeSignature='',lifeMove=null;let yardPick=0,yardType='bed',yardFlower='rose';const yardItems={bed:'花坛',path:'石板小径',fence:'花木围栏',bench:'双人长椅',swing:'双人秋千',lamp:'庭院灯',shell:'贝壳纪念摆件',stone:'圆石纪念摆件'},yardSeasons={spring:'春日花信',summer:'夏日绿荫',autumn:'秋日暖阳',winter:'冬日静雪'};
function nearLife(x,y,r=85){const p=me();return !!p&&Math.hypot(p.x-x,p.y-y)<=r;}
function lifeSend(action,extra={}){send({type:'life',action,...extra});}
function openLife(mode,selectedSlot=null){if(!connected||state?.combat||state?.invite)return;resetForDialog();lifeMode=mode;if(mode==='yard60'&&Number.isInteger(selectedSlot)){const f=state.world.yard60?.pieces.find(q=>q.id===selectedSlot);if(f)yardPick=f.cell;}lifeSignature='';lifeMove=null;designDraft=null;const p=me();if(mode==='farm'&&p)lifeSlot=farmPlots.map(([x,y],i)=>[i,Math.hypot(p.x-x,p.y-y)]).sort((a,b)=>a[1]-b[1])[0][0];if(mode==='furniture'&&p){lifeSlot=interiorSlots.map(([x,y],i)=>[i,Math.hypot(p.x-x,p.y-y)]).sort((a,b)=>a[1]-b[1])[0][0];}if(Number.isInteger(selectedSlot))lifeSlot=selectedSlot;$('#lifeDialog').showModal();renderLife();}
function fishUIClock(f,t){return !f?'idle':t>f.expires?'expired':f.phase==='wait'?(t>=f.bite?'bite':'wait'):(t-f.last>=.65?'ready':'cooldown');}
const flower55Names={daisy:'雏菊',rose:'玫瑰',lavender:'薰衣草',tulip:'郁金香',sunflower:'向日葵',hydrangea:'绣球',blush:'蜜桃玫瑰',moon:'月光绣球'};
const flower55Times={daisy:'2分钟',rose:'2分钟',lavender:'2分钟',tulip:'15分钟',sunflower:'2小时',hydrangea:'8小时',blush:'1天',moon:'2天'};
const flower55Parents={blush:['rose','tulip'],moon:['lavender','hydrangea']};
let petPick60=0,petAdopt60='dog',petNameDraft60='',petAdoptName60='';
const petSpecies60={cat:'小猫',dog:'小狗',rabbit:'小兔',fox:'小狐狸'},petModes60={rest:'休息',sun:'晒太阳',play:'玩耍',follow:'跟随',wander:'散步',greet:'迎接',social:'一起玩'};
function petNear60(v){return !!v&&v.scene===me()?.scene&&nearLife(v.x,v.y,95);}
let flower55Choice='daisy',flower55Tab='plant',flower55Message='';
function flower55Time(sec){sec=Math.max(0,Math.ceil(sec));return sec>=86400?`${Math.floor(sec/86400)}天 ${Math.floor(sec%86400/3600)}小时`:sec>=3600?`${Math.floor(sec/3600)}小时 ${Math.ceil(sec%3600/60)}分钟`:sec>=60?`${Math.floor(sec/60)}分 ${sec%60}秒`:`${sec}秒`;}
function renderLife(){
 if(!state)return;if(lifeMode==='pets60'&&document.activeElement?.classList.contains('pets60-name'))return;const w=state.world,d=w.life||{},p=me();const td=w.town||{};if(lifeMode==='garden44'||lifeMode==='yard60')for(const el of document.querySelectorAll('[data-flower-ready]'))el.textContent='还需 '+flower55Time(Number(el.dataset.flowerReady)-now());const sig=JSON.stringify([lifeMode,lifeMode==='hearth60'?[w.hearth60,hearthTab60,hearthPresenceR02(state,id),(p?.scene==='interior'?w.interior||[]:w.house60?.rooms?.[p?.scene]?.furniture||[]).map(f=>hearthSeatR02(state,id,f)),nearLife(805,240,95),p?.lifePose?.kind,p?.lifePose?.slot,(p?.scene==='interior'?w.interior||[]:w.house60?.rooms?.[p?.scene]?.furniture||[]).map(f=>nearLife(...furniturePos(f),100)),state.navigation?.busy,state.bond?.mode,state.atmosphere?.weather]:null,lifeMode==='pets60'?[w.pets60,petPick60,(state.atmosphere?.pets60||[]).map(v=>[v.id,v.scene,v.mode,v.follow,petNear60(v)]),(w.pets60?.pets||[]).map(f=>f.last+20<=now()),state.navigation?.busy,state.bond?.mode]:null,lifeSlot,lifeMove,lifeMode==='kitchen'?state.coastfarm?.animals:null,w.interior,w.home53,w.house60,w.decor60,lifeMode==='yard60'?[w.yard60,yardPick,yardType,yardFlower,p?.x,p?.y,p?.lifePose?.yardId,(w.yard60?.pieces||[]).map(f=>f.flower?.ready<=now())]:null,lifeMode==='house60'?[state.players.map(q=>[q.id,q.scene]),state.navigation?.busy,state.bond?.mode]:null,designDraft,lifeMode==='welcome53'?[state.homecoming,state.players.some(q=>q.id!==id),!!state.bond,!!state.navigation?.busy,w.plants,w.mail42,(w.plants||[]).map(t=>t<=now()),Object.values(w.home44?.flowers||{}).map(f=>f.ready<=now()),p?.scene,nearLife(650,505,85)]:null,d,w.coins,w.materials,connected,p?.scene,td,w.exploration,state.exploration,w.home44,w.garden55,lifeMode==='garden44'?[flower55Tab,flower55Choice,p?.x,p?.y,Object.values(w.home44?.flowers||{}).map(f=>f.ready<=now())]:null,lifeMode==='journal'?w.memory47:null,lifeMode==='pet'?[petNear54(),petHome54(),(w.exploration?.pet54?.search?.ready||Infinity)<=now(),(d.pet_at||0)<=now()]:null,lifeMode==='ecology'?[state.atmosphere?.ecology,w.ecology48,Math.floor(state.now||0),p?.x,p?.y,(state.atmosphere?.npcs||[]).map(n=>[n.id,n.scene===p?.scene&&nearLife(n.x,n.y,85)])]:null,lifeMode==='fish'?fishUIClock(state.exploration?.fishing?.[String(id)],now()):(['farm','event'].includes(lifeMode)||lifeMode==='garden44'&&flower55Tab==='tree')?Math.floor(now()):0]);if(sig===lifeSignature)return;lifeSignature=sig;
 const body=$('#lifeBody');body.replaceChildren();$('#lifeTitle').textContent={ecology:'自然图鉴与居民委托',garden44:soloPlay()?'花开有时 · 我的花园':'花开有时 · 共同花园',furniture:'共同家园 · 家具工坊',layout53:'属于我们的家 · '+placeName(p?.scene)+'布置',house60:soloPlay()?'我的小屋 · 住宅总览':'我们的新家 · 住宅总览',yard60:'四季小院 · 共同布置',welcome53:'欢迎回家',kitchen:'小屋厨房',pet:'共同宠物',pets60:'家里的小伙伴',hearth60:'人间烟火 · 我们的日常',merchant:'海滨商人',farm:'共同农场',forge:'铁匠工坊',market:'海滨集市',journal:soloPlay()?'个人旅行手账':'双人旅行手账',fish:'双人海钓',event:'小镇世界事件'}[lifeMode];
 const hint=$('#lifeHint');hint.textContent=`共享金币 ${w.coins} · 材料 ${w.materials} · 鲜鱼 ${d.fish||0} · 香草 ${d.herbs||0}`;
 function text(str){const v=document.createElement('p');v.textContent=str;body.append(v);return v;}
 function button(label,fn,disabled=false){const b=document.createElement('button');b.type='button';b.textContent=label;b.disabled=disabled||!connected||!!state.invite;b.onclick=fn;return b;}
 function row(...children){const el=document.createElement('div');el.className='life-row';el.append(...children);body.append(el);}
 if(lifeMode==='hearth60'){
  const s=p?.scene,house=['interior','kitchen60','bedroom'].includes(s),kitchen=['interior','kitchen60'].includes(s),store=w.hearth60||{drafts:{},ready:{}},draft=store.drafts?.[s],ready=store.ready?.[s],fs=s==='interior'?w.interior||[]:w.house60?.rooms?.[s]?.furniture||[],tables=fs.filter(f=>f.item==='table'),seats=fs.filter(f=>['sofa','bed','doublebed'].includes(f.item)),busy=wardrobeBusy60(),counter=kitchen&&nearLife(805,240,95);
  hint.textContent='一屋，两人，三餐，四季。料理为生活体验，不增加战斗收益，也没有过期时间。';
  const tabs=document.createElement('div');tabs.className='hearth60-tabs';for(const [key,title] of [['food','一起做饭'],['table','餐桌时光'],['rest','闲暇与晚安']]){const b=button(title,()=>{hearthTab60=key;lifeSignature='';renderLife();});b.setAttribute('aria-pressed',String(hearthTab60===key));tabs.append(b);}body.append(tabs);
  if(!house){text('回到客厅、厨房或卧室，就能开始日常生活。');row(button('回到共同客厅',()=>{$('#lifeDialog').close();setNavigation('interior');}));return;}
  const presence=hearthPresenceR02(state,id);if(presence){const card=document.createElement('p');card.className='hearth60-presence';card.textContent=presence.text;body.append(card);}
  if(hearthTab60==='food'){
   text(`食材：鲜鱼 ${d.fish||0} · 香草 ${d.herbs||0} · 番茄 ${td.tomatoes||0} · 小麦 ${td.wheat||0}。${counter?'已在厨房工作台附近':'请靠近厨房工作台'}`);
   if(ready){text('已经做好：'+hearthRecipes60[ready.recipe][0]+'，等待端上餐桌。');row(button('去餐桌时光',()=>{hearthTab60='table';lifeSignature='';renderLife();}),button('收起待端料理',()=>{confirmGame('收起料理？不会返还食材。',()=>hearthSend60('discard',{confirm:true}));},busy||!counter));}
   else if(draft){text('正在准备 '+hearthRecipes60[draft.recipe][0]+' · '+hearthRecipes60[draft.recipe][1]);const steps=document.createElement('div');steps.className='hearth60-steps';for(let i=0;i<3;i++){const b=button((i<draft.step?'✓ ':i===draft.step?'→ ':'')+(['tea','coffee'].includes(draft.recipe)?['准备杯具','备好饮品','冲泡热饮'][i]:hearthStepNames60[i]),()=>hearthSend60('step',{step:hearthSteps60[i]}),busy||!counter||i!==draft.step);steps.append(b);}body.append(steps);text('两人均可继续下一步；只有最后烹饪成功才消耗食材。');row(button('取消准备',()=>hearthSend60('cancel'),busy||!counter));}
   else {const grid=document.createElement('div');grid.className='hearth60-recipes';for(const [key,[label,needs]] of Object.entries(hearthRecipes60)){const b=button('',()=>hearthSend60('start',{recipe:key}),busy||!counter),img=document.createElement('img'),name=document.createElement('strong'),small=document.createElement('small');img.src=`/art/v25/v60a6-${key}.webp`;img.alt='';name.textContent=label;small.textContent=needs;b.append(img,name,small);grid.append(b);}body.append(grid);}
   row(button('远征餐盒（旧玩法）',()=>{lifeMode='kitchen';lifeSignature='';renderLife();},!kitchen));
  }else if(hearthTab60==='table'){
   text(ready?'待端料理：'+hearthRecipes60[ready.recipe][0]:'在厨房准备料理，再端到本房间的餐桌。');if(!tables.length)text('本房间暂无餐桌，可先通过全屋布置添加。');
   for(const f of tables){const q=f.supper60,close=nearLife(...furniturePos(f),100),box=document.createElement('section');box.className='hearth60-card';const title=document.createElement('strong');title.textContent=`餐桌 ${f.slot+1} · ${close?'在附近':'请靠近'}`;box.append(title);const seated=hearthSeatR02(state,id,f);if(seated){const note=document.createElement('p');note.className='hearth60-peer';note.textContent=seated;box.append(note);}if(q){const img=document.createElement('img');img.src=`/art/v25/v60a6-${q.recipe}.webp`;img.alt='';box.append(img);const info=document.createElement('p');info.textContent=hearthRecipes60[q.recipe][0]+` · ${q.eaten.includes(id)?'你已享用':'留有你的一份'} · ${q.eaten.length}/${soloPlay()?1:2} 已用餐`;box.append(info);const portion=hearthPortionR02(state,id,q);if(portion){const note=document.createElement('p');note.className='hearth60-peer';note.textContent=portion;box.append(note);}box.append(button('享用我的一份',()=>{hearthSend60('eat',{slot:f.slot});},busy||!close||q.eaten.includes(id)),button('收拾剩余料理',()=>{confirmGame('收拾剩余料理？不会返还食材。',()=>hearthSend60('clear',{slot:f.slot,confirm:true}));},busy||!close));}else box.append(button('端上餐桌',()=>hearthSend60('serve',{slot:f.slot}),busy||!close||!ready));body.append(box);}
  }else{
   text('在沙发上读书或听雨，在床边道一声晚安。没有奖励、时间限制或强制同步。');if(!seats.length)text('本房间暂无沙发或床铺。');for(const f of seats){const close=nearLife(...furniturePos(f),100),seated=hearthSeatR02(state,id,f);if(seated){const note=text(`${lifeFurniture[f.item][0]} ${f.slot+1} · ${seated}`);note.className='hearth60-peer';}row(button(`${lifeFurniture[f.item][0]} · 阅读`,()=>{hearthSend60('read',{slot:f.slot});},busy||!close),button(state.atmosphere?.weather==='rain'?'听窗外的雨':'静静休息',()=>hearthSend60('rain',{slot:f.slot}),busy||!close),...(['bed','doublebed'].includes(f.item)?[button('晚安休息',()=>hearthSend60('sleep',{slot:f.slot}),busy||!close)]:[]));}
  }
  if(p?.lifePose)row(button('起身 / 结束动作',()=>hearthSend60('leave'),busy));
 }else if(lifeMode==='pets60'){
  const store=w.pets60||{revision:0,pets:[]},pets=store.pets,live=state.atmosphere?.pets60||[],home=p?.scene==='interior',busy=!!state.navigation?.busy||!!state.bond,act=(action,extra={})=>send({type:'pets60',action,revision:store.revision,...extra});
  hint.textContent='每只小伙伴都有自己的生活与回忆 · 无饥饿、无离线惩罚 · 最多三只。';
  const cards=document.createElement('div');cards.className='pets60-cards';body.append(cards);
  const list=[{id:0,name:d.pet_name||'小橘',species:w.exploration?.pet_species||'cat',affection:d.pet_affection||0},...pets];
  for(const f of list){const b=button('',()=>{petPick60=f.id;petNameDraft60='';lifeSignature='';renderLife();});b.dataset.pet60=f.id;b.setAttribute('aria-pressed',String(petPick60===f.id));const im=document.createElement('img');im.src=f.accessory&&f.accessory!=='classic'?`/art/v25/v58-pet-${f.accessory}-${f.species}.webp`:`/art/v25/v54-pet-${f.species}.webp`;im.alt='';const v=f.id===0?state.atmosphere?.pet:live.find(v=>v.id===f.id);const label=document.createElement('span');label.textContent=f.name+' · '+petSpecies60[f.species];const small=document.createElement('small');small.textContent=(v?placeName(v.scene)+' · '+(petModes60[v.mode]||''):'在家休息')+(f.gift?' · ♡':'');b.append(im,label,small);cards.append(b);}
  const panel=document.createElement('div');panel.className='pet54-panel pets60-detail';body.append(panel);const left=document.createElement('section'),right=document.createElement('section');panel.append(left,right);
  const line=(root,s,tag='p')=>{const el=document.createElement(tag);el.textContent=s;root.append(el);return el;};
  const group=(root,...els)=>{const el=document.createElement('div');el.className='life-row';el.append(...els);root.append(el);};
  const select=(entries,val)=>{const el=document.createElement('select');for(const [k,n] of Object.entries(entries)){const o=document.createElement('option');o.value=k;o.textContent=n;el.append(o);}el.value=val;return el;};
  const nameInput=(value,change)=>{const el=document.createElement('input');el.maxLength=12;el.className='pets60-name';el.placeholder='给它起个名字';el.value=value;el.oninput=()=>change(el.value);return el;};
  const f=pets.find(q=>q.id===petPick60),v=live.find(q=>q.id===petPick60);
  if(f){const near=petNear60(v),setting=home||near,call=(action,extra={})=>act(action,{id:f.id,...extra});line(left,f.name+' · '+petSpecies60[f.species],'h3');line(left,'共同陪伴 '+f.affection+' 次 · 玩耍 '+f.plays+' 次');const prog=document.createElement('progress');prog.max=f.affection<3?3:f.affection<10?10:30;prog.value=f.affection;left.append(prog);
   group(left,button('摸摸',()=>call('touch'),busy||!near||f.last+20>now()),button('一起玩',()=>call('play'),busy||!near||f.last+20>now()),button(v?.follow===id?'自由活动':'跟随我',()=>call('follow'),busy||!near||v?.follow!=null&&v.follow!==id));
   if(v&&!near)group(left,button('去看看它',()=>{$('#lifeDialog').close();setNavigation(v.scene===p.scene?{scene:v.scene,point:[v.x,v.y],radius:70,label:f.name}:v.scene);},busy));
   if(f.gift)group(left,button('打开小心意',()=>call('gift'),busy||!near));line(left,'陪伴纪念：'+(f.milestones.map(m=>m.count+'次').join(' · ')||'慢慢积累'));line(left,'小收藏：'+(Object.entries(f.finds).map(([k,n])=>({shell:'贝壳',flower:'野花',leaf:'四叶草',stone:'圆石'}[k]+' ×'+n)).join(' · ')||'还没有'));
   line(right,'专属装扮与小窝','h3');const name=nameInput(petNameDraft60||f.name,x=>petNameDraft60=x);group(right,name,button('改名',()=>{call('name',{value:name.value});petNameDraft60='';},busy||!setting));
   for(const [field,label,choices] of [['personality','性格',{gentle:'温柔',playful:'活泼',curious:'好奇',quiet:'安静'}],['nest','小窝',{mint:'薄荷',rose:'蔷薇',sand:'暖阳'}],['accessory','领巾',{classic:'不佩戴',lavender:'紫藤',honey:'暖杏',...(w.collection58?.owned?.pet_rose?{rose:'莓果'}:{}),...(w.collection58?.owned?.pet_ocean?{ocean:'海盐'}:{})}]]){const tag=document.createElement('span');tag.textContent=label;const el=select(choices,f[field]);el.disabled=busy||!setting;el.onchange=()=>call(field,{value:el.value});group(right,tag,el);}
  }else{line(left,'最早的小伙伴','h3');line(left,'原有名字、成长、寻宝与收藏都完整保留。');group(left,button('查看原有宠物档案',()=>{lifeMode='pet';lifeSignature='';renderLife();}));}
  if(!f||pets.length<2)line(right,'欢迎新的小伙伴','h3');line(right,'小家已有 '+(pets.length+1)+' / 3 位伙伴。');if(pets.length<2){const species=select(Object.fromEntries(Object.entries(petSpecies60).filter(([k])=>k!=='fox'||Object.keys(w.exploration?.islands||{}).length)),petAdopt60);species.onchange=()=>petAdopt60=species.value;const name=nameInput(petAdoptName60,x=>petAdoptName60=x);group(right,species);group(right,name,button('领养',()=>{act('adopt',{species:species.value,name:name.value});petAdoptName60='';},busy||!home));if(!home)group(right,button('回客厅领养',()=>{$('#lifeDialog').close();setNavigation('interior');}));}else if(!f)line(right,'小家已经很热闹啦。');if(!f||pets.length<2)line(right,'新伙伴会在已建好的房间和小院自由活动，夜间回屋休息，偶尔带回一份心意。');return;
 }
 if(lifeMode==='yard60'){
  const yard=w.yard60||{revision:0,pieces:[],season:'spring'},pieces=yard.pieces,here=p?.scene==='yard60',busy=!!state.navigation?.busy||!!state.bond;
  const act=(action,extra={})=>send({type:'yard60',action,revision:yard.revision,...extra});
  hint.textContent='小院装饰免费，花朵按现实时间生长，成熟不会枯萎。景观可随时切换。';
  if(!here){row(button('前往四季小院',()=>{$('#lifeDialog').close();setNavigation('yard60');}));return;}
  const panel=document.createElement('div');panel.className='yard60-panel';body.append(panel);const left=document.createElement('section'),right=document.createElement('section');panel.append(left,right);
  const line=(root,s,tag='p')=>{const e=document.createElement(tag);e.textContent=s;root.append(e);return e;};
  line(left,'景观 · 自由选择','h3');const seasons=document.createElement('div');seasons.className='life-row';left.append(seasons);for(const [k,n] of Object.entries(yardSeasons))seasons.append(button(n,()=>act('season',{season:k}),busy||yard.season===k));
  const grid=document.createElement('div');grid.className='yard60-grid';left.append(grid);for(let cell=0;cell<12;cell++){const f=pieces.find(q=>q.cell===cell),b=button(f?yardItems[f.item]:'空地',()=>{yardPick=cell;lifeSignature='';renderLife();});b.dataset.cell=cell;b.dataset.selected=String(cell===yardPick);if(f){const im=document.createElement('img');im.src=`/art/v25/v60a3-${f.item}.webp`;im.alt='';b.prepend(im);}if(f?.flower){const small=document.createElement('small');small.textContent=f.flower.ready<=now()?'已盛开':'生长中';b.append(small);}grid.append(b);}
  line(left,'小径与四周通道始终保留，点击格子选择位置。');
  const f=pieces.find(q=>q.cell===yardPick),xy=cell=>[[340,470,730,860][cell%4],[235,315,395][Math.floor(cell/4)]];
  const select=(root,entries,val,change)=>{const e=document.createElement('select');for(const [k,n] of entries){const o=document.createElement('option');o.value=k;o.textContent=n;e.append(o);}e.value=String(val);e.onchange=()=>change(e.value);root.append(e);return e;};
  const near=f&&nearLife(...xy(f.cell),85);line(right,f?yardItems[f.item]:'空地 · 新装饰','h3');
  if(!f){select(right,Object.entries(yardItems),yardType,v=>{yardType=v;});right.append(button('摆放装饰',()=>act('place',{cell:yardPick,item:yardType}),busy));}
  else {const empty=Array.from({length:12},(_,i)=>i).filter(c=>!pieces.some(q=>q.cell===c));if(empty.length){const dest=select(right,empty.map(i=>[i,'空地 '+(i+1)]),empty[0],()=>{});right.append(button('移动到空地',()=>act('move',{id:f.id,cell:Number(dest.value)}),busy));}right.append(button('收起装饰',()=>act('remove',{id:f.id}),busy||!!f.flower));
   if(['bed','bench','swing'].includes(f.item)){right.append(button('走近这里',()=>{$('#lifeDialog').close();const [x,y]=xy(f.cell);setNavigation({scene:'yard60',point:[x,y+50],radius:25,label:yardItems[f.item]});}));}
   if(f.item==='bed'){if(f.flower){line(right,flower55Names[f.flower.kind]);const status=line(right,f.flower.ready<=now()?'已经盛开':'还需 '+flower55Time(f.flower.ready-now()));if(f.flower.ready>now())status.dataset.flowerReady=f.flower.ready;right.append(button('采摘2枝',()=>act('harvest',{id:f.id}),busy||!near||f.flower.ready>now()),button('清理花坛',()=>act('clear',{id:f.id}),busy||!near));}else{const kinds=Object.entries(flower55Names).filter(([k])=>!['blush','moon'].includes(k)||w.garden55?.unlocked?.includes(k));if(!kinds.some(([k])=>k===yardFlower))yardFlower='rose';select(right,kinds,yardFlower,v=>{yardFlower=v;});right.append(button('免费种花',()=>act('plant',{id:f.id,flower:yardFlower}),busy||!near));}}
   if(['bench','swing'].includes(f.item))right.append(button('坐下赏景',()=>{act('seat',{id:f.id});$('#lifeDialog').close();},busy||!near||!!p.lifePose?.yardId));
  }
  line(right,'花材与原有花园共享，首次采摘进入共同收藏图鉴。');const feedback=line(right,'');feedback.id='yard60Feedback';
 }else if(lifeMode==='house60'){
  const d=w.house60||{revision:0,rooms:{}},rooms=d.rooms||{},here=p?.scene,partner=state.players.find(q=>q.id!==id),busy=!!state.navigation?.busy||!!state.bond;
  hint.textContent='慢慢把小屋变成我们喜欢的样子。扩建免费，无时间限制。';
  const cards=document.createElement('div');cards.className='house60-cards';body.append(cards);
  for(const [key,name,desc] of [['interior','共同客厅','原来的小屋，收藏、留言、宠物都在这里。'],['bedroom','温馨卧室','一张床、一盏灯，从属于我们的卧室开始。'],['kitchen60','共同厨房','独立做饭、吃饭、布置餐桌的生活空间。']]){
   const open=key==='interior'||!!rooms[key],card=document.createElement('article');card.className='house60-card';card.dataset.room=key;const h=document.createElement('h3');h.textContent=name;card.append(h);const detail=document.createElement('p');detail.textContent=desc;card.append(detail);const status=document.createElement('small');status.textContent=open?`${here===key?'你在这里 · ':''}${partner?.scene===key?'伙伴在这里 · ':''}${(key==='interior'?w.interior:rooms[key]?.furniture)?.length||0} 件家具`:'尚未扩建';card.append(status);
   if(open){card.append(button(here===key?'布置房间':'前往'+name,()=>{if(here===key){lifeMode='layout53';designDraft=null;lifeSignature='';renderLife();}else{$('#lifeDialog').close();setNavigation(key);}},busy));}
   else card.append(button('免费扩建'+name,()=>send({type:'house60',action:'expand',room:key,revision:d.revision}),busy||here!=='interior'||(key==='kitchen60'&&!rooms.bedroom)));
   cards.append(card);
  }
  if(here!=='interior'&&(!rooms.bedroom||!rooms.kitchen60))row(button('回客厅扩建',()=>{$('#lifeDialog').close();setNavigation('interior');},busy));
  text('走到房门进入，不传送另一位旅人。新房间各自独立装修。');const feedback=text('');feedback.id='house60Feedback';
 }else if(lifeMode==='welcome53'){
  const hc=state.homecoming||{},pending=hc.pending||[],gift=hc.gift,flowers=Object.values(w.home44?.flowers||{}),ripe=(w.plants||[]).filter(v=>v<=now()).length+flowers.filter(v=>v.ready<=now()).length,unread=(w.mail42||[]).filter(v=>v.to===id&&!v.read).length;
  hint.textContent='不必完成任何事。这里仅展示尚未查看的真实变化和已留下的心意。';
  const panel=document.createElement('div');panel.className='home56-panel';body.append(panel);
  const left=document.createElement('section'),right=document.createElement('section');panel.append(left,right);
  const line=(parent,value,tag='p')=>{const el=document.createElement(tag);el.textContent=value;parent.append(el);return el;};
  const add=(parent,label,fn,disabled=false)=>{const el=button(label,fn,disabled);parent.append(el);return el;};
  const act=(action,extra={})=>send({type:'homecoming',action,...extra});
  const near=p?.scene==='interior'&&nearLife(650,505,85)&&!state.navigation?.busy&&!state.bond;
  const greeting=document.createElement('div');greeting.className='home56-greeting';greeting.textContent=homecomingGreetingR02(state,id)||'随时回来看看，按自己的节奏生活。';panel.prepend(greeting);
  line(left,'家的新消息 · '+pending.length,'h3');
  const feed=document.createElement('div');feed.className='home56-feed';left.append(feed);
  for(const item of [...pending].reverse()){const card=document.createElement('article');card.className='home56-entry';line(card,({flower:'🌷',pet:'🐾',home:'🏡',mail:'💌',gift:'🎁',collection:'✨',together:'♡'})[item.kind]+' '+item.title,'strong');line(card,new Date(item.at*1000).toLocaleString('zh-CN',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'}),'small');add(card,'看过了',()=>act('ack',{ids:[item.id]}));feed.append(card);}
  if(!pending.length)line(feed,'暂时没有新的消息。坐坐、看看花，或者去喜欢的地方走走。');
  if(pending.length)add(left,'本次都看过了',()=>act('ack',{ids:pending.map(v=>v.id)}));
  line(left,`花园成熟 ${ripe} 处`+(soloPlay()?'':` · 信箱未读 ${unread} 封`));const search=w.exploration?.pet54?.search;if(search)line(left,search.ready<=now()?'宠物的小惊喜已准备好':'小伙伴正在寻找小物件');
  const links=document.createElement('div');links.className='life-row';left.append(links);
  add(links,'花园',()=>{lifeMode='garden44';lifeSignature='';renderLife();},!['home','interior'].includes(p?.scene));add(links,'宠物',()=>{lifeMode='pet';lifeSignature='';renderLife();});if(!soloPlay())add(links,'信箱',()=>{$('#lifeDialog').close();$('#mailOpen').click();});
  if(soloPlay()){line(right,'自己的小日子','h3');line(right,'看看花开的样子，记下喜欢的风景，给未来的自己留一封信。');add(right,'个人旅行',()=>{$('#lifeDialog').close();openDates();});add(right,'我的生活手账',()=>{$('#lifeDialog').close();openMemory60();});return;}
  line(right,'小屋心意角','h3');
  if(gift){line(right,'有一份未打开的惊喜，等你亲自拆开。');add(right,'打开惊喜',()=>act('open',{id:gift.id}),!near);}
  if(!near){line(right,'回到小屋入口附近就能打开或留下心意。');if(p?.scene==='home')add(right,'去小屋',()=>{$('#lifeDialog').close();startTap({x:360,y:245},{key:'home',type:'action',label:'进入小屋',point:[360,245],range:85});});}
  if(hc.outgoing)line(right,'你留下的心意正在等伙伴回来。');
  else if(near){const pick=document.createElement('select');pick.setAttribute('aria-label','心意类型');for(const [k,label] of [['note','手写心意卡（免费）'],...Object.entries(flower55Names).filter(([k])=>(w.garden55?.bouquets?.[k]||0)>0).map(([k,v])=>[k,v+'花束'])]){const opt=document.createElement('option');opt.value=k;opt.textContent=label;pick.append(opt);}if(!Array.from(pick.options).some(o=>o.value===home56Kind))home56Kind='note';pick.value=home56Kind;pick.onchange=()=>home56Kind=pick.value;right.append(pick);const input=document.createElement('textarea');input.maxLength=120;input.placeholder='写一句想说的话';input.setAttribute('aria-label','心意留言');input.value=home56Draft;input.oninput=()=>home56Draft=input.value;right.append(input);add(right,'把心意留在小屋',()=>act('leave',{kind:home56Kind,text:home56Draft}));}
  const kept=hc.keepsakes||[];line(right,'收到的心意 · 最近'+kept.length+'份','h3');const archive=document.createElement('div');archive.className='home56-archive';right.append(archive);
  for(const item of [...kept].reverse()){const card=document.createElement('article');card.className='home56-entry home56-keepsake';const art=document.createElement('img');art.src=item.kind==='note'?'/art/v25/v56-envelope.webp':`/art/v25/v55-vase-${item.kind}.webp`;art.alt=item.kind==='note'?'手写心意卡':flower55Names[item.kind]+'花束';card.append(art);line(card,item.name+' · '+(item.kind==='note'?'手写心意卡':flower55Names[item.kind]+'花束'),'strong');line(card,item.text||'一份安静的心意');line(card,new Date(item.at*1000).toLocaleString(),'small');archive.append(card);}if(!kept.length)line(archive,'收到的心意会留在这里。');
 }else if(lifeMode==='ecology'){
  const e=state.atmosphere?.ecology||{},npcs=state.atmosphere?.npcs||[],busy=!!(state.navigation?.busy||state.bond);const act=(action,target)=>send({type:'atmosphere',action,target});
  text('随缘探索 · 不限时，双方共享图鉴和委托。');
  const quests=e.quests||[],npcFor=v=>npcs.find(n=>n.id===v.id),isNear=v=>{const n=npcFor(v);return n&&n.scene===p?.scene&&nearLife(n.x,n.y,85);};
  function questCard(v){const n=npcFor(v),close=isNear(v);text(`${v.npc} · ${v.title} · ${v.status==='done'?'已完成':v.status==='active'?'进行中':'可接受'}：${v.need} · 奖励 ${v.coins}金币${v.materials?' + '+v.materials+'材料':''}`);if(close){text(n.line);row(button('交谈',()=>send({type:'atmosphere',action:'talk',npc:n.id}),busy),...(v.status==='new'?[button('接受委托',()=>act('quest_accept',v.id),busy)]:v.status==='active'?[button('完成委托',()=>act('quest_complete',v.id),busy||!v.ready)]:[]));}else if(v.status!=='done')text('交接：'+placeName(v.scene));}
  const closeQuests=quests.filter(isNear);if(closeQuests.length){text('身边的居民').className='eco-heading';closeQuests.forEach(questCard);}
  const seen=(e.wildlife||[]).filter(v=>v.seen).length;text(`自然图鉴 ${seen}/${(e.wildlife||[]).length}`).className='eco-heading';
  const conditions={always:'全天',day:'清晨、白昼或黄昏',night:'夜晚',rain:'雨天'};
  for(const v of e.wildlife||[]){const label=natureStatus(v);text(`${v.name} · ${placeName(v.scene)} · ${conditions[v.condition]} · ${label}`);if(natureAnimalAction(v)&&p?.scene===v.scene&&nearLife(...v.point,65))row(button(natureActionLabel(v),()=>act('observe',v.id),busy));}
  text('自然资源 · 共享恢复 120 秒').className='eco-heading';for(const v of e.resources||[]){const left=Math.max(0,Math.ceil(v.readyAt-(state.now||0)));text(`${v.name} · ${placeName(v.scene)} · ${left?`恢复中 ${left}秒`:'可采集'} · +${v.amount}`);if(p?.scene===v.scene&&nearLife(...v.point,65))row(button('采集'+v.name,()=>act('gather',v.id),busy||left>0));}
  text(`居民委托 ${quests.filter(v=>v.status==='done').length}/${quests.length}`).className='eco-heading';quests.filter(v=>!isNear(v)).forEach(questCard);
 }else if(lifeMode==='journal'){
  const x=w.exploration||{};text(`陆地秘密 ${state.secrets?.found?.length||0}/${state.secrets?.total||3} · 偶遇 ${state.secrets?.events||0}次`);text(`已发现岛屿 ${Object.keys(x.islands||{}).length}/3 · 鱼类 ${Object.keys(x.fish||{}).length}/3 · 世界事件 ${x.event_count||0}次`);
  for(const [key,label] of Object.entries(islandNames))text(`${label} · ${x.islands?.[key]?.visits||0}次登陆`);
  for(const [key,label] of Object.entries(fishNames))text(`${label} · ${x.fish?.[key]||0}条`);
  const list=document.createElement('div');list.className='travel-entries';for(const entry of (x.journal||[]).slice().reverse()){const item=document.createElement('article');const stamp=document.createElement('small');stamp.textContent=new Date(entry.at*1000).toLocaleString();const title=document.createElement('strong');title.textContent=entry.title;item.append(stamp,title);const pinned=(w.memory47?.notes||[]).some(v=>v.source&&JSON.stringify(v.source)===JSON.stringify(entry));item.append(button(pinned?'已收藏':'收藏到纪念册',()=>send({type:'memory',kind:'notes',action:'pin',source:entry}),pinned||memoryBusy()));list.append(item);}body.append(list);if(!x.journal?.length)text('第一次共同出发，将在这里留下故事。');row(button('打开共同纪念册',()=>{$('#lifeDialog').close();openMemories('notes');},memoryBusy()));
 }else if(lifeMode==='fish'){
  const f=state.exploration?.fishing?.[String(id)],t=now();text('在海钓点停船，两位旅人各自抛竿。');
  if(!f||t>f.expires){text('鱼竿空闲');row(button('抛竿',()=>exploreSend('cast'),!nearLife(710,450,95)));}
  else if(f.phase==='wait'){text(t<f.bite?'等待咬钩…':'鱼漂下沉！立即提竿');row(button('提竿',()=>exploreSend('hook'),t<f.bite),button('收起鱼竿',()=>exploreSend('cancel_fish')));}
  else{for(const [label,value] of [['收线进度',f.progress*25],['鱼线张力',f.tension]]){text(`${label} ${value}%`);const bar=document.createElement('progress');bar.max=100;bar.value=value;body.append(bar);}text('张力达到100%会断线，记得交替放线。');row(button('收线',()=>exploreSend('reel'),t-f.last<.65),button('放线',()=>exploreSend('rest'),t-f.last<.65),button('放弃',()=>exploreSend('cancel_fish')));}
 }else if(lifeMode==='event'){
  const e=state.exploration?.event; if(e){text(e.name+' · 每五分钟随机抽取一次');text(`共同参加奖励 ${e.coins}金币 + ${e.materials}材料`);text(`剩余 ${Math.max(0,Math.ceil(e.until-now()))} 秒`);row(button('一起参加',()=>exploreSend('event'),$('#worldEvent').disabled));}
 }else if(lifeMode==='garden44'){
  const h=w.home44||{},g=w.garden55||{},tree=h.tree||{contributors:[],planted_at:null,watered_by:[]},inside=p?.scene==='interior',near=p?.scene==='home'&&[530,570,610].some(x=>nearLife(x,270));
  const unlocked=k=>!flower55Parents[k]||(g.unlocked||[]).includes(k),stems=k=>g.stems?.[k]||0,bouquets=k=>g.bouquets?.[k]||0;
  hint.textContent='现实时间成长 · 成熟永不枯萎 · 无需签到';
  const tabs=document.createElement('div');tabs.className='flower55-tabs';for(const [key,label] of [['plant','种植与采摘'],['cross','培育与图鉴'],['bouquet','花束与心意'],['tree','纪念树']]){const b=button(label,()=>{flower55Tab=key;lifeSignature='';renderLife();});b.setAttribute('aria-pressed',String(flower55Tab===key));tabs.append(b);}body.append(tabs);
  const cards=document.createElement('div');cards.className='flower55-cards';body.append(cards);
  function card(k,title,desc){const el=document.createElement('section');el.className='flower55-card';if(k){const im=document.createElement('img');im.src=`/art/v25/v55-flower-${k}.webp`;im.alt=flower55Names[k];el.append(im);}const hd=document.createElement('strong');hd.textContent=title;el.append(hd);const sub=document.createElement('small');sub.textContent=desc;el.append(sub);cards.append(el);return el;}
  if(flower55Tab==='plant'){
    const select=document.createElement('select');select.setAttribute('aria-label','花卉品种');for(const k of Object.keys(flower55Names)){const opt=document.createElement('option');opt.value=k;opt.textContent=flower55Names[k]+' · '+flower55Times[k]+(unlocked(k)?'':' · 待培育');opt.disabled=!unlocked(k);select.append(opt);}if(!unlocked(flower55Choice))flower55Choice='daisy';select.value=flower55Choice;select.onchange=()=>{flower55Choice=select.value;lifeSignature='';renderLife();};tabs.append(select);
    for(let i=0;i<3;i++){const f=h.flowers?.[i],close=p?.scene==='home'&&nearLife(530+i*40,270),ripe=f&&f.ready<=now();const el=card(f?.kind||flower55Choice,`${i+1}号 · ${f?flower55Names[f.kind]:'空花圃'}`,f?(ripe?'盛开 · 随时采摘':'还需 '+flower55Time(f.ready-now())):'免费种植 · '+flower55Times[flower55Choice]);if(f){if(!ripe)el.querySelector('small').dataset.flowerReady=f.ready;el.append(button('采摘 2枝',()=>lifeSend('flower_harvest',{bed:i}),!close||!ripe));el.append(button('清理',()=>{confirmGame('清理后这株花将消失，确定吗？',()=>lifeSend('flower_clear',{bed:i}));},!close));}else el.append(button('种下'+flower55Names[flower55Choice],()=>lifeSend('flower_plant',{bed:i,flower:flower55Choice}),!close));}
    text(near?'每株成熟后可采2枝，也可以一直留在花圃观赏。':'请走近共同纪念花园再种植或采摘。');
  }else if(flower55Tab==='cross'){
    for(const k of Object.keys(flower55Names)){const parents=flower55Parents[k],el=card(k,flower55Names[k],`${(g.discovered||[]).includes(k)?'已收录':'尚未采摘'} · 花材 ${stems(k)}枝`);if(parents&&!unlocked(k))el.append(button('培育：'+parents.map(x=>flower55Names[x]).join('+'),()=>lifeSend('flower_cross',{flower:k}),!near||parents.some(x=>stems(x)<1)));else el.append(document.createTextNode('可免费种植 · '+flower55Times[k]));}
    text(`共同图鉴 ${(g.discovered||[]).length}/8 · 亲本各1枝永久解锁新品种，不随机失败。`);
  }else if(flower55Tab==='bouquet'){
    const message=document.createElement('input');message.maxLength=100;message.placeholder='给伙伴的一句话（可选）';message.setAttribute('aria-label','花束留言');message.value=flower55Message;message.oninput=()=>flower55Message=message.value;if(!soloPlay())tabs.append(message);
    for(const k of Object.keys(flower55Names).filter(k=>stems(k)||bouquets(k)||g.display===k)){const el=card(k,flower55Names[k],`花材 ${stems(k)}枝 · 花束 ${bouquets(k)}份${g.display===k?' · 正在陈列':''}`);el.append(button('制作花束',()=>lifeSend('flower_craft',{flower:k}),!(near||inside)||stems(k)<2),button('摆在小屋',()=>lifeSend('flower_show',{flower:k}),!inside||!bouquets(k)||g.display===k),...(soloPlay()?[]:[button('寄给伙伴',()=>lifeSend('flower_gift',{flower:k,text:flower55Message}),!(near||inside)||!bouquets(k))]));}
    if(!cards.children.length)text('采摘两枝同种花材，就能制作第一份花束。');if(g.display)row(button('收起陈列花束',()=>lifeSend('flower_show',{flower:null}),!inside));text('制作消耗2枝，陈列可收起，寄出后伙伴可在信箱查看心意。陈列优先使用餐桌，没有餐桌时放在厨房台面。');
  }else{
    const ready=tree.planted_at!=null&&now()>=tree.planted_at+600-60*tree.watered_by.length;
    text(tree.planted_at==null?`${soloPlay()?'我的纪念树':'共同纪念树'} · ${tree.contributors.length}/${soloPlay()?1:2} 位旅人已准备`:ready?'共同纪念树已长成 · 永远留在家园':`共同纪念树生长中 · ${flower55Time(tree.planted_at+600-60*tree.watered_by.length-now())}`);
    text(soloPlay()?'亲手种下一棵纪念树，离线继续生长。可浇水一次，不需要消耗资源。':'两个人可以在不同时间准备树苗；离线继续生长。每人可浇水一次，不需要消耗资源。');row(button('准备我的树苗',()=>lifeSend('tree_plant'),p?.scene!=='home'||!nearLife(570,200)||tree.planted_at!=null||tree.contributors.includes(id)),button('为树浇水',()=>lifeSend('tree_water'),p?.scene!=='home'||!nearLife(570,200)||tree.planted_at==null||ready||tree.watered_by.includes(id)));
  }
 }else if(lifeMode==='layout53'){
  const roomKey=['bedroom','kitchen60'].includes(p?.scene)?p.scene:null;const h=roomKey?w.house60?.rooms?.[roomKey]:(w.home53||{starter:['rug','sofa','plant'],theme:'classic',changes:[],revision:0}),pieces=roomKey?(h?.furniture||[]):w.interior||[];if(!h||(!roomKey&&p?.scene!=='interior')){text('请先进入需要装修的房间。');return;}
  const revision=h.revision||0,stash=w.decor60||{revision:0,storage:[]};if(designDraft&&(designDraft.revision!==revision||designDraft.kind==='unpack'&&designDraft.storageRevision!==stash.revision))designDraft=null;
  const pick=(draft)=>{designDraft={...draft,revision};lifeSignature='';renderLife();};
  const submit=(action,extra)=>{if(roomKey)send({type:'house60',room:roomKey,action:action.replace('layout_',''),revision,...extra});else lifeSend(action,{revision,...extra});designDraft=null;lifeSignature='';renderLife();};
  const decor=(action,extra)=>{send({type:'decor60',room:roomKey||'interior',action,revision,storageRevision:stash.revision,...extra});designDraft=null;lifeSignature='';renderLife();};
  text('不用走到家具旁。选择家具，再点平面图上的目标位置，确认布置。入门家具免费，不必战斗。');
  const editor=document.createElement('div');editor.className='design53-editor';body.append(editor);
  const plan=document.createElement('div');plan.className='design53-plan';plan.dataset.theme=h.theme;plan.setAttribute('aria-label','小屋布置平面图');editor.append(plan);
  const pin=(el,x,y)=>{el.style.left=((x-315)/570*100)+'%';el.style.top=((y-225)/300*100)+'%';plan.append(el);};
  for(const [x,y,label] of roomKey?[[600,505,'回客厅'],...(roomKey==='kitchen60'?[[805,240,'厨房']]:[])]:[[600,505,'出口'],[805,240,'厨房'],[480,475,'宠物'],...(w.house60?.rooms?.bedroom?[[330,490,'卧室']]:[]),...(w.house60?.rooms?.kitchen60?[[870,490,'新厨房']]:[])]){const el=document.createElement('span');el.className='design53-zone';el.textContent=label;pin(el,x,y);}
  for(const f of pieces){const el=button(lifeFurniture[f.item]?.[0]||f.item,()=>{});el.className='design53-piece';el.dataset.slot=f.slot;el.title=(f.rotation===90?'侧向':'正向');el.dataset.rotation=f.rotation||0;el.setAttribute('aria-pressed',String(designDraft?.kind==='move'&&designDraft.slot===f.slot));el.onclick=e=>{e.stopPropagation();pick({kind:'move',slot:f.slot,item:f.item,pos:[...furniturePos(f)]});};const image=document.createElement('img');image.src=f.rotation===90?`/art/v25/v60-classic-${f.item}-side.webp`:`/art/v25/rc1-${f.item}.webp`;image.alt='';el.prepend(image);pin(el,...furniturePos(f));}
  if(designDraft?.pos){const mark=document.createElement('span');mark.className='design53-target';mark.textContent='目标';pin(mark,...designDraft.pos);}
  plan.onclick=e=>{if(!designDraft)return;const r=plan.getBoundingClientRect(),[u,v]=logicalPoint(e,r),x=Math.max(350,Math.min(850,Math.round((315+u*570)/10)*10)),y=Math.max(260,Math.min(450,Math.round((225+v*300)/10)*10));pick({...designDraft,pos:[x,y]});};
  const controls=document.createElement('div');controls.className='design53-controls';editor.append(controls);
  const label=document.createElement('p');label.textContent=`家具 ${pieces.length}/15 · 免费库存 ${h.starter?.length||0} 件`;controls.append(label);
  const select=document.createElement('select');select.id='design53Choice';for(const [item,[name,c,m]] of Object.entries(lifeFurniture)){const o=document.createElement('option');o.value=item;o.textContent=`${name} · ${c}金币 ${m}材料`;select.append(o);}if(designDraft?.item)select.value=designDraft.item;controls.append(select,button('制作新家具',()=>pick({kind:'place',item:select.value,starter:false,pos:null}),pieces.length>=15));
  const free=document.createElement('div');free.className='design53-free';for(const item of h.starter||[])free.append(button('免费'+lifeFurniture[item][0],()=>pick({kind:'place',item,starter:true,pos:null}),pieces.length>=15));controls.append(free);if(!roomKey)controls.append(button('5金币换1材料',()=>submit('layout_material',{}),w.coins<5));
  if(designDraft){const p=document.createElement('p');p.textContent=`${designDraft.kind==='move'?'移动':designDraft.kind==='unpack'?'取出':'布置'}${lifeFurniture[designDraft.item]?.[0]||''} · ${designDraft.pos?designDraft.pos.join(' / '):'点击平面图选位置'}`;controls.append(p);
   const dest=designDraft.pos;controls.append(button('确认布置',()=>designDraft.kind==='unpack'?decor('unpack',{id:designDraft.id,x:dest[0],y:dest[1]}):submit(designDraft.kind==='move'?'layout_move':'layout_place',{slot:designDraft.slot,item:designDraft.item,starter:designDraft.starter,x:dest[0],y:dest[1]}),!dest),button('取消',()=>{designDraft=null;lifeSignature='';renderLife();}));
   if(designDraft.kind==='move'){controls.append(button('收起家具',()=>submit('layout_store',{slot:designDraft.slot})),button('搬入储物箱',()=>decor('pack',{slot:designDraft.slot}),stash.storage.length>=45));if(['rug','bed','sofa','table','doublebed','nightstand','dresser','sideboard'].includes(designDraft.item))controls.append(button('旋转90°',()=>decor('rotate',{slot:designDraft.slot})));}}
  const themes=document.createElement('div');themes.className='design53-themes';for(const [theme,name] of Object.entries({classic:'暖木原色',sage:'薄荷小屋',rose:'奶油蔷薇'})){const b=button(name,()=>submit('layout_theme',{theme}),theme===h.theme);b.dataset.theme=theme;themes.append(b);}body.append(themes);
  const details=document.createElement('details');details.className='decor60-panel';details.open=true;const summary=document.createElement('summary');summary.textContent='墙纸 · 地板 · 窗帘 · 灯光 · 家具风格';details.append(summary);body.append(details);
  for(const [part,title,choices] of [['wall','墙纸',{inherit:'随主题',cream:'奶油',sage:'薄荷',rose:'蔷薇'}],['floor','地板',{inherit:'随主题',oak:'暖木',white:'浅白',walnut:'胡桃'}],['curtain','窗帘',{inherit:'随主题',linen:'亚麻',ocean:'海盐',rose:'蔷薇'}],['light','灯光',{inherit:'自动',warm:'暖灯',soft:'柔光',off:'关闭家具灯光'}],['style','家具风格',{inherit:'随收藏套装',classic:'经典',rose:'蔷薇',ocean:'海盐',oak:'原木'}]]){const line=document.createElement('label');line.textContent=title;const menu=document.createElement('select');menu.dataset.finish=part;for(const [value,name] of Object.entries(choices)){const o=document.createElement('option');o.value=value;o.textContent=name;if(part==='style'&&['rose','ocean'].includes(value)&&!w.collection58?.owned?.['style_'+value]){o.disabled=true;o.textContent+=' · 待解锁';}menu.append(o);}menu.value=h.finishes?.[part]||'inherit';menu.onchange=()=>decor('finish',{part,value:menu.value});line.append(menu);details.append(line);}
  const storage=document.createElement('details');storage.className='decor60-panel';storage.open=true;const sh=document.createElement('summary');sh.textContent=`共享储物箱 · ${stash.storage.length}/45`;storage.append(sh);body.append(storage);const desc=document.createElement('p');desc.textContent='收起家具会按旧规则回收；搬入储物箱保留原件和朝向。走到其他房间再取出，不重复收费，配色随房间。';storage.append(desc);for(const item of stash.storage)storage.append(button('取出'+lifeFurniture[item.item][0]+(item.rotation===90?' · 侧向':''),()=>pick({kind:'unpack',id:item.id,item:item.item,pos:null,storageRevision:stash.revision}),pieces.length>=15));const df=text('');df.id='decor60Feedback';
  if(roomKey){const feedback=text('');feedback.id='house60Feedback';}else text('家的变化 · 最近4条（完整记录见回家看看）');for(const change of (h.changes||[]).slice(-4).reverse())text(`${change.by===id?'你':'伙伴'} · ${change.title}`);
 }else if(lifeMode==='furniture'){
  row(button('打开全屋布置',()=>{lifeMode='layout53';designDraft=null;lifeSignature='';renderLife();}));text('靠近家具即可使用；移动与制作请打开全屋布置。');const grid=document.createElement('div');grid.className='life-grid furniture-grid';
  for(const i of ((w.interior||[]).some(v=>v.pos)?(w.interior||[]).map(v=>v.slot):[0,9,1,10,2,3,11,4,12,5,6,13,7,14,8])){const f=(w.interior||[]).find(v=>v.slot===i);const b=button(`${i+1} · ${f?lifeFurniture[f.item]?.[0]||f.item:'空位'}`,()=>{lifeSlot=i;renderLife();});b.setAttribute('aria-pressed',String(i===lifeSlot));if(f){const image=document.createElement('img');image.src=`/art/v25/rc1-${f.item}.webp`;image.alt='';b.prepend(image);}grid.append(b);}body.append(grid);
  const f=(w.interior||[]).find(v=>v.slot===lifeSlot),close=nearLife(...(f?furniturePos(f):interiorSlots[lifeSlot]),100);text(close?'位置在交互范围内':'距离过远，请关闭面板并走近该位置。');
  if(lifeMove!==null){row(button(f?'交换位置':'移动到此处',()=>{lifeSend(f?'swap':'move',{source:lifeMove,slot:lifeSlot});lifeMove=null;renderLife();},lifeMove===lifeSlot||!close||!nearLife(...interiorSlots[lifeMove],100)),button('取消移动',()=>{lifeMove=null;renderLife();}));}
  else if(f){row(button(me()?.lifePose?.slot===lifeSlot?'结束互动':'使用家具',()=>{lifeSend('use',{slot:lifeSlot});$('#lifeDialog').close();},!close),button('移动',()=>{lifeMode='layout53';designDraft={kind:'move',slot:f.slot,item:f.item,pos:[...furniturePos(f)],revision:w.home53?.revision||0};lifeSignature='';renderLife();}),button('回收',()=>lifeSend('remove',{slot:lifeSlot}),!close));}
  else {const select=document.createElement('select');select.id='furnitureChoice';for(const [key,[name,c,m]] of Object.entries(lifeFurniture)){const o=document.createElement('option');o.value=key;o.textContent=`${name} · ${c}金币 ${m}材料`;select.append(o);}row(select,button('制作并放置',()=>lifeSend('place',{slot:lifeSlot,item:select.value}),!close));}
  if(f?.item==='bookshelf'){const x=w.exploration||{},items={...(Object.keys(x.islands||{}).length?{island:'远航纪念'}:{}),...(Object.keys(x.fish||{}).length?{fish:'海钓纪念'}:{}),...(w.secrets41?.found?.includes('cache')?{cave:'萤石纪念'}:{})};text('收藏展示：'+(items[w.home44?.display]||'尚未陈列'));row(...Object.entries(items).map(([item,label])=>button(label,()=>lifeSend('display',{item}),!close)),button('清空陈列',()=>lifeSend('display',{item:null}),!close));}
 }else if(lifeMode==='kitchen'){
  row(button('人间烟火 · 家常料理',()=>{lifeMode='hearth60';hearthTab60='food';lifeSignature='';renderLife();}));
  text('海鲜汤：1鲜鱼 + 1香草 → 双人下次远征最大生命 +12。香草沙拉：2香草 → 双人下次远征攻击 +3。两种餐盒不叠加。');
  row(button('制作海鲜汤',()=>lifeSend('cook',{recipe:'fish_stew'}),!d.fish||!d.herbs),button('制作香草沙拉',()=>lifeSend('cook',{recipe:'herb_salad'}),(d.herbs||0)<2));
  if(state.coastfarm?.animals){const fa=state.coastfarm.animals;text('牧场食谱 · 每份产物搭配1香草，制作远征餐盒。');row(button('牧场蛋汤',()=>lifeSend('cook',{recipe:'farm_egg'}),!fa.chicken.stock||!d.herbs),button('香草鸭蛋羹',()=>lifeSend('cook',{recipe:'farm_duck'}),!fa.duck.stock||!d.herbs),button('潮汐鱼汤',()=>lifeSend('cook',{recipe:'farm_fish'}),!fa.fish.stock||!d.herbs));}
  text('新食谱：1番茄 + 1香草 → 攻击餐盒；2小麦 → 生命餐盒。');row(button('制作田园炖菜',()=>lifeSend('cook',{recipe:'garden_stew'}),!td.tomatoes||!d.herbs),button('制作麦香面包',()=>lifeSend('cook',{recipe:'wheat_bread'}),(td.wheat||0)<2));
  text(`餐盒：生命餐盒 ${d.meals?.hearty||0} · 攻击餐盒 ${d.meals?.fresh||0} · ${d.next_meal?'已准备':'未准备'}`);row(button('准备生命餐盒',()=>lifeSend('meal',{meal:'hearty'}),!d.meals?.hearty||!!d.next_meal),button('准备攻击餐盒',()=>lifeSend('meal',{meal:'fresh'}),!d.meals?.fresh||!!d.next_meal));
 }else if(lifeMode==='pet'){
  row(button('查看全家小伙伴',()=>{lifeMode='pets60';lifeSignature='';renderLife();}));
  const px=w.exploration||{},pet=px.pet54||{},home=petHome54(),near=petNear54()||(home&&!state.atmosphere?.pet),aff=d.pet_affection||0,stage=aff>=30?3:aff>=10?2:aff>=3?1:0;
  const species={cat:'小猫',dog:'小狗',rabbit:'小兔',fox:'小狐狸'},personalities={gentle:'温柔',playful:'活泼',curious:'好奇',quiet:'安静'},nests={mint:'薄荷',rose:'蔷薇',sand:'暖阳'},finds={shell:'海风贝壳',flower:'小野花',leaf:'四叶草',stone:'圆圆石'};
  hint.textContent='随时来看看，不用签到，不会挨饿，也不会因为离线而失去陪伴进度。';
  const panel=document.createElement('div');panel.className='pet54-panel';body.append(panel);
  const left=document.createElement('section'),right=document.createElement('section');panel.append(left,right);
  const header=document.createElement('div');header.className='pet54-portrait';const image=document.createElement('img');image.src=`/art/v25/v54-pet-${px.pet_species||'cat'}.webp`;image.alt=species[px.pet_species||'cat'];header.append(image);const info=document.createElement('div');info.textContent=`${d.pet_name||'小橘'} · ${species[px.pet_species||'cat']} · ${personalities[pet.personality||'gentle']}`;header.append(info);left.append(header);
  function line(parent,s){const el=document.createElement('p');el.textContent=s;parent.append(el);}
  function buttons(parent,...els){const el=document.createElement('div');el.className='life-row';el.append(...els);parent.append(el);}
  line(left,`${['初次相识','逐渐熟悉','亲密伙伴','形影不离'][stage]} · 共同陪伴 ${aff} 次`);
  const meter=document.createElement('progress');meter.max=[3,10,30,30][stage];meter.value=aff;meter.setAttribute('aria-label','共同陪伴进度');left.append(meter);
  const name=document.createElement('input');name.maxLength=12;name.value=d.pet_name||'小橘';name.setAttribute('aria-label','宠物名字');buttons(left,name,button('改名',()=>lifeSend('pet_name',{name:name.value}),!home));
  buttons(left,button('摸摸',()=>exploreSend('pet_touch'),!near||(d.pet_at||0)>now()),button('一起玩',()=>exploreSend('pet_play'),!near||(d.pet_at||0)>now()),button(px.pet_follow===id?'结束跟随':'跟随我',()=>exploreSend('pet_follow'),!(home||near)||px.pet_follow!=null&&px.pet_follow!==id&&state.players.some(p=>p.id===px.pet_follow)));
  line(left,home?'更换外观保留名字和共同成长。':'靠近宠物可陪伴，回小窝可修改设置。');
  buttons(left,...Object.entries(species).map(([k,v])=>button(v,()=>exploreSend('pet_species',{species:k}),!home||px.pet_species===k||k==='fox'&&!Object.keys(px.islands||{}).length)));
  line(right,'性格 · 影响散步、玩耍和休息的时间');buttons(right,...Object.entries(personalities).map(([k,v])=>button(v,()=>exploreSend('pet_personality',{personality:k}),!home||(pet.personality||'gentle')===k)));
  line(right,'小窝 · 免费更换');buttons(right,...Object.entries(nests).map(([k,v])=>button(v,()=>exploreSend('pet_nest',{nest:k}),!home||(pet.nest||'mint')===k)));
  line(right,pet.search?(pet.search.ready<=now()?'小惊喜已经准备好！随时来看。':'小伙伴正在寻找小物件（10分钟，自然完成）。'):'小小寻宝 · 带回一件共同收藏，不消耗资源。');
  buttons(right,pet.search?button('查看小惊喜',()=>exploreSend('pet_collect'),!home||pet.search.ready>now()):button('寻找小物件',()=>exploreSend('pet_search'),!home));
  line(right,'共同收藏：'+(Object.entries(pet.finds||{}).map(([k,v])=>`${finds[k]||k} ×${v}`).join('、')||'还没有，慢慢来。'));
 }else if(lifeMode==='farm'){
  text('共享田地 · 作物离线继续成长。浇水一次缩短25%生长周期。');const grid=document.createElement('div');grid.className='farm-plots';for(let i=0;i<6;i++){const f=td.plots?.[i];const b=button(`${i+1}号 · ${f?cropNames[f.crop]+(f.ready<=now()?' 成熟':` ${Math.ceil(f.ready-now())}秒`):'空地'}`,()=>{lifeSlot=i;renderLife();});b.setAttribute('aria-pressed',String(i===lifeSlot));grid.append(b);}body.append(grid);const f=td.plots?.[lifeSlot],close=nearLife(...farmPlots[lifeSlot],100);if(!close)text('请关闭面板并靠近这块田地');if(f)row(button('浇水',()=>townSend('water',{plot:lifeSlot}),!close||f.watered||f.ready<=now()),button('收获',()=>townSend('harvest',{plot:lifeSlot}),!close||f.ready>now()));else row(...Object.entries(cropNames).map(([crop,label])=>button(`播种${label} · ${crop==='herb'?1:2}金币`,()=>townSend('plant',{plot:lifeSlot,crop}),!close||w.coins<(crop==='herb'?1:2))));
 }else if(lifeMode==='forge'){
  text('消耗共享金币与远征材料，制作归属于自己的稀有装备。制作完成后在背包穿戴。');for(const [slot,[name,c,m,stat]] of Object.entries(forgeRecipes)){text(`${name} · ${stat}`);row(button(`制作 · ${c}金币 ${m}材料`,()=>townSend('craft',{slot}),w.coins<c||w.materials<m));}
 }else if(lifeMode==='market'){
  text('将农作物或鱼出售给集市商人。');for(const [resource,name,count,price] of [['tomatoes','番茄',td.tomatoes,3],['wheat','小麦',td.wheat,2],['herbs','香草',d.herbs,2],['fish','鲜鱼',d.fish,3]])row(button(`出售${name} (${count||0}) · +${price}金币`,()=>townSend('sell',{resource}),!count));
 }else if(lifeMode==='merchant'){
  text('海滨商人 · 出售鲜鱼，补充烹饪食材。');row(button('购买香草 · 3金币',()=>lifeSend('buy_ingredients'),w.coins<3),button('出售鲜鱼 · +3金币',()=>lifeSend('sell_fish'),!d.fish));
 }
}
$('#hearth60Open').onclick=()=>openLife('hearth60');
$('#pets60Open').onclick=()=>openLife('pets60');
$('#yard60Go').onclick=()=>setNavigation('yard60');$('#yard60Back').onclick=()=>setNavigation('home');$('#yard60Open').onclick=()=>openLife('yard60');$('#yard60Stand').onclick=()=>send({type:'yard60',action:'leave_seat'});
$('#house60Open').onclick=$('#house60Home').onclick=$('#annex60House').onclick=()=>openLife('house60');$('#annex60Decor').onclick=()=>openLife('layout53');$('#annex60Cook').onclick=()=>openLife('kitchen');$('#annex60Back').onclick=()=>setNavigation('interior');
$('#indoorFlowers').onclick=()=>{flower55Tab='bouquet';openLife('garden44');};$('#homeChanges').onclick=$('#indoorChanges').onclick=()=>openLife('welcome53');$('#garden44Open').onclick=()=>openLife('garden44');$('#homeDoor').onclick=()=>lifeSend('enter');$('#leaveHome').onclick=()=>lifeSend('exit');$('#merchantOpen').onclick=()=>openLife('merchant');$('#decorateRoom').onclick=()=>openLife('layout53');$('#kitchenOpen').onclick=()=>openLife('kitchen');$('#petOpen').onclick=()=>openLife('pet');$('#lifeDialog').addEventListener('close',()=>{lifeSignature='';});

$('#indoorHug').onclick=()=>send({type:'interaction',action:'hug'});$('#indoorHand').onclick=()=>send({type:'interaction',action:'hand'});$('#indoorStop').onclick=()=>send({type:'interaction',action:'stop'});

$('#homeUpgrade').onclick=()=>send({type:'action',action:'home'});

$('#townEnter').onclick=()=>townSend('enter');$('#townExit').onclick=()=>townSend('exit');$('#townFarm').onclick=()=>openLife('farm');$('#townForge').onclick=()=>openLife('forge');$('#townMarket').onclick=()=>openLife('market');$('#townSail').onclick=()=>send({type:'town_invite',destination:['fern','amber','moon'].includes(navGoal)?navGoal:undefined});$('#seaDock').onclick=()=>townSend('dock');$('#seaCache').onclick=()=>townSend('cache');

$('#ecologyOpen').onclick=()=>openLife('ecology');$('#travelJournal').onclick=()=>openLife('journal');$('#seaFish').onclick=()=>openLife('fish');$('#worldEvent').onclick=()=>openLife('event');$('#islandLand').onclick=()=>exploreSend('land');$('#islandReturn').onclick=()=>exploreSend('embark');$('#islandCache').onclick=()=>exploreSend('island_cache');$('#islandHerbs').onclick=()=>exploreSend('island_herbs');

function partySend(action){send({type:'party',action});}
function partyAction(){const g=state?.party;if(g?.phase==='playing')partySend(g.mode==='race'?'boost':g.mode==='arena'?'push':'use');}
function renderPark(){
 const p=me(),g=state.party,atPark=p?.scene==='park';$('#parkStatus').hidden=!atPark;$('#parkEnter').disabled=!connected||!nearLife(850,200,100);$('#partyBrake').hidden=!(atPark&&g?.mode==='race'&&g.phase==='playing');$('#partyDiscard').hidden=!(atPark&&g?.mode==='kitchen'&&g.phase==='playing');if(!atPark)return;
 const solo=soloPlay(),names=solo?{kitchen:'小餐厅',race:'环岛计时',arena:'宝石收集',puzzle:'机关遗迹',random:'随机挑战'}:partyNames;
 $('#partyCancel').hidden=!(solo&&g&&g.phase!=='done');
 const two=connected&&state.players.length===(solo?1:2)&&state.players.every(q=>q.scene==='park'&&Math.hypot(q.x-600,q.y-365)<=100);const rec=state.world.party?.records||{};$('#parkTitle').textContent=g?names[g.mode]:'欢乐游乐园';$('#parkChoices').hidden=!!g;$('#partyReturn').hidden=g?.phase!=='done';$('#parkExit').disabled=!nearLife(245,505)||!!state.invite;
 for(const b of all('[data-party-mode]')){b.disabled=!two||!!g||!!state.invite;b.textContent=names[b.dataset.partyMode]||'随机挑战';}
 $('#parkRecord').textContent=g?'':Object.entries(rec).map(([k,v])=>`${names[k]} ${v.completed}次${v.best==null?'':` · 最快 ${v.best}s`}`).join(' / ');
 if(!g){$('#parkInfo').textContent=solo?'走到中央广场后选择个人挑战。':'两人走到中央广场后选择挑战。'+(two?' 已集合！':' 等待伙伴集合');return;}
 if(g.phase==='countdown'){$('#parkInfo').textContent='准备开始 · '+Math.max(0,Math.ceil(g.start-now()))+' 秒';return;}
 if(g.phase==='done'){const res=g.result;$('#parkInfo').textContent=`${res.success?(res.winner==null?'挑战完成':res.winner===id?'你获胜！':'伙伴获胜！'):'挑战结束'} · ${res.seconds}s · ${solo?'个人':'共同'}奖励 ${res.reward}金币`;return;}
 const left=Math.max(0,Math.ceil(g.end-now()));let info='';
 if(g.mode==='kitchen'){const names={tomato:'番茄',wheat:'小麦'},stages={raw:'生食材',cut:'已切好',cooking:'烹饪中',cooked:'可上菜'},held=g.held[String(id)];info=`订单 ${g.served+1}/${g.orders.length} · ${names[g.orders[g.served]]} · 手中 ${held?names[held.food]+' / '+stages[held.stage]+(held.stage==='cooking'?' '+Math.max(0,Math.ceil(held.ready-now()))+'s':''):'空'} · ${solo?'切好后自己烹饪并上菜':'切好后交给伙伴，烹饪并上菜'}`;}
 if(g.mode==='race'){const c=g.cars[String(id)],cp=[[850,190],[950,350],[850,505],[350,505],[250,350],[350,190]][c.checkpoint],dx=cp[0]-p.x,dy=cp[1]-p.y,dir=['→','↘','↓','↙','←','↖','↑','↗'][(Math.round(Math.atan2(dy,dx)/(Math.PI/4))+8)%8];info=`圈数 ${c.laps}/2 · 检查点 ${c.checkpoint+1}/6 ${dir} ${Math.round(Math.hypot(dx,dy))}${solo?'':` · 伙伴 ${g.scores[1-id]}/2圈`} · 加速${c.boost_at>now()?' '+Math.ceil(c.boost_at-now())+'s':'就绪'}`;}
 if(g.mode==='arena')info=solo?`收集 ${g.scores[id]}/10 颗 · 躲开红圈`:`你 ${g.scores[id]} : ${g.scores[1-id]} 伙伴 · 抢到10颗获胜，躲开红圈，近身可推开对手`;
 if(g.mode==='puzzle')info=solo?(g.open?'靠近宝箱按交互，再搬运至出口':`依次踩亮踏板 ${g.plates?.length||0}/2`):g.open?`踏板已开启 · 两人到宝箱按交互，再一起走向出口 (${g.carriers.length}/2人)`:'两人分别站上左右踏板';
 $('#parkInfo').textContent=`${left}s · ${info}`;
}
$('#partyCancel').onclick=()=>partySend('cancel');$('#parkEnter').onclick=()=>partySend('enter');$('#parkExit').onclick=()=>partySend('exit');$('#partyReturn').onclick=()=>partySend('return');$('#partyBrake').onclick=()=>partySend('brake');$('#partyDiscard').onclick=()=>partySend('discard');for(const b of all('[data-party-mode]'))b.onclick=()=>send({type:'party_invite',mode:b.dataset.partyMode});

// 5.0: private resident conversations; all inventory mutations use existing server actions.
let conversation=null, conversationRequest=0, conversationTimer=null, conversationPending=null, conversationLine='', conversationTyping=null, conversationQuestSig='';
function openConversation(key){
 if(memoryBusy()||state.bond||all('dialog[open]').length)return;
 resetInput();conversation=null;conversationQuestSig='';conversationPending=++conversationRequest;
 const n=state.atmosphere?.npcs?.find(v=>v.id===key);if(!n)return;
 $('#npcName').textContent=n.name;$('#npcTitle').textContent='正在交谈';$('#npcPortrait').src=`/art/v25/v52-npc-${n.id}.webp`;$('#npcOptions').replaceChildren();$('#npcQuest').replaceChildren();$('#npcRegionStory').replaceChildren();$('#npcStoryRecord').hidden=true;storyRecordPending=null;$('#npcBack').hidden=true;$('#npcLine').textContent='…';$('#npcLine').setAttribute('aria-label','正在等待居民回应');$('#npcDialog').showModal();
 if(!send({type:'npc_dialogue',npc:key,request:conversationPending})){$('#npcDialog').close();return;}
 clearTimeout(conversationTimer);conversationTimer=setTimeout(()=>{if(conversationPending!==null){$('#npcDialog').close();notice('居民暂未回应，请再试一次。');}},3500);
}
function receiveConversation(m){
 if(!$('#npcDialog').open||m.request!==conversationPending)return;
 clearTimeout(conversationTimer);conversationPending=null;
 if(m.error||m.scene!==me()?.scene||memoryBusy()||state.bond){$('#npcDialog').close();notice(m.error||'交谈已结束');return;}
 conversation=m;conversationQuestSig='';$('#npcName').textContent=m.name;$('#npcTitle').textContent=m.title+(m.routine?' · '+m.routine:'');showConversationTopics();renderConversationQuest();
}
function writeConversationLine(line){
 clearInterval(conversationTyping);conversationLine=line;const el=$('#npcLine');el.textContent=line;el.setAttribute('aria-label',line);
 if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 // The accessible label remains complete while the visual text is revealed.
 el.setAttribute('aria-label',line);el.textContent='';let n=0;const chars=Array.from(line);conversationTyping=setInterval(()=>{n+=2;el.textContent=chars.slice(0,n).join('');if(n>=chars.length)clearInterval(conversationTyping);},28);
}
$('#npcLine').onclick=()=>{clearInterval(conversationTyping);$('#npcLine').textContent=conversationLine;};
function conversationButton(label,handler){const b=document.createElement('button');b.textContent=label;b.onclick=handler;return b;}
function showConversationTopics(){if(!conversation)return;writeConversationLine(conversation.line);const root=$('#npcOptions');root.replaceChildren();$('#npcBack').hidden=true;
 for(const topic of conversation.topics)root.append(conversationButton(topic.label,()=>{writeConversationLine(topic.line);root.replaceChildren();$('#npcBack').hidden=false;if(topic.destination&&topic.destination!==me()?.scene)root.append(conversationButton('查看前往'+placeName(topic.destination)+'的路线',()=>{$('#npcDialog').close();mapSelected=topic.destination;openMap(true);}));}));
 if(typeof conversation.anecdote==='string'&&conversation.anecdote)root.append(conversationButton('听一段岛上小事',()=>{writeConversationLine(conversation.anecdote);root.replaceChildren();$('#npcBack').hidden=false;}));
 if(state.collections58?.catalog?.some(q=>q.id==='story_'+conversation.npc))root.append(conversationButton('听听生活故事',()=>send({type:'collection58',action:'story',item:'story_'+conversation.npc})));
 const farewell=conversationButton('下次再聊',()=>$('#npcDialog').close());farewell.classList.add('npc-farewell');root.append(farewell);
}
function renderConversationQuest(){if(!conversation)return;const n=state.atmosphere?.npcs?.find(x=>x.id===conversation.npc),q=state.atmosphere?.ecology?.quests?.find(x=>x.id===conversation.npc)||conversation.quest,p=me();
 if(!n||!p||p.scene!==conversation.scene||memoryBusy()||state.bond){$('#npcDialog').close();return;}
 const title=conversation.title+(n.routineLabel?' · '+n.routineLabel:'');if($('#npcTitle').textContent!==title)$('#npcTitle').textContent=title;
 const near=Math.hypot(n.x-p.x,n.y-p.y)<=85, sig=JSON.stringify([q,near]);if(updateResidentStoryRecord(n,near))return;renderResidentStory(conversation.npc,near);if(sig===conversationQuestSig)return;conversationQuestSig=sig;
 const root=$('#npcQuest');root.replaceChildren();const text=document.createElement('div');text.textContent=`委托 · ${q.title} · ${q.status==='done'?'已完成':q.status==='active'?'进行中':'可接受'}：${q.need}`;root.append(text);
 if(q.status!=='done'){const b=conversationButton(q.status==='new'?'接受委托':q.ready?'交付委托':'尚未满足条件',()=>{if(send({type:'atmosphere',action:q.status==='new'?'quest_accept':'quest_complete',target:q.id})){b.disabled=true;conversationQuestSig='';}});b.disabled=!near||(q.status==='active'&&!q.ready);b.classList.add('npc-quest-action');root.append(b);if(!near){const hint=document.createElement('small');hint.textContent='居民已走远，靠近后再交接委托。';root.append(hint);}}
}
$('#npcBack').onclick=showConversationTopics;$('#npcDialog').addEventListener('close',()=>{clearTimeout(conversationTimer);clearInterval(conversationTyping);conversationPending=null;conversation=null;storyRecordPending=null;$('#npcStoryRecord').hidden=true;resetInput();});

// 3.5: map topology is supplied by the authoritative server. Navigation never moves a player.
const chartNodes={bamboo:[354,34],lostruins:[388,110],hiddenbay:[388,219],coastfarm:[34,219],yard60:[113,177],home:[113,111],interior:[42,65],forest:[99,34],cave:[179,75],mountain:[220,34],town:[223,111],park:[45,165],sea:[230,175],island:[293,220]};
function placeName(key){if(soloPlay()&&key==='interior')return '我的客厅';if(soloPlay()&&key==='sea')return '海上旅行';if(key==='island')return islandNames[state?.exploration?.voyage?.island]||'探索海岛';return state?.navigation?.names?.[key]||({home:'海岸家园',interior:'共同客厅',bedroom:'卧室',kitchen60:'厨房',town:'海滨小镇',park:'欢乐游乐园',forest:'神秘森林',mountain:'冒险山脉',sea:'双人海域',fern:'蕨语岛',amber:'琥珀湾',moon:'月影礁'}[key]||key);}
function pathTo(src,dst){const queue=[[src,[]]],seen=new Set([src]);while(queue.length){const [at,path]=queue.shift();if(at===dst)return path;for(const e of state?.navigation?.edges||[]){if(e.from!==at||e.locked||seen.has(e.to))continue;seen.add(e.to);queue.push([e.to,[...path,e]]);}}return null;}
function rawNavStep(){const own=me();if(!own||!navGoal||state?.combat||state?.party)return null;const src=own.scene||'home';const local=typeof navGoal==='object'?navGoal:null;let dst=local?.scene||navGoal;if(local&&src===dst){const npc=local.npc&&state.atmosphere?.npcs?.find(n=>n.id===local.npc&&n.scene===src),point=npc?[npc.x,npc.y]:local.point;if(Math.hypot(own.x-point[0],own.y-point[1])<=local.radius)return {arrived:true,label:local.label};return {point,label:local.label,kind:'activity',range:local.radius};}const partner=state.players.find(p=>p.id!==id);if(dst==='partner'){if(!partner)return {waiting:true,label:'伙伴离线'};dst=partner.scene||'home';if(dst===src)return Math.hypot(own.x-partner.x,own.y-partner.y)<=65?{arrived:true,label:'伙伴'}:{point:[partner.x,partner.y],label:'伙伴',kind:'partner',range:65};}
 if(dst==='mountain'&&!state.world.unlocked?.includes('mountain')){if(src==='forest')return {point:[600,300],kind:'survey',label:'森林路标 · 解锁山脉'};dst='forest';}
 const named=['fern','amber','moon'].includes(dst);const v=state.exploration?.voyage;
 if(named){if(src==='island'&&v?.island===dst)return {arrived:true,label:placeName(dst)};if(src==='sea'){const shore=v?.destinations?.indexOf(dst)??-1;return shore>=0?{point:[[540,395],[830,445]][shore],kind:'land',label:placeName(dst)}:{point:[260,475],kind:'dock',label:'返航后选择'+placeName(dst)};}if(src==='island')dst='sea';else dst='sea';}
 if(src===dst)return {arrived:true,label:placeName(dst)};const path=pathTo(src,dst);if(!path?.length)return {locked:true,label:placeName(dst)};const e={...path[0]};if(e.kind==='land'){const options=[[540,395],[830,445]];e.point=options.reduce((a,b)=>Math.hypot(own.x-a[0],own.y-a[1])<=Math.hypot(own.x-b[0],own.y-b[1])?a:b);}
 return {...e,label:placeName(e.to)};
}
function computeNavStep(){
 const step=rawNavStep(),own=me();if(!step?.point||!own)return step;
 const mode=own.scene||'home',g=state.navigation?.geometry?.[mode];if(!g)return step;
 const boat=mode==='sea',leader=boat?state.players.find(p=>p.id===state.bond?.leader)||own:own;
 const start=[leader.x,leader.y],end=step.point;
 const key=JSON.stringify([mode,g,start,end,boat]);
 if(routeCache?.key!==key)routeCache={key,path:terrainRoute(g,start,end,boat)};
 const path=routeCache.path;if(!path)return {...step,unrouted:true};
 return {...step,route:path,origin:start,waypoint:path[1]||end,distance:path.slice(1).reduce((sum,p,i)=>sum+Math.hypot(p[0]-path[i][0],p[1]-path[i][1]),0)};
}
function navStep(){
 if(navMemo&&navMemo.state===state&&navMemo.goal===navGoal)return navMemo.result;
 const result=computeNavStep();navMemo={state,goal:navGoal,result};return result;
}
function setNavigation(key){clearTap();navGoal=key;for(const sel of ['#mapDialog','#journeyDialog'])if($(sel).open)$(sel).close();renderNavigation();}
let mapSelected=null,mapListOpen=false;
function syncAtlasPanel(){const list=$('#mapDestinations'),preview=$('#mapPreview'),panel=$('#mapScrollR09');list.hidden=!mapListOpen;preview.hidden=mapListOpen||!mapSelected;panel.hidden=!mapListOpen&&!mapSelected;$('#mapDetailTitle').textContent=mapListOpen?'地点列表':'地点详情';$('#mapListToggle').setAttribute('aria-expanded',String(mapListOpen));}
function openMap(keepSelection=false){if(!connected||!state||state.combat||state.party||blockingInvite()||all('dialog[open]').length)return;resetForDialog();if(keepSelection!==true)mapSelected=null;mapListOpen=false;resetAtlasView();mapSignature='';$('#mapDialog').showModal();syncAtlasPanel();$('#mapScrollR09').scrollTop=0;renderWorldMap();}
const atlasDescriptions={bamboo:'穿过神秘森林，寻找竹鹿、风铃古亭与竹根木匣。',lostruins:'沿竹林古道前行，调查石碑、月光蝶与双星宝匣。',hiddenbay:'从海岸牧场进入，发现天然石拱、翠鸟与潮汐宝藏。',coastfarm:'海岸家园的新区域：鸡舍、鸭塘、鱼池、居民委托和自然发现。',yard60:'自由布置、种花、长椅和双人秋千。',home:'共同生活、花园、垂钓和远征的起点。',interior:'摆放家具、烹饪和休息。',bedroom:'独立卧室，可自由布置。',kitchen60:'独立厨房，可烹饪和布置。',town:'农田、铁匠、集市与出海码头。',park:'餐厅、竞速、竞技和默契挑战。',forest:'自然图鉴、香草、林间营火和古树秘密。',mountain:'观景、山野资源与通往小镇的山道。',cave:'矿晶与需要两人开启的宝箱。',sea:'两人共同登船，可海钓、寻宝和登陆。',island:'随本次航线探索不同海岛。',fern:'蕨语岛，可在发起出海邀请时指定。',amber:'琥珀湾，可在发起出海邀请时指定。',moon:'月影礁，可在发起出海邀请时指定。'};
function atlasRoute(src,dst){const named=['fern','amber','moon'].includes(dst),v=state.exploration?.voyage;let goal=dst,notes=[];
 if(dst==='mountain'&&!state.world.unlocked?.includes('mountain')){goal='forest';notes.push('抵达森林后调查中央路标，再继续前往山脉。');}
 if(named){if(src==='island'&&v?.island===dst)return {edges:[],notes,arrived:true};goal='sea';if(src==='sea'&&!v?.destinations?.includes(dst)){goal='town';notes.push('本次航线没有此岛；返航后由你在码头发起指定海岛的出海邀请。');}else notes.push(soloPlay()?'在码头出海时指定该岛为首站。':'在码头由你发起邀请时会指定该岛为首站；如果由伙伴发起，以实际航线为准。');}
 let edges=pathTo(src,goal);if(named&&edges&&goal==='sea'){const land=(state.navigation?.edges||[]).find(e=>e.from==='sea'&&e.to==='island');if(land)edges=[...edges,land];}if(edges?.some(e=>['sail','land','embark'].includes(e.kind)))notes.push(soloPlay()?'靠近对应码头、登陆点后即可独自航行。':'出海、登陆及登船需伙伴同行，并满足原有交互条件。');
 if(!soloPlay()&&edges?.some(e=>e.kind==='sail')&&state.players.length<2)notes.push('伙伴当前离线，可以先前往码头等待。');
 return {edges:edges||[],notes,unavailable:edges===null,arrived:src===dst&&!named};}
function selectMapDestination(key){mapSelected=key;mapListOpen=false;syncAtlasPanel();$('#mapScrollR09').scrollTop=0;mapSignature='';renderWorldMap();}
function renderAtlasPreview(plan,src,visited){const root=$('#mapPreview');root.replaceChildren();const title=document.createElement('h3');title.textContent=placeName(mapSelected);root.append(title);const line=document.createElement('p');line.textContent=(soloPlay()?({home:'个人生活、花园、垂钓与家园。',cave:'矿晶与可独自开启的宝箱。',sea:'独自驾驶小船，可海钓、寻宝和登陆。'}[mapSelected]):null)||atlasDescriptions[mapSelected]||'';root.append(line);const region=state.region_journey?.regions?.find(q=>q.id===mapSelected);if(region){const info=document.createElement('p');info.className='map-region-progress';info.textContent='共同探索 '+region.done+'/'+region.total+' · '+(region.claimed?'奖励已领取':region.done===region.total?'可领取奖励':'尚有待发现内容');root.append(info);const btn=conversationButton('区域详情',()=>{const dialog=$('#mapDialog');dialog.addEventListener('close',()=>openRegionJourney('explore'),{once:true});dialog.close();});root.append(btn);}const route=document.createElement('p');route.textContent=plan.arrived?'已经在这里':plan.unavailable?'暂时没有可用路线':`路线：${[src,...plan.edges.map(e=>e.to)].map(k=>k==='island'&&['fern','amber','moon'].includes(mapSelected)?placeName(mapSelected):placeName(k)).join(' → ')}${mapSelected==='mountain'&&!state.world.unlocked?.includes('mountain')?' → 调查路标 → 冒险山脉':''}`;root.append(route);for(const note of plan.notes){const p=document.createElement('p');p.textContent=note;root.append(p);}const go=conversationButton('仅查看路线',()=>setNavigation(mapSelected));go.id='atlasStart';go.disabled=plan.arrived||plan.unavailable||!!state.navigation?.busy;const auto=conversationButton('自动前往',()=>{const goal=mapSelected,d=$('#mapDialog');d.addEventListener('close',()=>{if(connected){setNavigation(goal);beginAutoNavigation();}},{once:true});d.close();});auto.id='atlasAuto';auto.disabled=go.disabled;root.append(auto,go);if(['home','interior','town','park','forest','mountain'].includes(mapSelected)&&['home','interior','town','park','forest','mountain'].includes(src)&&visited.includes(mapSelected)&&mapSelected!==src&&visited.includes(src)){const dst=mapSelected,fast=conversationButton('快旅',()=>{clearTap();send({type:'navigation',action:'travel',destination:dst});$('#mapDialog').close();navGoal=null;});fast.disabled=!!state.navigation?.busy;root.append(fast);}}
function renderWorldMap(){const own=me();if(!own)return;const src=own.scene||'home',partner=state.players.find(p=>p.id!==id),v=state.exploration?.voyage;const visited=state.world.navigation?.[String(id)]||['home'];const sig=JSON.stringify([src,partner?.scene,visited,state.navigation?.edges,state.navigation?.busy,v?.destinations,v?.island,mapSelected,!!partner,state.world.unlocked,state.region_journey?.regions]);if(sig===mapSignature)return;mapSignature=sig;
 $('#mapPosition').textContent=`你在 ${placeName(src)} · ${soloPlay()?'独自生活':partner?'伙伴在 '+placeName(partner.scene||'home'):'伙伴离线'}`;
 const regionList=state.region_journey?.regions||[];$('#mapFogSummary').textContent='共同探索 · '+regionList.filter(q=>q.visited).length+'/'+regionList.length+'区域已到访 · 灰色为个人尚未到访';
 const svg=$('#worldChart'),NS='http://www.w3.org/2000/svg';svg.replaceChildren();function shape(tag,attrs,text){const el=document.createElementNS(NS,tag);for(const [k,val] of Object.entries(attrs))el.setAttribute(k,val);if(text)el.textContent=text;svg.append(el);return el;}
 shape('rect',{width:440,height:244,rx:9,fill:'#315960'});const preview=mapSelected?atlasRoute(src,mapSelected):{edges:[],notes:[]};const activeEdges=new Set(preview.edges.map(e=>e.from+'>'+e.to));shape('path',{d:'M18 28 Q90 0 161 15 Q256 2 352 12 Q430 25 425 120 L420 219 Q369 241 310 220 L275 152 Q242 152 160 148 L90 190 Q12 192 18 28Z',fill:'#819c75',stroke:'#c5bf9a','stroke-width':3});
 for(const e of state.navigation?.edges||[]){const a=chartNodes[e.from],b=chartNodes[e.to];if(!a||!b)continue;shape('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:activeEdges.has(e.from+'>'+e.to)||activeEdges.has(e.to+'>'+e.from)?'#fff1a1':e.locked?'#82918a':'#d0c5a5','stroke-width':activeEdges.has(e.from+'>'+e.to)||activeEdges.has(e.to+'>'+e.from)?5:e.kind==='walk'?3:2,'stroke-dasharray':e.kind==='walk'?'0':'5 4'});}
 for(const [key,[x,y]] of Object.entries(chartNodes)){if(['cave','coastfarm','bamboo','lostruins','hiddenbay'].includes(key)&&!state.navigation?.names?.[key])continue;const here=key===src,there=key===(partner?.scene||'__'),locked=key==='mountain'&&!state.world.unlocked?.includes('mountain'),selected=key===mapSelected||key==='island'&&['fern','amber','moon'].includes(mapSelected);const discovered=visited.includes(key)||here;const g=shape('g',{role:'button',tabindex:0,'aria-label':placeName(key),'aria-pressed':String(selected),'data-fog':String(!discovered)});const rect=shape('rect',{x:x-36,y:y-11,width:72,height:24,rx:7,fill:here?'#efe1ad':selected?'#5d826c':!discovered||locked?'#64766a':'#203c35',stroke:there?'#77e1ce':selected?'#fff0ab':'#d0c6a1','stroke-width':there||selected?2.6:1});g.append(rect);g.append(shape('text',{x,y:y+4,'text-anchor':'middle','font-size':10,fill:here?'#31463b':'#fff0d0'},key==='island'?'探索海岛':placeName(key)));if(here)g.append(shape('circle',{cx:x-31,cy:y-8,r:3,fill:'#f7bc55'}));g.onclick=()=>selectMapDestination(key);g.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();selectMapDestination(key);}};}
 if(mapSelected)renderAtlasPreview(preview,src,visited);else $('#mapPreview').replaceChildren();
 syncAtlasPanel();
 const root=$('#mapDestinations');root.replaceChildren();for(const key of ['home',...(state.navigation?.names?.coastfarm?['coastfarm']:[]),'yard60','interior',...['bedroom','kitchen60'].filter(k=>state.navigation?.names?.[k]),'town','park','forest','mountain',...Object.keys(state.wildjourney?.names||{}),'sea','fern','amber','moon',...(state.navigation?.names?.cave?['cave']:[])]){const row=document.createElement('div');row.className='map-destination';row.dataset.selected=String(key===mapSelected);row.dataset.fog=String(!visited.includes(key)&&src!==key);const name=document.createElement('span');name.textContent=placeName(key)+(visited.includes(key)||src===key?' · 已到访':' · 尚未到访')+(key==='mountain'&&!state.world.unlocked?.includes('mountain')?' · 需森林路标解锁':'')+(v?.destinations?.includes(key)?' · 本次航线':'');row.append(name);const go=document.createElement('button');go.textContent='查看';go.onclick=()=>selectMapDestination(key);row.append(go);if(['home','interior','town','park','forest','mountain'].includes(key)&&['home','interior','town','park','forest','mountain'].includes(src)&&visited.includes(key)&&key!==src&&visited.includes(src)){const fast=document.createElement('button');fast.textContent='快旅';fast.disabled=!!state.navigation?.busy;fast.onclick=()=>{clearTap();send({type:'navigation',action:'travel',destination:key});$('#mapDialog').close();navGoal=null;};row.append(fast);}root.append(row);}
 $('#mapPartner').disabled=!partner;
}
function renderNavigation(){const own=me();if(!own)return;const src=own.scene||'home';$('#regionStatus').hidden=!!state.combat||!['forest','mountain','cave'].includes(src);$('#regionTitle').textContent=placeName(src);$('#regionHint').textContent=src==='forest'?'中央路标解锁山脉 · 西北古树有秘密 · 西南回家':src==='cave'?'深入洞窟寻找宝箱 · 两人共同开启 · 西南返回森林':'中央观景路标 · 西北山涧 · 西南回森林 · 东北前往小镇';$('#secretProgress').textContent=`共同发现 ${state.secrets?.found?.length||0}/${state.secrets?.total||3} · 偶遇 ${state.secrets?.events||0}次`;$('#surveyRegion').hidden=src==='cave';$('#surveyRegion').disabled=Math.hypot(own.x-600,own.y-300)>75;
 const strip=$('#navigationStrip');if(state.dates57?.active)navGoal=null;document.body.classList.toggle('navigation-active-r03',!!navGoal);strip.hidden=!!state.combat||!!state.party||!!state.dates57?.active;$('#worldMap').disabled=!!state.combat||!!state.party||!!state.invite;const partner=state.players.find(p=>p.id!==id);$('#navLocation').textContent=`${placeName(src)} · ${soloPlay()?'独自生活':partner?'伙伴 '+placeName(partner.scene||'home'):'伙伴离线'}`;
 const step=navStep();let info='M / 地图 · 选择目的地';if(src==='island'&&!navGoal)info='离岛：西南码头 → 两人共同登船';if(src==='sea'&&!navGoal)info='西南港口返航 · 两座登陆点可探索';if(step?.arrived){info='已抵达 '+step.label;navGoal=null;if(navAuto)clearTap();notice(info);}else if(step?.waiting)info='伙伴离线 · 上线后继续定位';else if(step?.locked)info='路线未解锁 · 先探索森林';else if(step?.point){const target=step.waypoint||step.point,origin=step.origin||[own.x,own.y],dx=target[0]-origin[0],dy=target[1]-origin[1],n=step.distance??Math.hypot(dx,dy),dir=['→','↘','↓','↙','←','↖','↑','↗'][(Math.round(Math.atan2(dy,dx)/(Math.PI/4))+8)%8];const hint={walk:'沿路牌进入',sail:'双方到码头后邀请出海',dock:'靠近港口后点击返航',land:'双方靠近后点击登陆',embark:'双方到码头后共同登船',partner:'寻找伙伴',activity:'靠近后按交互',survey:'调查路标后继续'}[step.kind];info=`${dir} ${step.label} · ${Math.round(n)} 米 · ${hint}`;if(step.unrouted)info+=' · 暂无避障路线';if(src==='sea'&&state.bond?.leader!==id)info+='（伙伴掌舵）';}
 strip.dataset.active=String(!!navGoal||!!step?.arrived||src==='sea'||src==='island');$('#navDirection').textContent=info;const compactMatch=step?.point?info.match(/^(.*?) · (\d+ 米)(?: · |$)/):null;$('#navCompactLabel').textContent=compactMatch?compactMatch[1]:info;$('#navCompactDistance').textContent=compactMatch?compactMatch[2]:'';$('#navCompact').title=info;$('#navCancel').hidden=!navGoal;$('#navWalk').textContent=navAuto?'暂停寻路':'自动前往';$('#navWalk').setAttribute('aria-label',navAuto?'暂停寻路':'自动前往');$('#navCancel').setAttribute('aria-label','取消导航');$('#navWalk').hidden=!navGoal||!step?.point;$('#navWalk').disabled=!!state.navigation?.busy||!!state.invite||!!state.combat||!!state.party||(['sail','ride','hand'].includes(state.bond?.mode)&&state.bond.leader!==id);if($('#mapDialog').open)renderWorldMap();}
// Continuous navigation uses the existing terrain planner and authoritative movement/portal messages.
// Manual input cancels; ordinary dialogs hold the route, then replan from the authoritative position.
function stopAutoNavigation(){
 if(!navAuto)return;
 navAuto=null;
 $('#navWalk').textContent='自动前往';
}
function beginAutoNavigation(){
 if(!connected||!navGoal||state.navigation?.busy||state.invite||state.combat||state.party||state.dates57?.active||blockingDialogR10()||['sail','ride','hand'].includes(state.bond?.mode)&&state.bond.leader!==id)return;
 clearTap();keys.clear();stopStick();
 viewAnchorR09=null;
 navAuto={goal:navGoal,expected:null,deadline:0,started:performance.now()};
 $('#navWalk').textContent='暂停寻路';
 tickAutoNavigation();
}
function tickAutoNavigation(){
 const run=navAuto,p=me();if(!run)return;
 if(!p||run.goal!==navGoal||!connected||state.navigation?.busy||state.combat||state.invite||state.party||state.dates57?.active||state.activity||state.race||['sail','ride','hand'].includes(state.bond?.mode)&&state.bond.leader!==id){clearTap();return;}
 if(blockingDialogR10()){holdAutoForDialog();return;}
 if(run.pausedAt!=null){const elapsed=performance.now()-run.pausedAt;run.started+=elapsed;if(run.expected)run.deadline+=elapsed;delete run.pausedAt;}
 if(sceneLoading64){if(sceneLoadingFailed64)clearTap();return;}
 if(performance.now()-run.started>180000){clearTap();notice('寻路时间较长，请重新选择目的地');return;}
 if(run.expected){if(performance.now()>run.deadline){clearTap();notice('入口暂不可通行，请手动确认');}return;}
 const step=navStep();
 if(!step||step.arrived||step.waiting||step.locked){clearTap();return;}
 if(!step.point){clearTap();return;}
 const range=step.kind==='walk'?55:Math.max(30,step.range||55);
 const distance=Math.hypot(p.x-step.point[0],p.y-step.point[1]);
 if(distance<=range-5){
  if(step.kind==='walk'){
   clearTap(true);run.expected=step.to;run.deadline=performance.now()+5000;
   if(!send({type:'navigation',action:'enter',destination:step.to})){clearTap();notice('连接中断，请重新寻路');}
  }else{clearTap();notice('已靠近 '+step.label+' · 请手动完成互动');}
  return;
 }
 if(tapGoal){
  if(tapGoal.navPoint&&Math.hypot(tapGoal.navPoint[0]-step.point[0],tapGoal.navPoint[1]-step.point[1])<=35)return;
  if(performance.now()-tapGoal.replan<600)return;
  clearTap(true);
 }
 const g=tapGeometry(),route=chooseTapPath(g,[p.x,p.y],step.point,{range,point:step.point},bikeRouteOffset());
 if(!route){clearTap();notice('暂无可通行路径，请手动选择路线');return;}
 const stamp=performance.now();
 tapGoal={...route,target:null,scene:tapScene(),index:1,last:[p.x,p.y],progress:stamp,created:stamp,replan:stamp,geometry:JSON.stringify(g),navPoint:step.point};
 $('#tapStop').hidden=false;
}
$('#navWalk').onclick=()=>{if(navAuto)pauseWalking();else beginAutoNavigation();};
$('#worldMap').onclick=openMap;$('#navCancel').onclick=()=>{clearTap();navGoal=null;renderNavigation();send({type:'move',dx:0,dy:0,autoPortal:false});};$('#mapHome').onclick=()=>setNavigation('home');$('#mapPartner').onclick=()=>setNavigation('partner');$('#mapJournal').onclick=()=>{$('#mapDialog').close();openLife('journal');};$('#surveyRegion').onclick=()=>send({type:'navigation',action:'survey'});$('#mapDialog').addEventListener('close',resetForDialog);
$('#mapCloseR09').onclick=()=>$('#mapDialog').close();
// A rotated top-layer modal needs logical-axis drag, not physical vertical scroll.
const mapScrollR09=$('#mapScrollR09');
// Atlas viewport is independent of the scrollable detail sheet. Use SVG's
// inverse screen matrix so rotated Android portrait uses the same map coordinates.
const atlasSvg=$('#worldChart'),atlasTouches=new Map();
let atlasView={x:0,y:0,w:440,h:244},atlasGesture=null,atlasClickUntil=0;
function applyAtlasView(x,y,w){w=Math.max(146.667,Math.min(440,w));const h=w*244/440;atlasView={x:Math.max(0,Math.min(440-w,x)),y:Math.max(0,Math.min(244-h,y)),w,h};atlasSvg.setAttribute('viewBox',[atlasView.x,atlasView.y,w,h].join(' '));}
function resetAtlasView(){atlasTouches.clear();atlasGesture=null;atlasClickUntil=0;applyAtlasView(0,0,440);}
function atlasPoint(clientX,clientY){const matrix=atlasSvg.getScreenCTM();if(!matrix)return null;const p=atlasSvg.createSVGPoint();p.x=clientX;p.y=clientY;return p.matrixTransform(matrix.inverse());}
function atlasZoom(f,clientX,clientY){const p=atlasPoint(clientX,clientY);if(!p)return;const old=atlasView,w=Math.max(146.667,Math.min(440,old.w/f)),k=w/old.w;applyAtlasView(p.x-(p.x-old.x)*k,p.y-(p.y-old.y)*k,w);}
function atlasCenterZoom(f){const b=atlasSvg.getBoundingClientRect();atlasZoom(f,b.x+b.width/2,b.y+b.height/2);}
$('#atlasZoomIn').onclick=()=>atlasCenterZoom(1.3);$('#atlasZoomOut').onclick=()=>atlasCenterZoom(1/1.3);$('#atlasZoomReset').onclick=resetAtlasView;
$('#mapListToggle').onclick=()=>{mapListOpen=!mapListOpen;if(!mapListOpen)mapSelected=null;syncAtlasPanel();mapScrollR09.scrollTop=0;mapSignature='';renderWorldMap();};
$('#mapDetailClose').onclick=()=>{mapSelected=null;mapListOpen=false;syncAtlasPanel();mapSignature='';renderWorldMap();};
atlasSvg.addEventListener('wheel',e=>{e.preventDefault();atlasZoom(Math.exp(-e.deltaY*.002),e.clientX,e.clientY);},{passive:false});
function atlasDown(e){if(e.pointerType==='mouse'&&e.button!==0)return;atlasClickUntil=0;atlasTouches.set(e.pointerId,{x:e.clientX,y:e.clientY});atlasGesture=null;}
function atlasMove(e){const old=atlasTouches.get(e.pointerId);if(!old)return;const next={x:e.clientX,y:e.clientY};const others=[...atlasTouches].filter(([id])=>id!==e.pointerId);if(!atlasGesture&&!others.length&&Math.hypot(next.x-old.x,next.y-old.y)<6)return;
 if(!atlasGesture){atlasGesture=true;for(const id of atlasTouches.keys())try{atlasSvg.setPointerCapture(id);}catch{}}
 if(e.cancelable)e.preventDefault();atlasClickUntil=performance.now()+450;
 if(others.length){const other=others[0][1],before=Math.hypot(old.x-other.x,old.y-other.y),after=Math.hypot(next.x-other.x,next.y-other.y);if(before>4&&after>4)atlasZoom(after/before,(next.x+other.x)/2,(next.y+other.y)/2);}
 else{const a=atlasPoint(old.x,old.y),b=atlasPoint(next.x,next.y);if(a&&b)applyAtlasView(atlasView.x+a.x-b.x,atlasView.y+a.y-b.y,atlasView.w);}
 atlasTouches.set(e.pointerId,next);
}
function atlasUp(e){if(e.type==='lostpointercapture'&&e.target!==atlasSvg)return;atlasTouches.delete(e.pointerId);if(atlasGesture)atlasClickUntil=performance.now()+450;if(!atlasTouches.size)atlasGesture=null;}
atlasSvg.addEventListener('pointerdown',atlasDown);atlasSvg.addEventListener('pointermove',atlasMove,{passive:false});for(const type of ['pointerup','pointercancel','lostpointercapture'])atlasSvg.addEventListener(type,atlasUp);
atlasSvg.addEventListener('click',e=>{if(e.detail!==0&&performance.now()<atlasClickUntil){e.preventDefault();e.stopImmediatePropagation();}},true);
$('#mapDialog').addEventListener('close',resetAtlasView);



$('#islandGuide').onclick=()=>{navGoal='home';renderNavigation();};

// 4.9: optional activity discovery, using existing navigation and actions only.
const journeyPlaces=[
 {group:'life',title:'海岸牧场',scene:'coastfarm',desc:'走进家园西侧新区域，照料鸡鸭鱼、查看居民委托与发现。'},
 {group:'life',title:'四季小院',scene:'yard60',point:[600,455],radius:65,desc:'免费布置花坛、小径、秋千和庭院灯。'},
 {group:'life',title:'共育花圃',scene:'home',point:[360,420],radius:65,desc:'播种免费，18秒成熟；收获5金币和1香草。'},
 {group:'life',title:'纪念花园',scene:'home',point:[570,200],radius:45,desc:'种下共同纪念树、装饰花圃，无需资源。'},
 {group:'life',title:'共同厨房',scene:'interior',point:[805,240],radius:65,desc:'用鲜鱼、香草或农作物做远征餐盒。'},
 {group:'life',title:'海滨农场',scene:'town',point:[540,400],radius:65,desc:'种植、浇水、收获，作物可用于烹饪或出售。'},
 {group:'life',title:'铁匠工坊',scene:'town',point:[350,300],radius:65,desc:'用金币和材料打造个人装备。'},
 {group:'explore',title:'森林路标',scene:'forest',point:[600,300],radius:60,desc:'调查路标，开启冒险山脉。'},
 {group:'explore',title:'林间香草',scene:'forest',point:[520,365],radius:50,desc:'自然资源每120秒恢复，可用于烹饪。'},
 {group:'explore',title:'山野香草',scene:'mountain',point:[780,340],radius:50,desc:'山间采集与野生动物观察。'},
 {group:'explore',title:'洞窟矿晶',scene:'cave',point:[550,295],radius:50,desc:'探索萤石洞窟，采集锻造材料。'},
 {group:'together',title:'林间营火',scene:'forest',point:[600,450],radius:50,desc:'靠近后休息；伙伴也可加入。'},
 {group:'together',title:'双人远航',scene:'town',point:[870,460],radius:60,desc:'两人到码头后邀请出海。',pair:true},
 {group:'together',title:'欢乐游乐园',scene:'park',desc:'餐厅、竞速、竞技、默契遗迹。',pair:true},
 {group:'together',title:'地下遗迹',scene:'home',desc:'回到海岸，在手册中选择难度并发起远征。',pair:true},
 {group:'together',title:'今天去哪里约会',action:'date',desc:'九处约会地点、双人休闲与共同纪念卡。'},
 {group:'together',title:'共同纪念册',action:'memory',desc:'记录回忆、纪念日与愿望，可错峰上线。'},
 {group:'together',title:'给伙伴写信',action:'mail',desc:'离线也能留下心意，不消耗金币。'},
];
let journeyGroup='today',journeySignature='';
$('#todayR02').onclick=()=>{journeyGroup='today';openJourney();};
function openJourney(){if(memoryBusy()){notice('请先结束当前挑战或邀请，再查看旅程指南。');return;}if(all('dialog[open]').length)return;resetForDialog();journeySignature='';$('#journeyDialog').showModal();renderJourney();}
function renderJourney(){
 const own=me();if(!own)return;const w=state.world,d=w.life||{},partner=state.players.find(p=>p.id!==id);
 $('#journeyResources').textContent=`金币 ${w.coins||0} · 材料 ${w.materials||0} · 鲜鱼 ${d.fish||0} · 香草 ${d.herbs||0} · ${soloPlay()?'独自生活':partner?'伙伴在线':'伙伴离线'}`;
 const solo=soloPlay();if(solo&&journeyGroup==='together')journeyGroup='explore';
 const ideas=todayIdeasR02(state,id);$('#journeyTitle').textContent=solo?'今天想做什么？':'今天想一起做什么？';
 const signature=JSON.stringify([solo,journeyGroup,own.scene,!!partner,w.unlocked,state.navigation?.names?.cave,!!state.navigation?.busy,journeyGroup==='today'?ideas:null]);
 if(signature===journeySignature)return;journeySignature=signature;
 for(const button of all('[data-journey]')){button.hidden=solo&&button.dataset.journey==='together';button.setAttribute('aria-pressed',String(button.dataset.journey===journeyGroup));}
 const list=$('#journeyList');list.replaceChildren();
 if(journeyGroup==='today'){
  const actions={date:()=>{dateTab='places';openDates();},welcome:()=>openLife('welcome53'),hearth:()=>{hearthTab60=hearthPresenceR02(state,id)?.tab||'food';openLife('hearth60');},garden:()=>openLife('garden44'),memory:()=>openMemory60(),journey:()=>{journeyGroup='explore';openJourney();}};
  for(const item of ideas){const row=document.createElement('article'),copy=document.createElement('div'),title=document.createElement('strong'),desc=document.createElement('p'),go=document.createElement('button');
   row.className='journey-row today-r02';row.dataset.idea=item.key;title.textContent=item.title;desc.textContent=item.desc;go.type='button';go.textContent='看看';go.disabled=memoryBusy();
   copy.append(title,desc);row.append(copy,go);go.onclick=()=>{if(memoryBusy())return;$('#journeyDialog').close();actions[item.key]?.();};list.append(row);}
  if(!ideas.length){const p=document.createElement('p');p.textContent='先结束当前活动，再随心选择。';list.append(p);}
  return;
 }
 const choices=solo?[...journeyPlaces.filter(v=>v.group!=='together'),{group:'explore',title:'一个人的诗与远方',action:'date',desc:'九处休闲地点，烟花、风筝、影院、晚餐与纪念卡。'},{group:'explore',title:'独自远航',scene:'town',point:[870,460],radius:60,desc:'靠近码头后独自出海。'},{group:'explore',title:'欢乐游乐园',scene:'park',desc:'个人餐厅、环岛计时、宝石收集与机关遗迹。'},{group:'explore',title:'个人远征',scene:'home',desc:'回到海岸，在手册中选择职业与难度。'},{group:'life',title:'个人手账',action:'memory',desc:'保存小岛生活与未来来信。'}]:journeyPlaces;
 for(const item of choices.filter(v=>v.group===journeyGroup&&(v.scene!=='cave'||state.navigation?.names?.cave))){
  const row=document.createElement('article'),copy=document.createElement('div'),title=document.createElement('strong'),desc=document.createElement('p'),go=document.createElement('button');
  row.className='journey-row';title.textContent=item.title;desc.textContent=item.desc+(item.scene?' · '+placeName(item.scene):'')+(item.pair&&!partner?' · 等待伙伴上线':'');copy.append(title,desc);row.append(copy,go);
  go.textContent=item.action?'打开':'导航';go.disabled=!!state.navigation?.busy||item.scene==='mountain'&&!w.unlocked?.includes('mountain');
  if(go.disabled&&item.scene==='mountain')go.title='请先调查森林路标';
  go.onclick=()=>{if(memoryBusy())return;if(item.action){$('#journeyDialog').close();if(item.action==='memory')openMemory60();else if(item.action==='date')openDates();else $('#mailOpen').click();return;}setNavigation(item.point?{...item,label:item.title}:item.scene);setGuide(null);};
  list.append(row);
 }
}
for(const button of all('[data-journey]'))button.onclick=()=>{journeyGroup=button.dataset.journey;renderJourney();};
$('#journeyDialog').addEventListener('close',resetForDialog);


function renderAmbient(){const a=state?.atmosphere,visible=!!a&&!state.combat&&!state.party;const own=me(),umbrella=$('#umbrellaToggle');umbrella.hidden=!visible||!own||!['home','town','forest','mountain','island','park','yard60','coastfarm','bamboo','lostruins','hiddenbay'].includes(own.scene)||a.weather!=='rain';umbrella.textContent=own?.umbrella?'收伞':'撑伞';umbrella.setAttribute('aria-pressed',String(!!own?.umbrella));umbrella.disabled=!connected||!!state.invite||!!state.race||!!state.activity;$('#ambientStatus').hidden=!visible;if(visible){const hr=Math.floor(a.hour),min=Math.floor(a.hour%1*60);$('#ambientClock').title=`完整昼夜周期 ${Math.round((a.dayDuration||300)/60)} 分钟`;const clock=$('#ambientClock'),season=({spring:'春',summer:'夏',autumn:'秋',winter:'冬'})[a.season]||'',phase={dawn:'清晨',day:'白昼',dusk:'黄昏',night:'夜晚'}[a.phase],weather={clear:'晴',rain:'雨',mist:'雾'}[a.weather],time=`${String(hr).padStart(2,'0')}:${String(min).padStart(2,'0')}`;clock.title+=(season?' · 岛屿'+season+'季（循环，无限时奖励）':'');clock.setAttribute('aria-label',`${time} · ${phase} · ${season?season+'季 · ':''}${weather}`);clock.textContent=hybridControls()?`${time} · ${season}${weather}`:`${time} · ${phase} · ${season}${weather}`;}updateAmbientAudio();updateMusic();playHearth60();}
$('#umbrellaToggle').onclick=()=>send({type:'atmosphere',action:'umbrella'});
const hearthHeard60=new Map();
function playHearth60(){const own=me();if(!connected||!own||!sound||!ambientEnabled||document.hidden)return;for(const p of state.players){const pose=p.lifePose;if(p.scene!==own.scene||!['wash','cut','cook','serve','read'].includes(pose?.kind)||now()-pose.started>3||Math.hypot(p.x-own.x,p.y-own.y)>180)continue;const key=pose.kind+':'+pose.started;if(hearthHeard60.get(p.id)===key)continue;hearthHeard60.set(p.id,key);const clip=new Audio('/art/v25/v60a6-'+pose.kind+'.ogg');clip.volume=.26;clip.play().catch(()=>{});}}
function fadeAmbient(track,target,dispose=false){
 if(!track)return;clearInterval(ambientFades.get(track));const from=track.volume,start=performance.now();
 const timer=setInterval(()=>{const f=Math.min(1,(performance.now()-start)/650);track.volume=from+(target-from)*f;if(f===1){clearInterval(timer);ambientFades.delete(track);if(dispose){track.pause();track.removeAttribute('src');track.load();}}},40);ambientFades.set(track,timer);
}
function ambientSceneKey(){
 const a=state?.atmosphere,scene=me()?.scene;
 if(!ambientEnabled||!sound||!connected||!a||state.combat||document.hidden||!scene)return '';
 if(['interior','bedroom','kitchen60'].includes(scene))return a.weather==='rain'?'rain':'interior';
 if(scene==='cave')return 'cave';
 if(a.weather==='rain')return 'rain';
 if(scene==='park')return 'park';
 if(['home','town','sea','island'].includes(scene))return 'coast';
 if(a.phase==='night')return 'night';
 return scene==='mountain'?'mountain':'forest';
}
function disposeAmbient(track){if(!track)return;clearInterval(ambientFades.get(track));ambientFades.delete(track);track.pause();track.removeAttribute('src');track.load();}
function updateAmbientAudio(retryGesture=false){
 const key=ambientSceneKey();
 if(key!==ambientKey){const old=ambientTrack;ambientTrack=null;ambientKey=key;ambientBlocked='';if(old){if(key)fadeAmbient(old,0,true);else disposeAmbient(old);}}
 if(!key){for(const track of [...ambientFades.keys()])disposeAmbient(track);return;}
 if(retryGesture)ambientBlocked='';
 if(ambientTrack||ambientBlocked===key)return;
 const clip=new Audio('/art/v25/'+(['rain','coast','forest'].includes(key)?'ambient36-':'ambient7-')+key+'.ogg');
 ambientTrack=clip;clip.loop=true;clip.volume=0;
 clip.play().then(()=>{if(ambientTrack===clip&&ambientSceneKey()===key)fadeAmbient(clip,['interior','bedroom','kitchen60'].includes(me()?.scene)&&key==='rain'?.15:.25);else if(!ambientFades.has(clip))disposeAmbient(clip);}).catch(()=>{if(ambientTrack===clip){ambientTrack=null;ambientBlocked=key;}disposeAmbient(clip);});
}
// Autoplay rejection must not trigger retries on every network snapshot.
// A new trusted pointer/key gesture is the only retry for a blocked scene.
for(const event of ['pointerdown','keydown'])document.addEventListener(event,e=>{if(e.isTrusted&&ambientBlocked)updateAmbientAudio(true);},{capture:true,passive:true});

$('#ambientAudio').setAttribute('aria-pressed',String(ambientEnabled));$('#ambientAudio').onclick=()=>{ambientEnabled=!ambientEnabled;localStorage.setItem('banyu-ambient',ambientEnabled?'on':'off');$('#ambientAudio').setAttribute('aria-pressed',String(ambientEnabled));updateAmbientAudio(true);};document.addEventListener('visibilitychange',()=>updateAmbientAudio());
// Original 16-bar island theme, "山海相伴": soft plucked melody and warm broken chords.
// Render one quiet mono buffer once per page; no network request, no per-frame synthesis.
function buildBgmBuffer(context){
 const rate=22050,beat=.72,bars=16,len=Math.round(rate*beat*4*bars);
 const buffer=context.createBuffer(1,len,rate),out=buffer.getChannelData(0);
 const chords=[[48,55,60,64],[45,52,57,60],[41,48,53,57],[43,50,55,59],[48,55,60,64],[45,52,57,60],[41,48,53,57],[43,50,55,62],[45,52,57,60],[40,47,52,55],[41,48,53,57],[48,55,60,64],[41,48,53,57],[43,50,55,59],[48,55,60,64],[48,55,60,67]];
 const melody=[[72,76,79,null],[76,74,72,null],[69,72,76,74],[71,null,74,null],[72,76,81,79],[76,null,72,null],[69,72,74,76],[74,null,67,null],[72,76,81,null],[79,76,71,null],[69,72,77,76],[72,null,67,null],[69,72,76,74],[71,74,79,null],[76,74,72,null],[67,null,72,null]];
 function note(midi,start,duration,volume,soft){
  const offset=Math.round(start*beat*rate),count=Math.min(len-offset,Math.round(duration*beat*rate)),w=2*Math.PI*440*2**((midi-69)/12)/rate;
  const attack=Math.max(1,Math.round(rate*(soft ? .07 : .012))),release=Math.max(1,Math.round(rate*(soft ? .28 : .16)));
  for(let i=0;i<count;i++){
   const env=Math.min(1,i/attack,(count-1-i)/release)*Math.exp(-i/(rate*(soft ? 1.8 : .65)));
   const phase=w*i,tone=Math.sin(phase)+.17*Math.sin(2*phase)+.045*Math.sin(3*phase);
   out[offset+i]+=volume*env*tone;
  }
 }
 for(let bar=0;bar<bars;bar++){
  const start=bar*4,chord=chords[bar];
  note(chord[0],start,3.8,.11,true);
  for(let i=0;i<8;i++)note(chord[1+i%3],start+i*.5,.83,.075,true);
  for(let i=0;i<4;i++)if(melody[bar][i]!==null)note(melody[bar][i],start+i,1.25,.20,false);
 }
 // Fade only the loop edges; keep the phrase continuous and avoid a hard PCM seam.
 const edge=Math.round(rate*.06);let peak=0;
 for(let i=0;i<len;i++){out[i]*=Math.min(1,i/edge,(len-1-i)/edge);peak=Math.max(peak,Math.abs(out[i]));}
 if(peak>0)for(let i=0;i<len;i++)out[i]*=.82/peak;
 return buffer;
}
function stopMusic(){
 if(!musicSource)return;
 const source=musicSource;musicSource=null;
 try{source.stop();}catch{}
 source.disconnect();musicGain?.disconnect();musicGain=null;
}
function updateMusic(){
 const allowed=musicEnabled&&sound&&connected&&!!state&&!document.hidden&&!state.combat;
 if(!allowed||musicContext?.state!=='running'){stopMusic();return;}
 if(musicSource)return;
 try{
  musicBuffer??=buildBgmBuffer(musicContext);
  const source=musicContext.createBufferSource(),gain=musicContext.createGain();
  source.buffer=musicBuffer;source.loop=true;source.connect(gain);gain.connect(musicContext.destination);
  gain.gain.setValueAtTime(0,musicContext.currentTime);gain.gain.linearRampToValueAtTime(.24,musicContext.currentTime+.45);
  musicSource=source;musicGain=gain;source.start();
 }catch{stopMusic();}
}
function unlockMusic(){
 if(!musicEnabled||!sound||document.hidden)return;
 const Context=window.AudioContext||window.webkitAudioContext;if(!Context)return;
 try{
  if(!musicContext){musicContext=new Context();musicContext.addEventListener('statechange',updateMusic);}
  if(musicContext.state==='running')updateMusic();else musicContext.resume().then(updateMusic).catch(()=>{});
 }catch{}
}
$('#bgmToggle').setAttribute('aria-pressed',String(musicEnabled));
$('#bgmToggle').onclick=()=>{musicEnabled=!musicEnabled;localStorage.setItem('banyu-bgm',musicEnabled?'on':'off');$('#bgmToggle').setAttribute('aria-pressed',String(musicEnabled));updateMusic();if(musicEnabled)unlockMusic();};
for(const event of ['click','keydown'])document.addEventListener(event,e=>{if(e.isTrusted&&(!musicContext||musicContext.state!=='running'))unlockMusic();},{capture:true,passive:true});
document.addEventListener('visibilitychange',updateMusic);



// Contextual social actions work independently of the expedition handbook.
const socialModes={hand:'牵手同行',hug:'拥抱',dance:'共舞',pat:'摸摸头',cuddle:'温柔依偎',goodnight:'晚安拥抱'};
function renderCompanion(){
 const own=me(),other=state?.players.find(p=>p.id!==id),bond=state?.bond,active=!!socialModes[bond?.mode];
 const near=!!own&&!!other&&(own.scene||'home')===(other.scene||'home')&&['home','interior','bedroom','kitchen60','town','forest','mountain','island','cave','yard60','coastfarm','bamboo','lostruins','hiddenbay'].includes(own.scene||'home')&&Math.hypot(own.x-other.x,own.y-other.y)<=85;
 const visible=!soloPlay()&&connected&&!state?.dates57?.active&&!state?.combat&&!state?.party&&!state?.activity&&!state?.race&&(active||near&&!bond);
 const toggle=$('#companionToggle'),panel=$('#companionPanel');toggle.hidden=!visible;toggle.textContent=active?'互动中':'伙伴互动';
 if(!visible||state?.invite){panel.hidden=true;toggle.setAttribute('aria-expanded','false');}
 toggle.disabled=!!state?.invite;
 $('#companionName').textContent=other?.name||'伙伴';$('#companionChoices').hidden=active;$('#companionEnd').hidden=!active;
 $('#companionHint').textContent=active?(bond.mode==='hand'?(bond.leader===id?'你带路，伙伴可随时独立移动':'伙伴带路 · 移动即可松手'):`${socialModes[bond.mode]} · 随时可以结束`):'靠近伙伴，选择一个互动。双方同意后开始。';
 for(const b of all('[data-companion]')){b.hidden=b.dataset.companion==='goodnight'&&own?.scene!=='bedroom';b.disabled=!near||!!state?.invite||!!bond;}
}
$('#companionToggle').onclick=()=>{const panel=$('#companionPanel');panel.hidden=!panel.hidden;$('#companionToggle').setAttribute('aria-expanded',String(!panel.hidden));};
$('#companionClose').onclick=()=>{$('#companionPanel').hidden=true;$('#companionToggle').setAttribute('aria-expanded','false');};
$('#companionEnd').onclick=()=>send({type:'interaction',action:'stop'});
for(const b of all('[data-companion]'))b.onclick=()=>{resetInput();send({type:'interaction',action:b.dataset.companion});$('#companionClose').click();};

let areaExpanded=!touchControls.matches,areaScene='',areaDate64='';
function renderAreaPanel(scene){
 const safe=['home','interior','bedroom','kitchen60','town','forest','mountain','park','cave','yard60','coastfarm','bamboo','lostruins','hiddenbay'].includes(scene)&&!state?.combat&&!state?.party;
 const dateKey=quiet64&&state?.dates57?.active?.id||'';
 if(areaScene!==scene||areaDate64!==dateKey){areaScene=scene;areaDate64=dateKey;areaExpanded=!dateKey&&((!touchControls.matches&&!(scene==='home'&&state?.story_rebirth?.done<3))||(soloPlay()&&scene==='park'));}
 document.body.classList.toggle('quiet-date64',!!dateKey);
 const button=$('#areaToggle');button.hidden=!safe;button.textContent=areaExpanded?'收起区域':scene==='interior'?'小屋菜单':'区域';button.setAttribute('aria-expanded',String(areaExpanded));document.body.classList.toggle('area-collapsed',safe&&!areaExpanded);
}
$('#areaToggle').onclick=()=>{areaExpanded=!areaExpanded;renderAreaPanel(me()?.scene||'home');};

// Keep draft fields outside the rendered list, so frequent world snapshots never erase a message.
let mailSignature='', mailPending=null;
const giftNames={flower:'一束花',shell:'海边贝壳',star:'一颗星星'};
function renderMailbox(){
 const box=state?.world?.mail42||[],unread=box.filter(v=>v.to===id&&!v.read).length,open=$('#mailOpen');
 open.textContent='信箱'+(unread?' · '+unread:'');open.disabled=!connected||!!state?.combat||!!state?.party||!!state?.invite;
 if(mailPending&&box.some(v=>v.from===id&&!mailPending.ids.includes(v.id)&&v.text===mailPending.text&&v.gift===mailPending.gift)){$('#mailText').value='';$('#mailGift').value='';mailPending=null;}
 if(mailPending&&performance.now()-mailPending.at>2500)mailPending=null;
 if(!$('#mailDialog').open)return;
 $('#mailSend').disabled=!connected||!!mailPending||!!state?.combat||!!state?.party||!!state?.invite;$('#mailText').disabled=$('#mailGift').disabled=!!mailPending;
 const signature=JSON.stringify([id,box,connected]);if(signature===mailSignature)return;mailSignature=signature;
 $('#mailSummary').textContent=`${unread} 封未读 · 最近 ${box.length} 封来往信件`;
 const list=$('#mailList');list.replaceChildren();for(const item of [...box].reverse()){
  const entry=document.createElement('article'),title=document.createElement('strong'),stamp=document.createElement('small'),text=document.createElement('p');
  title.textContent=(item.from===id?'我寄出的心意':item.name+'的来信')+(item.to===id&&!item.read?' · 未读':'')+(item.gift?' · '+giftNames[item.gift]:'');stamp.textContent=new Date(item.at*1000).toLocaleString();text.textContent=item.text;entry.append(title,stamp,text);
  if(item.to===id&&!item.read){const b=document.createElement('button');b.type='button';b.textContent='标记已读';b.onclick=()=>send({type:'mail',action:'read',id:item.id});entry.append(b);}list.append(entry);
 }if(!box.length)list.textContent='还没有来信，写下你们的第一份心意吧。';
}
$('#mailOpen').onclick=()=>{if(!connected||state?.combat||state?.party||state?.invite)return;resetForDialog();mailSignature='';$('#mailDialog').showModal();renderMailbox();};
$('#mailDialog').addEventListener('close',resetForDialog);
$('#mailCompose').onsubmit=e=>{e.preventDefault();const text=$('#mailText').value.trim(),gift=$('#mailGift').value;if(!text&&!gift){notice('请输入留言或选择礼物');return;}if(!connected||mailPending)return;mailPending={text,gift,ids:(state?.world?.mail42||[]).map(v=>v.id),at:performance.now()};send({type:'mail',action:'send',text,gift});renderMailbox();};

// 4.7: durable shared scrapbook, calendar dates, wishes and optional mood cards.
let memoryMode='notes',memoryEdit=null,memorySignature='',memoryPending=null;
const memoryLabels={notes:'回忆',dates:'纪念日',wishes:'愿望',moods:'心情'};
const moodLabels={happy:'开心',miss:'想你',tired:'有点累',quiet:'想安静待一会儿',excited:'期待一起玩'};
function memoryBusy(){return !connected||!state||!!(state.combat||state.party||state.invite||state.activity||state.race);}
function memorySend(action,extra={}){return !memoryBusy()&&send({type:'memory',kind:memoryMode,action,...extra});}
function resetMemoryForm(){
 memoryEdit=null;memoryPending=null;$('#memoryName').value='';$('#memoryText').value='';$('#memoryDate').value='';$('#memoryMood').value='happy';memorySignature='';
}
function openMemories(mode='notes'){
 if(memoryBusy())return;resetForDialog();memoryMode=mode;resetMemoryForm();if(!$('#memoryDialog').open)$('#memoryDialog').showModal();renderMemories();
}
function memoryButton(label,fn,disabled=false){const b=document.createElement('button');b.type='button';b.textContent=label;b.disabled=disabled||memoryBusy();b.onclick=fn;return b;}
function memoryElement(tag,text){const e=document.createElement(tag);e.textContent=text;return e;}
// Annual anniversaries use the viewer's calendar day, not the accelerated world clock.
function anniversaryDays(value,today=new Date()){
 const parts=value.split('-').map(Number),year=today.getFullYear(),start=Date.UTC(year,today.getMonth(),today.getDate());
 const occurrence=y=>Date.UTC(y,parts[1]-1,Math.min(parts[2],new Date(Date.UTC(y,parts[1],0)).getUTCDate()));
 const first=Date.parse(value+'T00:00:00Z');if(first>start)return Math.round((first-start)/86400000);
 let target=occurrence(year);if(target<start)target=occurrence(year+1);return Math.round((target-start)/86400000);
}
function renderMemories(){
 const d=state?.world?.memory47||{},busy=memoryBusy(),dialog=$('#memoryDialog');$('#memoryOpen').disabled=busy;if(!dialog.open)return;
 const mood=memoryMode==='moods',dates=memoryMode==='dates',items=d[memoryMode]||[];
 if(memoryPending){const p=memoryPending;const found=p.mode==='moods'?d.moods?.[String(id)]?.mood===p.mood&&d.moods?.[String(id)]?.text===p.text:items.some(v=>v.by===id&&v.title===p.title&&v.text===p.text&&(!dates||v.date===p.date)&&(p.id?v.id===p.id:!p.ids.includes(v.id)));if(found)resetMemoryForm();else if(performance.now()-p.at>4000)memoryPending=null;}
 for(const b of all('[data-memory]')){b.setAttribute('aria-pressed',String(b.dataset.memory===memoryMode));b.disabled=!!memoryPending;}
 $('#memoryName').hidden=$('#memoryNameLabel').hidden=mood;$('#memoryName').required=!mood;$('#memoryDate').hidden=$('#memoryDateLabel').hidden=!dates;$('#memoryDate').required=dates;$('#memoryMood').hidden=$('#memoryMoodLabel').hidden=!mood;$('#memoryText').maxLength=mood?80:160;
 $('#memorySave').textContent=memoryPending?'保存中…':mood?'留下心情':memoryEdit?'保存修改':'添加'+memoryLabels[memoryMode];$('#memoryCancel').hidden=!memoryEdit;$('#memoryClear').hidden=!mood;$('#memoryClear').disabled=busy||!!memoryPending||!d.moods?.[String(id)];$('#memoryCancel').disabled=!!memoryPending;
 for(const el of ['memoryName','memoryText','memoryDate','memoryMood','memorySave'])$('#'+el).disabled=busy||!!memoryPending;
 $('#memoryPinHint').hidden=$('#memoryJournal').hidden=memoryMode!=='notes';
 const sig=JSON.stringify([memoryMode,items,id,busy,d.moods,state?.players.map(p=>[p.id,p.name]),memoryEdit,new Date().toDateString()]);if(sig===memorySignature)return;memorySignature=sig;
 const list=$('#memoryList');list.replaceChildren();const name=slot=>slot===id?'我':state?.players.find(p=>p.id===slot)?.name||'伙伴';
 if(mood){$('#memorySummary').textContent='双方各自保留最新心情，离线也能看见。';for(const slot of [id,1-id]){const v=d.moods?.[String(slot)],card=document.createElement('article');card.append(memoryElement('strong',name(slot)+' · '+(v?moodLabels[v.mood]:'暂未留下心情')));if(v){card.append(memoryElement('small',new Date(v.at*1000).toLocaleString()));if(v.text)card.append(memoryElement('p',v.text));}list.append(card);}return;}
 $('#memorySummary').textContent=`已保存 ${items.length}/${{notes:60,dates:12,wishes:30}[memoryMode]} 条${memoryMode==='wishes'?' · 双方确认才算实现':''}`;
 if(!items.length)list.append(memoryElement('p','还没有'+memoryLabels[memoryMode]+'，从第一条开始吧。'));
 for(const v of [...items].reverse()){
  const card=document.createElement('article');card.append(memoryElement('strong',v.title),memoryElement('small',`${name(v.by)} · ${new Date(v.at*1000).toLocaleString()}`));
  if(v.source)card.append(memoryElement('small','旅行收藏 · '+new Date(v.source.at*1000).toLocaleString()));
  if(v.date){const days=anniversaryDays(v.date);card.append(memoryElement('p','纪念日期：'+v.date),memoryElement('small',days===0?'今天就是纪念日 ♥':`距离下一次纪念日 ${days} 天`));}if(v.text)card.append(memoryElement('p',v.text));
  if(memoryMode==='wishes')card.append(memoryElement('small',v.completed?'已共同实现 · '+new Date(v.completed*1000).toLocaleDateString():`双方确认 ${v.done?.length||0}/2`));
  const actions=document.createElement('div');actions.className='memory-actions';const liked=v.hearts?.includes(id);actions.append(memoryButton(`${liked?'♥':'♡'} ${v.hearts?.length||0}`,()=>memorySend('heart',{id:v.id,value:!liked})));
  if(memoryMode==='wishes'&&!v.completed){const confirmed=v.done?.includes(id);actions.append(memoryButton(confirmed?'撤回确认':'确认实现',()=>memorySend('wish',{id:v.id,value:!confirmed})));}
  if(v.by===id){if(!v.completed)actions.append(memoryButton('编辑',()=>{memoryEdit=v.id;$('#memoryName').value=v.title;$('#memoryText').value=v.text;$('#memoryDate').value=v.date||'';memorySignature='';renderMemories();$('#memoryName').focus();},!!memoryPending));actions.append(memoryButton('删除',()=>{confirmGame('移除这条纪念记录？',()=>{memorySend('remove',{id:v.id});if(memoryEdit===v.id)resetMemoryForm();});},!!memoryPending));}
  card.append(actions);list.append(card);
 }
}
$('#memoryOpen').onclick=()=>openMemory60();$('#memory60Open').onclick=()=>openMemory60();$('#memoryJournal').onclick=()=>{$('#memoryDialog').close();openLife('journal');};
for(const b of all('[data-memory]'))b.onclick=()=>{if(memoryPending)return;memoryMode=b.dataset.memory;resetMemoryForm();renderMemories();};
$('#memoryDialog').addEventListener('close',()=>{resetForDialog();resetMemoryForm();});$('#memoryCancel').onclick=()=>{resetMemoryForm();renderMemories();};$('#memoryClear').onclick=()=>memorySend('clear_mood');
$('#memoryCompose').onsubmit=e=>{e.preventDefault();if(memoryBusy()||memoryPending)return;const data={title:$('#memoryName').value.trim(),text:$('#memoryText').value.trim(),date:$('#memoryDate').value,mood:$('#memoryMood').value};const action=memoryMode==='moods'?'mood':memoryEdit?'edit':'add';const pending={...data,id:memoryEdit,mode:memoryMode,ids:(Array.isArray(state.world.memory47?.[memoryMode])?state.world.memory47[memoryMode]:[]).map(v=>v.id),at:performance.now()};if(memorySend(action,{...data,id:memoryEdit})){memoryPending=pending;renderMemories();}};

// Fullscreen must originate from an explicit user gesture. Safari/WebView may reject it.
const fullscreenButton=$('#fullscreen');
function fullscreenActive(){return !!(document.fullscreenElement||document.webkitFullscreenElement);}
function standaloneActive(){return !!(navigator.standalone||matchMedia('(display-mode: standalone)').matches||matchMedia('(display-mode: fullscreen)').matches);}
function canFullscreen(){return !!(document.documentElement.requestFullscreen||document.documentElement.webkitRequestFullscreen)&&(document.fullscreenEnabled!==false||!!document.webkitFullscreenEnabled);}
let immersiveLock='not-requested',fullscreenAttempt='not-requested',orientationAttempt=false;
function immersiveMode(){return androidShell?'android-shell':fullscreenActive()?'native-fullscreen':standaloneActive()?'standalone':'web-viewport';}
function syncOrientationGate(){
 syncVirtualLandscape();orientationBlocked=false;const b=$('#fullscreen'),mode=immersiveMode();
 b.hidden=androidShell||standaloneActive();b.textContent=fullscreenActive()?'退出全屏':'全屏';b.setAttribute('aria-pressed',String(fullscreenActive()));
 b.title=mode==='native-fullscreen'?'系统全屏 · '+(virtualLandscape()?'网页旋转':'横屏'):mode==='standalone'?'独立应用窗口':'尝试系统全屏（微信可能限制）';
}
async function lockNativeLandscape(){
 if(androidShell||!hybridControls()||orientationAttempt||immersiveLock==='locked'||(!fullscreenActive()&&!standaloneActive()))return;
 if(typeof screen.orientation?.lock!=='function'){immersiveLock='unsupported';return;}
 orientationAttempt=true;immersiveLock='pending';
 try{await screen.orientation.lock('landscape');immersiveLock='locked';}
 catch{immersiveLock='denied';}finally{orientationAttempt=false;syncOrientationGate();syncViewportR08();}
}
async function requestImmersiveR09(){
 if(androidShell)return;
 if(immersivePending)return;
 if(fullscreenActive()||standaloneActive()){await lockNativeLandscape();return;}
 if(!canFullscreen()){immersiveFallback=true;fullscreenAttempt='unsupported';syncOrientationGate();return;}
 immersivePending=true;fullscreenAttempt='pending';
 try{
  await (document.documentElement.requestFullscreen||document.documentElement.webkitRequestFullscreen).call(document.documentElement);
  fullscreenAttempt=fullscreenActive()?'granted':'requested';
  if(fullscreenActive())await lockNativeLandscape();
 }catch{immersiveFallback=true;fullscreenAttempt='denied';}
 finally{immersivePending=false;syncOrientationGate();syncViewportR08();}
}
fullscreenButton.onclick=async()=>{
 if(fullscreenActive()){try{await (document.exitFullscreen||document.webkitExitFullscreen).call(document);}catch{}}
 else{await requestImmersiveR09();if(!fullscreenActive()&&!standaloneActive())notice(/MicroMessenger/i.test(navigator.userAgent)?'微信限制系统全屏；已使用网页横屏。可从右上角菜单在系统浏览器打开。':'浏览器限制系统全屏；可尝试在主屏幕独立打开。');}
 syncOrientationGate();
};
for(const event of ['fullscreenchange','webkitfullscreenchange'])document.addEventListener(event,()=>{
 if(fullscreenActive()){fullscreenAttempt='granted';void lockNativeLandscape();}
 else{if(immersiveLock==='locked')try{screen.orientation.unlock();}catch{}immersiveLock='not-requested';}
 syncOrientationGate();syncViewportR08();
});

// One same-document guard per active mobile session. Never intercept external
// navigation on the login screen and never synthesize OS/WebView privileges.
const backKey='banyuMobileBackV1';
let mobileBackCount=0,mobileBackLast='',backBusy=false;
function armMobileBack(){
 if(androidShell||!hybridControls()||history.state?.[backKey]==='guard')return;
 try{
  history.replaceState({...history.state,[backKey]:'base'},'',location.href);
  history.pushState({...history.state,[backKey]:'guard'},'',location.href);
 }catch{}
}
function backLayer(){
 if(textEditor(document.activeElement)){document.activeElement.blur();return 'keyboard';}
 const dialogs=all('dialog[open]');
 if(dialogs.length){
  const d=dialogs.at(-1);
  // A nested choice or action is topmost even when its DOM order differs.
  const choice=$('#expeditionChoiceDialog'),action=$('#actionDialog'),inv=$('#inviteDialog');
  if(choice?.open){choice.close();return 'dialog';}
  if(action.open){action.close('cancel');return 'dialog';}
  if(inv.open&&state?.invite){
   const i=state.invite;inviteCommand(i.phase==='pending'&&i.by!==id?'invite_reject':'invite_cancel');return 'invite';
  }
  d.close();return 'dialog';
 }
 if(!$('#towerTools').hidden&&$('#towerTools').classList.contains('open')){setTowerTools(false);return 'menu';}
 if(document.body.classList.contains('more-open')){$('#moreToggle').click();return 'menu';}
 if($('#expeditions').classList.contains('open')){$('#menu').click();return 'menu';}
 if(!$('#companionPanel').hidden){$('#companionClose').click();return 'menu';}
 if(view476){setView476(false);return 'view';}
 if(!connected||!me()){
  if(!$('#lobby').hidden&&joining){returnToLobby();return 'login';}
  notice('连接恢复后再返回家园；也可使用连接面板返回登录。');return 'connection';
 }
 if(state.invite){notice('请先处理当前邀请。');return 'invite';}
 if(state.combat){confirmGame('确定结束本次远征，返回家园？',leaveExpedition);return 'expedition';}
 if(state.party){confirmGame('确定结束当前挑战，返回广场？',()=>partySend(state.party?.phase==='done'?'return':'cancel'));return 'activity';}
 if(state.activity||state.race||state.dates57?.active){notice('请先通过当前活动的结束入口退出，再返回家园。');return 'activity';}
 if(me().scene!=='home'){
  if(navAuto?.goal==='home'){notice('正在返回家园，请沿路线前进。');return 'home-route';}
  if(state.navigation?.busy){notice('请先结束当前活动。');return 'activity';}
  setNavigation('home');beginAutoNavigation();
  if(!navAuto)notice('请依照地图返回家园；共同航行需要伙伴配合。');
  else notice('正在按正常路线返回家园。海上入口仍需确认互动。');
  return 'home-route';
 }
 confirmGame('返回登录界面？家园存档会保留。',returnToLobby);return 'lobby-confirm';
}
addEventListener('popstate',event=>{
 if(androidShell||event.state?.[backKey]!=='base'||!hybridControls()||backBusy)return;
 mobileBackCount++;
 const active=$('#lobby').hidden||joining||textEditor(document.activeElement);
 if(!active){mobileBackLast='exit';history.back();return;}
 backBusy=true;
 try{armMobileBack();mobileBackLast=backLayer();}finally{backBusy=false;}
});
document.addEventListener('focusin',e=>{
 if(!hybridControls()||!textEditor(e.target))return;
 if(editingLandscape===null){editingLandscape=virtualLandscape();editingHeight=window.visualViewport?.height||innerHeight;}
 armMobileBack();syncViewportR08();
});
document.addEventListener('focusout',()=>{
 queueMicrotask(()=>{if(textEditor(document.activeElement))return;editingLandscape=null;editingHeight=0;keyboardRaised=false;syncVirtualLandscape();syncViewportR08();});
});
screen.orientation?.addEventListener?.('change',()=>{
 if(editingLandscape!==null)editingLandscape=!landscapeTouch.matches;
 syncOrientationGate();syncViewportR08();
});
// Native host calls the same authoritative return layers; no synthetic browser history.
if(androidShell){
 window.banyuAndroidBack=()=>{
  if(backBusy)return true;
  mobileBackCount++;
  if(!$('#lobby').hidden&&!joining&&!textEditor(document.activeElement)&&!all('dialog[open]').length){mobileBackLast='exit';return false;}
  backBusy=true;
  try{mobileBackLast=backLayer();return true;}finally{backBusy=false;}
 };
 window.banyuAndroidPause=()=>resetInput();
 window.banyuAndroidResume=()=>{syncTouchLayout();resumeGameConnection();};
}
window.banyuImmersiveDiagnostics=()=>({mode:immersiveMode(),fullscreen:fullscreenActive(),standalone:standaloneActive(),fullscreenAttempt,orientationLock:immersiveLock,rotated:virtualLandscape(),keyboardRaised,editing:textEditor(document.activeElement),guard:history.state?.[backKey]||null,backCount:mobileBackCount,lastBack:mobileBackLast});


// 5.7: choice of outings, real route, consent and durable illustrated postcards.
let dateTab='places',dateSignature='';
const dateWeather={clear:'晴天',rain:'雨天',mist:'薄雾'},datePhase={dawn:'清晨',day:'白昼',dusk:'黄昏',night:'星夜'};
function openDates(){if(memoryBusy()||all('dialog[open]').length)return;resetForDialog();dateSignature='';$('#dateDialog').showModal();renderDates();}
function dateButton(text,fn,disabled=false){const b=document.createElement('button');b.textContent=text;b.type='button';b.disabled=disabled;b.onclick=fn;return b;}
function dateEl(tag,text,cls){const el=document.createElement(tag);if(text)el.textContent=text;if(cls)el.className=cls;return el;}
function dateNear(p,spot){return !!p&&p.scene===spot.scene&&Math.hypot(p.x-spot.point[0],p.y-spot.point[1])<=66;}
function dateImage(spot,base=false){const im=document.createElement('img');im.loading='lazy';im.src=spot.coverArt?'/art/v25/'+spot.coverArt+'.webp':'/art/v25/v57-'+(base||soloPlay()?'base-':'date-')+(spot.cardArt||spot.id)+'.webp';im.alt=spot.name;return im;}
const skyStyles64={fireworks:{gold:'金色星雨',rose:'蔷薇爱心',blue:'海蓝星星'},kite:{butterfly:'蝴蝶',star:'星星',heart:'爱心',rabbit:'小兔'},cinema:{ocean:'海风物语',forest:'森林漫游',stars:'星河旅人'},dinner:{sea:'海味晚餐',garden:'花园蔬食',dessert:'甜蜜茶点'}};
function skyControls64(active){
 const options=skyStyles64[active.key];if(!options)return null;
 const box=dateEl('div','','date57-actions sky64-controls');const waiting=active.key==='fireworks'&&active.effect&&now()-active.effect.at<8;
 for(const [style,name] of Object.entries(options)){
  const selected=active.effect?.style===style,button=dateButton(name,()=>{if(send({type:'date57',action:'effect',id:active.id,style})&&active.key==='fireworks')$('#dateDialog').close();},!!waiting||active.key!=='fireworks'&&selected);
  button.setAttribute('aria-pressed',String(selected));box.append(button);
 }
 return box;
}
function skyCard64(photo,entry){
 const style=entry?.effect?.style;if(!skyStyles64[entry?.spot]?.[style])return;
 const mark=dateEl('span',skyStyles64[entry.spot][style],'sky64-card-mark');mark.dataset.style=style;photo.append(mark);
}
function renderDates(){
 const btn=$('#dateOpen'),dialog=$('#dateDialog'),d=state?.dates57,own=me(),partner=state?.players.find(p=>p.id!==id),active=d?.active;
 const solo=soloPlay();btn.hidden=false;btn.textContent=solo?(active?'赏景中':'旅行'):(active?'约会中':'约会');btn.disabled=!d||memoryBusy();
 if(!dialog.open||!d||!own)return;
 const near=d.spots.map(s=>[s.id,dateNear(own,s),dateNear(partner,s),s.unlocked]),suggestion=dateSuggestionR02(state,id);
 const album=state.world.dates57?.album||[],busy=!!state.bond||memoryBusy();
 const signature=JSON.stringify(dateTab==='album'?[room,solo,dateTab,album]:[room,solo,dateTab,active?{id:active.id,key:active.key,saved:active.saved,started:active.started,effect:active.effect,moment:active.moment}:null,near,suggestion,busy,!!partner,state.atmosphere?.phase,state.atmosphere?.weather,active?now()-active.started>=2:false,active?.effect?now()-active.effect.at>=1.5:false,active?.effect?now()-active.effect.at>=8:false]);
 if(signature===dateSignature)return;dateSignature=signature;
 $('#dateTitle').textContent=solo?(active?'享受这一刻':'一个人的诗与远方'):(active?'正在享受约会':'今天去哪里约会');
 $('#datePlaces').textContent=solo?'赏景地点':'约会地点';$('#dateAlbum').textContent=solo?'个人纪念卡':'共同纪念卡';
 $('#dateHint').textContent=solo?(active?'不赶时间，移动或主动结束即可离开。':'九处休闲地点，无门票、无打卡。走到喜欢的地方，坐一小会儿。'):active?'移动或主动结束即可离开，不影响伙伴的进度。':'无门票、无打卡。各自导航抵达后，双方确认即可。';
 $('#datePlaces').setAttribute('aria-pressed',String(dateTab==='places'));$('#dateAlbum').setAttribute('aria-pressed',String(dateTab==='album'));
 const body=$('#dateBody');body.replaceChildren();
 if(dateTab==='album'){
  if(!album.length){body.append(dateEl('p',solo?'这里还没有纪念卡。遇见喜欢的风景，就留下这一刻。':'这里还没有纪念卡。和伙伴度过一段时光后，可以自愿留下回忆。'));return;}
  const list=dateEl('div','','date57-album');for(const entry of album.slice().reverse()){
   const spot=d.spots.find(s=>s.id===entry.spot);if(!spot)continue;
   const card=dateEl('article','','date57-card');const photo=dateEl('div','','date57-photo');photo.append(dateImage(spot,true));photo.dataset.phase=entry.phase;photo.dataset.weather=entry.weather;skyCard64(photo,entry);
   const poses=dateEl('div','','date57-poses');for(const q of entry.players){const img=document.createElement('img');wardrobePhoto60(img,q);poses.append(img);}photo.append(poses);card.append(photo,dateEl('strong',entry.title),dateEl('small',entry.players.map(q=>q.name).join(' & ')+' · '+new Date(entry.at*1000).toLocaleString()),dateEl('small',[({spring:'春日',summer:'夏日',autumn:'秋日',winter:'冬日'})[entry.islandSeason],datePhase[entry.phase],dateWeather[entry.weather],entry.moment].filter(Boolean).join(' · ')));list.append(card);
  }body.append(list);return;
 }
 if(active){const spot=d.spots.find(s=>s.id===active.key);if(!spot)return;const box=dateEl('article','','date57-active');box.append(dateImage(spot));const copy=dateEl('div');copy.append(dateEl('h3',spot.name+' · '+spot.action),dateEl('p',active.moment||'不赶时间，静静享受这一刻。'),dateEl('small',`${datePhase[state.atmosphere?.phase]||''} · ${dateWeather[state.atmosphere?.weather]||''}`));const sky=skyControls64(active);if(sky){copy.append(dateEl('small',active.key==='fireworks'?'选择形状与配色，点亮一场烟花。':active.key==='kite'?'选择喜欢的风筝。':active.key==='cinema'?'选择原创动态风景短片，回到场景欣赏。':'选择晚餐主题，自由享受，无需食材。'));copy.append(sky);}const row=dateEl('div','','date57-actions');row.append(dateButton(active.saved?'已收藏纪念卡':'收藏这一刻',()=>send({type:'date57',action:'save',id:active.id}),active.saved||now()-active.started<2||(active.key==='fireworks'&&(!active.effect||now()-active.effect.at<1.5))),dateButton(solo?'结束赏景':'结束约会',()=>{send({type:'date57',action:'stop',id:active.id});dialog.close();}),dateButton('回到风景',()=>dialog.close()));copy.append(row);box.append(copy);body.append(box);return;}
 const intro=dateEl('section','','date57-suggestion');if(suggestion){intro.append(dateEl('strong','此刻可以去 · '+suggestion.name),dateEl('p',suggestion.reason+' 只是建议，所有地点仍可自由选择。'));}else{intro.append(dateEl('strong',solo?'慢慢看风景':!partner?'错峰也能留下心意':'随心选择'),dateEl('p',!solo&&!partner?'伙伴暂时离线，可以先看看地点，或回小屋留下心意。':'没有每日任务，也没有错过的奖励。'));if(!solo&&!partner)intro.append(dateButton('回家看看',()=>{dialog.close();openLife('welcome53');},busy));}body.append(intro);
 const list=dateEl('div','','date57-grid');for(const spot of d.spots){const a=dateNear(own,spot),b=dateNear(partner,spot),card=dateEl('article','','date57-card');card.dataset.spot=spot.id;card.append(dateImage(spot),dateEl('strong',spot.name),...(suggestion?.id===spot.id?[dateEl('small','此刻推荐','date57-pick')]:[]),dateEl('small',placeName(spot.scene)+' · '+spot.hint),dateEl('small',!spot.unlocked?'请先解锁对应地点':solo?(a?'已抵达 · 可以赏景':'前往赏景地点'):!partner?'伙伴离线，可先去看看':a&&b?'两人均已抵达':a?'你已抵达，等待伙伴':b?'伙伴已抵达':'前往约会地点','date57-status'));
 const row=dateEl('div','','date57-actions');row.append(dateButton(a?'已抵达':'导航',()=>{dialog.close();setNavigation({scene:spot.scene,point:spot.point,radius:48,label:spot.name});setGuide(null);},!spot.unlocked||a||memoryBusy()),dateButton(solo?'开始赏景':'邀请约会',()=>{dialog.close();send({type:'date_invite',spot:spot.id});},!spot.unlocked||!a||(!solo&&!b)||busy));card.append(row);list.append(card);}body.append(list);
}
$('#dateOpen').onclick=openDates;$('#datePlaces').onclick=()=>{dateTab='places';renderDates();};$('#dateAlbum').onclick=()=>{dateTab='album';renderDates();};$('#dateDialog').addEventListener('close',resetForDialog);

// 5.8: one shared catalog, cosmetic controls and a wall-mounted display.
let collectionTab58='nature',collectionSig58='';
const collectionTabs58={together:'长久的陪伴',nature:'自然',travel:'旅行与故事',wardrobe:'衣橱',furniture:'家具',pet:'宠物',display:'小屋陈列'};
function ensureWardrobe58(){for(const q of state?.collections58?.catalog||[]){if(q.category!=='wardrobe'||$(`[data-outfit="${q.look}"]`))continue;const b=dateButton('',()=>send({type:'look',index:q.look}));b.dataset.outfit=q.look;b.setAttribute('aria-pressed','false');const im=document.createElement('img');im.src='/art/v25/'+q.art+'.webp';im.alt='';b.append(im,dateEl('span',q.name),dateEl('small','选择'));$('#wardrobeGrid').append(b);}}
function collectionImage58(q){const im=document.createElement('img');im.src='/art/v25/'+q.art+'.webp';im.alt=q.name;im.loading='lazy';return im;}
function collectionSend58(action,fields={}){send({type:'collection58',action,revision:state.world.collection58.revision,...fields});}
function collectionNav58(q){$('#collectionDialog').close();setNavigation({scene:q.scene,point:q.point,radius:55,label:q.name});setGuide(null);}
function renderCollections58(){
 const btn=$('#collectionOpen'),dlg=$('#collectionDialog');if(!btn||!dlg)return;const entries=state?.collections58?.catalog,d=state?.world?.collection58,p=me();btn.disabled=!entries||memoryBusy()||!!state?.dates57?.active;
 if(!dlg.open||!entries||!d||!p)return;
 const own=d.owned||{},inside=p.scene==='interior',busy=memoryBusy()||!!state.bond||!!state.dates57?.active;
 const near=q=>q.point&&p.scene===q.scene&&Math.hypot(p.x-q.point[0],p.y-q.point[1])<=85;
 const sig=JSON.stringify([collectionTab58,collectionTab58==='together'?[state.world.together59,Object.values(state.world.home44?.flowers||{}).map(f=>f.ready<=now()),p.scene, state.players.length]:null,d.revision,p.look,inside,busy,entries.filter(q=>q.point).map(q=>[q.id,!!near(q),q.unlocked]),state.world.dates57?.album?.map(e=>e.id)]);
 if(sig===collectionSig58)return;collectionSig58=sig;
 $('#collectionSummary').textContent=`${soloPlay()?'个人':'共同'}收藏 ${Object.keys(own).length}/${entries.length} · 永久收录，无签到、抽卡或期限。原有六款免费服装另计。`;
 const tabs=$('#collectionTabs');tabs.replaceChildren();if(soloPlay()&&collectionTab58==='together')collectionTab58='nature';
 for(const [k,n] of Object.entries(collectionTabs58)){if(soloPlay()&&k==='together')continue;const b=dateButton(n,()=>{collectionTab58=k;collectionSig58='';renderCollections58();});b.setAttribute('aria-pressed',String(k===collectionTab58));tabs.append(b);}
 const body=$('#collectionBody');body.replaceChildren();
 if(collectionTab58==='together'){renderTogether59(body,busy);return;}
 if(collectionTab58==='display'){
  body.append(dateEl('p',inside?(soloPlay()?'选择三件珍藏、挂上一张旅行纪念卡。':'选择三件珍藏、挂上一张共同纪念卡。'):(soloPlay()?'回到小屋后即可调整个人收藏柜和纪念墙。':'回到小屋后即可调整共同收藏柜和纪念墙。'),'muted'));
  if(!inside)body.append(dateButton('回小屋',()=>{$('#collectionDialog').close();setNavigation('interior');}));
  const shelf=dateEl('div','','collection58-shelf');for(let i=0;i<3;i++){const box=dateEl('article','','collection58-cell'),q=entries.find(q=>q.id===d.display[i]);box.append(dateEl('strong','陈列格 '+(i+1)));if(q)box.append(collectionImage58(q),dateEl('small',q.name));else box.append(dateEl('p','等一件小小的珍藏'));const select=document.createElement('select');select.setAttribute('aria-label','陈列格 '+(i+1));select.append(new Option('收起 / 留空',''));for(const v of entries.filter(q=>own[q.id]&&['nature','travel'].includes(q.category)&&(!d.display.includes(q.id)||q.id===d.display[i])))select.append(new Option(v.name,v.id));select.value=d.display[i]||'';select.disabled=!inside||busy;box.append(select,dateButton('确认陈列',()=>collectionSend58('display',{item:select.value||null,slot:i}),!inside||busy));shelf.append(box);}body.append(shelf);
  const photo=dateEl('article','','collection58-photo');photo.append(dateEl('h3',soloPlay()?'我的纪念墙':'我们的纪念墙'));if(d.photo){const spot=state.dates57?.spots?.find(s=>s.id===d.photo.spot);if(spot){const pic=dateEl('div','','date57-photo');pic.append(dateImage(spot,true));skyCard64(pic,d.photo);const poses=dateEl('div','','date57-poses');for(const q of d.photo.players){const im=document.createElement('img');wardrobePhoto60(im,q);poses.append(im);}pic.append(poses);photo.append(pic);}photo.append(dateEl('strong',d.photo.title));}else photo.append(dateEl('p',soloPlay()?'有一天，这里会挂上属于你的旅行回忆。':'有一天，这里会挂上属于你们的回忆。'));
  const sel=document.createElement('select');sel.setAttribute('aria-label','选择纪念卡');sel.append(new Option('收起纪念卡',''));for(const e of (state.world.dates57?.album||[]).slice().reverse())sel.append(new Option(e.title+' · '+new Date(e.at*1000).toLocaleDateString(),e.id));if(d.photo&&!Array.from(sel.options).some(o=>o.value===d.photo.id))sel.append(new Option(d.photo.title+'（已保留）',d.photo.id));sel.value=d.photo?.id||'';sel.disabled=!inside||busy;photo.append(sel,dateButton('确认纪念墙',()=>{if(sel.value===d.photo?.id)return;collectionSend58('photo',{item:sel.value||null});},!inside||busy));body.append(photo);return;
 }
 const filtered=entries.filter(q=>q.category===collectionTab58);body.append(dateEl('p',`本类 ${filtered.filter(q=>own[q.id]).length}/${filtered.length} · ${collectionTab58==='wardrobe'?(soloPlay()?'解锁更多穿搭，自由选择。':'双方共享解锁，各自选择穿搭。'):collectionTab58==='furniture'?'家具款式可重复切换，不改变位置或花费。':collectionTab58==='pet'?'宠物装饰免费更换，陪伴不衰减。':'每个小物件都有自己的来历。'}`,'muted'));
 if(['furniture','pet'].includes(collectionTab58)){body.append(dateButton('恢复原始'+(collectionTab58==='pet'?'领巾':'家具款式'),()=>collectionSend58(collectionTab58==='pet'?'pet':'style',{item:'classic'}),!inside||busy||(collectionTab58==='pet'?d.pet:d.style)==='classic'));if(!inside)body.append(dateEl('small',' · 进入小屋后更换'));}
 if(collectionTab58==='wardrobe')body.append(dateButton('打开完整衣橱',()=>{dlg.close();$('#look').click();}));
 const grid=dateEl('div','','collection58-grid');for(const q of filtered){const got=!!own[q.id],card=dateEl('article','','collection58-card');card.dataset.owned=String(got);card.dataset.item=q.id;card.append(collectionImage58(q),dateEl('strong',q.name),dateEl('small',got?'已永久收录':'尚未收录','collection58-status'),dateEl('small',q.source));
  if(got&&q.story)card.append(dateEl('p',q.story));
  if(q.point&&(!got||q.npc)){if(near(q))card.append(dateButton(q.npc?'听故事':'观察 / 拾取',()=>collectionSend58(q.npc?'story':'discover',{item:q.id}),busy));else card.append(dateButton(q.unlocked?'前往':'区域尚未解锁',()=>collectionNav58(q),busy||!q.unlocked));}
  if(q.outing&&!got)card.append(dateButton('去赏景',()=>{dlg.close();dateTab='places';openDates();},busy));
  if(got&&q.look!==undefined)card.append(dateButton(!p.appearance60?.active&&p.look===q.look?'正在穿戴':'换上',()=>send({type:'look',index:q.look}),busy||(!p.appearance60?.active&&p.look===q.look)));
  if(got&&q.style)card.append(dateButton(d.style===q.style?'正在使用':'应用套装',()=>collectionSend58('style',{item:q.style}),!inside||busy||d.style===q.style));
  if(got&&q.accessory)card.append(dateButton(d.pet===q.accessory?'正在使用':'戴上领巾',()=>collectionSend58('pet',{item:q.accessory}),!inside||busy||d.pet===q.accessory));
  if(got&&q.toy)card.append(dateButton(d.toy?'收起玩具':'摆放玩具',()=>collectionSend58('toy',{visible:!d.toy}),!inside||busy));grid.append(card);
 }body.append(grid);
}
$('#collectionOpen').onclick=()=>{if(memoryBusy()||state?.dates57?.active||all('dialog[open]').length)return;resetForDialog();collectionSig58='';$('#collectionFeedback').textContent='';$('#collectionDialog').showModal();renderCollections58();};
$('#collectionDialog').addEventListener('close',resetForDialog);

// 5.9: open-ended shared plans, direct links to existing gameplay, and living notes.
const togetherPlans59={flower:'采一朵盛开的花',pet:'陪小伙伴玩一会儿',date:'留下一张约会纪念卡',discover:'发现一个自然小物或居民故事'};
let togetherDraft59=null,togetherPlanDraft59=null;
function openTogether59(){if(soloPlay()||memoryBusy()||state?.dates57?.active||all('dialog[open]').length)return;collectionTab58='together';togetherDraft59=null;togetherPlanDraft59=null;$('#collectionOpen').click();}
$('#homeTogether59').onclick=openTogether59;$('#indoorTogether59').onclick=openTogether59;
$('#collectionDialog').addEventListener('close',()=>{togetherDraft59=null;togetherPlanDraft59=null;});
function renderTogether59(body,busy){
 const data=state.world.together59;if(!data){body.append(dateEl('p','请升级服务器到5.9'));return;}
 const own=data.cards[String(id)],other=data.cards[String(1-id)];if(!own||!other)return;
 const send59=(action,fields)=>send({type:'together59',action,revision:own.revision,...fields});
 const jump=(fn)=>{ $('#collectionDialog').close();fn(); };
 const flower=()=>{flower55Tab='plant';if(me()?.scene==='home'&&nearLife(570,270,85))openLife('garden44');else setNavigation({scene:'home',point:[570,270],radius:50,label:'共同花园'});};
 const pet=()=>{if(petNear54()||petHome54())openLife('pet');else setNavigation({scene:'interior',point:[480,475],radius:55,label:'宠物角'});};
 body.append(dateEl('h3','慢慢过我们的日子'),dateEl('p','想做什么就做什么。小约定由任一旅人完成（约会需要两人），不计分、不设期限、不发奖励。','muted'));
 const quick=dateEl('div','','together59-quick');
 const ripe=Object.values(state.world.home44?.flowers||{}).filter(f=>f.ready<=now()).length;
 for(const [label,fn] of [[ripe?`花园有${ripe}朵花开了`:'去共同花园',flower],['陪陪宠物',pet],['挑个约会地点',openDates],['看看自然收藏',()=>{$('#collectionDialog').showModal();collectionTab58='nature';collectionSig58='';renderCollections58();}],['回家看看',()=>openLife('welcome53')]])quick.append(dateButton(label,()=>jump(fn),busy));
 body.append(quick);
 const grid=dateEl('div','','together59-grid');
 for(const [c,isOwn] of [[own,true],[other,false]]){const box=dateEl('article','','together59-card');box.append(dateEl('h3',isOwn?'我的小卡片':(c.name||'伙伴')+'的小卡片'));box.append(dateEl('p',c.note||'还没有留言，想说什么随时可以写。','together59-note'));box.append(dateEl('p',c.plan?'小约定 · '+togetherPlans59[c.plan]:'没有待完成的小约定。'));
  if(isOwn){const input=document.createElement('textarea');input.maxLength=100;input.rows=2;input.placeholder='留一句话，等伙伴回来…';input.setAttribute('aria-label','共同留言');input.value=togetherDraft59??c.note;input.oninput=()=>togetherDraft59=input.value;const noteActions=dateEl('div','','together59-actions');noteActions.append(dateButton('保存留言',()=>send59('note',{text:input.value}),busy),dateButton('收起留言',()=>{togetherDraft59='';send59('note',{text:''});},busy||!c.note));box.append(input,noteActions);
   const sel=document.createElement('select');sel.setAttribute('aria-label','选择小约定');sel.append(new Option('不设置小约定',''));for(const [key,label] of Object.entries(togetherPlans59))sel.append(new Option(label,key));sel.value=togetherPlanDraft59??c.plan??'';sel.onchange=()=>togetherPlanDraft59=sel.value;const planActions=dateEl('div','','together59-actions');planActions.append(sel,dateButton('留个小约定',()=>send59('plan',{kind:sel.value||null}),busy));box.append(planActions);
  }else if(c.plan){const actions={flower,pet,date:openDates,discover:()=>{$('#collectionDialog').showModal();collectionTab58='nature';collectionSig58='';renderCollections58();}};box.append(dateButton('去看看',()=>jump(actions[c.plan]),busy));}
  grid.append(box);
 }body.append(grid);
 const history=dateEl('div','','together59-history');history.append(dateEl('h3','我们一起完成的小事'));for(const h of [...data.history].reverse()){history.append(dateEl('p',`${h.name} · ${togetherPlans59[h.kind]} · ${new Date(h.at*1000).toLocaleDateString()}`));}if(!data.history.length)history.append(dateEl('p','不着急，生活会慢慢填满这里。','muted'));body.append(history);
}

// A7: bounded on-demand pages; sealed letters are never in the shared snapshot.
let memory60Tab='timeline',memory60Page=0,memory60Request=0,memory60Pending=null,memory60Data=null,memory60Timer;
const memory60Seasons={spring:'春',summer:'夏',autumn:'秋',winter:'冬',unknown:'未记录季节'};
const memory60Kinds={home:'家与日常',companion:'相伴',scenic:'闲暇',wish:'愿望',daily:'手写日常',pet:'小伙伴',date:'约会',island:'远航',treasure:'发现',trail:'徒步',fish:'垂钓',discovery:'探索',wildlife:'自然',event:'偶遇',quest:'居民故事',combat:'冒险',party:'共同挑战',collection:'珍藏'};
const memory60Scenes={home:'海岸家园',interior:'共同客厅',bedroom:'温馨卧室',kitchen60:'共同厨房',yard60:'四季小院',town:'小镇',forest:'森林',mountain:'山脉',island:'海岛',sea:'海上',park:'游乐园'};
function memory60Send(action,fields={}){
 if(!connected||!state||memory60Pending)return false;
 const request=++memory60Request;if(!send({type:'memory60',action,request,...fields}))return false;
 memory60Pending={request,action};clearTimeout(memory60Timer);memory60Timer=setTimeout(()=>{memory60Pending=null;$('#memory60Feedback').textContent='连接暂时没有回应，请刷新确认后再操作。';},action==='export'?12000:5000);return true;
}
function loadMemory60(){
 if(memory60Pending)return;const y=Number($('#memory60Year').value)||0;
 memory60Send('list',{tab:memory60Tab,page:memory60Page,group:$('#memory60Group').value,season:$('#memory60Season').value,year:memory60Tab==='review'?(y||new Date().getUTCFullYear()):y});
}
function selectMemory60(tab,filters={}){
 if(memory60Pending)return;memory60Tab=tab;memory60Page=0;memory60Data=null;$('#memory60Feedback').textContent='';
 $('#memory60Group').value='all';$('#memory60Season').value=filters.season||'all';$('#memory60Year').replaceChildren(new Option('所有年份','0'));if(Number.isInteger(filters.year)&&filters.year>=1900&&filters.year<=9999){$('#memory60Year').append(new Option(filters.year+' 年（UTC）',String(filters.year)));$('#memory60Year').value=String(filters.year);}
 for(const b of all('[data-memory60]'))b.setAttribute('aria-pressed',String(b.dataset.memory60===tab));
 for(const [key,v] of [['Moment','timeline'],['Letter','letters'],['Cover','album'],['Review','review']])$('#memory60'+key).hidden=tab!==v;
 $('#memory60Group').hidden=!['timeline','album'].includes(tab);$('#memory60Season').hidden=!['timeline','album'].includes(tab);$('#memory60Year').hidden=tab==='letters';
 $('#memory60List').replaceChildren();$('#memory60List').scrollTop=0;$('#memory60Summary').textContent='正在打开记忆…';loadMemory60();
}
function openMemory60(){if(memoryBusy())return;const solo=soloPlay();$('#memory60Title').textContent=solo?'我的生活手账':'岁月有痕';$('[data-memory60=album]').textContent=solo?'个人纪念册':'共同纪念册';$('#memory60Letter h3').textContent=solo?'写给未来的自己':'写给未来的她 / 他';$('#memory60Letter p').textContent=solo?'在开启时间之前，标题和正文保持封存。没有到期删除。':'在开启时间之前，伙伴看不到标题和正文。没有到期删除。';$('#memory60Cover h3').textContent=solo?'我的纪念册':'我们的纪念册';$('#memory60Name').placeholder=solo?'例如：今天的海风很温柔':'例如：她给我留了一份晚餐';resetForDialog();document.body.classList.remove('more-open');$('#moreToggle').setAttribute('aria-expanded','false');if(!$('#memory60Dialog').open)$('#memory60Dialog').showModal();selectMemory60('timeline');}
function receiveMemory60(m){
 if(!memory60Pending||m.request!==memory60Pending.request)return;
 const action=memory60Pending.action;clearTimeout(memory60Timer);memory60Pending=null;if(!$('#memory60Dialog').open)return;
 if(m.type==='memory60_export'){
  if(!m.data){$('#memory60Feedback').textContent='请间隔10秒后再导出。';return;}
  const url=URL.createObjectURL(new Blob([JSON.stringify(m.data,null,2)],{type:'application/json;charset=utf-8'}));
  const a=document.createElement('a');a.href=url;a.download='banyu-memories-'+new Date().toISOString().slice(0,10)+'.json';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
  $('#memory60Feedback').textContent=soloPlay()?'已发起下载：个人日常与纪念册（不含时光信）。请妥善保存。':'已发起下载：共同日常与纪念册（不含时光信）。请妥善保存。';return;
 }
 if(m.type==='memory60_page'){if(!m.data){$('#memory60Feedback').textContent='无法读取这一页';return;}memory60Data=m.data;renderMemory60();return;}
 $('#memory60Feedback').textContent=m.message||'';if(m.ok){if(['remove','unpin'].includes(action)&&memory60Data?.items?.length===1&&memory60Page>0)memory60Page--;if(action==='moment')$('#memory60Write').reset();if(action==='letter')$('#memory60Seal').reset();loadMemory60();}
}
function memory60Card(e,view){
 const s=e.source,card=dateEl('article','','memory60-card'),head=dateEl('div','','memory60-card-head');head.append(dateEl('span',soloPlay()&&s.kind==='date'?'旅行':soloPlay()&&s.kind==='party'?'个人挑战':memory60Kinds[s.kind]||'生活','memory60-tag'),dateEl('small',new Date(s.at*1000).toLocaleString()));card.append(head);
 if(e.card){const spot=state.dates57?.spots?.find(v=>v.id===e.card.spot);if(spot){const photo=dateEl('div','','date57-photo');photo.append(dateImage(spot,true));skyCard64(photo,e.card);const poses=dateEl('div','','date57-poses');for(const q of e.card.players||[]){const img=document.createElement('img');wardrobePhoto60(img,q);poses.append(img);}photo.append(poses);card.append(photo);}}
 const season=Object.hasOwn(memory60Seasons,s.islandSeason)&&s.islandSeason!=='unknown'?s.islandSeason:'unknown';card.dataset.islandSeason=season;card.append(dateEl('small',season==='unknown'?'未记录岛屿季节':'岛屿 · '+memory60Seasons[season]+'季','memory60-season'),dateEl('h3',s.title));const bits=[s.scene&&memory60Scenes[s.scene],s.name||(Number.isInteger(s.player)?'旅人 '+(s.player+1):''),s.phase&&datePhase[s.phase],s.weather&&dateWeather[s.weather]].filter(Boolean);
 if(bits.length)card.append(dateEl('small',bits.join(' · ')));if(s.text)card.append(dateEl('p',s.text));if(s.present?.length)card.append(dateEl('small','当时同场景：'+s.present.map(q=>q.name).join('、')));
 if(s.home)card.append(dateEl('small',`当时的家 · 客厅 ${s.home.living} 件家具 · ${Object.entries(s.home.rooms).map(([k,n])=>(memory60Scenes[k]||k)+' '+n+' 件').join(' · ')} · 庭院 ${s.home.yard} 件装饰`));
 if(e.card?.moment)card.append(dateEl('p',e.card.moment));if(e.card?.players?.length)card.append(dateEl('small',e.card.players.map(q=>q.name).join(' & ')));
 if(view.tab!=='review'){const pinned=view.pinned?.includes(e.id),row=dateEl('div','','memory60-card-actions');row.append(dateButton(pinned?'移出纪念册':'♡ 珍藏这一页',()=>memory60Send(pinned?'unpin':'pin',{id:e.id})));if(s.kind==='daily'&&s.player===id)row.append(dateButton('删除手写记录',()=>{confirmGame('删除这条自己写下的日常？纪念册中的对应条目也会移除。',()=>memory60Send('remove',{id:e.id,confirm:true}));}));card.append(row);}return card;
}
function renderMemory60(){
 const v=memory60Data;if(!v||v.tab!==memory60Tab)return;
 const list=$('#memory60List');list.replaceChildren();$('#memory60Dialog').dataset.cover=v.cover;
 for(const b of all('[data-cover60]'))b.setAttribute('aria-pressed',String(b.dataset.cover60===v.cover));
 if(['timeline','album'].includes(v.tab))$('#memory60Season').value=v.season||'all';
 const yearSelect=$('#memory60Year'),selected=v.tab==='review'?String(v.year):yearSelect.value;
 yearSelect.replaceChildren();if(v.tab!=='review')yearSelect.append(new Option('所有年份','0'));for(const y of v.years||[])yearSelect.append(new Option(y+' 年（UTC）',String(y)));if(v.tab!=='letters')yearSelect.value=Array.from(yearSelect.options).some(o=>o.value===selected)?selected:yearSelect.options[0]?.value||'0';
 $('#memory60Summary').textContent=(v.tab==='letters'?'时光信件 · ':v.tab==='review'?v.year+' 年 · ':v.tab==='album'?(soloPlay()?'个人珍藏 · ':'共同珍藏 · '):'真实生活记录 · ')+v.total+' 条'+(v.tab==='timeline'?`（总计 ${v.count}/${v.limit}${v.full?' · 已满，后续自动记录暂停':''}）`:'');
 if(v.tab==='review'){
  const book=dateEl('section','','memory60-review-book');
  book.append(dateEl('h3',v.year+' · '+(soloPlay()?'我的生活书页':'我们的生活书页')),dateEl('p',v.total?'不必是特别的日子。每一页，都是曾经真实留下的记录。':'这一年还没有记录。不需要补写，也不必赶时间。'));
  if(v.total){const row=dateEl('div','','memory60-review-links');for(const season of memoryReviewSeasonsR02(v)){const b=dateButton(season.label+' · '+season.count+' 条',()=>selectMemory60('timeline',{year:season.year,season:season.season}));b.dataset.reviewSeason=season.season;row.append(b);}const allYear=dateButton('翻阅这一年',()=>selectMemory60('timeline',{year:v.year,season:'all'}));allYear.dataset.reviewSeason='all';row.append(allYear);book.append(row);}
  list.append(book);
  if(v.total){const detail=dateEl('details','','memory60-review-detail');detail.append(dateEl('summary','记录分类（仅用于查阅）'));const grid=dateEl('div','','memory60-review-grid');for(const [k,n] of Object.entries(v.counts||{})){const box=dateEl('div','','memory60-review-stat');box.append(dateEl('strong',String(n)),dateEl('small',memory60Kinds[k]||k));grid.append(box);}detail.append(grid);list.append(detail);}
 }
 if(!v.items.length)list.append(dateEl('p',v.tab==='letters'?(soloPlay()?'还没有时光来信。可以写给未来的自己。':'还没有时光来信。可以写一封给未来的伙伴。'):'这里还没有记录。日子会慢慢填满它。','memory60-empty'));
 for(const [index,e] of v.items.entries()){if(v.tab!=='letters'){if(v.tab==='review')list.append(dateEl('h3',v.items.length===1?'这一年的唯一收录记录':index===0?'这一年的首条收录':'这一年的末条收录','memory60-review-caption'));list.append(memory60Card(e,v));continue;}const own=e.by===id,card=dateEl('article','','memory60-card memory60-envelope');card.append(dateEl('small',(soloPlay()?'寄给未来的自己':own?'寄给伙伴':'来自 '+e.name)+' · '+new Date(e.at*1000).toLocaleDateString()),dateEl('h3',e.title||(e.ready?'一封等待打开的信':'一封封存的信')),dateEl('p','开启时间：'+new Date(e.open_at*1000).toLocaleString()));if(e.text)card.append(dateEl('p',e.text));card.append(dateEl('small',e.opened?'已经打开':e.ready?'已到开启时间，可随时打开':'等待未来的那一天 · 不会过期'));if((!own||soloPlay())&&e.ready&&!e.opened)card.append(dateButton('亲手打开',()=>memory60Send('open',{id:e.id})));list.append(card);}
 const pages=v.tab==='review'?1:Math.max(1,Math.ceil(v.total/20));$('#memory60Page').textContent=`${v.page+1} / ${pages}`;$('#memory60Prev').disabled=v.page===0||v.tab==='review';$('#memory60Next').disabled=v.page+1>=pages||v.tab==='review';
}
for(const b of all('[data-memory60]'))b.onclick=()=>selectMemory60(b.dataset.memory60);
for(const b of all('[data-cover60]'))b.onclick=()=>memory60Send('cover',{value:b.dataset.cover60});
$('#memory60Dates').onclick=()=>{$('#memory60Dialog').close();openMemories('dates');};$('#memory60Return').onclick=()=>{$('#memoryDialog').close();openMemory60();};
$('#memory60Write').onsubmit=e=>{e.preventDefault();memory60Send('moment',{title:$('#memory60Name').value,text:$('#memory60Text').value});};
$('#memory60Seal').onsubmit=e=>{e.preventDefault();memory60Send('letter',{title:$('#memory60LetterTitle').value,text:$('#memory60LetterText').value,open_at:Math.floor(new Date($('#memory60When').value).getTime()/1000)});};
$('#memory60Export').onclick=()=>{confirmGame(soloPlay()?'导出个人日常与纪念册？文件含个人文字，请妥善保存。时光信不会导出。':'导出共同日常与纪念册？文件含双方共享的私人文字，请妥善保存。时光信不会导出。',()=>memory60Send('export'));};$('#memory60Refresh').onclick=()=>loadMemory60();for(const k of ['Group','Year','Season'])$('#memory60'+k).onchange=()=>{if(memory60Pending)return;memory60Page=0;loadMemory60();};
$('#memory60Prev').onclick=()=>{if(!memory60Pending&&memory60Page>0){memory60Page--;loadMemory60();}};$('#memory60Next').onclick=()=>{if(!memory60Pending){memory60Page++;loadMemory60();}};
$('#memory60Dialog').addEventListener('close',()=>{resetForDialog();clearTimeout(memory60Timer);memory60Pending=null;memory60Data=null;$('#memory60Feedback').textContent='';});

// R11: fixed modal header and a single explicit scroll viewport. Preserve
// existing element IDs, forms, event listeners and invite consent semantics.
// Mobile-first scrolling: one native TouchEvent path for all scrollable UI,
// including rotated top-layer dialogs and nested lists. Never capture world gestures.
const scrollRootMobile='#mapScrollR09,.dialog-scroll-r11,#inviteDialog,#menuBody,.hud-panel,#lobby,#moreActions,#towerActions';
// Text editors and selects share tap-to-edit / drag-to-scroll semantics.
// Preserve date/time/color/file pickers, sliders and custom editable surfaces.
const scrollExcludeMobile='input[type=range],input[type=color],input[type=file],input[type=date],input[type=time],[contenteditable],.design53-plan';
let scrollDragMobile=null,scrollClickMobile=null;
function scrollChainMobile(target,root){
 const chain=[];
 for(let el=target;el instanceof Element;el=el.parentElement){
   if(el.scrollHeight>el.clientHeight+1&&/^(auto|scroll|overlay)$/.test(getComputedStyle(el).overflowY))chain.push(el);
   if(el===root)break;
 }
 return chain;
}
function scrollMobileDelta(chain,delta){
 for(const el of chain){
   if(!el.isConnected)continue;
   const before=el.scrollTop;el.scrollTop=before+delta;delta-=el.scrollTop-before;
   if(Math.abs(delta)<.5)break;
 }
}
// Virtual landscape owns the pointer after the drag threshold, even when
// a live list rerenders under the finger. Native landscape keeps browser scroll.
const scrollTraceMobile={start:0,move:0,end:0,cancel:0,last:null};
window.banyuScrollDiagnostics=()=>({...scrollTraceMobile,last:scrollTraceMobile.last});
function beginScrollMobile(t,id){
 scrollClickMobile=null;
 if(!hybridControls()||!virtualLandscape()||!(t.target instanceof Element)||t.target.closest(scrollExcludeMobile))return;
 const root=t.target.closest(scrollRootMobile);if(!root||!root.getClientRects().length)return;
 const outer=root.closest('#menuBody')||root,chain=scrollChainMobile(t.target,outer);if(!chain.length)return;
 scrollDragMobile={id,root:outer,chain,x:t.clientX,y:t.clientY,last:0,axis:null,rotated:true,origin:t.target,wasFocused:document.activeElement===t.target};
 scrollTraceMobile.start++;scrollTraceMobile.last={root:outer.id||outer.closest('dialog')?.id||outer.className,hit:t.target.tagName,hitId:t.target.id||''};
}
function moveScrollMobile(t,id,e,capture=false){
 const d=scrollDragMobile;if(!d||d.id!==id)return;
 if(!d.root.isConnected||!d.root.getClientRects().length||!virtualLandscape()){scrollDragMobile=null;return;}
 const dx=t.clientX-d.x,dy=t.clientY-d.y;
 if(!d.axis){if(Math.max(Math.abs(dx),Math.abs(dy))<6)return;d.axis=Math.abs(dx)>=Math.abs(dy)?'x':'y';if(capture)try{d.root.setPointerCapture(id);}catch{}}
 const pos=d.axis==='x'?dx:-dy;if(e.cancelable)e.preventDefault();
 scrollMobileDelta(d.chain,pos-d.last);d.last=pos;scrollTraceMobile.move++;
 scrollTraceMobile.last={root:d.root.id||d.root.closest('dialog')?.id||d.root.className,axis:d.axis,delta:pos,top:d.chain.map(el=>el.scrollTop),hit:d.origin.tagName,hitId:d.origin.id||''};
}
function endScrollMobile(id,e,cancel=false){
 const d=scrollDragMobile;if(!d||d.id!==id)return;scrollDragMobile=null;
 scrollTraceMobile[cancel?'cancel':'end']++;
 if(d.axis){scrollClickMobile={root:d.root,until:performance.now()+450};if(e.cancelable)e.preventDefault();
   // If the browser focused an editor during this drag, dismiss that accidental
   // focus only after scrolling; do not blur a previously focused editor.
   if(!d.wasFocused&&d.origin.matches?.('input,textarea,select')&&document.activeElement===d.origin)d.origin.blur();
 }
}
if(pointerTouchR10){
 document.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'&&e.pointerType!=='pen')return;if(scrollDragMobile){if(scrollDragMobile.id!==e.pointerId)scrollDragMobile=null;return;}beginScrollMobile(e,e.pointerId);},{capture:true,passive:true});
 document.addEventListener('pointermove',e=>moveScrollMobile(e,e.pointerId,e,true),{capture:true,passive:false});
 document.addEventListener('pointerup',e=>endScrollMobile(e.pointerId,e),true);
 document.addEventListener('pointercancel',e=>endScrollMobile(e.pointerId,e,true),true);
}else{
 document.addEventListener('touchstart',e=>{if(e.touches.length!==1){scrollDragMobile=null;return;}const t=e.changedTouches[0];if(t)beginScrollMobile(t,t.identifier);},{capture:true,passive:true});
 document.addEventListener('touchmove',e=>{for(const t of e.changedTouches)moveScrollMobile(t,t.identifier,e);},{capture:true,passive:false});
 for(const type of ['touchend','touchcancel'])document.addEventListener(type,e=>{for(const t of e.changedTouches)endScrollMobile(t.identifier,e,type==='touchcancel');},{capture:true,passive:false});
}
document.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'||e.pointerType==='pen')scrollClickMobile=null;},true);
document.addEventListener('mousedown',e=>{
 const s=scrollClickMobile;
 if(e.sourceCapabilities?.firesTouchEvents&&s&&performance.now()<s.until&&s.root.contains(e.target)){e.preventDefault();e.stopImmediatePropagation();}
},true);
document.addEventListener('click',e=>{
 if(e.detail===0||e.pointerType==='pen'||e.pointerType==='mouse'&&!e.sourceCapabilities?.firesTouchEvents)return;
 const s=scrollClickMobile;if(s&&performance.now()<s.until&&s.root.contains(e.target)){e.preventDefault();e.stopImmediatePropagation();scrollClickMobile=null;}
},true);
function clearScrollMobile(){scrollDragMobile=null;scrollClickMobile=null;}
addEventListener('blur',clearScrollMobile);addEventListener('resize',clearScrollMobile);
document.addEventListener('visibilitychange',clearScrollMobile);
for(const dialog of all('dialog'))dialog.addEventListener('close',()=>{if(dialog.open)return;if(scrollDragMobile&&dialog.contains(scrollDragMobile.root))clearScrollMobile();if(scrollClickMobile&&dialog.contains(scrollClickMobile.root))scrollClickMobile=null;const el=dialog.querySelector('#mapScrollR09,.dialog-scroll-r11');if(el)el.scrollTop=0;});
// Dialog.close() clears the open attribute before its queued close event.
// Synchronize HUD state with that actual DOM transition, not the next snapshot.
let dialogWasBlocking=blockingDialogR10();
const modalControlsObserver=new MutationObserver(()=>{
 const blocked=blockingDialogR10();
 if(blocked&&!dialogWasBlocking)resetForDialog();
 else if(!blocked&&dialogWasBlocking){keys.clear();clearTap(!!navAuto);}
 dialogWasBlocking=blocked;
 updateZoomControlsR08();
});
for(const dialog of all('dialog'))modalControlsObserver.observe(dialog,{attributes:true,attributeFilter:['open']});
for(const d of all('dialog.panel:not(#inviteDialog):not(#mapDialog)')){
 const form=d.querySelector(':scope > form[method=dialog]');if(!form)continue;
 const heading=document.createElement('header');heading.className='dialog-header-r11';
 const title=document.createElement('span');title.className='dialog-title-r11';const sourceTitle=d.querySelector('h2');const fallbackTitle={lifeDialog:'生活互动',npcDialog:'居民对话',actionDialog:'请确认',memoryDialog:'回忆录'}[d.id]||'伴屿';const updateTitle=()=>{const next=sourceTitle?.textContent.trim()||fallbackTitle;if(title.textContent!==next)title.textContent=next;};updateTitle();if(sourceTitle)new MutationObserver(updateTitle).observe(sourceTitle,{childList:true,characterData:true,subtree:true});
 form.classList.add('dialog-close-r10');const btn=form.querySelector('button');if(btn)btn.textContent='返回 ×';
 const scroll=document.createElement('div');scroll.className='dialog-scroll-r11';scroll.tabIndex=0;
 for(const child of [...d.childNodes])if(child!==form)scroll.append(child);
 heading.append(title,form);d.append(heading,scroll);d.classList.add('dialog-shell-r11');
 if(d.id==='storyDialog'){d.append($('#storyActions'));sourceTitle?.setAttribute('class','story-source-title');}
 if(d.id==='regionDialog'||d.id==='farmDialog'){const tabs=d.querySelector('nav');if(tabs){tabs.classList.add('fixed-journey-tabs');d.insertBefore(tabs,scroll);}}
 // Unified document touch handler covers this scrollport and nested lists.
}
// Re-evaluate logical geometry before an open dialog can receive focus.
// Dynamic headings remain inside the existing content; static header is a return bar.

// Detect dynamic life/wardrobe/collection fields and changing visibility/options.
const landscapeChoiceObserver=new MutationObserver(records=>{
 if(records.some(r=>r.type==='attributes'?r.target.matches(choiceSelector+',dialog')||r.attributeName==='hidden'&&r.target.querySelector?.(choiceSelector):r.target.matches?.('select,optgroup,option')||[...r.addedNodes,...r.removedNodes].some(n=>n.nodeType===1&&(n.matches(choiceSelector)||n.querySelector(choiceSelector)))))syncExpeditionChoices();
});
landscapeChoiceObserver.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:['open','disabled','hidden','selected','value']});
addEventListener('resize',syncExpeditionChoices);

// A single visible, optional chapter tracker, independent of the daily leisure menu.
let storySignature='';
const storyInteractions={fish:['fish','action','海边垂钓，咬钩后收竿'],fisher:['fisher','npc','找阿潮交付一条鲜鱼'],forest:['survey','navigation','调查中央路标'],clue:['clue','secret','调查古树刻痕'],falls:['falls','secret','寻找山涧瀑布'],lighthouse:['light','coastfarm','调查旧灯塔'],market:['vendor','npc','听小满的故事'],forest_letter:['walker','npc','听小岚的故事'],mountain_promise:['guide','npc','听山野向导的故事'],crystal:['cave_ore','ecology','采集洞窟矿晶']};
// LIVING WORLD III: read-only task presentation, shared by both chapter entrances.
// BEGIN LIVING WORLD III PURE
const storyClues={
 arrival:'海风从小屋吹来，先记下旅途的起点。',
 fish:'带一条鲜鱼去见阿潮；咬钩后收竿。',
 fisher:'阿潮等着一条鲜鱼，先听听码头的故事。',
 forest:'沿小岚熟悉的古道，调查森林中央路标。',
 clue:'古树的刻痕藏着另一条路。',
 falls:'循着山间水声，寻找西北瀑布。',
 lighthouse:'归航灯留下了岛屿最早的航海记号。',
 market:'听小满说说岛上的第一次丰收。',
 forest_letter:'小岚的笔记记录了林间的发现。',
 mountain_promise:'听向导讲讲瀑布旁的约定。',
 crystal:'洞窟里的矿晶，记录着古道的回声。'
};
function storyProjection(s){
 const first=s?.story_rebirth,second=s?.region_journey?.chapter;
 if(first?.current)return {q:first.current,ready:!!first.ready,chapter:1,book:first};
 if(second?.unlocked&&second.current)return {q:second.current,ready:!!second.ready,chapter:2,book:second};
 return null;
}
function storyClaimMessage(current){
 if(!current?.ready||!current.q?.id)return null;
 return current.chapter===1?{type:'story_rebirth',action:'claim',step:current.q.id}:current.chapter===2?{type:'region_journey',action:'chapter_claim',target:current.q.id}:null;
}
function storyDirectMessage(q,place){
 return q?.id==='lighthouse'&&q.scene==='coastfarm'&&place?.key==='light'&&place.type==='coastfarm'&&place.action==='discover'
  ?{type:'coastfarm',action:'discover',target:'light'}:null;
}
function storyHint(current,s,scene,place){
 if(!current)return '两卷故事已完成，自由看看山海。';
 const {q,ready}=current;
 if(ready)return '目标已完成 · 记录 +'+q.reward+'金币';
 if(q.id==='fisher'){
  const order=s?.atmosphere?.ecology?.quests?.find(x=>x.id==='fisher');
  if(order?.status==='active')return order.ready?'鲜鱼已备好 · 找阿潮交付':'阿潮等着鲜鱼 · 去海岸钓点垂钓';
 }
 if(q.id==='crystal'&&scene===q.scene&&!place){
  const ore=s?.atmosphere?.ecology?.resources?.find(x=>x.id==='cave_ore');
  if(ore&&ore.readyAt>s.now)return '矿晶正在自然恢复 · 可以先看看洞窟';
 }
 if(scene!==q.scene)return storyClues[q.id]||q.desc||'前往下一处风景';
 return place&&q.npc?'就在身边 · 与居民交谈':storyClues[q.id]||q.desc||'慢慢探索';
}
function storyResidentCanRecord(current,npc,near,blocked){
 return !!(!blocked&&near&&npc&&current?.ready&&current.q.npc===npc);
}
// END LIVING WORLD III PURE
let storyTrackerQuiet=false,storyRecordPending=null;
function activeStory(){return storyProjection(state);}
function storyContextTarget(q){const rule=storyInteractions[q?.id];if(!rule||me()?.scene!==q.scene||state?.navigation?.busy||state?.bond)return null;return tapTargets().find(v=>v.key===rule[0]&&v.type===rule[1]&&nearLife(...v.point,v.range))||null;}
function storyButtonLabel(q,place){return place.key==='fish'?actionLabel(place,state.world,me(),now()):place.type==='npc'?'交谈':place.type==='ecology'?'采集':'调查';}
function storyBlocked(){return memoryBusy()||!!state?.bond||!!state?.dates57?.active||!!state?.navigation?.busy;}
function storyPerform(current){
 if(!current||storyBlocked()||all('dialog[open]').length)return false;
 const actual=activeStory();if(!actual||actual.chapter!==current.chapter||actual.q.id!==current.q.id)return false;
 const claim=storyClaimMessage(actual);if(claim)return send(claim);
 const q=actual.q,place=storyContextTarget(q);
 if(place){
  if(place.key==='fish'&&me()?.fishUntil>now())return false;
  const direct=storyDirectMessage(q,place);
  if(direct){clearTap();return send(direct);}
  interact(place);return true;
 }
 setNavigation({scene:q.scene,point:q.point,radius:q.radius,label:q.label,npc:q.npc});beginAutoNavigation();return true;
}
function storyTrackerAction(){storyPerform(activeStory());}
function renderStoryRebirth(){
 const s=state?.story_rebirth,second=state?.region_journey?.chapter,current=activeStory(),q=current?.q,book=current?.book||(second?.unlocked?second:s);
 const blocked=!connected||!s||!!(state?.combat||state?.party||state?.activity||state?.race||state?.invite||state?.dates57?.active);
 $('#storyOpen').hidden=blocked;
 $('#storyTracker').hidden=blocked||!q||storyTrackerQuiet;
 if(!s||!book)return;
 const name=book.chapter||book.title;
 $('#storyTrackChapter').textContent=name+' · '+book.done+'/'+book.total;
 $('#storyTrackTitle').textContent=q?.title||'山海旅程已完成';
 const ready=current?.ready,place=q&&!ready?storyContextTarget(q):null;
 $('#storyTrackHint').textContent=storyHint(current,state,me()?.scene,place);
 $('#storyTrackAction').textContent=ready?'记录':place?storyButtonLabel(q,place):'前往';
 const disabled=storyBlocked()||!!(place?.key==='fish'&&me()?.fishUntil>now());
 $('#storyTrackAction').disabled=disabled;
 $('#storyTrackAction').title=q?.desc||'';
 $('#storyOpen').setAttribute('aria-label','任务 · '+book.done+'/'+book.total+(storyTrackerQuiet?' · 引导已隐藏':''));
 if(!$('#storyDialog').open)return;
 $('#storyTitle').textContent='旅程 · '+name;
 $('#storyQuiet').textContent=storyTrackerQuiet?'显示主线引导':'隐藏主线引导';
 $('#storyQuiet').setAttribute('aria-pressed',String(storyTrackerQuiet));
 const sig=JSON.stringify([name,book.done,ready,q,!!place,place?storyButtonLabel(q,place):'',disabled]);
 if(storySignature===sig)return;
 storySignature=sig;$('#storyProgress').max=book.total;$('#storyProgress').value=book.done;
 const root=$('#storySteps');root.replaceChildren();
 for(const [i,item] of book.steps.entries()){
  const row=document.createElement('article');row.className='story-step';row.dataset.status=i<book.done?'done':i===book.done?'current':'future';
  const mark=document.createElement('span');mark.className='story-mark';mark.textContent=i<book.done?'✓':String(i+1);
  const copy=document.createElement('div'),title=document.createElement('strong'),desc=document.createElement('p');title.textContent=item.title;desc.textContent=i>book.done?'后续旅程 · 敬请探索':item.desc;copy.append(title,desc);row.append(mark,copy);root.append(row);
 }
 $('#storyGo').hidden=!q||ready;$('#storyClaim').hidden=!q||!ready;
 $('#storyGo').disabled=disabled;$('#storyClaim').disabled=disabled;
 $('#storyGo').textContent=place?storyButtonLabel(q,place):'自动前往';
 $('#storyClaim').textContent=q?'记录完成 · +'+q.reward+'金币':'记录完成';
}
function storyClaim(){
 const current=activeStory(),message=storyClaimMessage(current);if(message&&!storyBlocked())send(message);
}
function storyGo(){
 const current=activeStory();if(!current||storyBlocked())return;
 const run=()=>storyPerform(current);
 const dialog=$('#storyDialog');
 if(dialog.open){dialog.addEventListener('close',run,{once:true});dialog.close();}else run();
}
$('#storyOpen').onclick=()=>{if(!connected||all('dialog[open]').length)return;resetForDialog();storySignature='';$('#storyDialog').showModal();renderStoryRebirth();};
$('#storyTrackAction').onclick=storyTrackerAction;
$('#storyGo').onclick=storyGo;$('#storyClaim').onclick=storyClaim;
$('#storyQuiet').onclick=()=>{storyTrackerQuiet=!storyTrackerQuiet;renderStoryRebirth();};
function updateResidentStoryRecord(n,near){
 const current=activeStory(),button=$('#npcStoryRecord'),key=current?current.chapter+':'+current.q.id:null;
 if(storyRecordPending){
  if(key!==storyRecordPending.key){storyRecordPending=null;$('#npcDialog').close();return true;}
  if(performance.now()-storyRecordPending.at>2500)storyRecordPending=null;
 }
 const available=storyResidentCanRecord(current,n.id,near,storyBlocked());
 button.hidden=!available;button.disabled=!!storyRecordPending;
 if(available)button.textContent='记录主线 · +'+current.q.reward+'金币';
 return false;
}
$('#npcStoryRecord').onclick=()=>{
 const current=activeStory(),n=state?.atmosphere?.npcs?.find(x=>x.id===conversation?.npc),p=me();
 if(!n||!p||p.scene!==n.scene||!storyResidentCanRecord(current,n.id,nearLife(n.x,n.y,85),storyBlocked())||storyRecordPending)return;
 const msg=storyClaimMessage(current);
 if(msg&&send(msg)){storyRecordPending={key:current.chapter+':'+current.q.id,at:performance.now()};$('#npcStoryRecord').disabled=true;}
};
 
// REBIRTH II: location-aware starter farm, existing resident quests remain authoritative.
let farmTab='animals',farmFocus='',farmSignature='';
function farmNavigate(goal){
 const run=()=>{if(connected){setNavigation(goal);beginAutoNavigation();}};
 const dialog=$('#farmDialog');
 if(dialog.open){dialog.addEventListener('close',run,{once:true});dialog.close();}else run();
}
function openCoastFarm(tab='animals',focus=''){
 if(!state?.coastfarm||memoryBusy()||all('dialog[open]').length)return;
 resetForDialog();farmTab=tab;farmFocus=focus;farmSignature='';$('#farmDialog').showModal();renderCoastFarm();
}
function renderCoastFarm(){
 const f=state?.coastfarm,p=me(),busy=memoryBusy()||!!state?.bond||!!state?.dates57?.active,here=p?.scene==='coastfarm';
 $('#farmOpen').hidden=!f||!!state?.combat||!!state?.party;
 $('#farmGo').hidden=!f;$('#farmGo').disabled=busy;
 $('#farmStatus').hidden=!f||!here||!!state?.combat||!!state?.party;
 if(!f)return;
 const count=f.found.length,total=f.targets.filter(q=>q.kind==='discovery').length;
 $('#farmSummary').textContent='发现 '+count+'/'+total+' · 鸡蛋 '+f.animals.chicken.stock+' · 鸭蛋 '+f.animals.duck.stock+' · 养殖鱼 '+f.animals.fish.stock;
 if(!$('#farmDialog').open)return;
 const quests=state.atmosphere?.ecology?.quests||[],npcs=state.atmosphere?.npcs||[];
 const rows=f.targets.filter(q=>q.kind===(farmTab==='animals'?'animal':'discovery'));
 const signature=JSON.stringify([farmTab,farmFocus,f,quests,here,busy,state.world.coins,nearLife(575,405,65),rows.map(q=>[nearLife(...q.point,65),!!f.animals[q.id]?.ready_at&&f.animals[q.id].ready_at<=now()])]);
 // The signature only changes at a one-second cadence; no new textures or network actions.
 if(signature===farmSignature)return;farmSignature=signature;
 for(const b of all('[data-farm-tab]'))b.setAttribute('aria-pressed',String(b.dataset.farmTab===farmTab));
 const root=$('#farmContent');root.replaceChildren();
 const make=(key,title,desc,actions,focus=false)=>{
  const card=document.createElement('article');card.className='farm-card';card.dataset.farm=key;card.dataset.focus=String(focus);
  const copy=document.createElement('div'),strong=document.createElement('strong'),p=document.createElement('p'),controls=document.createElement('div');
  strong.textContent=title;p.textContent=desc;copy.append(strong,p);controls.className='farm-card-actions';controls.append(...actions);card.append(copy,controls);root.append(card);
 };
 const button=(label,fn,disabled=false)=>{const b=conversationButton(label,fn);b.disabled=disabled;return b;};
 if(farmTab==='catalogue'){
  const items=f.catalogue||[],summary=document.createElement('p');summary.className='farm-catalogue-summary';summary.textContent='发现图鉴 '+items.filter(q=>q.found).length+'/'+items.length+' · 养殖品种与海岸地标';root.append(summary);
  const grid=document.createElement('div');grid.className='farm-catalogue';root.append(grid);
  for(const q of items){const card=document.createElement('article');card.dataset.found=String(q.found);const badge=document.createElement('small'),title=document.createElement('strong'),hint=document.createElement('p');badge.textContent=q.rarity;title.textContent=q.found?q.name:'？ '+q.name;hint.textContent=q.hint;card.append(badge,title,hint);grid.append(card);}
  return;
 }
 const boardNear=here&&nearLife(575,405,65),boardGo=()=>farmNavigate({scene:'coastfarm',point:[575,405],radius:55,label:'居民委托栏'});
 if(farmTab==='trade'){
  for(const q of f.targets.filter(q=>q.kind==='animal')){const v=f.animals[q.id];make(q.id,q.product,v.stock+'份库存 · '+v.sale+'金币 / 份',
   [button('前往交易',boardGo,busy||boardNear),button('出售1份',()=>send({type:'coastfarm',action:'sell',target:q.id}),busy||!boardNear||!v.stock),button('出售5份',()=>send({type:'coastfarm',action:'sell',target:q.id,amount:5}),busy||!boardNear||v.stock<5)]);}
  const hint=document.createElement('p');hint.className='muted';hint.textContent='也可以带产物回厨房制作远征餐盒，或在委托栏完成供货委托。';root.append(hint);return;
 }
 if(farmTab==='quests'){
  for(const q of f.orders||[]){const v=f.animals[q.id],action=q.status==='new'?'order_accept':'order_complete';make('order-'+q.id,q.name,'牧场供货 · '+v.stock+'/'+q.need+'份 · '+q.reward+'金币 · '+(q.status==='done'?'已完成':q.status==='active'?'已领取':'可领取'),
    [button('前往公告栏',boardGo,busy||boardNear),button(q.status==='new'?'领取':q.status==='done'?'已完成':'交付',()=>send({type:'coastfarm',action,target:q.id}),busy||!boardNear||q.status==='done'||q.status==='active'&&v.stock<q.need)]);}
  for(const q of quests){const npc=npcs.find(n=>n.id===q.id);const locked=q.scene==='mountain'&&!state.world.unlocked?.includes('mountain');
   make(q.id,q.title,q.npc+' · '+q.need+' · '+(q.status==='done'?'已完成':q.status==='active'?(q.ready?'可交付':'进行中'):'可领取')+' · '+q.coins+'金币',
    [button('前往居民',()=>farmNavigate({scene:q.scene,point:[npc.x,npc.y],radius:55,label:q.npc,npc:q.id}),busy||!npc||locked||q.status==='done')]);
  }
  return;
 }
 for(const q of rows){
  const near=here&&nearLife(...q.point,65),go=button('自动前往',()=>farmNavigate({scene:'coastfarm',point:q.point,radius:55,label:q.name}),busy||near);
  if(q.kind==='animal'){
   const v=f.animals[q.id],ready=!!v.ready_at&&v.ready_at<=now(),status=ready?'可以收获':v.ready_at?'成长中 · 稍后收获':'等待照料';
   const act=button(ready?'收获':'投喂',()=>send({type:'coastfarm',action:ready?'collect':'feed',target:q.id}),busy||!near||!!v.ready_at&&!ready||v.stock>=99);
   make(q.id,q.name,v.members.length+'/'+v.capacity+'只 / 尾 · 成年 '+v.adults+' · '+status+' · '+q.product+' '+v.stock+'/99',[go,act],farmFocus===q.id);
   const card=root.lastElementChild,details=document.createElement('div');details.className='farm-herd';
   const counts=new Map();for(const animal of v.members){const name=f.catalogue.find(a=>a.id===q.id+'-'+animal.variety)?.name||q.species;const label=name+(animal.adult?'':' · 幼年');counts.set(label,(counts.get(label)||0)+1);}
   const herd=document.createElement('p');herd.textContent=[...counts].map(([name,n])=>name+' ×'+n).join('　');details.append(herd);
   const actions=document.createElement('div');actions.className='farm-card-actions';
   actions.append(button('繁殖 · '+v.breed_cost+'产物',()=>send({type:'coastfarm',action:'breed',target:q.id}),busy||!near||v.adults<2||v.stock<v.breed_cost||v.members.length>=v.capacity),
    button(v.expand_cost?'扩容 · '+v.expand_cost+'金币':'最大容量',()=>send({type:'coastfarm',action:'expand',target:q.id}),busy||!near||!v.expand_cost||state.world.coins<v.expand_cost));
   details.append(actions);card.append(details);card.classList.add('farm-card-herd');
  }else{
   const found=f.found.includes(q.id),act=button(found?'已记录':'调查',()=>send({type:'coastfarm',action:'discover',target:q.id}),busy||!near||found);
   make(q.id,q.name,found?q.desc:'尚未发现 · 走近调查',[go,act],farmFocus===q.id);
  }
 }
}
for(const b of all('[data-farm-tab]'))b.onclick=()=>{farmTab=b.dataset.farmTab;farmFocus='';farmSignature='';renderCoastFarm();};
$('#farmOpen').onclick=$('#farmManage').onclick=()=>openCoastFarm();
$('#farmGo').onclick=()=>farmNavigate('coastfarm');
$('#farmBack').onclick=()=>farmNavigate('home');
$('#farmDialog').addEventListener('close',()=>{farmSignature='';});

// REBIRTH IV — optional regional journey and server-validated resident stories.
let regionTab='chapter',regionSignature='',residentStorySig='';
function regionNavigate(q){
 const run=()=>{if(connected){setNavigation(q.point?{scene:q.scene,point:q.point,radius:q.radius||55,label:q.label||q.title,npc:q.npc}:q.scene);beginAutoNavigation();}};
 const d=$('#regionDialog');if(d.open){d.addEventListener('close',run,{once:true});d.close();}else run();
}
function openRegionJourney(tab='chapter'){
 if(!state?.region_journey||memoryBusy()||all('dialog[open]').length)return;
 resetForDialog();regionTab=tab;regionSignature='';$('#regionDialog').showModal();renderRegionJourney();
}
$('#regionOpen').onclick=()=>{const d=$('#storyDialog');d.addEventListener('close',()=>openRegionJourney('chapter'),{once:true});d.close();};
for(const b of all('[data-region-tab]'))b.onclick=()=>{regionTab=b.dataset.regionTab;regionSignature='';renderRegionJourney();};
function regionCard(root,title,desc,actions=[],items=[]){
 const el=document.createElement('article');el.className='region-card';const heading=document.createElement('strong');heading.textContent=title;
 const text=document.createElement('p');text.textContent=desc;el.append(heading,text);
 if(items.length){const list=document.createElement('div');list.className='region-checklist';for(const item of items){const span=document.createElement('span');span.dataset.done=String(item.done);span.textContent=(item.done?'✓ ':'○ ')+item.label;list.append(span);}el.append(list);}
 if(actions.length){const row=document.createElement('div');row.className='region-actions';row.append(...actions);el.append(row);}root.append(el);return el;
}
function regionButton(label,fn,disabled=false){const b=conversationButton(label,fn);b.disabled=disabled;return b;}
function renderRegionJourney(){
 if(!$('#regionDialog').open||!state?.region_journey)return;
 const f=state.region_journey,busy=memoryBusy()||!!state.bond||!!state.dates57?.active;
 const sig=JSON.stringify([regionTab,f,busy,me()?.scene,regionTab==='prosperity'?state.prosperity:null,regionTab==='wild'?state.wildjourney:null,regionTab==='wild'?(state.wildjourney?.targets||[]).map(q=>me()?.scene===q.scene&&nearLife(...q.point,65)):null,regionTab==='wild'&&state.wildjourney?.event?me()?.scene===state.wildjourney.event.scene&&nearLife(...state.wildjourney.event.point,65):null]);if(sig===regionSignature)return;regionSignature=sig;
 for(const b of all('[data-region-tab]'))b.setAttribute('aria-pressed',String(b.dataset.regionTab===regionTab));
 const root=$('#regionContent');root.replaceChildren();
 if(regionTab==='prosperity'){renderProsperity(root,busy);return;}
 if(regionTab==='wild'){renderWildJourney(root,busy);return;}
 if(regionTab==='chapter'){
  const q=f.chapter;regionCard(root,q.title,q.unlocked?'进度 '+q.done+'/'+q.total:'完成第一卷后领取第二卷剧情奖励；探索及居民故事始终开放。');
  for(const [i,step] of q.steps.entries()){
   const current=i===q.done,done=i<q.done,actions=[];
   if(current&&q.unlocked)actions.push(regionButton(q.ready?'记录完成 · +'+step.reward+'金币':'自动前往',()=>q.ready?send({type:'region_journey',action:'chapter_claim',target:step.id}):regionNavigate(step),busy));
   regionCard(root,(done?'✓ ':current?'◆ ':'○ ')+step.title,done||current&&q.unlocked?step.desc:'后续故事 · 待探索',actions);
  }return;
 }
 if(regionTab==='explore'){
  for(const q of f.regions){
   const actions=[regionButton('自动前往',()=>regionNavigate({scene:q.id}),busy||!q.unlocked||me()?.scene===q.id)];
   if(q.done===q.total&&!q.claimed)actions.push(regionButton('领取 '+q.reward+'金币',()=>send({type:'region_journey',action:'region_claim',target:q.id}),busy));
   const card=regionCard(root,q.name+' · '+q.done+'/'+q.total,(q.visited?'已到访':'尚未到访')+' · '+(q.claimed?'奖励已领取':'探索奖励 '+q.reward+'金币'),actions,q.items);card.dataset.region=q.id;
  }return;
 }
 for(const q of f.residents){
  const npc=state.atmosphere?.npcs?.find(n=>n.id===q.id);
  regionCard(root,(npc?.name||q.id)+' · '+(q.heard?q.title:'未听过的故事'),(q.heard?q.line:'走近居民并交谈，了解他们的过去。')+' '+(q.heard?q.order+'：'+q.need+' · '+(q.status==='done'?'已完成':q.status==='active'?'已领取':'可领取'):''),
   [regionButton('前往居民',()=>regionNavigate({scene:npc.scene,point:[npc.x,npc.y],npc:npc.id,label:npc.name}),busy||!npc||npc.scene==='mountain'&&!state.world.unlocked?.includes('mountain'))]);
 }
}
function renderResidentStory(key,near){
 const q=state?.region_journey?.residents?.find(v=>v.id===key),root=$('#npcRegionStory');
 const sig=JSON.stringify([key,q,near]);if(sig===residentStorySig&&root.childElementCount)return;residentStorySig=sig;root.replaceChildren();if(!q)return;
 const heading=document.createElement('strong');heading.textContent=q.heard?q.title:'居民的个人故事';root.append(heading);
 if(!q.heard){root.append(regionButton('听听居民的故事',()=>send({type:'region_journey',action:'hear',target:key}),!near));return;}
 const text=document.createElement('p');text.textContent=q.line;root.append(text);
 const order=document.createElement('p');order.textContent=q.order+' · '+q.need+' · '+q.reward+'金币 · '+(q.status==='done'?'已完成':q.status==='active'?'已领取':'可领取');root.append(order);
 if(q.status!=='done')root.append(regionButton(q.status==='new'?'领取故事委托':q.ready?'交付故事委托':'尚未备齐',()=>send({type:'region_journey',action:q.status==='new'?'accept':'complete',target:key}),!near||q.status==='active'&&!q.ready));
}

// Secret journal: static hints plus current authoritative event; no polling or extra assets.
function renderWildJourney(root,busy){
 const f=state.wildjourney;if(!f)return;
 const known=f.catalogue.filter(q=>q.found).length;
 regionCard(root,'秘密图鉴 · '+known+'/'+f.catalogue.length,'竹林、遗迹、海湾的发现与偶遇。随缘寻找，已收录的动物仍可再次观察，不重复奖励；偶遇会轮换，不必签到。');
 const ev=f.event,near=me()?.scene===ev.scene&&nearLife(...ev.point,65);
 regionCard(root,'当前偶遇 · '+ev.name,placeName(ev.scene)+' · '+(ev.claimed?'本轮已记录':'可前往调查'),[regionButton('自动前往',()=>regionNavigate({scene:ev.scene,point:ev.point,label:ev.name}),busy||ev.claimed||near),regionButton('记录偶遇',()=>send({type:'wildjourney',action:'event',target:ev.id,cycle:ev.cycle}),busy||ev.claimed||!near)]);
 for(const item of f.catalogue){
  const q=f.targets.find(x=>x.id===item.id),actions=[];
  if(q&&(!item.found||q.kind==='animal')){const close=me()?.scene===q.scene&&nearLife(...q.point,65);
   actions.push(regionButton('寻找线索',()=>regionNavigate({scene:q.scene,point:q.point,label:item.name}),busy||close||(q.kind==='animal'&&!q.visible)));
   actions.push(regionButton(q.kind==='animal'?(q.found?'再次观察':'观察'):'调查',()=>send({type:'wildjourney',action:'discover',target:q.id}),busy||!close||!q.visible));
  }
  const card=regionCard(root,(item.found?'✓ ':'○ ')+item.name,placeName(item.scene)+' · '+item.hint+(q?.kind==='animal'?' · '+natureStatus(q):'')+(q?.shared?' · 双人房间共同开启':''),actions);
  card.dataset.secret=item.id;card.dataset.found=String(item.found);
 }
}

$('#prosperityOpen').onclick=()=>{const d=$('#storyDialog');d.addEventListener('close',()=>openRegionJourney('prosperity'),{once:true});d.close();};
$('#prosperityMore').onclick=()=>openRegionJourney('prosperity');
function renderProsperity(root,busy){
 const f=state.prosperity;if(!f)return;
 const head=regionCard(root,'家园 Lv.'+f.level+' · '+f.title,'建设成就 '+f.points+'/'+f.milestones.length+' · '+(f.next===null?'已达最高等级':'下一等级需要 '+f.next+' 项成就')+'。自然游玩即可成长，不需要消耗金币升级。');
 head.classList.add('prosperity-heading');
 const progress=document.createElement('progress');progress.max=f.milestones.length;progress.value=f.points;head.append(progress);
 for(const slot of (f.solo?[0]:[id,1-id])){
  const name=slot===id?'我的熟练度':'伙伴的熟练度',card=regionCard(root,name,'仅记录成长系统上线后的真实个人操作；既有共享成就保留。');
  const grid=document.createElement('div');grid.className='prosperity-skills';
  for(const skill of f.skills[slot]||[]){const row=document.createElement('div');const label=document.createElement('span');label.textContent=skill.name+' Lv.'+skill.level+' · '+skill.count+'/'+skill.max;const bar=document.createElement('progress');bar.max=skill.max;bar.value=skill.count;row.append(label,bar);grid.append(row);}
  card.append(grid);
 }
 for(const q of f.milestones){
  const actions=q.done&&!q.claimed?[regionButton('领取 '+q.reward+'金币',()=>send({type:'prosperity',action:'claim',target:q.id}),busy)]:[];
  const card=regionCard(root,(q.done?'✓ ':'○ ')+q.name,q.description+' · '+q.count+'/'+q.total+' · '+(q.claimed?'纪念已领取':'一次性奖励 '+q.reward+'金币'),actions);
  card.dataset.milestone=q.id;card.dataset.claimed=String(q.claimed);
 }
}

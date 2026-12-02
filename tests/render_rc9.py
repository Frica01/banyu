"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'rc9';out.mkdir(parents=True,exist_ok=True)
def data(p):return 'data:'+('image/webp' if p.suffix=='.webp' else 'image/svg+xml')+';base64,'+base64.b64encode(p.read_bytes()).decode()
assets={p.stem:data(p) for p in (root/'art'/'v25').glob('*.webp')};assets.update({p.stem:data(p) for p in (root/'art').glob('*.svg') if p.stem in ('flowers','bench','lamp','pillar')})
css=(root/'diorama.css').read_text();css=re.sub(r'url\(/art/v25/([\w-]+)\.webp\)',lambda m:'url('+assets[m[1]]+')',css)
html=(root/'index.html').read_text();html=re.sub(r'<link rel="stylesheet"[^>]*>','',html);html=re.sub(r'<script[^>]*src=[^>]*></script>','',html);html=html.replace('</head>','<style>'+css+'</style></head>')
html=re.sub(r'src="/art/v25/([\w-]+)\.webp"',lambda m:'src="'+assets[m[1]]+'"',html)
world=(root/'world25.js').read_text().replace('export ','');engine=re.sub(r'^import.*\n','',(root/'engine.js').read_text(),flags=re.M).replace('export function','function').replace('`/art/v25/${key}.webp`','ART[key]').replace('`/art/v25/${directionSheet(key)}.webp`','ART[directionSheet(key)]').replace('`/art/v25/${key}-walk.webp`','ART[`${key}-walk`]').replace('`/art/${key}.svg`','ART[key]');modes=(root/'renderer40.js').read_text().replace('export ','');client=re.sub(r'^import.*\n','',(root/'diorama.js').read_text(),flags=re.M);client=client.replace('`/art/v25/rc9-skill-${actor.role}-${ability}.webp`','ART[`rc9-skill-${actor.role}-${ability}`]').replace('`/art/v25/rc8-portrait-${member.role}.webp`','ART[`rc8-portrait-${member.role}`]').replace('`/art/v25/item-${key}.webp`','ART[`item-${key}`]').replace('`/art/v25/item-${item.slot}.webp`','ART[`item-${item.slot}`]').replace('`/art/v25/item-${loot.slot}.webp`','ART[`item-${loot.slot}`]')
client=client.replace('`/art/v25/rc1-${f.item}.webp`','ART[`rc1-${f.item}`]').replace("'/art/v25/life-cat.webp'","ART['life-cat']").replace("'/art/v25/fox33.webp'","ART['fox33']")
players=[{'id':0,'name':'Traveler A','x':540,'y':435,'look':0,'scene':'town'},{'id':1,'name':'Traveler B','x':690,'y':300,'look':1,'scene':'town'}]
world_state={'coins':35,'materials':10,'plants':[],'furniture':[],'bridge':1,'unlocked':['forest'],'events':[],'interior':[],'life':{'fish':2,'herbs':3},'town':{'plots':{'0':{'crop':'herb','ready':time.time()-1,'watered':False},'4':{'crop':'tomato','ready':time.time()+40,'watered':True}},'tomatoes':2,'wheat':3,'cache_at':0}}
fixture={'world':world_state,'players':players,'now':time.time(),'combat':None,'invite':None,'bond':None,'activity':None,'race':None}
fixture['exploration']={'voyage':{'id':'demo','island':'fern','shore':0,'collected':False,'herbs':False},'event':{'cycle':99,'key':'lantern','name':'海风灯会','coins':5,'materials':0,'until':time.time()+190},'fishing':{}}
world_state['exploration']={'islands':{'fern':{'visits':1,'cache_at':0}},'fish':{'silver':2},'journal':[{'kind':'island','title':'共同登陆蕨语岛','at':int(time.time())},{'kind':'fish','title':'钓到银鳞鱼','at':int(time.time())}],'event_claim':-1,'event_count':1,'pet_species':'fox','pet_follow':0}
import navigation, atmosphere
fixture['navigation']=navigation.snapshot({'world':world_state})
fixture['atmosphere']=atmosphere.snapshot({'world':world_state},0)

fixture['secrets']=navigation.secret_snapshot({'world':world_state},time.time())
world_state['secrets41']={'found':['clue'],'last_event':-1,'events':0}
world_state['navigation']={'0':['home','forest','cave'],'1':['home','forest','cave']}
world_state['unlocked'].append('mountain')
fixture['navigation']=navigation.snapshot({'world':world_state})
fixture['secrets']=navigation.secret_snapshot({'world':world_state},time.time())


# Shared daylight fixture, with one accepted quest and discovered rabbit.
t=2550;fixture['now']=t;world_state['ecology48']={'gathered':{},'observed':{'rabbit':t},'quests':{'walker':'active'}}
fixture['atmosphere']=atmosphere.snapshot({'world':world_state},t)
n=next(n for n in fixture['atmosphere']['npcs'] if n['id']=='walker');fixture['players']=[{**players[0],'scene':'forest','x':n['x']-44,'y':n['y']+12},{**players[1],'scene':'forest','x':710,'y':270}]

import copy
# Fixture snapshots for individual scenes. Same local renderer and actual client handlers.
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
 for label,w,h in ([('mobile',390,844)] if os.environ.get('MOBILE_ONLY') else [('desktop',1440,900)] if os.environ.get('DESKTOP_ONLY') else [('desktop',1440,900),('mobile',390,844)]):
  page=browser.new_page(viewport={'width':w,'height':h},has_touch=label=='mobile',device_scale_factor=1,reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+client+'\n'+"id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;renderGuide();renderStatus();window.sentRC=[];socket={readyState:WebSocket.OPEN,bufferedAmount:0,send:s=>sentRC.push(JSON.parse(s))};window.rc=()=>game.scene.getScenes(true)[0];lastPacket=performance.now();setInterval(()=>lastPacket=performance.now(),500);")
  page.wait_for_function("rc()?.entities?.get('rc1-npc-walker')?.visible",timeout=12000)
  assert page.evaluate("rc().labels.get('rc1-label-npc-walker')?.visible && nearby().type==='npc'")
  expect(page.locator('#interact')).to_have_attribute('data-kind','npc');page.screenshot(path=str(out/f'forest-{label}.png'))
  def scene(mode,x,y,other=None):
   page.evaluate("([mode,x,y,other])=>{clearTap();navGoal=null;navMemo=null;state.players[0]={...state.players[0],scene:mode,x,y,fishUntil:0};state.players[1]={...state.players[1],scene:mode,x:other?other[0]:x+95,y:other?other[1]:y+30};stateAt=performance.now();renderStatus()}",[mode,x,y,other]);page.wait_for_timeout(450)
   if label=='mobile':assert page.evaluate('rc().land.displayHeight*rc().cameras.main.zoom>=game.canvas.height-.5'),mode
  def marker(key,asset):
   assert page.evaluate("([key,asset])=>rc().entities.get('rc1-'+key)?.visible && rc().entities.get('rc1-'+key).texture.key==='rc1-'+asset",[key,asset]),key
  assert page.evaluate("rc().land.texture.key==='rc5-rc2-forest' && rc().groundDetail.depth===-1100 && !rc().textures.exists('world35-forest') && !rc().textures.exists('rc7-daily-warden') && rc().textures.exists('rc8-idle-warden')")
  scene('forest',440,170,[710,270]);assert page.evaluate("rc().entities.get('region-obs-0').alpha<.5"), 'local occlusion'
  scene('forest',520,365);assert page.evaluate("rc().entities.get('region-obs-0').alpha===1"), 'occlusion release';
  if label=='desktop':
   page.emulate_media(reduced_motion='no-preference');scene('forest',440,170,[710,270]);page.wait_for_timeout(450);assert page.evaluate("rc().entities.get('region-obs-0').alpha<.5"), 'animated occlusion'
   page.screenshot(path=str(out/'occlusion-desktop.png'));scene('forest',520,365);page.wait_for_timeout(450);assert page.evaluate("rc().entities.get('region-obs-0').alpha>.98"), 'animated release';page.emulate_media(reduced_motion='reduce')
  if label=='desktop':
   page.emulate_media(reduced_motion='no-preference');page.wait_for_timeout(400)
   assert page.evaluate("rc().entities.get('traveler-0').texture.key==='rc8-daily-warden' && rc().textures.get('rc8-daily-warden').frameTotal>=20")
   for dx,dy,row in [(0,-1,10),(1,0,5),(0,1,0),(-1,0,5)]:
    page.evaluate("([dx,dy])=>{me().x+=dx*30;me().y+=dy*30;me().facing=[dx,dy];stateAt=performance.now()}",[dx,dy]);page.wait_for_timeout(180)
    assert page.evaluate("row=>{const s=rc().entities.get('traveler-0');return +s.frame.name>=row&&+s.frame.name<row+5}",row), (dx,dy,row)
   assert page.evaluate("rc().entities.get('traveler-0').flipX")
   page.wait_for_timeout(350);assert page.evaluate("rc().traces.length<=28")
   scene('forest',565,465,[635,465]);page.evaluate("me().scenic='forest';me().facing=[0,1]");page.wait_for_timeout(180);assert page.evaluate("+rc().entities.get('traveler-0').frame.name===15");page.screenshot(path=str(out/'rest-desktop.png'))
   page.evaluate("delete me().scenic;me().emote='👋';me().emoteUntil=now()+20");page.wait_for_timeout(180);assert page.evaluate("+rc().entities.get('traveler-0').frame.name===17");page.screenshot(path=str(out/'wave-desktop.png'))
   scene('forest',660,360,[696,360]);page.evaluate("me().emoteUntil=0;state.bond={mode:'hug',scene:'forest',leader:0,started:now()-1}");page.wait_for_timeout(350);assert page.evaluate("+rc().entities.get('traveler-0').frame.name===18&&+rc().entities.get('traveler-1').frame.name===18");page.screenshot(path=str(out/'hug-desktop.png'))
   page.evaluate("state.bond={mode:'hand',scene:'forest',leader:0,started:now()-1};me().x+=26;state.players[1].x+=26;me().facing=[1,0];stateAt=performance.now()")
   page.wait_for_timeout(90);assert page.evaluate("+rc().entities.get('traveler-0').frame.name>=19&&+rc().entities.get('traveler-0').frame.name<=22"), 'hand walking frame'
   page.screenshot(path=str(out/'hand-walk-desktop.png'))
   page.evaluate("state.bond={mode:'dance',scene:'forest',leader:0,started:now()-1};renderStatus()");page.wait_for_timeout(220)
   assert page.evaluate("+rc().entities.get('traveler-0').frame.name===16&&+rc().entities.get('traveler-1').frame.name===16")
   page.screenshot(path=str(out/'dance-desktop.png'))
   page.evaluate("state.bond=null;me().facing=[0,1]");scene('forest',565,465,[635,465])
   page.evaluate("me().scenic='forest';state.players[1].scenic='forest';state.atmosphere.hour=22;state.atmosphere.phase='night';state.atmosphere.weather='clear';renderStatus()")
   page.wait_for_timeout(1700);assert page.evaluate('rc().ambientShade>.25 && rc().lightLayer.commandBuffer.length>0');page.screenshot(path=str(out/'campfire-night.png'))
   page.evaluate("delete me().scenic;delete state.players[1].scenic;state.atmosphere.hour=12;state.atmosphere.phase='day';renderStatus()");scene('forest',520,365)
   page.wait_for_timeout(300);angle=page.evaluate("rc().entities.get('region-obs-0').angle");page.wait_for_timeout(500);assert page.evaluate("rc().entities.get('region-obs-0').angle")!=angle
   page.emulate_media(reduced_motion='reduce');page.wait_for_timeout(200);assert page.evaluate("rc().traces.length===0&&rc().entities.get('region-obs-0').angle===0")
   print('PASS RC6 directional frame selection, left flip, gestures, campfire lighting, sway, bounded trails and reduced motion',flush=True)
  if label=='desktop':
   scene('home',600,400)
   page.locator('#look').click();expect(page.locator('#wardrobeDialog')).to_be_visible();page.wait_for_function("[...document.querySelectorAll('#wardrobeGrid img')].every(i=>i.complete&&i.naturalWidth>0)")
   page.locator('[data-outfit="5"]').click();assert page.evaluate("sentRC.some(m=>m.type==='look'&&m.index===5)")
   page.keyboard.down('w');assert page.evaluate("movementInput().every(x=>x===0)&&!keys.has('w')");page.keyboard.up('w');page.evaluate("me().look=5;renderStatus()");expect(page.locator('[data-outfit="5"]')).to_have_attribute('aria-pressed','true');page.wait_for_function("rc().entities.get('traveler-0').texture.key==='rc8-daily-mystic-garden'");page.screenshot(path=str(out/'wardrobe-desktop.png'))
   page.evaluate("$('#wardrobeDialog').close();me().look=0;renderStatus()")
   print('PASS RC9 wardrobe six previews, selection, authoritative update, new sprite',flush=True)
   scene('forest',520,365)
  marker('eco-resource-forest_herb','plant');expect(page.locator('#interact')).to_have_attribute('data-kind','plant');page.locator('#interact').click();assert page.evaluate("sentRC.some(x=>x.action==='gather'&&x.target==='forest_herb')")
  scene('home',850,480,[760,430]);marker('spot-fish','fish');assert page.evaluate("rc().land.texture.key==='rc5-court39' && rc().entities.get('pond').texture.key==='rc5-pond' && rc().entities.get('bridge').texture.key==='rc5-bridge-fixed'");marker('gate-town','town');marker('gate-interior','home');marker('gate-park','park');expect(page.locator('#interact')).to_have_attribute('data-kind','fish');assert page.evaluate("rc().labels.get('rc1-label-spot-fish')?.visible && !rc().labels.get('rc1-label-gate-interior')?.visible");page.screenshot(path=str(out/f'home-{label}.png'))
  scene('home',360,245);expect(page.locator('#interact')).to_have_attribute('data-kind','home');page.locator('#interact').click();assert page.evaluate("sentRC.some(x=>x.action==='enter'&&x.destination==='interior')")
  page.evaluate("state.world.interior=[{slot:0,item:'sofa'},{slot:2,item:'bookshelf'},{slot:4,item:'table'},{slot:8,item:'bed'}]")
  scene('interior',805,240,[600,350]);assert page.evaluate("rc().land.texture.key==='rc7-rc2-interior'");assert page.evaluate("rc().entities.get('interior-0')?.texture.key==='rc1-sofa'&&rc().entities.get('interior-2')?.texture.key==='rc1-bookshelf'");marker('kitchen','kitchen');expect(page.locator('#interact')).to_have_attribute('data-kind','kitchen');page.screenshot(path=str(out/f'interior-{label}.png'))
  scene('town',350,300,[650,300]);assert page.evaluate("rc().land.texture.key==='rc5-rc2-town'");marker('forge-npc','forge');marker('market-npc','market');marker('dock','dock');page.screenshot(path=str(out/f'town-{label}.png'))
  scene('mountain',600,300);assert page.evaluate("rc().land.texture.key==='rc5-rc2-mountain'");marker('survey-stone','trail');marker('gate-town','town');page.screenshot(path=str(out/f'mountain-{label}.png'))
  scene('cave',310,505);marker('gate-forest','trail');marker('secret-cache','cache');assert page.evaluate("rc().land.texture.key==='rc5-cave41'");page.screenshot(path=str(out/f'cave-{label}.png'))
  scene('sea',710,450,[732,450]);page.evaluate("state.bond={mode:'sail',leader:0}");page.wait_for_timeout(250);marker('fishing','fish');marker('port','dock');assert page.evaluate("rc().land.texture.key==='rc5-sea32'");page.screenshot(path=str(out/f'sea-{label}.png'))
  page.evaluate("state.bond=null");scene('island',820,260);marker('island-chest','cache');marker('island-exit','dock');assert page.evaluate("rc().land.texture.key==='rc5-island33-fern'");page.screenshot(path=str(out/f'island-{label}.png'))
  scene('park',600,365);marker('lobby','park');marker('gate-home','home');assert page.evaluate("rc().land.texture.key==='rc7-party34-park'");page.screenshot(path=str(out/f'park-{label}.png'))
  if label=='desktop':
   import party
   for mode in ('kitchen','race','arena','puzzle'):
    room={'players':{0:{**players[0],'scene':'park','x':580,'y':365},1:{**players[1],'scene':'park','x':620,'y':365}},'world':world_state,'bond':None};assert party.start(room,mode,time.time());page.evaluate("g=>{state.party=g;renderStatus()}",room['party']);page.wait_for_timeout(450);assert page.evaluate("mode=>rc().land.texture.key==='rc7-party34-'+mode",mode);page.screenshot(path=str(out/f'park-{mode}.png'))
   page.evaluate("state.party=null;renderStatus()");page.wait_for_timeout(350)
   print('PASS RC7 park lobby and four minigame backgrounds',flush=True)
  # All props remain noninteractive and renderer resets old entities on scene change.
  assert page.evaluate("!rc().entities.has('rc1-island-chest') && [...rc().entities.values()].every(o=>!o.input)")
  r={'players':dict(enumerate([{**q,'scene':'home'} for q in players])),'world':world_state};combat.start(r,'dungeon',time.time(),difficulty='normal');battle=r['combat'];battle['adventure']['gateOpen']=True
  page.evaluate("g=>{state.combat=g;state.now=Date.now()/1000;stateAt=performance.now();state.players[0].scene='home';state.players[1].scene='home';renderStatus()}",battle);page.wait_for_timeout(500);assert page.evaluate("rc().entities.get('rc1-battle-exit')?.visible && rc().land.texture.key.startsWith('rc5-room-') && [...rc().entities.entries()].filter(([k])=>k.startsWith('enemy-')).every(([k,o])=>o.texture.key.startsWith('rc5-')) && ['grunt','guard','runner','caster','golem','pillar'].every(k=>rc().textures.exists('rc5-'+k)) && [...document.querySelectorAll('.party-member img')].every(img=>img.complete&&img.naturalWidth>0)");page.screenshot(path=str(out/f'battle-{label}.png'))
  if label=='desktop':
   page.evaluate("const e=state.combat.enemies[0];state.combat.fx=[{kind:'hit',x:e.x,y:e.y,damage:4,duration:1,until:now()+1}]");page.wait_for_timeout(150);assert page.evaluate("rc().entities.get('enemy-'+state.combat.enemies[0].id).tintTopLeft===0xffc4ad");page.screenshot(path=str(out/'hit-desktop.png'))
   page.evaluate("state.combat.fx=[]");page.wait_for_timeout(150);assert page.evaluate("rc().entities.get('enemy-'+state.combat.enemies[0].id).tintTopLeft===0xffffff")
   print('PASS enemy authoritative hit feedback and tint reset',flush=True)
   # Actual renderer: inject valid role/shot snapshots and verify graphical paths render.
   page.emulate_media(reduced_motion='no-preference');page.wait_for_timeout(120)
   for role in ('vanguard','ranger','arcanist','support'):
    page.evaluate("role=>{const a=state.combat.actors['0'];a.role=role;a.pose={kind:'cast',duration:8,until:now()+4};state.combat.shots=['ranger','arcanist','support'].map((role,i)=>({id:'visual-'+role,x:a.x+65+i*32,y:a.y-30-i*20,dx:1,dy:0,radius:16,role,enemy:false}));renderStatus()}",role)
    page.wait_for_timeout(200)
    assert page.evaluate("rc().motion.has('shot-visual-arcanist') && rc().motion.has('shot-visual-support') && rc().effects.commandBuffer.length>0")
    assert page.evaluate("[...document.querySelectorAll('.party-member img')].every(img=>img.complete&&img.naturalWidth>0)")
    if role=='arcanist':page.screenshot(path=str(out/'skills-desktop.png'))
   page.evaluate("state.combat.shots=[];delete state.combat.actors['0'].pose;state.combat.actors['0'].role='vanguard';renderStatus()")
   page.emulate_media(reduced_motion='reduce')
   print('PASS RC8 four cast styles and three role projectiles, matching portraits',flush=True)
   for role in ('vanguard','ranger','arcanist','support'):
    page.evaluate("role=>{const a=state.combat.actors['0'];a.role=role;a.skill=now()+3;renderStatus()}",role)
    page.wait_for_function("[...document.querySelectorAll('.ability-icon')].every(img=>img.complete&&img.naturalWidth===96)")
    assert page.evaluate("document.querySelector('[data-act=skill]').disabled&&parseFloat(document.querySelector('[data-act=skill]').style.getPropertyValue('--cool-progress'))>0")
    page.screenshot(path=str(out/f'skill-{role}.png'))
   page.evaluate("state.combat.actors['0'].skill=0;renderStatus()")
   print('PASS RC9 all 24 skill icons, cooldown progress and disabled gating',flush=True)

  if label=='mobile':
   # Test real mobile pointer events mapped through the actual camera; state is simulated at the server boundary.
   page.evaluate("state.combat=null;state.bond=null;state.party=null;state.players[0].scene='home';state.players[1].scene='home';state.players[0].x=480;state.players[0].y=485;state.players[1].x=890;state.players[1].y=395;stateAt=performance.now();renderStatus();sentRC.length=0;window.mockMove=true;socket.send=raw=>{const m=JSON.parse(raw);sentRC.push(m);if(window.mockMove&&m.type==='move'){const p=me(),g=tapGeometry(),dx=m.dx*15.75,dy=m.dy*15.75;if(terrainValid(g,p.x+dx,p.y))p.x+=dx;if(terrainValid(g,p.x,p.y+dy))p.y+=dy;stateAt=performance.now();renderStatus();}};void 0;")
   page.wait_for_timeout(500)
   assert page.locator('#joystick').is_hidden() and page.locator('#aimPad').is_hidden()
   assert page.evaluate('rc().land.displayHeight*rc().cameras.main.zoom>=game.canvas.height-.5')
   def tap_world(x,y):
    pos=page.evaluate("([x,y])=>{const c=rc().cameras.main,r=game.canvas.getBoundingClientRect(),a=c.getWorldPoint(0,0),b=c.getWorldPoint(100,100);return [r.left+(x-a.x)*100/(b.x-a.x)*r.width/game.canvas.width,r.top+(y*.72-a.y)*100/(b.y-a.y)*r.height/game.canvas.height]}",[x,y]);assert 0<pos[0]<w and 0<pos[1]<h,pos;page.touchscreen.tap(*pos)
   tap_world(525,500)
   page.wait_for_function("Math.hypot(me().x-525,me().y-500)<9 && !tapGoal",timeout=8000)
   assert page.evaluate("sentRC.some(m=>m.type==='move'&&m.dx>0&&m.autoPortal===false)")
   # Tap a rendered garden marker from outside its activation range and allow walking to it.
   page.evaluate("me().x=370;me().y=535;stateAt=performance.now();sentRC.length=0;renderStatus()")
   page.wait_for_timeout(450)
   hit=page.evaluate("rc().landmarkHits.find(v=>v.id==='spot-garden')");tap_world(hit['sx'],(hit['sy']-hit['size']*.4)/.72)
   page.wait_for_function("sentRC.some(m=>m.type==='action'&&m.action==='garden')",timeout=12000)
   assert page.evaluate("sentRC.filter(m=>m.type==='action'&&m.action==='garden').length===1&&!tapGoal")
   # Click a point during walking to replace the destination, then cancel on visibility/focus loss.
   page.evaluate("window.mockMove=false;me().x=480;me().y=485;stateAt=performance.now();renderStatus()")
   page.wait_for_timeout(400);tap_world(535,510);page.wait_for_function('!!tapGoal');assert page.locator('#tapStop').is_visible();tap_world(535,475);page.wait_for_function('tapGoal&&Math.abs(tapGoal.end[1]-475)<3');page.screenshot(path=str(out/'tap-mobile.png'));page.locator('#tapStop').click();assert page.evaluate('!tapGoal');tap_world(535,475);page.wait_for_function('!!tapGoal');page.evaluate("dispatchEvent(new Event('blur'))");assert page.evaluate('!tapGoal') and page.locator('#tapStop').is_hidden()
   assert page.evaluate("(()=>{const g={bounds:[0,0,400,400],circles:[[200,200,55]]};const r=chooseTapPath(g,[100,200],[300,200],null,false);return r&&r.path.length>2&&r.path.slice(1).every((v,i)=>segmentClear(g,r.path[i],v));})()")
   page.locator('#fullscreen').click();page.wait_for_function('!!document.fullscreenElement');expect(page.locator('#fullscreen')).to_have_attribute('aria-pressed','true');page.locator('#fullscreen').click();page.wait_for_function('!document.fullscreenElement');expect(page.locator('#fullscreen')).to_have_attribute('aria-pressed','false')
   page.evaluate("Object.defineProperty(document.documentElement,'requestFullscreen',{value:undefined,configurable:true});Object.defineProperty(document.documentElement,'webkitRequestFullscreen',{value:undefined,configurable:true})")
   page.locator('#fullscreen').click();expect(page.locator('#notice')).to_contain_text('当前浏览器不支持网页全屏')
   # Combat: tap an actual enemy to lock + attack; no joystick.
   page.evaluate("g=>{state.combat=g;state.now=Date.now()/1000;stateAt=performance.now();state.players[0].scene='home';state.players[1].scene='home';stateAt=performance.now();renderStatus();sentRC.length=0}",battle)
   page.wait_for_timeout(500)
   page.evaluate("const a=state.combat.actors['0'];state.combat.enemies=[{...state.combat.enemies[0],id:'tap-test',x:a.x+55,y:a.y-30,hp:30,max:30,breed:'grunt'}];stateAt=performance.now()")
   page.wait_for_timeout(450);enemy=page.evaluate("state.combat.enemies[0]");tap_world(enemy['x'],enemy['y']-30)
   page.wait_for_function("sentRC.some(m=>m.type==='combat_lock'&&m.target==='tap-test')&&sentRC.some(m=>m.type==='combat_attack')")
   assert page.locator('#aimPad').is_hidden()
   page.evaluate("state.combat=null;state.bond=null;me().scene='home';me().x=600;me().y=400;stateAt=performance.now();renderStatus()");page.set_viewport_size({'width':844,'height':390});page.wait_for_timeout(650);assert page.evaluate('game.canvas.width===844&&game.canvas.height===390');assert page.locator('#joystick').is_visible() and page.locator('#menu').is_visible();page.evaluate("notice('')");page.wait_for_timeout(300);assert page.evaluate('rc().land.displayWidth*rc().cameras.main.zoom>=game.canvas.width-.5');assert page.locator('#navDirection').is_hidden();page.screenshot(path=str(out/'home-landscape.png'))
   page.locator('#menu').click();page.locator('#look').click();expect(page.locator('#wardrobeDialog')).to_be_visible();page.wait_for_function("[...document.querySelectorAll('#wardrobeGrid img')].every(i=>i.complete&&i.naturalWidth>0)");assert page.evaluate("[...document.querySelectorAll('#wardrobeGrid button')].every(b=>b.getBoundingClientRect().bottom<=document.querySelector('#wardrobeDialog').getBoundingClientRect().bottom)");page.screenshot(path=str(out/'wardrobe-landscape.png'));page.locator('#wardrobeDialog form button').click();page.locator('#menu').click()
   # Landscape joystick cancels tap route and emits manual movement. Real touch via CDP.
   assert page.evaluate("rc().entities.get('cottage').texture.key==='rc4-cottage' && rc().entities.get('grove').texture.key==='rc4-grove'")
   page.evaluate("startTap({x:630,y:435});sentRC.length=0");page.wait_for_function('!!tapGoal')
   box=page.locator('#joystick').bounding_box();cx=box['x']+box['width']/2;cy=box['y']+box['height']/2
   cdp=page.context.new_cdp_session(page);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':cx+25,'y':cy,'id':1}]});page.wait_for_function("!tapGoal&&stickX>.5&&sentRC.some(m=>m.type==='move'&&m.dx>.5)")
   cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_function('stickX===0&&stickY===0&&pointer===null');cdp.detach()
   page.locator('#moreToggle').click();assert page.locator('#invite').is_visible();page.locator('#sound').click();assert page.locator('#invite').is_hidden()
   # Test actual two-finger combat: releasing joystick must not release attack.
   page.evaluate("g=>{state.combat=g;state.now=Date.now()/1000;stateAt=performance.now();renderStatus();sentRC.length=0}",battle);page.wait_for_timeout(500)
   page.screenshot(path=str(out/'battle-landscape.png'))
   jb=page.locator('#joystick').bounding_box();ab=page.locator('[data-act=attack]').bounding_box();j={'x':jb['x']+jb['width']/2+24,'y':jb['y']+jb['height']/2,'id':1};a={'x':ab['x']+ab['width']/2,'y':ab['y']+ab['height']/2,'id':2}
   cdp=page.context.new_cdp_session(page);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[j]});cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[j,a]});page.wait_for_function("stickX>.5&&buttonHeld&&sentRC.some(m=>m.type==='combat_aim'&&m.hold)");print('PASS concurrent actual two-finger move + hold attack',flush=True);page.evaluate("pad.dispatchEvent(new PointerEvent('pointercancel',{pointerId:pointer,pointerType:'touch',bubbles:true}))");page.wait_for_function('pointer===null&&buttonHeld',timeout=3000);print('PASS synthetic independent joystick cancellation retains attack',flush=True);cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_function('!buttonHeld',timeout=3000);cdp.detach()
   page.evaluate("state.combat=null;renderStatus()")
   page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(650);assert page.evaluate('game.canvas.width===390&&game.canvas.height===844');assert page.locator('#joystick').is_hidden() and page.locator('#rotateHint').is_visible();
   print('mobile PASS real touch coordinate conversion, ground arrival, walk-to-target exactly once, retarget/cancel, obstacle route, fullscreen enter/exit and unsupported fallback, enemy tap, landscape resize, joystick takeover and release, compact menu, two-finger combat',flush=True)
  assert not errors,errors;print(label,'PASS nine scene transitions, new terrain textures, scenery occlusion/release, focus visibility, HUD category, real client messages, no page errors',flush=True);page.close()
 browser.close()

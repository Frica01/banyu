"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v51';out.mkdir(parents=True,exist_ok=True)
def data(p):return 'data:'+('image/webp' if p.suffix=='.webp' else 'image/svg+xml')+';base64,'+base64.b64encode(p.read_bytes()).decode()
assets={p.stem:data(p) for p in (root/'art'/'v25').glob('*.webp')};assets.update({p.stem:data(p) for p in (root/'art').glob('*.svg') if p.stem in ('flowers','bench','lamp','pillar')})
css=(root/'diorama.css').read_text();css=re.sub(r'url\(/art/v25/([\w-]+)\.webp\)',lambda m:'url('+assets[m[1]]+')',css)
html=(root/'index.html').read_text();html=re.sub(r'<link rel="stylesheet"[^>]*>','',html);html=re.sub(r'<script[^>]*src=[^>]*></script>','',html);html=html.replace('</head>','<style>'+css+'</style></head>')
html=re.sub(r'src="/art/v25/([\w-]+)\.webp"',lambda m:'src="'+assets[m[1]]+'"',html)
world=(root/'world25.js').read_text().replace('export ','');engine=re.sub(r'^import.*\n','',(root/'engine.js').read_text(),flags=re.M).replace('export function','function').replace('`/art/v25/${key}.webp`','ART[key]').replace('`/art/v25/${directionSheet(key)}.webp`','ART[directionSheet(key)]').replace("`/art/v25/${'v51-pair-'+key}.webp`","ART['v51-pair-'+key]").replace('`/art/v25/${key}-walk.webp`','ART[`${key}-walk`]').replace('`/art/${key}.svg`','ART[key]');modes=(root/'renderer40.js').read_text().replace('export ','');client=re.sub(r'^import.*\n','',(root/'diorama.js').read_text(),flags=re.M);client=client.replace('`/art/v25/rc9-skill-${actor.role}-${ability}.webp`','ART[`rc9-skill-${actor.role}-${ability}`]').replace('`/art/v25/rc8-portrait-${member.role}.webp`','ART[`rc8-portrait-${member.role}`]').replace('`/art/v25/item-${key}.webp`','ART[`item-${key}`]').replace('`/art/v25/item-${item.slot}.webp`','ART[`item-${item.slot}`]').replace('`/art/v25/item-${loot.slot}.webp`','ART[`item-${loot.slot}`]')
client=client.replace('`/art/v25/rc8-idle-${n.asset}.webp`','ART[`rc8-idle-${n.asset}`]').replace('`/art/v25/rc1-${f.item}.webp`','ART[`rc1-${f.item}`]').replace("'/art/v25/life-cat.webp'","ART['life-cat']").replace("'/art/v25/fox33.webp'","ART['fox33']")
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

fixture['players']=[{**players[0],'scene':'home','x':439,'y':365},{**players[1],'scene':'home','x':481,'y':365}]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
 for label,w,h in [('desktop',1440,900),('landscape',844,390),('portrait',390,844)]:
  page=browser.new_page(viewport={'width':w,'height':h},has_touch=label!='desktop',device_scale_factor=1,reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+client+'\n'+"id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;window.sentRC=[];socket={readyState:WebSocket.OPEN,bufferedAmount:0,send:s=>sentRC.push(JSON.parse(s))};window.rc=()=>game.scene.getScenes(true)[0];lastPacket=performance.now();setInterval(()=>lastPacket=performance.now(),500);renderGuide();renderStatus();")
  page.wait_for_function("rc()?.entities?.get('traveler-0')?.visible",timeout=20000)
  if label=='portrait':
   expect(page.locator('#orientationGate')).to_be_visible();assert page.evaluate("orientationBlocked&&$('#world').inert&&$('#hud').inert&&!send({type:'move',dx:1,dy:0})&&!send({type:'interaction',action:'hug'})&&send({type:'ping'})")
   page.screenshot(path=str(out/'rotate-portrait.png'));page.set_viewport_size({'width':844,'height':390});page.wait_for_timeout(350)
  if label!='desktop':
   if page.locator('#orientationGate').is_visible():
    # Attempt actual fullscreen on Chromium with an explicit gesture.
    page.locator('#orientationEnter').click();page.wait_for_function('!orientationBlocked',timeout=10000);print('fullscreen result:',page.evaluate('fullscreenActive()?"native fullscreen":"landscape fallback"'),flush=True)
   assert page.evaluate("!orientationBlocked&&!$('#world').inert&&hybridControls()")
   if label=='portrait':
    # Simulate refusal to verify landscape fallback (distinct from actual attempt).
    page.evaluate("async()=>{if(document.fullscreenElement)await document.exitFullscreen();document.documentElement.requestFullscreen=()=>Promise.reject(Error('denied'));immersiveFallback=false;syncOrientationGate()}")
    if page.locator('#orientationGate').is_visible():page.locator('#orientationEnter').click();page.wait_for_function('!orientationBlocked')
    assert page.evaluate('!orientationBlocked')
    page.set_viewport_size({'width':390,'height':844});page.wait_for_function('orientationBlocked');page.set_viewport_size({'width':844,'height':390});page.wait_for_function('!orientationBlocked');assert not errors,errors
    print('PASS portrait gate, blocked input, rotation, fullscreen attempt and refusal fallback',flush=True);page.close();continue
  if label=='landscape':page.locator('#menu').click()
  expect(page.locator('#routeRooms')).to_be_visible();assert page.evaluate("Array.from($('#routeRooms').querySelectorAll('img')).every(i=>i.complete&&i.naturalWidth>0)")
  page.locator('#expeditionRoute').select_option('random');expect(page.locator('#routeVariant')).to_be_visible();
  if label=='landscape':assert page.evaluate("$('#routeRooms').getBoundingClientRect().bottom<=$('#menuBody').getBoundingClientRect().bottom")
  page.screenshot(path=str(out/f'route-{label}.png'))
  page.locator('#difficulty').select_option('classic');expect(page.locator('#routeClassic')).to_be_visible();expect(page.locator('#expeditionRoute')).to_be_disabled();page.locator('#difficulty').select_option('normal')
  if label=='landscape':page.locator('#menu').click()
  page.evaluate("state.players[0].look=4;state.players[1].look=5;state.bond={mode:'hand',scene:'home',leader:0,started:now()-1,distance:90};renderStatus()")
  page.wait_for_function("rc().entities.get('traveler-0').texture.key==='v51-pair-warden-sailor'&&rc().entities.get('traveler-1').texture.key==='v51-pair-mystic-garden'")
  page.evaluate("state.players.forEach(p=>{p.y+=18;p.facing=[0,1]});state.bond.distance=108;renderStatus()");page.wait_for_function("rc().entities.get('traveler-0').frame.name===rc().entities.get('traveler-1').frame.name && rc().entities.get('traveler-0').frame.name>0");page.screenshot(path=str(out/f'hand-{label}.png'))
  page.emulate_media(reduced_motion='no-preference')
  page.evaluate("state.players[0].look=0;state.players[1].look=1;state.players[0].x=447;state.players[1].x=473;state.players.forEach(p=>p.y=365);state.bond={mode:'hug',scene:'home',leader:0,started:now()-2,until:now()+2,distance:0};renderStatus()")
  page.wait_for_function("rc().entities.get('traveler-0').frame.name===10&&rc().entities.get('traveler-1').frame.name===10")
  page.wait_for_function("rc().pairZoom>.85");page.screenshot(path=str(out/f'hug-{label}.png'))
  page.evaluate("state.bond={mode:'dance',scene:'home',leader:0,started:now()-2,until:now()+6,distance:0};renderStatus()")
  page.wait_for_function("rc().entities.get('traveler-0').frame.name===11&&rc().entities.get('traveler-1').frame.name===11")
  page.wait_for_function("rc().pairZoom>.85");page.screenshot(path=str(out/f'dance-{label}.png'))
  page.emulate_media(reduced_motion='reduce')
  page.evaluate("state.bond=null;state.players.forEach((p,i)=>{p.scenic='home';p.x=439+i*42;p.y=310});renderStatus()")
  page.wait_for_function("rc().entities.get('traveler-0').frame.name===12&&rc().entities.get('traveler-1').frame.name===12")
  page.screenshot(path=str(out/f'rest-{label}.png'))
  assert not errors,errors
  print('PASS 5.1 '+label+' route images, classic/random, six-costume pair atlas, hug/dance/rest',flush=True);page.close()
 browser.close()

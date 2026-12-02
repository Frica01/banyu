"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v51-regression';out.mkdir(parents=True,exist_ok=True)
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

import copy
# Fixture snapshots for individual scenes. Same local renderer and actual client handlers.
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
 for label,w,h in [('desktop',1440,900),('landscape',844,390)]:
  page=browser.new_page(viewport={'width':w,'height':h},has_touch=label!='desktop',device_scale_factor=1,reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+client+'\n'+"id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;renderGuide();renderStatus();window.sentRC=[];socket={readyState:WebSocket.OPEN,bufferedAmount:0,send:s=>sentRC.push(JSON.parse(s))};window.rc=()=>game.scene.getScenes(true)[0];lastPacket=performance.now();setInterval(()=>lastPacket=performance.now(),500);")
  page.wait_for_function("rc()?.entities?.get('rc1-npc-walker')?.visible",timeout=12000)
  if page.locator('#orientationGate').is_visible():
   page.locator('#orientationEnter').click();page.wait_for_function('!orientationBlocked')
  assert page.evaluate("rc().labels.get('rc1-label-npc-walker')?.visible && nearby().type==='npc'")
  expect(page.locator('#interact')).to_have_attribute('data-kind','npc');page.screenshot(path=str(out/f'forest-{label}.png'))
  # Interact through actual DOM control; simulate server response from real Python dialogue rules.
  r={'world':world_state,'players':{'a':fixture['players'][0],'b':fixture['players'][1]}}
  d=atmosphere.conversation(r,fixture['players'][0],'walker',t)
  assert 'error' not in d,d
  page.locator('#interact').click();expect(page.locator('#npcDialog')).to_be_visible()
  assert page.evaluate("sentRC.some(x=>x.type==='npc_dialogue'&&x.npc==='walker')")
  page.evaluate("d=>receiveConversation({...d,request:conversationPending})",d)
  expect(page.locator('#npcName')).to_have_text('旅人小岚');expect(page.locator('#npcLine')).to_contain_text('一个人')
  assert page.evaluate("$('#npcPortrait').complete&&$('#npcPortrait').naturalWidth>0") or page.wait_for_function("$('#npcPortrait').naturalWidth>0")
  page.screenshot(path=str(out/f'npc-{label}.png'))
  page.get_by_role('button',name='附近有什么好去处？').click();expect(page.locator('#npcLine')).to_contain_text('路标')
  page.get_by_role('button',name='查看前往冒险山脉的路线').click();expect(page.locator('#mapDialog')).to_be_visible();expect(page.locator('#mapPreview h3')).to_have_text('冒险山脉')
  assert page.evaluate("atlasRoute('home','sea').edges.map(e=>e.to).join(',')==='town,sea'")
  page.evaluate("state.world.unlocked=state.world.unlocked.filter(x=>x!=='mountain');state.navigation.edges.forEach(e=>{if(e.to==='mountain')e.locked=true});mapSignature='';renderWorldMap()")
  expect(page.locator('#mapPreview')).to_contain_text('调查中央路标');page.screenshot(path=str(out/f'map-{label}.png'))
  page.locator('#atlasStart').click();expect(page.locator('#mapDialog')).not_to_be_visible();assert page.evaluate("navGoal==='mountain'&&rawNavStep().kind==='survey'")
  page.evaluate("me().x=570;me().y=305;renderStatus()");page.locator('#navWalk').click();assert page.evaluate("sentRC.some(m=>m.type==='navigation'&&m.action==='survey')")
  page.evaluate("state.world.unlocked.push('mountain');state.navigation.edges.forEach(e=>{if(e.to==='mountain')e.locked=false});navMemo=null;renderStatus()")
  assert page.evaluate("rawNavStep().to==='mountain'");page.evaluate("navGoal=null;renderNavigation();openMap()")
  page.locator('#worldChart [aria-label=双人海域]').click();expect(page.locator('#mapPreview')).to_contain_text('海滨小镇');page.screenshot(path=str(out/f'voyage-{label}.png'))
  page.evaluate("state.players.pop();mapSignature='';renderWorldMap()")
  expect(page.locator('#mapPreview')).to_contain_text('伙伴当前离线');page.evaluate("$('#mapDialog').close();navGoal='partner';navMemo=null;renderNavigation()")
  assert page.evaluate("rawNavStep().waiting")
  page.evaluate("state.exploration.voyage={destinations:['fern','amber'],island:'fern'};state.players[0].scene='sea';navGoal='moon';navMemo=null;renderStatus()")
  assert page.evaluate("rawNavStep().kind==='dock'&&atlasRoute('sea','moon').edges[0].to==='town'")
  page.evaluate("navGoal='amber';navMemo=null;renderStatus()")
  assert page.evaluate("rawNavStep().kind==='land'&&rawNavStep().point[0]===830")
  if label=='desktop':
   page.emulate_media(reduced_motion='no-preference');page.wait_for_timeout(250)
   page.evaluate("window.transitionCalls=[];const c=rc().cameras.main,original=c.fadeIn.bind(c);c.fadeIn=(...a)=>{transitionCalls.push(a);return original(...a)};me().scene='cave';me().x=310;me().y=505;navGoal=null;navMemo=null;renderStatus()")
   page.wait_for_function("transitionCalls.some(a=>a[0]===720)");page.wait_for_timeout(750)
   page.evaluate("me().scene='interior';me().x=600;me().y=445;renderStatus()")
   page.wait_for_function("transitionCalls.some(a=>a[0]===520)")
   page.emulate_media(reduced_motion='reduce');page.evaluate("transitionCalls.length=0;me().scene='home';me().x=360;me().y=310;renderStatus()")
   page.wait_for_timeout(300);assert page.evaluate('transitionCalls.length===0')
   print('PASS differentiated fades and reduced motion',flush=True)
  assert not errors, errors
  print('PASS 5.0 '+label+' NPC, topic, map, locked survey, route resume and offline guidance',flush=True)
  page.close()
 browser.close()

"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v57';out.mkdir(parents=True,exist_ok=True)
def data(p):return 'data:'+('image/webp' if p.suffix=='.webp' else 'image/svg+xml')+';base64,'+base64.b64encode(p.read_bytes()).decode()
assets={p.stem:data(p) for p in (root/'art'/'v25').glob('*.webp')};assets.update({p.stem:data(p) for p in (root/'art').glob('*.svg') if p.stem in ('flowers','bench','lamp','pillar')})
css=(root/'diorama.css').read_text();css=re.sub(r'url\(/art/v25/([\w-]+)\.webp\)',lambda m:'url('+assets[m[1]]+')',css)
html=(root/'index.html').read_text();html=re.sub(r'<link rel="stylesheet"[^>]*>','',html);html=re.sub(r'<script[^>]*src=[^>]*></script>','',html);html=html.replace('</head>','<style>'+css+'</style></head>')
html=re.sub(r'src="/art/v25/([\w-]+)\.webp"',lambda m:'src="'+assets[m[1]]+'"',html)
world=(root/'world25.js').read_text().replace('export ','');engine=re.sub(r'^import.*\n','',(root/'engine.js').read_text(),flags=re.M).replace('export function','function').replace('`/art/v25/${key}.webp`','ART[key]').replace('`/art/v25/${directionSheet(key)}.webp`','ART[directionSheet(key)]').replace("`/art/v25/${'v51-pair-'+key}.webp`","ART['v51-pair-'+key]").replace('`/art/v25/${key}-walk.webp`','ART[`${key}-walk`]').replace('`/art/${key}.svg`','ART[key]');modes=(root/'renderer40.js').read_text().replace('export ','');client=re.sub(r'^import.*\n','',(root/'diorama.js').read_text(),flags=re.M);client=client.replace('`/art/v25/rc9-skill-${actor.role}-${ability}.webp`','ART[`rc9-skill-${actor.role}-${ability}`]').replace('`/art/v25/rc8-portrait-${member.role}.webp`','ART[`rc8-portrait-${member.role}`]').replace('`/art/v25/item-${key}.webp`','ART[`item-${key}`]').replace('`/art/v25/item-${item.slot}.webp`','ART[`item-${item.slot}`]').replace('`/art/v25/item-${loot.slot}.webp`','ART[`item-${loot.slot}`]')
client=client.replace('`/art/v25/v52-npc-${n.id}.webp`','ART[`v52-npc-${n.id}`]').replace('`/art/v25/rc1-${f.item}.webp`','ART[`rc1-${f.item}`]').replace("'/art/v25/life-cat.webp'","ART['life-cat']").replace("'/art/v25/fox33.webp'","ART['fox33']")
client=client.replace("`/art/v25/v54-pet-${px.pet_species||'cat'}.webp`","ART[`v54-pet-${px.pet_species||'cat'}`]")
client=client.replace('`/art/v25/v55-flower-${k}.webp`','ART[`v55-flower-${k}`]').replace("'/art/v25/v56-envelope.webp'","ART['v56-envelope']").replace('`/art/v25/v55-vase-${item.kind}.webp`','ART[`v55-vase-${item.kind}`]')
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
import dates57
world_state['home44']={'flowers':{'0':{'kind':'rose','ready':time.time()-60},'1':{'kind':'tulip','ready':time.time()-60},'2':{'kind':'lavender','ready':time.time()-60}}}
fixture['dates57']=dates57.snapshot({'world':world_state},time.time(),None)
fixture['now']=time.time();fixture['atmosphere']=atmosphere.snapshot({'world':world_state},fixture['now'])
fixture['players']=[{**players[0],'scene':'home','x':543,'y':295,'name':'旅人一'},{**players[1],'scene':'home','x':587,'y':295,'name':'旅人二'}]
client=client.replace("'/art/v25/v57-'+(base?'base-':'date-')+spot.id+'.webp'","ART['v57-'+(base?'base-':'date-')+spot.id]").replace("'/art/v25/v57-look-'+q.look+'.webp'","ART['v57-look-'+q.look]")
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
 for label,w,h in [('desktop',1440,900),('landscape',844,390)]:
  page=browser.new_page(viewport={'width':w,'height':h},has_touch=label!='desktop',device_scale_factor=1,reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+client)
  if label=='portrait':
   expect(page.locator('#orientationGate')).to_be_visible();assert page.evaluate("!connected&&orientationBlocked&&$('#lobby').inert&&$('#world').inert&&$('#hud').inert")
   page.screenshot(path=str(out/'launch-portrait.png'));page.set_viewport_size({'width':844,'height':390});page.wait_for_timeout(250)
  if label!='desktop':
   if page.locator('#orientationGate').is_visible():
    page.locator('#orientationEnter').click();page.wait_for_function('!orientationBlocked',timeout=10000);print('fullscreen result:',page.evaluate('fullscreenActive()?"native fullscreen":"landscape fallback"'),flush=True)
   assert page.evaluate("!orientationBlocked&&!$('#lobby').inert&&hybridControls()")
   if label=='landscape':
    expect(page.locator('#join')).to_be_visible();assert page.evaluate("$('#join').getBoundingClientRect().bottom<=innerHeight");page.screenshot(path=str(out/'login-landscape.png'))
   if label=='portrait':
    page.evaluate("async()=>{if(document.fullscreenElement)await document.exitFullscreen();document.documentElement.requestFullscreen=()=>Promise.reject(Error('denied'));immersiveFallback=false;syncOrientationGate()}")
    if page.locator('#orientationGate').is_visible():page.locator('#orientationEnter').click();page.wait_for_function('!orientationBlocked')
    page.set_viewport_size({'width':390,'height':844});page.wait_for_function('orientationBlocked');page.set_viewport_size({'width':844,'height':390});page.wait_for_function('!orientationBlocked');assert not errors,errors
    print('PASS pre-login landscape-only gate, native attempt, rejection fallback, return to portrait blocked',flush=True);page.close();continue
  page.evaluate("id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;window.sentRC=[];socket={readyState:WebSocket.OPEN,bufferedAmount:0,send:s=>sentRC.push(JSON.parse(s))};window.rc=()=>game.scene.getScenes(true)[0];lastPacket=performance.now();setInterval(()=>lastPacket=performance.now(),500);renderGuide();renderStatus();")
  page.wait_for_function("rc()?.entities?.get('traveler-0')?.visible",timeout=20000)

  page.locator('#dateOpen').click();expect(page.locator('.date57-grid .date57-card')).to_have_count(5)
  page.wait_for_function("Array.from(document.querySelectorAll('.date57-grid img')).every(i=>i.complete&&i.naturalWidth>0)")
  assert page.evaluate("Array.from(document.querySelectorAll('.date57-card')).every(e=>e.getBoundingClientRect().right<=innerWidth)")
  page.screenshot(path=str(out/f'places-{label}.png'))
  page.locator('.date57-card').filter(has_text='林间野餐地').get_by_role('button',name='导航').click();assert page.evaluate("navGoal.scene==='forest'&&navGoal.label==='林间野餐地'");expect(page.locator('#dateDialog')).not_to_be_visible()
  page.evaluate("navGoal=null;renderNavigation();openDates()")
  page.locator('.date57-card').filter(has_text='花园小径').get_by_role('button',name='邀请约会').click();assert page.evaluate("sentRC.some(m=>m.type==='date_invite'&&m.spot==='garden')")
  page.evaluate("state.invite={id:'date-test',kind:'date_garden',by:1,name:'伙伴',phase:'pending',until:now()+15,roles:{'0':'vanguard','1':'support'},ready:{'0':false,'1':false}};renderStatus()")
  expect(page.locator('#inviteDialog')).to_contain_text('去花园赏花');page.locator('#inviteAccept').click();assert page.evaluate("sentRC.some(m=>m.type==='invite_accept'&&m.id==='date-test')")
  page.evaluate("state.invite=null;renderStatus()")
  for key in ('sunset','garden','stars','picnic','fishing'):
   page.evaluate("key=>{const spot=state.dates57.spots.find(s=>s.id===key);state.now=Date.now()/1000;stateAt=performance.now();state.players.forEach((p,i)=>{p.scene=spot.scene;p.x=spot.point[0]+(i?22:-22);p.y=spot.point[1];p.facing=[0,1]});state.atmosphere.phase=key==='stars'?'night':key==='sunset'?'dusk':'day';state.atmosphere.hour=key==='stars'?22:key==='sunset'?18.5:12;state.atmosphere.weather='clear';state.dates57.active={id:key,key,scene:spot.scene,point:spot.point,seats:state.players.map(p=>[p.x,p.y]),started:now()-10,saved:false,moment:({sunset:'夕阳染暖海面',garden:'共同的花儿盛开了',stars:'星光在夜空闪烁',picnic:'林间微风与野餐时光',fishing:'水面荡起小小的涟漪'}[key])};renderStatus();}",key)
   page.wait_for_function("rc().labels.get('date-active')?.visible&&rc().entities.get('traveler-0')?.visible&&rc().entities.get('traveler-0').texture.key.startsWith('v51-pair-')")
   expect(page.locator('#interact')).to_contain_text('约会');page.wait_for_timeout(420);page.screenshot(path=str(out/f'{key}-{label}.png'))
  page.locator('#dateOpen').click();expect(page.get_by_role('button',name='收藏这一刻')).to_be_enabled();page.get_by_role('button',name='收藏这一刻').click();assert page.evaluate("sentRC.some(m=>m.type==='date57'&&m.action==='save'&&m.id==='fishing')")
  page.evaluate("state.world.dates57={album:[{id:'fishing',spot:'fishing',title:'湖边双人垂钓点 · 一起垂钓',at:Math.floor(now()),phase:'day',weather:'clear',moment:'水面荡起小小的涟漪',players:state.players.map(p=>({id:p.id,name:p.name,look:p.look}))}]};state.dates57.active.saved=true;renderStatus()")
  expect(page.get_by_role('button',name='已收藏纪念卡')).to_be_disabled();page.locator('#dateAlbum').click();expect(page.locator('.date57-album .date57-card')).to_have_count(1);page.wait_for_function("Array.from(document.querySelectorAll('.date57-album img')).every(i=>i.complete&&i.naturalWidth>0)");page.screenshot(path=str(out/f'album-{label}.png'))
  page.locator('#datePlaces').click();page.get_by_role('button',name='结束约会').click();assert page.evaluate("sentRC.some(m=>m.type==='date57'&&m.action==='stop')")
  assert not errors,errors;print('PASS 5.7 '+label+' five previews, navigation, invitation, poses, postcard and stop',flush=True);page.close()
 browser.close()

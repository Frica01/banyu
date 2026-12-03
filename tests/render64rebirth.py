"""6.0 A6 offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v64rebirth';out.mkdir(parents=True,exist_ok=True)
def data(p):return 'data:'+('image/webp' if p.suffix=='.webp' else 'image/svg+xml')+';base64,'+base64.b64encode(p.read_bytes()).decode()
assets={p.stem:data(p) for p in (root/'art'/'v25').glob('*.webp')};assets.update({p.stem:data(p) for p in (root/'art').glob('*.svg') if p.stem in ('flowers','bench','lamp','pillar')})
css=(root/'diorama.css').read_text();css=re.sub(r'url\(/art/v25/([\w-]+)\.webp\)',lambda m:'url('+assets[m[1]]+')',css)
html=(root/'index.html').read_text();html=re.sub(r'<link rel="stylesheet"[^>]*>','',html);html=re.sub(r'<script[^>]*src=[^>]*></script>','',html);html=html.replace('</head>','<style>'+css+'</style></head>')
html=re.sub(r'src="/art/v25/([\w-]+)\.webp"',lambda m:'src="'+assets[m[1]]+'"',html)
world=(root/'world25.js').read_text().replace('export ','');engine=re.sub(r'^import.*\n','',(root/'engine.js').read_text(),flags=re.M).replace('export function','function').replace('export const ','const ').replace('`/art/v25/${asset}.webp`','ART[asset]').replace('`/art/v25/${key}.webp`','ART[key]').replace('`/art/v25/${walkSheet(key)}.webp`','ART[walkSheet(key)]').replace('`/art/v25/${directionSheet(key)}.webp`','ART[directionSheet(key)]').replace("`/art/v25/${'v51-pair-'+key}.webp`","ART['v51-pair-'+key]").replace('`/art/v25/${key}-walk.webp`','ART[`${key}-walk`]').replace('`/art/${key}.svg`','ART[key]');modes=(root/'renderer40.js').read_text().replace('export ','');client=re.sub(r'^import.*\n','',(root/'diorama.js').read_text(),flags=re.M);client=client.replace('`/art/v25/rc9-skill-${actor.role}-${ability}.webp`','ART[`rc9-skill-${actor.role}-${ability}`]').replace('`/art/v25/rc8-portrait-${member.role}.webp`','ART[`rc8-portrait-${member.role}`]').replace('`/art/v25/item-${key}.webp`','ART[`item-${key}`]').replace('`/art/v25/item-${item.slot}.webp`','ART[`item-${item.slot}`]').replace('`/art/v25/item-${loot.slot}.webp`','ART[`item-${loot.slot}`]')
apk_module=(root/'apk-download.js').read_text().replace('export function','function')
client=client.replace('`/art/v25/v52-npc-${n.id}.webp`','ART[`v52-npc-${n.id}`]').replace('`/art/v25/rc1-${f.item}.webp`','ART[`rc1-${f.item}`]').replace("'/art/v25/life-cat.webp'","ART['life-cat']").replace("'/art/v25/fox33.webp'","ART['fox33']")
client=client.replace('`/art/v25/v60-classic-${f.item}-side.webp`','ART[`v60-classic-${f.item}-side`]')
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
client=client.replace("'/art/v25/v57-'+(base||soloPlay()?'base-':'date-')+(spot.cardArt||spot.id)+'.webp'","ART['v57-'+(base||soloPlay()?'base-':'date-')+(spot.cardArt||spot.id)]").replace("'/art/v25/v57-look-'+q.look+'.webp'","ART['v57-look-'+q.look]")

# Browser network is restricted in the build sandbox. Exercise the actual client using
# deterministic snapshots, and validate authoritative writes independently in network58.py.
import collections58
world_state['garden55']={'discovered':['rose','daisy']};world_state['interior']=[{'item':'sofa','slot':0,'pos':[420,340]},{'item':'rug','slot':1,'pos':[600,360]}];world_state['life']['pet_affection']=10
world_state['exploration']['pet54']={'finds':{'shell':1},'nest':'mint'}
world_state['dates57']={'album':[{'id':'postcard58','spot':'garden','title':'花园小径 · 并肩赏花','at':int(time.time()),'phase':'day','weather':'clear','players':[{'id':0,'name':'旅人甲','look':6,'name':'旅人一'},{'id':1,'name':'旅人乙','look':7,'name':'旅人二'}]}]}
collections58.sync(world_state);fixture['collections58']=collections58.snapshot({'world':world_state},time.time());fixture['atmosphere']['pet']={'scene':'interior','x':480,'y':475,'mode':'wander'}
client=client.replace("'/art/v25/'+q.art+'.webp'","ART[q.art]")
client=client.replace("'/art/v25/v57-look-'+q.look+'.webp'","ART['v57-look-'+q.look]")
fixture['players']=[{**fixture['players'][0],'scene':'interior','x':575,'y':490,'look':0},{**fixture['players'][1],'scene':'interior','x':640,'y':490,'look':1}]
fixture['world']['collection58']['style']='rose';fixture['world']['collection58']['pet']='rose';fixture['world']['collection58']['toy']=True;fixture['world']['collection58']['display']=['flower_rose','petfind_shell',None];fixture['world']['collection58']['photo']=world_state['dates57']['album'][0]
import together59
cards=together59.data(world_state)['cards'];cards['0'].update(note='记得给花儿留一点阳光。',plan='date',revision=1,name='旅人一');cards['1'].update(note='今晚想和你一起看海。',plan='flower',revision=1,name='旅人二')
import house60
r={'world':world_state,'players':{'a':fixture['players'][0],'b':fixture['players'][1]}}
house60.handle(r,fixture['players'][0],{'room':'bedroom','action':'expand','revision':0},100)
house60.handle(r,fixture['players'][0],{'room':'kitchen60','action':'expand','revision':1},101)
fixture['navigation']=navigation.snapshot(r)

import yard60
yard=yard60.data(world_state);yard['pieces'][0]['flower']={'kind':'rose','ready':fixture['now']-1};yard['pieces'][1]['flower']={'kind':'hydrangea','ready':fixture['now']-1};yard['pieces'] += [{'id':9,'item':'fence','cell':8},{'id':10,'item':'bed','cell':9,'flower':{'kind':'tulip','ready':fixture['now']-1}},{'id':11,'item':'shell','cell':10},{'id':12,'item':'stone','cell':11}];yard['next_id']=13
fixture['players']=[{**players[0],'scene':'yard60','x':600,'y':420,'look':6,'name':'旅人一'},{**players[1],'scene':'yard60','x':650,'y':380,'look':7,'name':'旅人二'}];fixture['navigation']=navigation.snapshot({'world':world_state});fixture['atmosphere'].update(hour=12,phase='day',weather='clear');client=client.replace('`/art/v25/v60a3-${f.item}.webp`','ART[`v60a3-${f.item}`]')
import appearance60
for i,actor in enumerate(fixture['players']):
 appearance60.attach(world_state,actor)
 cfg=dict(appearance60.DEFAULT,hair='bun',hairColor='rose',top='cardigan',topColor='rose',bottom='dress',bottomColor='cream',head='bow',accessory='none') if i==0 else dict(appearance60.DEFAULT,hair='short',hairColor='honey',top='sailor',topColor='ocean',bottom='pants',head='none',accessory='glasses')
 actor['appearance60'].update(active=True,config=cfg,revision=1);actor.update(x=540+i*65,y=320+i*8)

import pets60,life
client=client.replace('`/art/v25/v54-pet-${f.species}.webp`','ART[`v54-pet-${f.species}`]').replace('`/art/v25/v58-pet-${f.accessory}-${f.species}.webp`','ART[`v58-pet-${f.accessory}-${f.species}`]')
pp=fixture['players'][0];pp.update(scene='interior',x=480,y=475);rr={'world':world_state,'players':{'a':pp}}
pets60.handle(rr,pp,{'action':'adopt','species':'dog','name':'豆豆','revision':0},1000)
pets60.handle(rr,pp,{'action':'adopt','species':'rabbit','name':'棉棉','revision':1},1001)
fa,fb=pets60.data(world_state)['pets'];fa.update(accessory='lavender',affection=10,plays=4,gift='shell',milestones=[{'count':3,'at':1000,'by':0},{'count':10,'at':1001,'by':1}]);fb.update(accessory='honey',nest='rose',affection=3,plays=2)
rr['pets60_runtime'][1].update(scene='yard60',x=500,y=395,mode='play');rr['pets60_runtime'][2].update(scene='yard60',x=685,y=445,mode='sun');fixture['atmosphere']['pets60']=pets60.snapshot(rr);fixture['atmosphere']['pet']={'scene':'yard60','x':790,'y':345,'mode':'greet'}
pp.update(scene='yard60',x=565,y=420);fixture['players'][1].update(x=630,y=420)

import hearth60
client=client.replace('`/art/v25/v60a6-${key}.webp`','ART[`v60a6-${key}`]').replace('`/art/v25/v60a6-${q.recipe}.webp`','ART[`v60a6-${q.recipe}`]')
hearth60.data(world_state);q=world_state['house60']['rooms']['kitchen60'];q['finishes']={'wall':'cream','floor':'oak','curtain':'rose','light':'warm','style':'oak'};q['furniture'].append({'slot':3,'item':'lamp','pos':[740,350]});q['furniture'].append({'slot':4,'item':'sideboard','pos':[375,420]});world_state['house60']['rooms']['bedroom']['finishes']={'light':'warm','curtain':'rose'}
world_state['interior']=[{'slot':0,'item':'sofa','pos':[600,330]},{'slot':1,'item':'rug','pos':[600,400]},{'slot':2,'item':'lamp','pos':[720,310]},{'slot':3,'item':'bookshelf','pos':[375,270]}];life.design_data(world_state)['finishes']={'light':'warm','curtain':'rose','style':'oak'}
for i,actor in enumerate(fixture['players']):actor.update(scene='kitchen60',x=780+i*40,y=285,facing=[0,-1]);actor.pop('lifePose',None)
fixture['atmosphere'].update(hour=21,phase='night',weather='rain');fixture['atmosphere']['pets60'][0].update(scene='kitchen60',x=430,y=420,mode='rest');fixture['atmosphere']['pet'].update(scene='interior',x=480,y=475,mode='rest');fixture['navigation']=navigation.snapshot({'world':world_state})

# Use a real solo catalog/card projection in the simulated client snapshot.
world_state['mode']='solo';world_state['dates57']={'album':[]};fixture['dates57']=dates57.snapshot({'world':world_state},fixture['now'],None);fixture['collections58']=collections58.snapshot({'world':world_state},fixture['now'])
second=fixture['players'][1];fixture['players']=fixture['players'][:1];fixture['players'][0].update(scene='home',x=543,y=295)

client=client.replace("'/art/v25/'+spot.coverArt+'.webp'","ART[spot.coverArt]")
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
 for label,w,h in [('portrait',390,844),('landscape',844,390),('desktop',1440,900)]:
  page=browser.new_page(viewport={'width':w,'height':h},has_touch=label!='desktop',device_scale_factor=1,reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const store=new Map();const localStorage={getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v)};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+apk_module+'\n'+client)
  assert page.evaluate("game===null && $('#world').hidden && $('#assetLoading64').hidden")
  # Real login layout: both modes, including small landscape/virtual landscape.
  def assert_lobby_fit():
   assert page.evaluate("(()=>{const l=$('#lobby'),r=l.getBoundingClientRect();return l.scrollHeight<=l.clientHeight+1&&l.scrollWidth<=l.clientWidth+1&&['#name','#join','#soloMode','#duoMode',...($('#duoFields').hidden?[]:['#room','#random'])].every(k=>{const b=$(k).getBoundingClientRect();return b.width>0&&b.height>0&&b.left>=r.left-1&&b.right<=r.right+1&&b.top>=r.top-1&&b.bottom<=r.bottom+1;});})()")
  if label!='desktop':
   page.locator('#duoMode').click();assert_lobby_fit();page.screenshot(path=str(out/f'lobby-duo-r07-{label}.png'))
   page.set_viewport_size({'width':320 if label=='portrait' else 568,'height':568 if label=='portrait' else 320})
   page.wait_for_timeout(180);assert_lobby_fit();page.locator('#soloMode').click();assert_lobby_fit()
   page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(180)
  page.locator('#soloMode').click();assert page.evaluate("game===null")
  if label!='desktop': assert_lobby_fit()
  page.screenshot(path=str(out/f'lobby-{label}.png'))
  page.evaluate("id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";state.world.mode='solo';window.secondLook64="+json.dumps(second)+";state.players=state.players.slice(0,1);state.players[0].scene='interior';state.players[0].x=578;state.players[0].y=415;stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;window.sentRC=[];socket={readyState:WebSocket.OPEN,bufferedAmount:0,send:s=>sentRC.push(JSON.parse(s)),close(){}};window.rc=()=>game?.scene?.getScenes(true)[0];lastPacket=performance.now();setInterval(()=>lastPacket=performance.now(),500);renderGuide();renderStatus();")
  page.wait_for_function("gameReady64&&rc()?.mode==='interior'&&rc().entities.get('traveler-0')?.visible",timeout=25000)
  assert page.locator('#assetLoading64').is_hidden();assert page.evaluate("game.canvas.width>game.canvas.height")
  assert page.evaluate("rc().entities.get('traveler-0').texture.key.startsWith('person67-')")
  assert page.evaluate("rc().entities.get('interior-0').texture.key.startsWith('prop67-')")
  original_zoom=page.evaluate("rc().cameras.main.zoom")
  if label=='desktop':
   page.evaluate("$('#world').dispatchEvent(new WheelEvent('wheel',{deltaY:-200,bubbles:true,cancelable:true}))")
  else:
   page.evaluate("(()=>{const el=$('#world'),emit=(type,id,x,y)=>el.dispatchEvent(new PointerEvent(type,{pointerId:id,pointerType:'touch',clientX:x,clientY:y,button:0,bubbles:true,cancelable:true}));emit('pointerdown',41,100,100);emit('pointerdown',42,180,100);emit('pointermove',42,240,100);emit('pointerup',42,240,100);emit('pointerup',41,100,100);})()")
   assert page.evaluate("tapGoal===null&&!pinchR07.active")
  page.wait_for_function("viewZoomR07>1&&rc().cameras.main.zoom>"+str(original_zoom*1.1))
  assert page.locator('#zoomResetR07').is_visible()
  page.screenshot(path=str(out/f'zoom-r07-{label}.png'))
  page.locator('#zoomResetR07').click()
  page.wait_for_function("viewZoomR07===1&&Math.abs(rc().cameras.main.zoom-"+str(original_zoom)+")<.05")
  assert page.locator('#zoomResetR07').inner_text()=='100%'
  def click_top_action(selector):
   button=page.locator(selector)
   if not button.is_visible():
    assert page.locator('#moreActions '+selector).count()==1,(label,selector,'missing relocated action')
    more=page.locator('#moreToggle')
    assert more.is_visible() and more.get_attribute('aria-expanded')=='false',(label,selector,'unexpected menu state')
    more.click()
    assert button.is_visible(),(label,selector,'action inaccessible in More')
   button.click()
   assert page.locator('#moreToggle').get_attribute('aria-expanded')=='false',(label,selector,'More did not close')
  # Optional player-first activity entry: works in solo and restores normal HUD on close.
  click_top_action('#todayR02');assert page.locator('#journeyDialog').is_visible();assert page.locator('[data-idea=date]').is_visible();assert page.locator('[data-journey=together]').is_hidden()
  page.screenshot(path=str(out/f'today-r02-{label}.png'))
  page.locator('[data-idea=date] button').click();assert page.locator('#dateDialog').is_visible();page.locator('#dateDialog form button').click()
  page.evaluate("state.homecoming={pending:[{kind:'home',title:'家园近况',at:now()}]};renderStatus()")
  assert page.locator('#todayR02').inner_text()=='今天 · 1';click_top_action('#todayR02');assert page.locator('[data-idea=welcome]').is_visible();page.locator('#journeyDialog form button').click()
  page.evaluate("state.homecoming={pending:[]};renderStatus()")
  if label=='desktop': assert page.evaluate("Math.abs(rc().cameras.main.zoom/game.pixelRatio476-indoorFrameR02(1440,900).zoom)<.06")
  page.evaluate("state.atmosphere.hour=14;state.atmosphere.phase='day';state.atmosphere.weather='clear';renderStatus()")
  page.wait_for_timeout(350);page.screenshot(path=str(out/f'living-{label}.png'))
  click_top_action('#dateOpen');assert page.locator('.date57-grid .date57-card').count()==len(dates57.SPOTS)
  page.locator('.date57-grid .date57-card').filter(has_text='小屋家庭影院').get_by_role('button',name='开始赏景').click();assert page.evaluate("sentRC.some(m=>m.type==='date_invite'&&m.spot==='cinema')")
  page.evaluate("state.dates57.active={id:'cinema-card',key:'cinema',scene:'interior',point:[600,415],seats:[[578,415]],started:now()-8,saved:false,solo:true,effect:{style:'stars',at:now()-7}};state.atmosphere.hour=21;state.atmosphere.phase='night';state.atmosphere.weather='clear';renderStatus()")
  page.wait_for_function("rc().labels.get('date-active')?.visible&&rc().labels.get('date-active').text.startsWith('独自观影')")
  page.screenshot(path=str(out/f'cinema-{label}.png'));click_top_action('#dateOpen');page.get_by_role('button',name='海风物语',exact=True).click();assert page.evaluate("sentRC.some(m=>m.action==='effect'&&m.style==='ocean')")
  page.evaluate("state.world.dates57.album=[{id:'cinema-card',spot:'cinema',title:'小屋家庭影院 · 独自观影',at:Math.floor(now()),phase:'night',weather:'clear',solo:true,players:state.players,effect:{style:'stars',at:now()-2},moment:'星河旅人'}];renderDates()")
  page.locator('#dateAlbum').click();assert page.locator('.sky64-card-mark[data-style=stars]').count()==1;page.evaluate("window.card64=$('#dateBody').firstChild;state.atmosphere.weather='rain';renderDates();if(card64!==$('#dateBody').firstChild)throw Error('album rebuilt after weather update');state.atmosphere.weather='clear'");page.screenshot(path=str(out/f'card-{label}.png'));page.locator('#dateDialog form button').click()
  page.evaluate("state.world.mode='duo';state.players[0].x=738;state.players[0].y=420;state.players.push({...secondLook64,id:1,name:'伙伴',look:1,scene:'interior',x:782,y:420});state.dates57.active={id:'dinner-card',key:'dinner',scene:'interior',point:[760,420],seats:[[738,420],[782,420]],started:now()-8,saved:false,solo:false,effect:{style:'dessert',at:now()-7}};state.dates57.spots.find(s=>s.id==='dinner').action='共进烛光晚餐';renderStatus()")
  page.wait_for_function("rc().labels.get('date-active')?.text.startsWith('共进烛光晚餐')&&rc().entities.get('traveler-1')?.visible")
  assert page.evaluate("[0,1].every(i=>rc().entities.get('traveler-'+i).texture.key.startsWith('person67-'))")
  page.screenshot(path=str(out/f'dinner-{label}.png'));click_top_action('#dateOpen');page.locator('#datePlaces').click();page.get_by_role('button',name='花园蔬食',exact=True).click();assert page.evaluate("sentRC.some(m=>m.action==='effect'&&m.style==='garden')");page.locator('#dateDialog form button').click()
  page.evaluate("window.savedState64=state;window.savedGame64=game;returnToLobby()")
  assert page.evaluate("game===savedGame64&&$('#world').hidden&&$('#assetLoading64').hidden")
  page.evaluate("state=savedState64;id=0;connected=true;$('#lobby').hidden=true;$('#hud').hidden=false;renderStatus()")
  assert page.evaluate("game===savedGame64&&!$('#world').hidden&&$('#assetLoading64').hidden")
  # Calm mode is reversible, and scenic backgrounds load only on first visit.
  assert page.locator('#quiet64').get_attribute('aria-pressed')=='true';assert page.evaluate("document.body.classList.contains('quiet-date64')")
  click_top_action('#quiet64');assert not page.evaluate("document.body.classList.contains('quiet-date64')");click_top_action('#quiet64')
  assert page.evaluate("!rc().textures.exists('rc5-rc2-town')")
  page.evaluate("state.dates57.active=null;state.players.forEach(q=>{q.scene='town';q.x=650;q.y=435});renderStatus()")
  page.wait_for_function("rc().mode==='town'&&rc().textures.exists('rc5-rc2-town')&&$('#sceneLoading64').hidden",timeout=15000)
  assert page.evaluate("rc().land.texture.key.startsWith('land474-town-')&&rc().entities.get('forge').texture.key.startsWith('nature474-town-')")
  page.evaluate("window.townTexture64=rc().textures.get('rc5-rc2-town');state.players.forEach(q=>q.scene='interior');renderStatus()")
  page.wait_for_function("rc().mode==='interior'")
  page.evaluate("state.players.forEach(q=>q.scene='town');renderStatus()")
  page.wait_for_function("rc().mode==='town'&&rc().textures.get('rc5-rc2-town')===townTexture64&&$('#sceneLoading64').hidden")
  page.evaluate("state.players.forEach(q=>{q.scene='interior';q.appearance60.active=false;q.x=550+q.id*70;q.y=430;q.facing=[0,1]});renderStatus()")
  page.wait_for_function("rc().mode==='interior'&&[0,1].every(i=>rc().entities.get('traveler-'+i)?.texture.key.startsWith('person67-'))")
  assert page.evaluate("(()=>{const s=rc(),a=s.portrait66('rc8-daily-warden',0,false),b=s.portrait66('rc8-daily-warden',0,false);return a.asset===b.asset&&s.textures.get(a.asset).get(a.frame).cutWidth===224})()")
  assert page.evaluate("(()=>{const s=rc(),a=s.furniture66('v60-oak-sofa'),b=s.furniture66('v60-oak-sofa');return a===b&&s.textures.get(a).get().cutWidth===s.textures.get('v60-oak-sofa').get().cutWidth})()")
  assert page.locator('#moreToggle').is_visible();assert not page.locator('#returnLobby').is_visible();page.locator('#moreToggle').click();assert page.locator('#returnLobby').is_visible();page.locator('#moreToggle').click()
  page.screenshot(path=str(out/f'classic-{label}.png'))
  assert page.evaluate("rc().land.texture.key.startsWith('room67-interior-')")
  page.wait_for_function("(()=>{const s=rc(),q=[...s.entities].filter(([k,v])=>k.startsWith('curtain-r04-')&&v.visible);return q.length===4&&q.every(([k,v])=>v.angle===0&&v.originY===0);})()")
  assert page.evaluate("rc().motionR04.hz===0")
  page.locator('#view476').click();assert page.locator('#view476').get_attribute('aria-pressed')=='true';assert not page.locator('#stats').is_visible()
  page.wait_for_function("rc().viewR03&&[...rc().labels.values()].every(l=>!l.visible)")
  assert page.locator('#navigationStrip').is_hidden()
  page.screenshot(path=str(out/f'view476-{label}.png'))
  page.locator('#view476').click();assert page.locator('#stats').is_visible()
  page.wait_for_function("!rc().viewR03&&rc().labels.get('traveler-0')?.visible")
  assert page.evaluate("rc().labels.get('traveler-0').displayHeight*rc().cameras.main.zoom/game.pixelRatio476<40")
  assert page.evaluate("rc().entities.get('collection58-shelf').displayWidth===100&&rc().entities.get('collection58-photo').displayWidth===80")
  page.screenshot(path=str(out/f'normal-r03-{label}.png'))
  assert page.evaluate("game.pixelRatio476>0&&game.pixelRatio476<=1.5")
  page.wait_for_function("rc().performanceR05().samples>=15")
  stats=page.evaluate("rc().performanceR05()")
  assert stats['fps']>0 and stats['p95Ms']>0 and stats['updateMs']>=0 and stats['target']==60 and stats['limit']==0
  assert page.evaluate("game.loop.fpsLimit===0")
  (out/f'performance-r05-{label}.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
  # Separate steady-state observation from screenshot/action latency.
  # This still uses headless Chromium with SwiftShader and reduced motion, not hardware FPS.
  page.wait_for_timeout(500)
  page.evaluate("rc().perfR05.reset()")
  page.wait_for_timeout(5000)
  steady=page.evaluate("({...rc().performanceR05(),renderer:game.renderer.type===Phaser.WEBGL?'WebGL':'Canvas',reducedMotion:rc().reducedMotion})")
  assert steady['samples']>0 and steady['fps']>0
  steady.update({'windowMs':5000,'environment':'headless Chromium / SwiftShader requested','fixture':True})
  (out/f'performance-steady-r06-{label}.json').write_text(json.dumps(steady,indent=2),encoding='utf-8')
  # Render the four light/weather moods without changing the world clock implementation.
  for hour,phase,weather in [(6.5,'dawn','clear'),(18.5,'dusk','clear'),(22,'night','clear'),(12,'day','rain')]:
   page.evaluate("([hour,phase,weather])=>{Object.assign(state.atmosphere,{hour,phase,weather});renderStatus()}",[hour,phase,weather]);page.wait_for_timeout(120)
   assert page.evaluate("rc().light475&&rc().weather475&&Number.isFinite(rc().ambientShade)")
   page.screenshot(path=str(out/f'light475-{phase}-{weather}-{label}.png'))
  assert page.evaluate("(()=>{const s=rc();return s.room67('interior',{wall:'inherit'},'sage')===s.room67('interior',{wall:'sage'},'cream')&&roomWindows473().every(w=>w.glass.length===4);})()")
  assert page.evaluate("[24,29,34,55].every(f=>rc().wardrobe67(state.players[0].appearance60.config,f)?.width===224)")
  # Six pair actions use the same adult art; only the reaching arm is replaced.
  assert page.evaluate("""(()=>{const s=rc(),q=state.players[0],p=state.players[1];if(!p)return false;for(const mode of ['hand','hug','dance','pat','cuddle','goodnight']){const time=now(),bond={mode,leader:q.id,started:time-1,until:time+3};for(const [i,a,b] of [[0,q,p],[1,p,q]]){const x=580+i*42;const v={...a,x,y:330,moving:false,stride:0,direction:'side',flip:i===1};s.drawTraveler({...a,lifePose:null,scenic:false,visualMotion:v,social:bond,partnerX:580+(1-i)*42,partnerY:330},a,i===0,time,1,.016,false);const sprite=s.entities.get('traveler-'+a.id);if(!sprite.texture.key.startsWith('person67-472-')||!sprite.pair472)return false;if(!!sprite.pair472.arm!==(mode!=='pat'||i===0))return false;}s.pairArms.clear();s.drawPairContact([q,p],{x:580,y:330},{x:622,y:330},bond,1);}return true;})()""")
  for room in ['bedroom','kitchen60']:
   page.evaluate("room=>{state.players.forEach(q=>{q.scene=room;q.x=590+q.id*50;q.y=420});renderStatus()}",room)
   page.wait_for_function("room=>rc().mode===room&&rc().land.texture.key.startsWith('room67-'+room+'-')",arg=room)
   page.screenshot(path=str(out/f'{room}-{label}.png'))
  page.evaluate("state.players.forEach(q=>q.scene='interior');renderStatus()")
  page.wait_for_function("rc().mode==='interior'")
  if label=='desktop':
   page.emulate_media(reduced_motion='no-preference')
   page.wait_for_function("rc().motionR04.hz===15")
   assert page.evaluate("(()=>{const s=rc(),v=s.entities.get('curtain-r04-0--1');s.drawCurtainsR04(state,'interior',1);const a=v.angle;s.drawCurtainsR04(state,'interior',3);return Math.abs(v.angle-a)>.001&&Math.abs(v.angle)<=1;})()")
   page.screenshot(path=str(out/f'curtains-r04-{label}.png'))
   assert page.evaluate("(()=>{const s=rc(),q=state.players[0],v={...q,moving:true,stride:36,direction:'side',flip:false};s.drawTraveler({...q,visualMotion:v},q,true,now(),1,.016,false);const e=s.entities.get('traveler-0');return e.texture.key.startsWith('person67-')&&e.texture.key.includes('-side-3-0-0')})()")
   assert page.evaluate("(()=>{const s=rc(),q=state.players[0],v={...q,moving:false,stride:0,direction:'front',flip:false};s.drawTraveler({...q,visualMotion:v},q,true,now(),4.6,.016,false);return s.entities.get('traveler-0').texture.key.startsWith('person67-')&&s.entities.get('traveler-0').texture.key.endsWith('-1')})()")
   page.emulate_media(reduced_motion='reduce')
   page.wait_for_function("rc().motionR04.hz===0&&rc().breezeTickR04===null&&rc().entities.get('curtain-r04-0--1').angle===0")
  # Real Phaser loader, not a mocked texture manager. Do not enter a timed
  # expedition in the rendering fixture. Verify the deferred group itself.
  assert page.evaluate("rc().performanceR05().battleSheets===0")
  assert page.evaluate("rc().ensureBattleR14(performance.now())===false")
  page.wait_for_function("rc().performanceR05().battleSheets===10&&!rc().pendingLand64",timeout=30000)
  assert page.evaluate("rc().ensureBattleR14(performance.now())===true")
  (out/f'texture-r14-{label}.json').write_text(json.dumps(page.evaluate("rc().performanceR05()"),indent=2),encoding='utf-8')
  if label!='desktop':
   # Scan every option control, including fields hidden by the current game mode.
   assert page.evaluate("all('select,input[type=date],input[type=datetime-local]').every(s=>s.dataset.landscapeSource==='true'&&s.nextElementSibling?.classList.contains('landscape-choice-trigger'))")
   page.evaluate("$('#memoryDialog').showModal();$('#memoryDate').hidden=false;$('#memoryDateLabel').hidden=false;$('#memoryDate').required=true;$('#memoryDate').value='2027-02-28';syncExpeditionChoices()")
   page.locator('#memoryDateChoice').click()
   assert page.locator('#expeditionChoiceDialog').is_visible()
   page.locator('#expeditionChoiceOptions input[aria-label="日"]').fill('30')
   page.locator('#landscapeDateApply').click()
   assert page.locator('#landscapeChoiceError').is_visible() and page.locator('#memoryDate').input_value()=='2027-02-28'
   page.locator('#expeditionChoiceOptions input[aria-label="日"]').fill('27')
   page.screenshot(path=str(out/f'all-options-date-{label}.png'))
   page.locator('#landscapeDateApply').click()
   assert page.locator('#memoryDate').input_value()=='2027-02-27' and page.locator('#memoryDialog').is_visible()
   page.evaluate("$('#memoryDialog').close();$('#memory60Dialog').showModal();$('#memory60Letter').hidden=false;$('#memory60When').value='2027-03-01T19:20';syncExpeditionChoices()")
   page.locator('#memory60WhenChoice').click()
   page.locator('#expeditionChoiceOptions input[aria-label="分"]').fill('35')
   page.screenshot(path=str(out/f'all-options-datetime-{label}.png'))
   page.locator('#landscapeDateApply').click()
   assert page.locator('#memory60When').input_value()=='2027-03-01T19:35'
   page.evaluate("$('#memory60Dialog').close();$('#lifeDialog').showModal();const s=document.createElement('select');s.id='choiceFixture';s.add(new Option('甲','a'));s.add(new Option('乙','b'));s.add(new Option('不可选','c'));s.options[2].disabled=true;$('#lifeDialog .dialog-scroll-r11').append(s)")
   page.locator('#choiceFixtureChoice').click()
   assert page.locator('#expeditionChoiceOptions [data-value=c]').is_disabled()
   page.locator('#expeditionChoiceOptions [data-value=b]').click()
   assert page.locator('#choiceFixture').input_value()=='b'
   page.locator('#choiceFixtureChoice').click()
   page.evaluate("$('#choiceFixture').remove()")
   page.locator('#expeditionChoiceDialog').wait_for(state='hidden')
   page.evaluate("$('#lifeDialog').close()")
   # Explicit terminal-state fixture, separate from the real four-room network gate.
   terminal_room={'world':{'mode':'duo','gear':{}},'players':{str(q['id']):{**q,'scene':'home'} for q in players}}
   assert combat.start(terminal_room,'dungeon',time.time(),difficulty='normal')
   fight=terminal_room['combat']
   fight['adventure']['gateOpen']=True;fight['enemies']=[]
   page.evaluate("fight=>{state.combat=fight;renderStatus()}",fight)
   assert page.locator('#autoGate').is_visible()
   page.locator('#autoGate').click()
   page.wait_for_function("tapGoal?.autoGate&&tapGoal.path.length>=2")
   assert page.evaluate("tapGoal.path.slice(1).every((p,i)=>segmentClear(tapGeometry(),tapGoal.path[i],p))")
   page.screenshot(path=str(out/f'final-patch-autogate-{label}.png'))
   page.locator('#autoGate').click()
   assert page.evaluate("!tapGoal")
   page.locator('#autoGate').click()
   page.evaluate("keys.add('w');clearTap();keys.clear()")
   assert page.evaluate("!tapGoal")
   page.locator('#autoGate').click()
   page.evaluate("state.combat.adventure.index++;state.combat.adventure.gateOpen=false;renderStatus()")
   assert page.evaluate("!tapGoal") and not page.locator('#autoGate').is_visible()
   fight['phase']='won';fight['returnAt']=time.time()+18
   fight['reward']={'coins':35,'materials':5}
   page.evaluate("fight=>{state.combat=fight;renderStatus()}",fight)
   assert page.locator('#battle').is_visible() and page.locator('#leave').is_visible()
   assert not page.locator('#joystick').is_visible() and not page.locator('[data-act=attack]').is_visible()
   box=page.locator('#battle').bounding_box()
   assert box['x']>=-1 and box['y']>=-1 and box['x']+box['width']<=w+1 and box['y']+box['height']<=h+1,(label,box)
   page.screenshot(path=str(out/f'final-patch-result-won-{label}.png'))
   page.evaluate("state.combat.phase='lost';renderStatus()")
   assert not page.locator('[data-act=attack]').is_visible() and '挑战失败' in page.locator('#battleStatus').inner_text()
   page.screenshot(path=str(out/f'final-patch-result-lost-{label}.png'))
   page.evaluate("state.combat=null;state.players.forEach(q=>q.scene='home');renderStatus()")
   assert not page.locator('#battle').is_visible() and not page.locator('[data-act=attack]').is_visible()
   page.screenshot(path=str(out/f'final-patch-home-{label}.png'))
  assert not errors,errors;page.close();print('PASS',label,flush=True)
 browser.close()

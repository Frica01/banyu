"""5.8 offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v58';out.mkdir(parents=True,exist_ok=True)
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

# Browser network is restricted in the build sandbox. Exercise the actual client using
# deterministic snapshots, and validate authoritative writes independently in network58.py.
import collections58
world_state['garden55']={'discovered':['rose','daisy']};world_state['interior']=[{'item':'sofa','slot':0,'pos':[420,340]},{'item':'rug','slot':1,'pos':[600,360]}];world_state['life']['pet_affection']=10
world_state['exploration']['pet54']={'finds':{'shell':1},'nest':'mint'}
world_state['dates57']={'album':[{'id':'postcard58','spot':'garden','title':'花园小径 · 并肩赏花','at':int(time.time()),'phase':'day','weather':'clear','players':[{'id':0,'name':'旅人甲','look':6},{'id':1,'name':'旅人乙','look':7}]}]}
collections58.sync(world_state);fixture['collections58']=collections58.snapshot({'world':world_state},time.time());fixture['atmosphere']['pet']={'scene':'interior','x':480,'y':475,'mode':'wander'}
client=client.replace("'/art/v25/'+q.art+'.webp'","ART[q.art]")
client=client.replace("'/art/v25/v57-look-'+q.look+'.webp'","ART['v57-look-'+q.look]")
fixture['players']=[{**fixture['players'][0],'scene':'interior','x':575,'y':490,'look':0},{**fixture['players'][1],'scene':'interior','x':640,'y':490,'look':1}]
fixture['world']['collection58']['style']='rose';fixture['world']['collection58']['pet']='rose';fixture['world']['collection58']['toy']=True;fixture['world']['collection58']['display']=['flower_rose','petfind_shell',None];fixture['world']['collection58']['photo']=world_state['dates57']['album'][0]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
 for label,w,h in [('desktop',1440,900),('landscape',844,390)]:
  page=browser.new_page(viewport={'width':w,'height':h},has_touch=label!='desktop',device_scale_factor=1,reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+client)
  if label!='desktop' and page.locator('#orientationGate').is_visible():
   page.locator('#orientationEnter').click();page.wait_for_function('!orientationBlocked',timeout=10000)
  page.evaluate("id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;window.sentRC=[];socket={readyState:WebSocket.OPEN,bufferedAmount:0,send:s=>sentRC.push(JSON.parse(s))};window.rc=()=>game.scene.getScenes(true)[0];lastPacket=performance.now();setInterval(()=>lastPacket=performance.now(),500);renderGuide();renderStatus();")
  page.wait_for_function("rc()?.entities?.get('collection58-display-0')?.visible",timeout=20000)
  assert page.evaluate("rc().entities.get('interior-0').texture.key==='v58-rose-sofa'&&rc().entities.get('collection58-shelf').visible&&rc().entities.get('collection58-photo').visible&&rc().entities.get('collection58-toy').visible&&rc().entities.get('ambient-pet').texture.key==='v58-pet-rose-fox'")
  page.screenshot(path=str(out/f'home-{label}.png'))
  page.locator('#collectionOpen').click();expect(page.locator('.collection58-card')).to_have_count(20);expect(page.locator('[data-item=flower_rose]')).to_have_attribute('data-owned','true');page.wait_for_function("Array.from(document.querySelectorAll('.collection58-card img')).slice(0,4).every(i=>i.complete&&i.naturalWidth>0)");page.locator('#collectionDialog').screenshot(path=str(out/f'catalog-{label}.png'))
  page.get_by_role('button',name='衣橱',exact=True).click();expect(page.locator('.collection58-card')).to_have_count(4);page.locator('[data-item=look_6]').get_by_role('button',name='换上').click();assert page.evaluate("sentRC.some(m=>m.type==='look'&&m.index===6)");page.evaluate("state.players[0].look=6;renderStatus()");expect(page.locator('[data-item=look_6] button')).to_have_text('正在穿戴');page.locator('#collectionDialog').screenshot(path=str(out/f'wardrobe-{label}.png'));page.locator('#collectionDialog').get_by_role('button',name='关闭收藏').click();page.wait_for_function("rc().entities.get('traveler-0').texture.key==='rc8-daily-collection6'")
  page.locator('#collectionOpen').click();page.get_by_role('button',name='家具',exact=True).click();expect(page.locator('[data-item=style_rose] button')).to_have_text('正在使用');page.locator('#collectionTabs').get_by_role('button',name='宠物',exact=True).click();page.locator('[data-item=pet_ocean]').get_by_role('button',name='戴上领巾').click();assert page.evaluate("sentRC.some(m=>m.type==='collection58'&&m.action==='pet'&&m.item==='ocean')");page.get_by_role('button',name='小屋陈列',exact=True).click();expect(page.locator('.collection58-photo .date57-photo')).to_be_visible();page.get_by_label('陈列格 3',exact=True).select_option('flower_daisy');page.locator('.collection58-cell').nth(2).get_by_role('button',name='确认陈列').click();assert page.evaluate("sentRC.some(m=>m.type==='collection58'&&m.action==='display'&&m.slot===2&&m.item==='flower_daisy')");page.locator('#collectionDialog').screenshot(path=str(out/f'display-{label}.png'));page.locator('#collectionDialog').get_by_role('button',name='关闭收藏').click();page.screenshot(path=str(out/f'home-outfit-{label}.png'))
  page.evaluate("state.players[0].scene='forest';state.players[0].x=530;state.players[0].y=320;renderStatus()");page.wait_for_function("rc().entities.get('collection58-butterfly')?.visible");page.locator('#collectionOpen').click();page.get_by_role('button',name='自然',exact=True).click();page.locator('[data-item=butterfly]').get_by_role('button',name='观察 / 拾取').click();assert page.evaluate("sentRC.some(m=>m.type==='collection58'&&m.action==='discover'&&m.item==='butterfly')")
  assert not errors,errors;print('PASS',label,'catalog, outfit sprite, furniture, pet, wall display, collectible marker and input payloads; no JS errors',flush=True);page.close()
 browser.close()

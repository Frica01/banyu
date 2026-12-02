"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v46';out.mkdir(parents=True,exist_ok=True)
def data(p):return 'data:'+('image/webp' if p.suffix=='.webp' else 'image/svg+xml')+';base64,'+base64.b64encode(p.read_bytes()).decode()
assets={p.stem:data(p) for p in (root/'art'/'v25').glob('*.webp')};assets.update({p.stem:data(p) for p in (root/'art').glob('*.svg') if p.stem in ('flowers','bench','lamp','pillar')})
css=(root/'diorama.css').read_text();css=re.sub(r'url\(/art/v25/([\w-]+)\.webp\)',lambda m:'url('+assets[m[1]]+')',css)
html=(root/'index.html').read_text();html=re.sub(r'<link rel="stylesheet"[^>]*>','',html);html=re.sub(r'<script[^>]*src=[^>]*></script>','',html);html=html.replace('</head>','<style>'+css+'</style></head>')
html=re.sub(r'src="/art/v25/([\w-]+)\.webp"',lambda m:'src="'+assets[m[1]]+'"',html)
world=(root/'world25.js').read_text().replace('export ','');engine=re.sub(r'^import.*\n','',(root/'engine.js').read_text(),flags=re.M).replace('export function','function').replace('`/art/v25/${key}.webp`','ART[key]').replace('`/art/v25/${key}-walk.webp`','ART[`${key}-walk`]').replace('`/art/${key}.svg`','ART[key]');modes=(root/'renderer40.js').read_text().replace('export ','');client=re.sub(r'^import.*\n','',(root/'diorama.js').read_text(),flags=re.M);client=client.replace('`/art/v25/skill-${actor.role}-${ability}.webp`','ART[`skill-${actor.role}-${ability}`]').replace('`/art/v25/portrait-${member.role}.webp`','ART[`portrait-${member.role}`]').replace('`/art/v25/item-${key}.webp`','ART[`item-${key}`]').replace('`/art/v25/item-${item.slot}.webp`','ART[`item-${item.slot}`]').replace('`/art/v25/item-${loot.slot}.webp`','ART[`item-${loot.slot}`]')
client=client.replace('`/art/v25/life-${f.item}.webp`','ART[`life-${f.item}`]').replace("'/art/v25/life-cat.webp'","ART['life-cat']").replace("'/art/v25/fox33.webp'","ART['fox33']")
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

import life, adventure
world_state['interior']=[{'slot':1,'item':'bookshelf'},{'slot':9,'item':'plant'},{'slot':12,'item':'sofa'},{'slot':7,'item':'rug'}];world_state['home44']={'display':'island'}
fixture['navigation']=navigation.snapshot({'world':world_state});fixture['players']=[{**p,'scene':'interior','x':550+i*90,'y':315} for i,p in enumerate(players)]
pr=adventure.profile(world_state,0);pr['items']=[dict(id=str(i),slot=slot,name=name,rarity='rare',stats={stat:value}) for i,(slot,name,stat,value) in enumerate([('weapon','遗迹兵器','attack',6),('armor','遗迹护甲','hp',12),('charm','遗迹护符','heal',4)])];pr['equipped']={i['slot']:i['id'] for i in pr['items']}
import copy
r={'players':dict(enumerate([{**p,'scene':'home'} for p in players])),'world':world_state};t=time.time();combat.start(r,'dungeon',t,difficulty='normal');g=r['combat'];g['adventure'].update(variant=1,route=[n for n,_ in adventure.ROUTES[1]]);adventure.enter(g,1,t);battle=copy.deepcopy(fixture);battle['combat']=g
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for label,w,h in [('desktop',1440,900),('mobile',390,844)]:
  page=b.new_page(viewport={'width':w,'height':h},has_touch=label=='mobile',device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+client+'\n'+"id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;renderGuide();renderStatus();window.battleFixture="+json.dumps(battle));page.wait_for_timeout(600)
  assert page.evaluate("game.scene.getScenes(true)[0].entities.get('interior-9')?.visible&&game.scene.getScenes(true)[0].entities.get('interior-12')?.visible");page.screenshot(path=str(out/f'interior-{label}.png'))
  page.evaluate("openLife('furniture');lifeSlot=9;renderLife()");expect(page.locator('.furniture-grid button')).to_have_count(15);expect(page.locator('#lifeBody')).to_contain_text('绿植');page.screenshot(path=str(out/f'furniture-{label}.png'))
  page.evaluate("$('#lifeDialog').close();$('#modal').showModal();renderStatus()");expect(page.locator('#equipmentSets')).to_contain_text('遗迹 3/3');expect(page.locator('#equipmentSets .active')).to_have_count(1);page.locator('#equipmentSets').scroll_into_view_if_needed();page.screenshot(path=str(out/f'gear-{label}.png'))
  page.evaluate("$('#modal').close();state=battleFixture;battleExpanded=true;renderStatus()");expect(page.locator('#roomRoute')).to_contain_text('伏击回廊');expect(page.locator('#roomRoute .active')).to_have_text('静谧营地');page.wait_for_timeout(500);page.screenshot(path=str(out/f'route-{label}.png'));assert not errors,errors;print(label,'PASS 15 slots, new furniture sprites, set summary, alternate route display',flush=True);page.close()
 b.close()

"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v49';out.mkdir(parents=True,exist_ok=True)
def data(p):return 'data:'+('image/webp' if p.suffix=='.webp' else 'image/svg+xml')+';base64,'+base64.b64encode(p.read_bytes()).decode()
assets={p.stem:data(p) for p in (root/'art'/'v25').glob('*.webp')};assets.update({p.stem:data(p) for p in (root/'art').glob('*.svg') if p.stem in ('flowers','bench','lamp','pillar')})
css=(root/'diorama.css').read_text();css=re.sub(r'url\(/art/v25/([\w-]+)\.webp\)',lambda m:'url('+assets[m[1]]+')',css)
html=(root/'index.html').read_text();html=re.sub(r'<link rel="stylesheet"[^>]*>','',html);html=re.sub(r'<script[^>]*src=[^>]*></script>','',html);html=html.replace('</head>','<style>'+css+'</style></head>')
html=re.sub(r'src="/art/v25/([\w-]+)\.webp"',lambda m:'src="'+assets[m[1]]+'"',html)
world=(root/'world25.js').read_text().replace('export ','');engine=re.sub(r'^import.*\n','',(root/'engine.js').read_text(),flags=re.M).replace('export function','function').replace('`/art/v25/${key}.webp`','ART[key]').replace('`/art/v25/${key}-walk.webp`','ART[`${key}-walk`]').replace('`/art/${key}.svg`','ART[key]');modes=(root/'renderer40.js').read_text().replace('export ','');client=re.sub(r'^import.*\n','',(root/'diorama.js').read_text(),flags=re.M);client=client.replace('`/art/v25/skill-${actor.role}-${ability}.webp`','ART[`skill-${actor.role}-${ability}`]').replace('`/art/v25/portrait-${member.role}.webp`','ART[`portrait-${member.role}`]').replace('`/art/v25/item-${key}.webp`','ART[`item-${key}`]').replace('`/art/v25/item-${item.slot}.webp`','ART[`item-${item.slot}`]').replace('`/art/v25/item-${loot.slot}.webp`','ART[`item-${loot.slot}`]')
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
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
 for label,w,h in [('desktop',1440,900),('mobile',390,844)]:
  page=browser.new_page(viewport={'width':w,'height':h},has_touch=label=='mobile',device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+client+'\n'+"id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;renderGuide();renderStatus();window.sent49=[];socket={readyState:WebSocket.OPEN,bufferedAmount:0,send:s=>sent49.push(JSON.parse(s))};");page.wait_for_timeout(650)
  page.locator('#guideToggle').click();page.locator('#guideJourney').click();expect(page.locator('#journeyDialog')).to_be_visible();expect(page.locator('#journeyList')).to_contain_text('共育花圃');expect(page.locator('#journeyResources')).to_contain_text('香草 3');page.screenshot(path=str(out/f'journey-{label}.png'))
  page.keyboard.press('m');assert not page.locator('#mapDialog').is_visible();page.locator('[data-journey="explore"]').click();expect(page.locator('#journeyList')).to_contain_text('洞窟矿晶');page.screenshot(path=str(out/f'explore-{label}.png'))
  page.locator('.journey-row').filter(has_text='林间香草').locator('button').click();assert page.evaluate("navGoal.label==='林间香草'&&rawNavStep().kind==='activity'&&rawNavStep().point[0]===520");expect(page.locator('#navDirection')).to_contain_text('林间香草');page.screenshot(path=str(out/f'route-{label}.png'))
  # Walk-in arrival and contextual action; then cross-map guide route.
  page.evaluate("state.players[0].x=520;state.players[0].y=365;stateAt=performance.now();navMemo=null;renderStatus()")
  expect(page.locator('#notice')).to_contain_text('已抵达 林间香草');expect(page.locator('#interact')).to_contain_text('采集林间香草');page.locator('#interact').click();assert page.evaluate("sent49.some(v=>v.action==='gather'&&v.target==='forest_herb')")
  page.evaluate("openJourney();journeyGroup='life';renderJourney()")
  page.locator('.journey-row').filter(has_text='共育花圃').locator('button').click();assert page.evaluate("rawNavStep().kind==='walk'&&rawNavStep().to==='home'")
  page.evaluate("state.players[0].scene='home';state.players[0].x=490;state.players[0].y=465;navMemo=null;renderStatus()")
  assert page.evaluate("rawNavStep().kind==='activity'&&rawNavStep().label==='共育花圃'")
  # Fish state displayed and guarded; show ready-to-reel screenshot.
  page.evaluate("navGoal=null;state.players[0].x=850;state.players[0].y=480;state.players[0].fishUntil=state.now+100;renderStatus()")
  expect(page.locator('#interact')).to_contain_text('等待咬钩');expect(page.locator('#interact')).to_be_disabled()
  page.evaluate("state.players[0].fishUntil=now()-.2;renderStatus()")
  expect(page.locator('#interact')).to_contain_text('收竿');expect(page.locator('#interact')).to_be_enabled();page.screenshot(path=str(out/f'fish-{label}.png'))
  page.evaluate("state.players[0].fishUntil=now()-4;renderStatus()")
  expect(page.locator('#interact')).to_contain_text('重新抛竿')
  # Locked cave not leaked in guide; mountain needs survey; no partner still supports solo navigation.
  page.evaluate("delete state.navigation.names.cave;state.world.unlocked=['forest'];state.players=state.players.slice(0,1);openJourney();journeyGroup='explore';renderJourney()")
  assert page.locator('.journey-row').filter(has_text='洞窟矿晶').count()==0;expect(page.locator('.journey-row').filter(has_text='山野香草').locator('button')).to_be_disabled()
  page.locator('[data-journey="together"]').click();expect(page.locator('#journeyList')).to_contain_text('等待伙伴上线');page.locator('.journey-row').filter(has_text='共同纪念册').locator('button').click();expect(page.locator('#memoryDialog')).to_be_visible()
  assert not errors,errors;print(label,'PASS guide, local + cross-scene routing, nearby interaction, fishing states, locks, memory shortcut, no page errors',flush=True);page.close()
 browser.close()

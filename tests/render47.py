"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v47';out.mkdir(parents=True,exist_ok=True)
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

import companionship
r={'world':world_state};t=time.time();a={'id':0,'name':'Traveler A'};b={'id':1,'name':'Traveler B'}
def add(p,kind,action,**kw):return companionship.memory(r,p,dict(kind=kind,action=action,**kw),t)
add(a,'notes','pin',source=world_state['exploration']['journal'][0]);add(b,'notes','add',title='海边的晚风',text='希望下一次一起看日落。');add(a,'dates','add',title='第一次旅行',date='2026-08-01',text='属于我们的日子');add(a,'wishes','add',title='一起看海',text='找一个晴天出发');wish=world_state['memory47']['wishes'][0];add(a,'wishes','wish',id=wish['id'],value=True);add(b,'moods','mood',mood='miss',text='下次一起旅行');fixture['players']=[{**p,'scene':'home','x':450+i*80,'y':320} for i,p in enumerate(players)]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 for label,w,h in [('desktop',1440,900),('mobile',390,844)]:
  page=browser.new_page(viewport={'width':w,'height':h},has_touch=label=='mobile',device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+client+'\n'+"id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;renderGuide();renderStatus();window.sent47=[];socket={readyState:WebSocket.OPEN,bufferedAmount:0,send:s=>sent47.push(JSON.parse(s))};");page.wait_for_timeout(500)
  assert page.evaluate("anniversaryDays('2024-02-29',new Date(2025,1,28))===0&&anniversaryDays('2024-02-29',new Date(2024,1,28))===1&&anniversaryDays('2027-03-01',new Date(2026,11,31))===60");page.evaluate("openMemories('notes')");expect(page.locator('#memoryList')).to_contain_text('海边的晚风');expect(page.locator('#memoryList')).to_contain_text('旅行收藏');page.screenshot(path=str(out/f'notes-{label}.png'))
  page.locator('#memoryName').fill('新的回忆');page.locator('#memoryText').fill('这段文字不应因状态广播消失');page.evaluate('renderStatus()');expect(page.locator('#memoryText')).to_have_value('这段文字不应因状态广播消失');page.locator('#memorySave').click();assert page.evaluate("sent47.some(x=>x.type==='memory'&&x.action==='add'&&x.title==='新的回忆')");page.evaluate("state.world.memory47.notes.push({id:'new',by:0,title:'新的回忆',text:'这段文字不应因状态广播消失',at:state.now,hearts:[]});renderStatus()");expect(page.locator('#memoryName')).to_have_value('')
  page.locator('[data-memory=dates]').click();expect(page.locator('#memoryList')).to_contain_text('2026-08-01');page.screenshot(path=str(out/f'dates-{label}.png'))
  page.locator('[data-memory=wishes]').click();expect(page.locator('#memoryList')).to_contain_text('双方确认 1/2');page.screenshot(path=str(out/f'wishes-{label}.png'));page.locator('#memoryList button').filter(has_text='撤回确认').click();assert page.evaluate("sent47.some(x=>x.type==='memory'&&x.action==='wish'&&x.value===false)")
  page.locator('[data-memory=moods]').click();expect(page.locator('#memoryList')).to_contain_text('想你');page.screenshot(path=str(out/f'moods-{label}.png'));page.evaluate("$('#memoryDialog').close();openLife('journal')");expect(page.locator('#lifeBody')).to_contain_text('已收藏');expect(page.locator('#lifeBody')).to_contain_text('收藏到纪念册');assert not errors,errors;print(label,'PASS four tabs, draft retention, acknowledged save, wish action, no page errors',flush=True);page.close()
 browser.close()

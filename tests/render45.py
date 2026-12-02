"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v45';out.mkdir(parents=True,exist_ok=True)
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
import adventure, copy
r={'players':dict(enumerate([{**p,'scene':'home'} for p in players])),'world':world_state};t=time.time()
assert combat.start(r,'dungeon',t,{'0':'ranger','1':'arcanist'},'casual');g=r['combat'];adventure.enter(g,3,t);boss=g['enemies'][0];boss.update(x=500,y=270,hp=round(boss['max']*.7));combat.update_sigils(g,boss,t)
g['actors']['0'].update(x=340,y=470);g['actors']['1'].update(x=560,y=440);combat.update_sigils(g,boss,t);fixture['combat']=g;fixture['now']=t
fixture['type']='state';home=copy.deepcopy(fixture);home['combat']=None;home['players']=[{**p,'scene':'home','x':530+i*50,'y':280} for i,p in enumerate(players)]
mock="""const localStorage={getItem:()=>null,setItem:()=>{}};history.replaceState=()=>{};
class FakeSocket{static OPEN=1;static CLOSING=2;constructor(url){this.url=url;this.readyState=0;this.bufferedAmount=0;this.sent=[];FakeSocket.instances.push(this);}send(v){this.sent.push(JSON.parse(v));}open(){this.readyState=1;this.onopen?.();}packet(v){this.onmessage?.({data:JSON.stringify(v)});}close(code=1006){this.readyState=3;this.onclose?.({code});}}FakeSocket.instances=[];globalThis.WebSocket=FakeSocket;
"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for label,w,h in [('desktop',1440,900),('mobile',390,844)]:
        page=b.new_page(viewport={'width':w,'height':h},has_touch=label=='mobile',device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content=mock+'const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+client+'\n'+"sound=false;window.homeFixture="+json.dumps(home)+";window.combatFixture="+json.dumps(fixture)+";")
        page.evaluate("$('#room').value='TEST45';$('#name').value='A';connect();socket.open();socket.packet({type:'welcome',id:0,token:'a'.repeat(32)})")
        assert page.evaluate("!connected&&socket.sent.length===1&&send({type:'look'})===false")
        page.evaluate("socket.packet(homeFixture);setGuide('help')");page.wait_for_timeout(500);expect(page.locator('#guideMap')).to_be_visible();page.screenshot(path=str(out/f'guide-{label}.png'))
        page.evaluate("keys.add('w');autoHeld=true;mouseHeld=true;dispatchEvent(new Event('blur'));window.oldSocket=socket;socket.close()")
        assert page.evaluate("!connected&&!keys.size&&!autoHeld&&!mouseHeld&&movementInput().every(v=>v===0)");expect(page.locator('#connectionPanel')).to_be_visible();expect(page.locator('#guide')).to_be_hidden();expect(page.locator('#connectionText')).to_contain_text('重连');page.screenshot(path=str(out/f'reconnect-{label}.png'))
        page.locator('#connectionRetry').click();page.evaluate("socket.open();oldSocket.packet({...homeFixture,world:{...homeFixture.world,coins:999}});socket.packet({type:'welcome',id:0,token:'a'.repeat(32)});socket.packet(homeFixture)");assert page.evaluate("connected&&state.world.coins!==999&&socket!==oldSocket&&retryCount===0");expect(page.locator('#connectionPanel')).to_be_hidden();expect(page.locator('#guide')).to_be_visible()
        page.evaluate("socket.packet(combatFixture);setGuide('help')");expect(page.locator('#guideTitle')).to_have_text('远征操作');expect(page.locator('#guideMap')).to_be_hidden();page.screenshot(path=str(out/f'combat-guide-{label}.png'))
        page.evaluate("socket.close(4001)");expect(page.locator('#lobby')).to_be_visible();expect(page.locator('#error')).to_contain_text('另一个窗口');assert page.evaluate("!connected&&connectionPanel().hidden")
        page.evaluate("connect();socket.open();socket.close();$('#connectionExit').click()");assert page.evaluate("socket===null&&!connected&&state===null&&connectionPanel().hidden");expect(page.locator('#lobby')).to_be_visible();assert not errors,errors;print(label,'PASS handshake gating, guide, blur release, reconnection, stale socket rejection, duplicate login and exit',flush=True);page.close()
    b.close()

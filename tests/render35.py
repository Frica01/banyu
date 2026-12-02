"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v35';out.mkdir(parents=True,exist_ok=True)
def data(p):return 'data:'+('image/webp' if p.suffix=='.webp' else 'image/svg+xml')+';base64,'+base64.b64encode(p.read_bytes()).decode()
assets={p.stem:data(p) for p in (root/'art'/'v25').glob('*.webp')};assets.update({p.stem:data(p) for p in (root/'art').glob('*.svg') if p.stem in ('flowers','bench','lamp','pillar')})
css=(root/'diorama.css').read_text();css=re.sub(r'url\(/art/v25/([\w-]+)\.webp\)',lambda m:'url('+assets[m[1]]+')',css)
html=(root/'index.html').read_text();html=re.sub(r'<link rel="stylesheet"[^>]*>','',html);html=re.sub(r'<script[^>]*src=[^>]*></script>','',html);html=html.replace('</head>','<style>'+css+'</style></head>')
world=(root/'world25.js').read_text().replace('export ','');engine=re.sub(r'^import.*\n','',(root/'engine.js').read_text(),flags=re.M).replace('export function','function').replace('`/art/v25/${key}.webp`','ART[key]').replace('`/art/v25/${key}-walk.webp`','ART[`${key}-walk`]').replace('`/art/${key}.svg`','ART[key]');client=re.sub(r'^import.*\n','',(root/'diorama.js').read_text(),flags=re.M);client=client.replace('`/art/v25/skill-${actor.role}-${ability}.webp`','ART[`skill-${actor.role}-${ability}`]').replace('`/art/v25/portrait-${member.role}.webp`','ART[`portrait-${member.role}`]').replace('`/art/v25/item-${key}.webp`','ART[`item-${key}`]').replace('`/art/v25/item-${item.slot}.webp`','ART[`item-${item.slot}`]').replace('`/art/v25/item-${loot.slot}.webp`','ART[`item-${loot.slot}`]')
client=client.replace('`/art/v25/life-${f.item}.webp`','ART[`life-${f.item}`]').replace("'/art/v25/life-cat.webp'","ART['life-cat']").replace("'/art/v25/fox33.webp'","ART['fox33']")
players=[{'id':0,'name':'Traveler A','x':540,'y':435,'look':0,'scene':'town'},{'id':1,'name':'Traveler B','x':690,'y':300,'look':1,'scene':'town'}]
world_state={'coins':35,'materials':10,'plants':[],'furniture':[],'bridge':1,'unlocked':['forest'],'events':[],'interior':[],'life':{'fish':2,'herbs':3},'town':{'plots':{'0':{'crop':'herb','ready':time.time()-1,'watered':False},'4':{'crop':'tomato','ready':time.time()+40,'watered':True}},'tomatoes':2,'wheat':3,'cache_at':0}}
fixture={'world':world_state,'players':players,'now':time.time(),'combat':None,'invite':None,'bond':None,'activity':None,'race':None}
fixture['exploration']={'voyage':{'id':'demo','island':'fern','shore':0,'collected':False,'herbs':False},'event':{'cycle':99,'key':'lantern','name':'海风灯会','coins':5,'materials':0,'until':time.time()+190},'fishing':{}}
world_state['exploration']={'islands':{'fern':{'visits':1,'cache_at':0}},'fish':{'silver':2},'journal':[{'kind':'island','title':'共同登陆蕨语岛','at':int(time.time())},{'kind':'fish','title':'钓到银鳞鱼','at':int(time.time())}],'event_claim':-1,'event_count':1,'pet_species':'fox','pet_follow':0}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for label,w,h in [('desktop',1440,900),('mobile',390,844)]:
        page=b.new_page(viewport={'width':w,'height':h},has_touch=label=='mobile',device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+client+'\n'+"id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;renderGuide();renderStatus();");page.wait_for_timeout(800)
        import navigation
        nav=navigation.snapshot({'world':world_state})
        page.evaluate("n=>{state.navigation=n;state.players[0].scene='home';state.players[0].x=400;state.players[0].y=340;renderStatus()}",nav)
        page.locator('#worldMap').click();expect(page.locator('#mapDialog')).to_be_visible();expect(page.locator('#mapPosition')).to_contain_text('海岸家园');page.screenshot(path=str(out/f'map-{label}.png'))
        page.locator('.map-destination').filter(has_text='神秘森林').get_by_role('button',name='导航').click();expect(page.locator('#navDirection')).to_contain_text('神秘森林')
        for scene in ('forest','mountain'):
            page.evaluate("scene=>{state.players[0].scene=scene;state.players[0].x=600;state.players[0].y=350;renderStatus()}",scene);page.wait_for_timeout(450);assert page.evaluate("game.scene.getScenes(true)[0].land.texture.key")==f'world35-{scene}';expect(page.locator('#regionStatus')).to_be_visible();page.screenshot(path=str(out/f'{scene}-{label}.png'))
        page.evaluate("()=>{state.exploration.voyage.destinations=['fern','moon'];state.players[0].scene='island';state.players[0].x=650;state.players[0].y=380;state.players[1].scene='island';navGoal='home';renderStatus()}");expect(page.locator('#navDirection')).to_contain_text('共同登船');page.wait_for_timeout(400);page.screenshot(path=str(out/f'island-return-{label}.png'))
        assert not errors,errors;print(label,'PASS map, forest, mountain, island return navigation',flush=True);page.close()
    b.close()

"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v40';out.mkdir(parents=True,exist_ok=True)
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
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for label,w,h in [('desktop',1440,900),('mobile',390,844)]:
        page=b.new_page(viewport={'width':w,'height':h},has_touch=label=='mobile',device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+modes+'\n'+client+'\n'+"id=0;connected=true;sound=false;guideMode=null;state="+json.dumps(fixture)+";stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;renderGuide();renderStatus();");page.wait_for_timeout(800)
        page.evaluate("""()=>{state.players.forEach((q,i)=>Object.assign(q,{scene:'home',x:460+i*42,y:330,scenic:null}));Object.assign(state.atmosphere,{hour:18,phase:'dusk',weather:'clear'});renderStatus();}""")
        page.wait_for_timeout(850);
        if label=='mobile':
            expect(page.locator('#homeStatus')).to_be_hidden();page.locator('#areaToggle').click();expect(page.locator('#homeStatus')).to_be_visible();page.locator('#areaToggle').click();expect(page.locator('#homeStatus')).to_be_hidden()
        expect(page.locator('#companionToggle')).to_be_visible();page.locator('#companionToggle').click();expect(page.locator('#companionPanel')).to_be_visible();expect(page.locator('[data-companion=dance]')).to_be_enabled();page.screenshot(path=str(out/f'companion-{label}.png'))
        page.locator('#companionClose').click()
        for mode in ['hand','hug','dance']:
            page.evaluate("""mode=>{state.bond={mode,leader:0,scene:'home',started:now()-.8,until:now()+4};renderStatus();}""",mode)
            page.wait_for_timeout(750);assert page.evaluate("game.scene.getScenes(true)[0].labels.get('social-pair').visible");expect(page.locator('#companionToggle')).to_contain_text('同行中');page.screenshot(path=str(out/f'{mode}-{label}.png'))
        page.locator('#companionToggle').click();expect(page.locator('#companionEnd')).to_be_visible();page.screenshot(path=str(out/f'end-{label}.png'))
        page.evaluate("""()=>{state.bond=null;state.players[1].scene='forest';renderStatus();}""");expect(page.locator('#companionToggle')).to_be_hidden();expect(page.locator('#companionPanel')).to_be_hidden()
        page.evaluate("""()=>{state.bond=null;state.players.forEach((q,i)=>Object.assign(q,{scene:'home',x:460+i*65,y:330,look:i}));Object.assign(state.atmosphere,{hour:12,phase:'day',weather:'clear'});renderStatus();}""");page.wait_for_timeout(450)
        assert page.evaluate("game.scene.getScenes(true)[0].land.texture.key==='court39'"); print(label,'renderer',page.evaluate('game.renderer.type===Phaser.WEBGL?"WebGL":"Canvas fallback"'),flush=True); assert page.evaluate('game.renderer.type===(document.createElement("canvas").getContext("webgl")?Phaser.WEBGL:Phaser.CANVAS)')
        for look,name in enumerate(['warden','mystic','warden-alt','mystic-alt']):
            page.evaluate('v=>{state.players[0].look=v;renderStatus()}',look);page.wait_for_timeout(150)
            assert page.evaluate("name=>game.scene.getScenes(true)[0].entities.get('traveler-0').texture.key.startsWith('daily39-'+name)",name)
        page.evaluate("state.players[0].look=0;renderStatus()");page.wait_for_timeout(250);page.screenshot(path=str(out/f'home-{label}.png'))
        for scene in ['forest','mountain']:
            page.evaluate("""scene=>{state.players.forEach((q,i)=>Object.assign(q,{scene,x:470+i*75,y:405}));renderStatus();}""",scene);page.wait_for_timeout(550)
            assert page.evaluate("scene=>game.scene.getScenes(true)[0].land.texture.key==='world39-'+scene",scene)
            page.screenshot(path=str(out/f'{scene}-{label}.png'))
        # Walking uses the daily sheet and battle selects the original combat outfit.
        page.evaluate("""()=>{state.players[0].x+=90;renderStatus();}""");page.wait_for_timeout(50)
        assert page.evaluate("game.scene.getScenes(true)[0].entities.get('traveler-0').texture.key==='daily39-warden-walk'")
        page.evaluate("""()=>{state.players[0].x+=10;renderStatus();}""")
        t=time.time();r={'players':{i:{**v,'scene':'home'} for i,v in enumerate(players)},'world':world_state,'race':None,'activity':None};combat.start(r,'dungeon',t,{'0':'ranger','1':'support'});combat.step(r,t);g=r['combat']
        page.evaluate('state.combat='+json.dumps(g)+';state.now='+str(t)+';stateAt=performance.now();renderStatus()');page.wait_for_timeout(650)
        assert page.evaluate("game.scene.getScenes(true)[0].entities.get('traveler-0').texture.key.startsWith('ranger30')")
        assert page.evaluate("game.scene.getScenes(true)[0].entities.get('traveler-1').texture.key.startsWith('mystic-alt')")
        expect(page.locator('#battleMap')).to_be_visible();page.screenshot(path=str(out/f'battle-{label}.png'))
        page.evaluate("state.combat=null;state.players.forEach(p=>p.scene='home');renderStatus()");page.wait_for_timeout(400);page.locator('#menu').click() if not page.locator('#graphicsOpen').is_visible() else None;page.locator('#graphicsOpen').click();expect(page.locator('#graphicsStatus')).to_contain_text('Phaser');page.locator('#graphicsMode').select_option('three');page.locator('#graphicsApply').click();expect(page.locator('#graphicsStatus')).to_contain_text('Three.js 未就绪',timeout=10000);page.screenshot(path=str(out/f'graphics-{label}.png'));page.locator('#graphicsDialog form button').click();assert page.evaluate('game.renderer.type===(document.createElement("canvas").getContext("webgl")?Phaser.WEBGL:Phaser.CANVAS)');assert not errors,errors;print(label,'PASS social, daily skins, walking, home/forest/mountain, combat outfit and HUD',flush=True);page.close()
    b.close()

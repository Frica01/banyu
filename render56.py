"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v56';out.mkdir(parents=True,exist_ok=True)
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

  page.evaluate("state.now=Date.now()/1000;stateAt=performance.now();state.players.forEach((p,i)=>{p.scene='interior';p.x=615+i*90;p.y=465});state.world.interior=[{slot:0,item:'sofa',pos:[390,320],starter:true}];state.world.garden55={bouquets:{rose:1},display:'rose'};state.homecoming={pending:[{id:'a'.repeat(16),kind:'flower',title:'郁金香开花了',at:now()-600},{id:'b'.repeat(16),kind:'home',title:'布置了沙发',at:now()-300},{id:'c'.repeat(16),kind:'gift',title:'伙伴在小屋留下了一份惊喜',at:now()-100}],gift:{id:'d'.repeat(16),at:now()-100},outgoing:false,keepsakes:[]};renderStatus()")
  page.wait_for_function("rc().entities.get('v56-surprise')?.texture.key==='v56-envelope'");page.wait_for_timeout(450);page.screenshot(path=str(out/f'surprise-{label}.png'))
  page.evaluate("openLife('welcome53')");expect(page.locator('.home56-feed article')).to_have_count(3);expect(page.get_by_role('button',name='打开惊喜')).to_be_enabled();page.screenshot(path=str(out/f'welcome-{label}.png'))
  page.get_by_role('textbox',name='心意留言').fill('想你了');page.get_by_role('button',name='看过了').first.click();assert page.evaluate("sentRC.some(m=>m.action==='ack'&&m.ids.length===1)")
  page.evaluate("state.homecoming.pending.pop();renderStatus()");expect(page.get_by_role('textbox',name='心意留言')).to_have_value('想你了');page.get_by_role('button',name='打开惊喜').click();assert page.evaluate("sentRC.some(m=>m.action==='open'&&m.id==='d'.repeat(16))")
  page.evaluate("state.homecoming.gift=null;state.homecoming.keepsakes=[{kind:'rose',name:'伙伴',text:'给你一束亲手种的花',at:now()}];renderStatus()")
  expect(page.locator('.home56-archive')).to_contain_text('给你一束亲手种的花');page.screenshot(path=str(out/f'keepsake-{label}.png'));page.get_by_role('combobox',name='心意类型').select_option('rose');page.get_by_role('button',name='把心意留在小屋').click();assert page.evaluate("sentRC.some(m=>m.action==='leave'&&m.kind==='rose'&&m.text==='想你了')");assert not errors,errors
  # Exercise the real login callback with mocked transport, not just openLife().
  page.evaluate("""()=>{const payload=JSON.parse(JSON.stringify(state));payload.type='state';payload.homecoming.pending=[{id:'e'.repeat(16),kind:'home',title:'伙伴换了主题',at:now()}];$('#lifeDialog').close();history.replaceState=()=>{};window.WebSocket=class {static OPEN=1;static CLOSING=2;readyState=1;bufferedAmount=0;send(){}close(){this.readyState=3;}};socket=null;connected=false;$('#room').value='DEMO56';connect(false);socket.onmessage({data:JSON.stringify({type:'welcome',id:0,token:'a'.repeat(32)})});socket.onmessage({data:JSON.stringify(payload)});}""")
  expect(page.locator('#lifeDialog')).to_be_visible();expect(page.locator('.home56-feed')).to_contain_text('伙伴换了主题')
  page.evaluate("""()=>{const payload=JSON.parse(JSON.stringify(state));$('#lifeDialog').close();socket=null;connected=false;connect(true);socket.onmessage({data:JSON.stringify({type:'welcome',id:0,token:'a'.repeat(32)})});socket.onmessage({data:JSON.stringify(payload)});}""")
  expect(page.locator('#lifeDialog')).not_to_be_visible();assert not errors,errors
  print('PASS 5.6 '+label+' private recap, gift scene, read, draft, opening, archive, login and reconnect UI',flush=True);page.close()
 browser.close()

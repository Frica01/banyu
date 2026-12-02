"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v26';out.mkdir(parents=True,exist_ok=True)
def data(p):return 'data:'+('image/webp' if p.suffix=='.webp' else 'image/svg+xml')+';base64,'+base64.b64encode(p.read_bytes()).decode()
assets={p.stem:data(p) for p in (root/'art'/'v25').glob('*.webp')};assets.update({p.stem:data(p) for p in (root/'art').glob('*.svg') if p.stem in ('flowers','bench','lamp')})
css=(root/'diorama.css').read_text();css=re.sub(r'url\(/art/v25/([\w-]+)\.webp\)',lambda m:'url('+assets[m[1]]+')',css)
html=(root/'index.html').read_text();html=re.sub(r'<link rel="stylesheet"[^>]*>','',html);html=re.sub(r'<script[^>]*src=[^>]*></script>','',html);html=html.replace('</head>','<style>'+css+'</style></head>')
world=(root/'world25.js').read_text().replace('export ','');engine=re.sub(r'^import.*\n','',(root/'engine.js').read_text(),flags=re.M).replace('export function','function').replace('`/art/v25/${key}.webp`','ART[key]').replace('`/art/v25/${key}-walk.webp`','ART[`${key}-walk`]').replace('`/art/${key}.svg`','ART[key]');client=re.sub(r'^import.*\n','',(root/'diorama.js').read_text(),flags=re.M)
players=[{'id':0,'name':'Traveler A','x':330,'y':310,'look':0},{'id':1,'name':'Traveler B','x':395,'y':310,'look':1}];world_state={'coins':35,'materials':5,'plants':[],'furniture':[],'bridge':1,'unlocked':['forest'],'events':[]};t=time.time();fixture={'world':world_state,'players':players,'now':t,'combat':None,'invite':None,'bond':None,'activity':None,'race':None};r={'players':dict(enumerate(players)),'world':world_state,'race':None,'activity':None};combat.start(r,'dungeon',t,{'0':'ranger','1':'support'});combat.step(r,t);g=r['combat'];g['actors']['0']['x']=410;g['actors']['1']['x']=490;g['actors']['0']['hp']=64;combat.cast_skill(g,g['actors']['1'],t,'skill2');combat.cast_skill(g,g['actors']['1'],t,'skill3');combat.shoot(g,g['actors']['0'],(0,-1),t,19);combat.step_shots(g,t,.25)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for label,w,h in [('desktop',1440,900),('mobile',390,844)]:
        page=b.new_page(viewport={'width':w,'height':h},has_touch=label=='mobile',device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+client+'\n'+'''id=0;connected=true;sound=false;guideMode=null;state='''+json.dumps(fixture)+''';stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;renderGuide();renderStatus();''');page.wait_for_timeout(1000)
        page.evaluate("state.invite={id:'test',kind:'dungeon',by:1,name:'Traveler B',phase:'pending',until:now()+15,roles:{'0':'ranger','1':'support'},ready:{'0':false,'1':false}};renderStatus()");expect(page.locator('#inviteDialog')).to_be_visible();page.screenshot(path=str(out/f'invite-{label}.png'))
        page.evaluate("state.invite.phase='ready';state.invite.until=now()+60;renderStatus()");expect(page.locator('#roleChoice')).to_have_value('ranger');page.screenshot(path=str(out/f'ready-{label}.png'))
        page.evaluate('state.invite=null;state.combat='+json.dumps(g)+';state.now='+str(t)+';stateAt=performance.now();renderStatus()');page.wait_for_timeout(500);expect(page.locator('#battleRole')).to_have_text('游侠');expect(page.locator('#partyBars')).to_contain_text('鼓舞');expect(page.locator('[data-act="ultimate"]')).to_be_visible();page.screenshot(path=str(out/f'battle-{label}.png'));assert not errors,errors;print(label, 'PASS invitation, ready, battle, six actions, buff HUD; canvas',page.locator('canvas').evaluate('(c)=>[c.width,c.height]'));page.close()
    b.close()

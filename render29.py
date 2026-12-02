"""Offline Chromium render of actual Phaser/client code, with explicit fixture state.
Not an end-to-end network test. Uses local assets, no remote requests.
"""
import base64,json,sys,time,re,os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import combat
root=ROOT/'static';out=ROOT/'screenshots'/'v29';out.mkdir(parents=True,exist_ok=True)
def data(p):return 'data:'+('image/webp' if p.suffix=='.webp' else 'image/svg+xml')+';base64,'+base64.b64encode(p.read_bytes()).decode()
assets={p.stem:data(p) for p in (root/'art'/'v25').glob('*.webp')};assets.update({p.stem:data(p) for p in (root/'art').glob('*.svg') if p.stem in ('flowers','bench','lamp','pillar')})
css=(root/'diorama.css').read_text();css=re.sub(r'url\(/art/v25/([\w-]+)\.webp\)',lambda m:'url('+assets[m[1]]+')',css)
html=(root/'index.html').read_text();html=re.sub(r'<link rel="stylesheet"[^>]*>','',html);html=re.sub(r'<script[^>]*src=[^>]*></script>','',html);html=html.replace('</head>','<style>'+css+'</style></head>')
world=(root/'world25.js').read_text().replace('export ','');engine=re.sub(r'^import.*\n','',(root/'engine.js').read_text(),flags=re.M).replace('export function','function').replace('`/art/v25/${key}.webp`','ART[key]').replace('`/art/v25/${key}-walk.webp`','ART[`${key}-walk`]').replace('`/art/${key}.svg`','ART[key]');client=re.sub(r'^import.*\n','',(root/'diorama.js').read_text(),flags=re.M)
players=[{'id':0,'name':'Traveler A','x':330,'y':310,'look':0},{'id':1,'name':'Traveler B','x':395,'y':310,'look':1}];world_state={'coins':35,'materials':5,'plants':[],'furniture':[],'bridge':1,'unlocked':['forest'],'events':[]};t=time.time();fixture={'world':world_state,'players':players,'now':t,'combat':None,'invite':None,'bond':None,'activity':None,'race':None};r={'players':dict(enumerate(players)),'world':world_state,'race':None,'activity':None};combat.start(r,'dungeon',t,{'0':'ranger','1':'support'});combat.step(r,t);g=r['combat'];g['actors']['0']['x']=410;g['actors']['1']['x']=490;g['actors']['0']['hp']=64;combat.cast_skill(g,g['actors']['1'],t,'skill2');combat.cast_skill(g,g['actors']['1'],t,'skill3');combat.shoot(g,g['actors']['0'],(0,-1),t,19);combat.step_shots(g,t,.25)
import copy
boss=copy.deepcopy(g);boss['wave']=3;boss['enemies']=[dict(id='boss',x=500,y=220,hp=110,max=230,boss=True,breed='boss',next=t+2,cast=None)];combat.boss_stage(boss,boss['enemies'][0],t);boss['enemies'][0]['cast']=dict(kind='volley',x=500,y=220,dx=0,dy=1,radius=0,until=t+.85,duration=.85)
defense=copy.deepcopy(g);defense['mode']='defense';defense['towers']=[dict(x=x,y=y,kind=k,next=t+1,level=1) for x,y,k in [(300,320,'arrow'),(500,280,'cannon'),(700,320,'frost')]]
import adventure
r['combat']=None;combat.start(r,'dungeon',t,{'0':'ranger','1':'support'},'hard');exp=copy.deepcopy(r['combat']);exp['enemies']=[];adventure.update(exp);exp['actors']['0'].update(x=450,y=120);exp['actors']['1'].update(x=550,y=120)
pr=adventure.profile(world_state,0);pr['items']=[{'id':'render-item','slot':'weapon','rarity':'epic','name':'星辉之刃','stats':{'attack':9}}];pr['equipped']={'weapon':'render-item'};pr['talents']={'ranger':'marksman'}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
    for label,w,h in [('desktop',1440,900),('mobile',390,844)]:
        page=b.new_page(viewport={'width':w,'height':h},has_touch=label=='mobile',device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.add_script_tag(path=str(root/'vendor'/'phaser.min.js'));page.add_script_tag(content='const localStorage={getItem:()=>null,setItem:()=>{}};const ART='+json.dumps(assets)+';'+world+'\n'+engine+'\n'+client+'\n'+'''id=0;connected=true;sound=false;guideMode=null;state='''+json.dumps(fixture)+''';stateAt=performance.now();$('#lobby').hidden=true;$('#hud').hidden=false;renderGuide();renderStatus();''');page.wait_for_timeout(1000)
        page.evaluate("state.invite={id:'test',kind:'dungeon',by:1,name:'Traveler B',phase:'pending',until:now()+15,roles:{'0':'ranger','1':'support'},ready:{'0':false,'1':false}};renderStatus()");expect(page.locator('#inviteDialog')).to_be_visible();page.screenshot(path=str(out/f'invite-{label}.png'))
        page.evaluate("state.invite.phase='ready';state.invite.until=now()+60;renderStatus()");expect(page.locator('#roleChoice')).to_have_value('ranger');page.screenshot(path=str(out/f'ready-{label}.png'))
        page.evaluate('state.invite=null;state.combat='+json.dumps(g)+';state.now='+str(t)+';stateAt=performance.now();renderStatus()');page.wait_for_timeout(500);expect(page.locator('#battleRole')).to_have_text('游侠');expect(page.locator('#partyBars')).to_contain_text('鼓舞');expect(page.locator('[data-act="ultimate"]')).to_be_visible();page.screenshot(path=str(out/f'battle-{label}.png'));assert not errors,errors;print(label, 'PASS invitation, ready, battle, six actions, buff HUD; canvas',page.locator('canvas').evaluate('(c)=>[c.width,c.height]'))
        assert page.evaluate("(()=>{const s=game.scene.getScenes(true)[0];const a={x:200,y:310,role:'ranger'};const v=s.predict(a,state.combat,[1,0],.05,now());return v.x<=202&&s.textures.get('pillar').getSourceImage().height===128})()"), 'prediction collision or pillar texture size'
        assert page.evaluate("(()=>{const s=game.scene.getScenes(true)[0];return s.predict({x:400,y:440,role:'ranger'},state.combat,[1,0],.05,now()).x>400})()")
        page.evaluate("state.combat.phase='won';state.combat.returnAt=now()+6;state.combat.stats['0'].damage=123;renderStatus()");expect(page.locator('#combatScore')).to_contain_text('伤害 123');page.screenshot(path=str(out/f'score-{label}.png'));print(label,'PASS prediction collision, pillar dimensions, score HUD')
        page.evaluate('state.combat='+json.dumps(boss)+';state.now='+str(t)+';stateAt=performance.now();renderStatus()');page.wait_for_timeout(250);expect(page.locator('#bossBar')).to_contain_text('护卫减伤');page.screenshot(path=str(out/f'boss-{label}.png'))
        page.evaluate('state.combat='+json.dumps(defense)+';state.now='+str(t)+';stateAt=performance.now();renderStatus()');page.wait_for_timeout(250);expect(page.locator('#towerPicker')).to_be_visible();page.locator('#towerKind').select_option('cannon');expect(page.locator('#build')).to_contain_text('3 物资');
        if label=='mobile':
            assert page.locator('#aimPad').evaluate('(el)=>{const r=el.getBoundingClientRect();return el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}'), 'aim pad obstructed'
        page.screenshot(path=str(out/f'defense-{label}.png'));assert not errors,errors;print(label,'PASS boss phase and tower type selector');
        page.evaluate('state.combat='+json.dumps(exp)+';state.now='+str(t)+';stateAt=performance.now();renderStatus()');page.wait_for_timeout(300);expect(page.locator('#battleTitle')).to_contain_text('入口守卫');expect(page.locator('#roomGate')).to_be_enabled();page.screenshot(path=str(out/f'gate-{label}.png'))
        page.evaluate('state.combat=null;renderStatus();$("#modal").showModal();renderStatus()');expect(page.locator('#equipmentList')).to_contain_text('星辉之刃');expect(page.locator('#talentList button[aria-pressed=true]')).to_contain_text('鹰眼');page.screenshot(path=str(out/f'gear-{label}.png'));assert not errors,errors;print(label,'PASS four-room gate and equipment/talent panel');page.close()
    b.close()

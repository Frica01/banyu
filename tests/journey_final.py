"""Real browser / real WebSocket / fresh solo room, no game-state injection.
Complete both story chapters through the visible tracker and existing interactions.
The measured ten-minute onboarding window is an automated usability bound, not human feedback.
"""
import os,sys,time,tempfile,subprocess,urllib.request,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from player_live_r15 import observe,wait,ready
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'screenshots'/'v64rebirth';OUT.mkdir(parents=True,exist_ok=True)
URL='http://127.0.0.1:8770'

def run(browser):
    page=browser.new_page(viewport={'width':1280,'height':720},reduced_motion='reduce')
    obs=observe(page);start=time.monotonic();timeline=[]
    def state():return obs['latest'] or {}
    def record(label):
        timeline.append({'step':label,'elapsedSeconds':round(time.monotonic()-start,2),'coins':state().get('world',{}).get('coins')})
        page.screenshot(path=str(OUT/f'rebirth-final-journey-{len(timeline):02d}.png'))
    def tracker(label,timeout=90):
        page.wait_for_function("label=>document.querySelector('#storyTrackAction').textContent===label&&!document.querySelector('#storyTrackAction').disabled",arg=label,timeout=timeout*1000)
    def approach(label):
        if page.locator('#storyTrackAction').inner_text()=='前往':page.locator('#storyTrackAction').click()
        tracker(label)
        page.locator('#storyTrackAction').click()
    def claim(chapter,n):
        tracker('记录');page.locator('#storyTrackAction').click()
        wait(page,lambda:state().get('story_rebirth',{}).get('done')==n if chapter==1 else state().get('region_journey',{}).get('chapter',{}).get('done')==n,'chapter claim did not persist')
        page.wait_for_timeout(600);record(f'chapter-{chapter}-{n}')
    def close(dialog):
        page.locator(dialog+' .dialog-close-r10 button').click()
        page.wait_for_function('banyuDiagnostics().zoomAllowed',timeout=10000)
    def talk(story=True,chapter=None,n=None):
        approach('交谈');page.locator('#npcDialog').wait_for(state='visible')
        if story:
            page.locator('#npcRegionStory').get_by_role('button',name='听听居民的故事').click()
            page.locator('#npcRegionStory').get_by_role('button',name='领取故事委托').wait_for(state='visible')
        else:
            page.locator('#npcQuest').get_by_role('button',name='接受委托').click()
            page.locator('#npcQuest').get_by_role('button',name='交付委托').wait_for(state='visible')
            page.wait_for_timeout(650)
            page.locator('#npcQuest').get_by_role('button',name='交付委托').click()
            page.wait_for_function("document.querySelector('#npcQuest').textContent.includes('已完成')",timeout=10000)
        if chapter is None:close('#npcDialog');return
        button=page.locator('#npcStoryRecord');button.wait_for(state='visible',timeout=10000);button.click()
        wait(page,lambda:state().get('story_rebirth',{}).get('done')==n if chapter==1 else state().get('region_journey',{}).get('chapter',{}).get('done')==n,'resident chapter record did not persist')
        page.locator('#npcDialog').wait_for(state='hidden',timeout=10000)
        page.wait_for_timeout(600);record(f'chapter-{chapter}-{n}')
    try:
        page.goto(URL,wait_until='domcontentloaded');page.locator('#soloMode').click();page.locator('#name').fill('新岛旅人');page.locator('#join').click();ready(page)
        start=time.monotonic();record('first-view')
        if page.locator('#storyTrackAction').inner_text()=='前往':page.locator('#storyTrackAction').click()
        claim(1,1)
        # The visible bite label is based on an extrapolated client clock.
        # Require a fresh authoritative cast and a server-confirmed bite before
        # the native click; do not advance the chapter without actual inventory.
        def fish_count():return state().get('world',{}).get('life',{}).get('fish',0)
        def fish_actor():return next((p for p in state().get('players',[]) if p['id']==obs['slot']),{})
        before=fish_count()
        approach('抛竿')
        wait(page,lambda:fish_actor().get('fishUntil',0)>0,'cast not acknowledged by server',seconds=8)
        bite=fish_actor()['fishUntil']
        wait(page,lambda:state().get('now',0)>=bite,'server bite not observed',seconds=10)
        tracker('收竿！',3)
        assert state()['now']<bite+2.5,('bite expired before click',state()['now'],bite)
        print('FISH HOOK',json.dumps({'serverNow':state()['now'],'bite':bite,'actor':{k:fish_actor().get(k) for k in ('x','y','scene','fishUntil')},'before':before},ensure_ascii=False),flush=True)
        # The bite is time-critical. Playwright locator auto-wait for stable animation
        # frames timed out twice on CI even with an enabled, correct visible label.
        # Use a real mouse event on the current hit-tested button, not JS click/force.
        point=page.evaluate("""()=>{const e=document.querySelector('#storyTrackAction'),r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;return !e.disabled&&e.textContent==='收竿！'&&r.width>0&&r.height>0&&x>=0&&y>=0&&x<innerWidth&&y<innerHeight&&e.contains(document.elementFromPoint(x,y))?{x,y}:null}""")
        assert point is not None,'bite button not visible, enabled and hit-testable'
        assert state()['now']<bite+2.5,('bite expired before native mouse click',state()['now'],bite)
        page.mouse.click(point['x'],point['y'])
        wait(page,lambda:fish_count()==before+1,'hook did not credit actual fish',seconds=8)
        claim(1,2)
        talk(False,1,3)
        assert time.monotonic()-start<600,'automated first three goals exceeded ten minutes'
        approach('调查');claim(1,4)
        approach('调查');claim(1,5)
        approach('调查');claim(1,6)
        approach('调查')
        wait(page,lambda:'light' in state().get('coastfarm',{}).get('found',[]),'direct lighthouse discovery not acknowledged')
        assert not page.locator('#farmDialog').is_visible(),'lighthouse task unexpectedly opened farm menu'
        claim(2,1)
        page.locator('#storyOpen').click();assert '第二卷' in page.locator('#storyTitle').inner_text()
        close('#storyDialog')
        talk(True,2,2);talk(True,2,3);talk(True,2,4)
        approach('采集');claim(2,5)
        assert state()['story_rebirth']['done']==6 and state()['region_journey']['chapter']['done']==5
        page.locator('#storyOpen').click();page.locator('#prosperityOpen').click();page.locator('#regionDialog').wait_for(state='visible')
        page.locator('[data-milestone=first_chapter]').get_by_role('button',name='领取 6金币').click()
        page.locator('[data-milestone=first_chapter][data-claimed=true]').wait_for(state='visible',timeout=10000)
        record('growth-claim');close('#regionDialog')
        # Actual husbandry time and resource transaction, no clock manipulation.
        def farm_panel(tab='animals'):
            if not page.locator('#farmOpen').is_visible():page.locator('#moreToggle').click()
            page.locator('#farmOpen').click();page.locator('#farmDialog').wait_for(state='visible')
            page.locator('[data-farm-tab='+tab+']').click()
        def near_farm(x,y):
            page.wait_for_function("([x,y])=>{const p=banyuDiagnostics().player;return p.scene==='coastfarm'&&Math.hypot(p.x-x,p.y-y)<=55&&document.querySelector('#tapStop').hidden}",arg=[x,y],timeout=120000)
        farm_panel()
        page.locator('#farmContent [data-farm=chicken]').get_by_role('button',name='自动前往').click()
        near_farm(350,320)
        farm_panel()
        chicken=page.locator('#farmContent [data-farm=chicken]')
        chicken.get_by_role('button',name='投喂').click()
        wait(page,lambda:state().get('coastfarm',{}).get('animals',{}).get('chicken',{}).get('ready_at',0)>0,'feed not persisted')
        record('farm-feed')
        chicken.get_by_role('button',name='收获').wait_for(state='visible',timeout=110000)
        chicken.get_by_role('button',name='收获').click()
        wait(page,lambda:state()['coastfarm']['animals']['chicken']['stock']==1,'harvest did not credit inventory')
        assert state()['prosperity']['skills'][0][1]['count']==1
        record('farm-harvest')
        page.locator('[data-farm-tab=trade]').click()
        page.locator('#farmContent [data-farm=chicken]').get_by_role('button',name='前往交易').click()
        near_farm(575,405)
        farm_panel('trade')
        before=state()['world']['coins']
        page.locator('#farmContent [data-farm=chicken]').get_by_role('button',name='出售1份').click()
        wait(page,lambda:state()['coastfarm']['animals']['chicken']['stock']==0 and state()['world']['coins']==before+3,'sale did not deduct stock and credit coins')
        assert page.locator('#farmContent [data-farm=chicken]').get_by_role('button',name='出售1份').is_disabled()
        record('farm-sale')
        close('#farmDialog')
        assert not obs['errors'],obs['errors']
        (OUT/'rebirth-final-journey-report.json').write_text(json.dumps({'environment':'headless Chromium / real HTTP and WebSocket / fresh solo room','timeline':timeline,'firstChapter':state()['story_rebirth']['done'],'secondChapter':state()['region_journey']['chapter']['done'],'firstThreeSeconds':timeline[3]['elapsedSeconds']},ensure_ascii=False,indent=2),encoding='utf-8')
        print('PASS both chapters, first three goals < 600s, milestone claim, actual feed / harvest / sale',flush=True)
    except Exception:
        try:
            page.screenshot(path=str(OUT/'rebirth-final-journey-failure.png'))
            actor=next((p for p in state().get('players',[]) if p['id']==obs['slot']),{})
            evidence={'timeline':timeline,'serverNow':state().get('now'),'actor':{k:actor.get(k) for k in ('x','y','scene','fishUntil')},'story':state().get('story_rebirth'),'fish':state().get('world',{}).get('life',{}).get('fish'),'tracker':page.locator('#storyTrackAction').inner_text(timeout=1000),'pageErrors':obs['errors']}
            (OUT/'rebirth-final-journey-failure.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
            print('JOURNEY FAILURE',json.dumps(evidence,ensure_ascii=False),flush=True)
        except Exception as diagnostic_error:print('failure diagnostics unavailable',repr(diagnostic_error),flush=True)
        raise
    finally:page.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8770','--log-level','warning'],cwd=ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'world.db'),'GAME_ALLOWED_ORIGINS':''})
        try:
            for _ in range(150):
                try:urllib.request.urlopen(URL+'/healthz',timeout=.3).close();break
                except Exception:time.sleep(.1)
            else:raise RuntimeError('server unavailable')
            with sync_playwright() as p:
                browser=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
                try:run(browser)
                finally:browser.close()
        finally:proc.terminate();proc.wait(timeout=10)

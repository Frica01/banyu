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
    def talk(story=True):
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
        close('#npcDialog')
    try:
        page.goto(URL,wait_until='domcontentloaded');page.locator('#soloMode').click();page.locator('#name').fill('新岛旅人');page.locator('#join').click();ready(page)
        start=time.monotonic();record('first-view')
        if page.locator('#storyTrackAction').inner_text()=='前往':page.locator('#storyTrackAction').click()
        claim(1,1)
        approach('抛竿');tracker('收竿！',15);page.locator('#storyTrackAction').click()
        claim(1,2)
        talk(False);claim(1,3)
        assert time.monotonic()-start<600,'automated first three goals exceeded ten minutes'
        approach('调查');claim(1,4)
        approach('调查');claim(1,5)
        approach('调查');claim(1,6)
        approach('调查');page.locator('#farmDialog').wait_for(state='visible')
        page.locator('#farmContent [data-farm=light]').get_by_role('button',name='调查').click()
        page.wait_for_function("document.querySelector('#farmContent [data-farm=light]').textContent.includes('已记录')",timeout=10000)
        close('#farmDialog');claim(2,1)
        talk();claim(2,2);talk();claim(2,3);talk();claim(2,4)
        approach('采集');claim(2,5)
        assert state()['story_rebirth']['done']==6 and state()['region_journey']['chapter']['done']==5
        page.locator('#storyOpen').click();page.locator('#prosperityOpen').click();page.locator('#regionDialog').wait_for(state='visible')
        page.locator('[data-milestone=first_chapter]').get_by_role('button',name='领取 6金币').click()
        page.locator('[data-milestone=first_chapter][data-claimed=true]').wait_for(state='visible',timeout=10000)
        record('growth-claim');close('#regionDialog')
        assert not obs['errors'],obs['errors']
        (OUT/'rebirth-final-journey-report.json').write_text(json.dumps({'environment':'headless Chromium / real HTTP and WebSocket / fresh solo room','timeline':timeline,'firstChapter':state()['story_rebirth']['done'],'secondChapter':state()['region_journey']['chapter']['done'],'firstThreeSeconds':timeline[3]['elapsedSeconds']},ensure_ascii=False,indent=2),encoding='utf-8')
        print('PASS both chapters, first three goals < 600s, milestone claim',flush=True)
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

"""Actual HTTP modules, paired browsers and isolated server-side starting-position fixture.
No script concatenation or simulated client state. Starting furniture and positions only are seeded.
"""
import os,sys,time,tempfile,subprocess,urllib.request,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import player_live_r15 as pair
ROOT=pair.ROOT
OUT=pair.OUT
def click_menu(page,selector):
    if not page.locator(selector).is_visible():page.locator('#moreToggle').click()
    page.locator(selector).click()
def close(page,selector):
    page.locator(selector+' .dialog-header-r11 button').click()
def shot(page,name):
    page.screenshot(path=str(OUT/f'heart-iii-{name}.png'),scale='css')
def run(browser):
    contexts=[browser.new_context(viewport={'width':900,'height':520},reduced_motion='reduce'),browser.new_context(viewport={'width':568,'height':300},device_scale_factor=2,is_mobile=True,has_touch=True,reduced_motion='reduce')]
    for c in contexts:c.add_init_script("localStorage.setItem('banyu-quality476','economy');localStorage.setItem('banyu-guide-seen','1')")
    a,b=[c.new_page() for c in contexts];sa,sb=pair.observe(a),pair.observe(b)
    try:
        pair.join(a,'海风甲');pair.join(b,'海风乙')
        pair.wait(a,lambda:len(pair.players(sa))==len(pair.players(sb))==2,'shared room')
        assert all(p['scene']=='interior' for p in pair.players(sa))
        # Real reading action; partner's panel must reflect a live authoritative pose.
        click_menu(a,'#hearth60Open');a.get_by_role('button',name='闲暇与晚安').click()
        a.get_by_role('button',name='沙发 · 阅读').click()
        pair.wait(b,lambda:(pair.actor(sb,0).get('lifePose') or {}).get('kind')=='read','peer actual reading')
        click_menu(b,'#todayR02')
        expect(b.locator('#journeyList [data-idea=hearth]')).to_contain_text('在小屋陪陪伙伴')
        b.locator('#journeyList [data-idea=hearth] button').click()
        expect(b.locator('.hearth60-tabs button[aria-pressed=true]')).to_have_text('闲暇与晚安')
        expect(b.locator('.hearth60-presence')).to_contain_text('伙伴正在阅读')
        shot(b,'reading-landscape')
        b.get_by_role('button',name='沙发 · 阅读').click()
        pair.wait(a,lambda:(pair.actor(sa,1).get('lifePose') or {}).get('kind')=='read','second actual reading')
        expect(a.locator('.hearth60-peer').filter(has_text='两人都在这里')).to_be_visible()
        shot(a,'reading-desktop')
        close(a,'#lifeDialog');close(b,'#lifeDialog')
        for page,label in ((a,'desktop'),(b,'landscape')):
            click_menu(page,'#dateOpen')
            expect(page.locator('.date57-grid .date57-card')).to_have_count(9)
            expect(page.locator('.date57-suggestion')).to_contain_text('此刻可以去')
            expect(page.locator('.date57-pick')).to_have_count(1)
            expect(page.locator('[data-spot=stars]').get_by_role('button',name='导航')).to_be_disabled()
            assert not page.evaluate("document.querySelector('#dateDialog').scrollWidth>document.querySelector('#dateDialog').clientWidth+2")
            shot(page,'places-'+label)
            page.locator('[data-spot=fishing]').scroll_into_view_if_needed()
            shot(page,'last-card-'+label)
            close(page,'#dateDialog')
        b.close();pair.wait(a,lambda:len(pair.players(sa))==1,'peer left')
        click_menu(a,'#dateOpen')
        expect(a.locator('.date57-suggestion')).to_contain_text('错峰也能留下心意')
        assert a.locator('.date57-grid button').filter(has_text='邀请约会').count()==9
        assert all(a.locator('.date57-grid button').filter(has_text='邀请约会').nth(i).is_disabled() for i in range(9))
        a.locator('.date57-suggestion').get_by_role('button',name='回家看看').click()
        expect(a.locator('#lifeDialog')).to_be_visible()
        shot(a,'offline-recap')
        assert not sa['errors'] and not sb['errors'],(sa['errors'],sb['errors'])
        (OUT/'heart-iii-report.json').write_text(json.dumps({'fixture':'isolated initial furniture and resume positions only','realHttpModules':True,'actualWebSocket':True,'actualReading':True,'nineCards':True,'lockedNavigation':True,'offlineRecap':True,'environment':'headless Chromium SwiftShader'},indent=2),encoding='utf-8')
        print('PASS real modules, two actual reading actions, nine date choices, locked navigation and offline recap',flush=True)
    except Exception:
        for page,name in ((a,'a'),(b,'b')):
            try:shot(page,'failure-'+name)
            except Exception:pass
        raise
    finally:
        for c in contexts:c.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db'
        code="""import main,uvicorn
r=main.room('PAIR15')
r['world']['interior']=[{'item':'sofa','slot':1,'pos':[680,350]},{'item':'table','slot':0,'pos':[520,350]}]
r['resume45']={0:('interior',658,390),1:('interior',702,390)}
main.save(r)
uvicorn.run(main.app,host='127.0.0.1',port=8769,log_level='warning')"""
        proc=subprocess.Popen([sys.executable,'-c',code],cwd=ROOT,env={**os.environ,'GAME_DB':str(db),'GAME_ALLOWED_ORIGINS':''})
        try:
            for _ in range(150):
                try:urllib.request.urlopen(pair.URL+'/healthz',timeout=.3).close();break
                except Exception:time.sleep(.1)
            else:raise RuntimeError('server unavailable')
            with sync_playwright() as p:
                b=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
                try:run(b)
                finally:b.close()
        finally:proc.terminate();proc.wait(timeout=10)

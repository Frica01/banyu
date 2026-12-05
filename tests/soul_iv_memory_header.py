"""SOUL III real UI/WS: write and pin a memory in one browser, read it in another.
Natural server time, independent temporary SQLite, no state injection.
"""
import os,sys,time,tempfile,subprocess,urllib.request,json
from pathlib import Path
from playwright.sync_api import sync_playwright
import player_live_r15 as pair

def open_memory(page):
    page.bring_to_front()
    if not page.locator('#memory60Open').is_visible():page.locator('#moreToggle').click()
    page.locator('#memory60Open').click()
    page.locator('#memory60Dialog').wait_for(state='visible')
    page.wait_for_function("()=>!document.querySelector('#memory60Summary').textContent.includes('正在打开')")

def run(browser):
    contexts=[browser.new_context(viewport={'width':568,'height':300},device_scale_factor=2,is_mobile=True,has_touch=True,reduced_motion='reduce'),browser.new_context(viewport={'width':900,'height':520},reduced_motion='reduce')]
    for c in contexts:c.add_init_script("localStorage.setItem('banyu-quality476','economy')")
    a,b=[c.new_page() for c in contexts];sa,sb=[pair.observe(p) for p in (a,b)]
    try:
        pair.join(a,'回忆旅人甲');pair.join(b,'回忆旅人乙')
        pair.wait(a,lambda:len(pair.players(sa))==len(pair.players(sb))==2,'shared room')
        open_memory(a)
        a.locator('#memory60Name').fill('一起看海的日子')
        a.locator('#memory60Text').fill('今天的风很温柔。')
        a.locator('#memory60Write button[type=submit]').click()
        card=a.locator('#memory60List .memory60-card').filter(has_text='一起看海的日子')
        card.wait_for(state='visible')
        season=card.get_attribute('data-island-season')
        assert season in ('spring','summer','autumn','winter'),season
        assert '回忆旅人甲' in card.inner_text() and '回忆旅人乙' in card.inner_text()
        header=a.locator('#memory60Dialog .dialog-header-r11')
        title=header.locator('.dialog-title-r11')
        assert header.evaluate("el=>getComputedStyle(el).backgroundColor")=='rgb(255, 249, 238)'
        assert title.evaluate("el=>getComputedStyle(el).color")=='rgb(73, 63, 53)'
        a.screenshot(path=str(pair.OUT/'soul-iv-readable-memory-header.png'))
        card.get_by_role('button',name='♡ 珍藏这一页').click()
        card.get_by_role('button',name='移出纪念册').wait_for(state='visible')
        open_memory(b)
        b.locator('[data-memory60=album]').click()
        peer=b.locator('#memory60List .memory60-card').filter(has_text='一起看海的日子')
        peer.wait_for(state='visible')
        assert peer.get_attribute('data-island-season')==season
        b.locator('#memory60Season').select_option(season)
        b.wait_for_function("(season)=>document.querySelector('#memory60Season').value===season&&document.querySelector('#memory60List .memory60-card')?.dataset.islandSeason===season",arg=season)
        b.screenshot(path=str(pair.OUT/'soul-iii-album-desktop.png'))
        b.locator('#memory60Season').select_option('unknown')
        b.locator('#memory60List .memory60-empty').wait_for(state='visible')
        assert not peer.count()
        assert 'memories60' not in sa['latest']['world'] and 'memories60' not in sb['latest']['world']
        assert not sa['errors'] and not sb['errors'],(sa['errors'],sb['errors'])
        (pair.OUT/'soul-iii-report.json').write_text(json.dumps({'fixture':False,'season':season,'twoClients':True,'pinRead':True,'unknownFilter':True,'privateArchiveExcluded':True,'environment':'headless Chromium SwiftShader'},ensure_ascii=False,indent=2),encoding='utf-8')
        print('PASS real two-client memory write, season label, shared pin, filter and archive exclusion',flush=True)
    except Exception:
        for p,k in ((a,'a'),(b,'b')):
            try:p.screenshot(path=str(pair.OUT/f'soul-iii-failure-{k}.png'))
            except Exception:pass
        raise
    finally:
        for c in contexts:c.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8769','--log-level','warning'],cwd=pair.ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'world.db'),'GAME_ALLOWED_ORIGINS':''})
        try:
            for _ in range(150):
                try:urllib.request.urlopen(pair.URL+'/healthz',timeout=.3).close();break
                except Exception:time.sleep(.1)
            else:raise RuntimeError('server unavailable')
            with sync_playwright() as p:
                browser=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
                try:run(browser)
                finally:browser.close()
        finally:proc.terminate();proc.wait(timeout=10)

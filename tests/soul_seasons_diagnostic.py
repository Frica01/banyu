"""SOUL II fixture: pin only season_for_day inside isolated test server.
Real UI login, real WebSocket snapshots and Phaser, not a natural-clock test.
"""
import os,sys,time,tempfile,subprocess,urllib.request,json
from pathlib import Path
from playwright.sync_api import sync_playwright
import player_live_r15 as pair

SEASONS={'spring':'春','summer':'夏','autumn':'秋','winter':'冬'}
def run(browser):
    report=[]
    for season,label in SEASONS.items():
        with tempfile.TemporaryDirectory() as tmp:
            command="import os,atmosphere,uvicorn; atmosphere.season_for_day=lambda day:os.environ['SOUL_TEST_SEASON']; uvicorn.run('main:app',host='127.0.0.1',port=8769,log_level='warning')"
            proc=subprocess.Popen([sys.executable,'-c',command],cwd=pair.ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'world.db'),'GAME_ALLOWED_ORIGINS':'','SOUL_TEST_SEASON':season})
            contexts=[]
            try:
                for _ in range(150):
                    try:urllib.request.urlopen(pair.URL+'/healthz',timeout=.3).close();break
                    except Exception:time.sleep(.1)
                else:raise RuntimeError('server unavailable')
                for renderer,viewport in [('gpu',{'width':568,'height':300}),('canvas',{'width':900,'height':520})]:
                    c=browser.new_context(viewport=viewport,is_mobile=renderer=='gpu',has_touch=renderer=='gpu',reduced_motion='reduce')
                    contexts.append(c)
                    c.add_init_script("localStorage.setItem('banyu-quality476','economy');localStorage.setItem('banyu-render-mode-v40',"+json.dumps(renderer)+")")
                pages=[c.new_page() for c in contexts];states=[pair.observe(p) for p in pages]
                for i,p in enumerate(pages):pair.join(p,'四季验收'+str(i+1))
                for i,p in enumerate(pages):
                    p.bring_to_front()
                    pair.wait(p,lambda:len(pair.players(states[i]))==2 and (states[i]['latest'] or {}).get('atmosphere',{}).get('season')==season,'authoritative seasonal snapshot')
                    p.wait_for_function("(label)=>document.querySelector('#ambientClock').textContent.includes(label)",arg=label)
                    p.wait_for_timeout(500)
                    # The status is populated only by opening graphics settings.
                    # Use the actual UI handler as a diagnostic probe (not a touch test).
                    p.locator('#graphicsOpen').evaluate('el=>el.click()')
                    p.locator('#graphicsDialog').wait_for(state='visible')
                    p.wait_for_function("()=>document.querySelector('#graphicsStatus').textContent.includes('Phaser')&& !document.querySelector('#graphicsStatus').textContent.includes('初始化中')")
                    status=p.locator('#graphicsStatus').text_content()
                    p.locator('#graphicsDialog form button').click()
                    p.locator('#graphicsDialog').wait_for(state='hidden')
                    assert ('WebGL' if i==0 else 'Canvas') in status,status
                    assert not states[i]['errors'],states[i]['errors']
                    p.screenshot(path=str(pair.OUT/f'soul-ii-{season}-{i}.png'))
                    report.append({'season':season,'renderer':status,'viewport':p.viewport_size,'hud':p.locator('#ambientClock').inner_text(),'fixture':True})
            finally:
                for c in contexts:c.close()
                proc.terminate();proc.wait(timeout=10)
    (pair.OUT/'soul-ii-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS four season fixture, actual paired WebSocket login and eight rendered screenshots',flush=True)

if __name__=='__main__':
    with sync_playwright() as p:
        browser=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
        try:run(browser)
        finally:browser.close()

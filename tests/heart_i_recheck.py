"""HEART I: actual HTTP/WS + browser; isolated sealed-gift fixture, no production data."""
import os,sys,time,tempfile,subprocess,urllib.request,json
from pathlib import Path
from playwright.sync_api import sync_playwright
import player_live_r15 as pair
sys.path.insert(0,str(pair.ROOT))

def watch(page):
    state=pair.observe(page);welcomes=[]
    def receive(payload):
        try:m=json.loads(payload)
        except (ValueError,TypeError):return
        if m.get('type')=='welcome':welcomes.append(m.get('returning'))
    page.on('websocket',lambda ws:ws.on('framereceived',receive))
    page.add_init_script("""document.addEventListener('DOMContentLoaded',()=>{
      window.heartGreetings=[];
      const el=document.querySelector('#notice');
      if(el)new MutationObserver(()=>{if(!el.hidden&&el.textContent.startsWith('欢迎回来')&&window.heartGreetings.at(-1)!==el.textContent)window.heartGreetings.push(el.textContent);}).observe(el,{attributes:true,childList:true,characterData:true,subtree:true});
    });""")
    return state,welcomes

def run(browser):
    contexts=[browser.new_context(viewport={'width':568,'height':300},device_scale_factor=2,is_mobile=True,has_touch=True,reduced_motion='reduce'),browser.new_context(viewport={'width':900,'height':520},reduced_motion='reduce')]
    for c in contexts:c.add_init_script("localStorage.setItem('banyu-quality476','economy');localStorage.setItem('banyu-guide-seen','1')")
    a,b=[c.new_page() for c in contexts];(sa,wa),(sb,wb)=[watch(p) for p in (a,b)]
    try:
        pair.join(a,'归岛旅人甲');pair.join(b,'归岛旅人乙')
        pair.wait(a,lambda:len(pair.players(sa))==len(pair.players(sb))==2,'shared room')
        assert wa==[False] and wb==[False],(wa,wb)
        assert not a.evaluate('heartGreetings') and not b.evaluate('heartGreetings')
        assert not sa['latest']['homecoming']['gift'] and sb['latest']['homecoming']['gift']
        assert 'fixture-private-card' not in json.dumps(sb['latest'])
        # A deliberate fresh login, not the automatic reconnect path.
        pair.join(b,'归岛旅人乙')
        pair.wait(b,lambda:len(wb)==2 and len(pair.players(sb))==2,'return existing owner')
        assert wb==[False,True],wb
        assert b.evaluate('heartGreetings')==['欢迎回来，小屋有一份心意等你。']
        assert not b.locator('dialog[open]').count()
        b.locator('#todayR02').click()
        card=b.locator('#journeyList [data-idea=welcome]')
        assert '心意' in card.inner_text()
        card.get_by_role('button',name='看看').click()
        b.locator('#lifeDialog .home56-greeting').wait_for(state='visible')
        assert '心意' in b.locator('#lifeDialog .home56-greeting').inner_text()
        assert 'fixture-private-card' not in b.locator('#lifeDialog').inner_text()
        b.screenshot(path=str(pair.OUT/'heart-i-sealed-recap-desktop.png'))
        b.get_by_role('button',name='本次都看过了').click()
        pair.wait(b,lambda:not sb['latest']['homecoming']['pending'],'ack real pending')
        assert sb['latest']['homecoming']['gift']
        assert '心意' in b.locator('#todayR02').inner_text()
        b.locator('#lifeDialog .dialog-header-r11 button').click()
        b.locator('#todayR02').click()
        assert '心意' in card.inner_text()
        b.locator('#journeyDialog .dialog-header-r11 button').click()
        # First player returns on narrow landscape, no access to partner's sealed note.
        pair.join(a,'归岛旅人甲')
        pair.wait(a,lambda:len(wa)==2 and len(pair.players(sa))==2,'return first owner')
        assert wa==[False,True]
        assert not sa['latest']['homecoming']['gift']
        assert all('心意等你' not in v for v in a.evaluate('heartGreetings'))
        if not a.locator('#todayR02').is_visible():a.locator('#moreToggle').tap()
        a.locator('#todayR02').tap()
        a.screenshot(path=str(pair.OUT/'heart-i-today-landscape.png'))
        a.locator('#journeyDialog .dialog-header-r11 button').click()
        b.evaluate('window.heartGreetings=[]')
        contexts[1].set_offline(True)
        b.wait_for_function("!banyuDiagnostics().connection.connected",timeout=15000)
        contexts[1].set_offline(False);pair.ready(b)
        pair.wait(b,lambda:len(wb)==3 and len(pair.players(sb))==2,'automatic reconnect')
        assert wb[-1] is True and not b.evaluate('heartGreetings')
        assert sb['latest']['homecoming']['gift'] and not sb['latest']['homecoming']['pending']
        assert not sa['errors'] and not sb['errors'],(sa['errors'],sb['errors'])
        (pair.OUT/'heart-i-report.json').write_text(json.dumps({'fixture':'sealed gift and real pending seeded before login','environment':'headless Chromium SwiftShader','welcomeA':wa,'welcomeB':wb,'sealedGiftAfterAck':True,'noAutomaticGreeting':True,'privateBodyHidden':True},ensure_ascii=False,indent=2),encoding='utf-8')
        print('PASS actual first login, owner return, private sealed gift after ack, no greeting on auto reconnect',flush=True)
    except Exception:
        for p,k in ((a,'a'),(b,'b')):
            try:p.screenshot(path=str(pair.OUT/f'heart-i-failure-{k}.png'))
            except Exception:pass
        raise
    finally:
        for c in contexts:c.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';os.environ['GAME_DB']=str(db)
        import main,homecoming
        w=main.load(pair.CODE)
        room={'world':w,'players':{}}
        player={'id':0,'name':'归岛旅人甲','scene':'interior','x':650,'y':505}
        assert homecoming.handle(room,player,{'action':'leave','kind':'note','text':'fixture-private-card'},time.time())[0]
        main.save({'code':pair.CODE,'world':w})
        proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8769','--log-level','warning'],cwd=pair.ROOT,env={**os.environ,'GAME_ALLOWED_ORIGINS':''})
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

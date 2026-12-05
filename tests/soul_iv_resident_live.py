"""SOUL I: natural server clock, two real browsers and original NPC interaction.
No forced simulation time, state injection or production data.
"""
import os,sys,time,tempfile,subprocess,urllib.request,json,math
from pathlib import Path
from playwright.sync_api import sync_playwright
import player_live_r15 as pair
import mobile_live_r08 as mobile

ROOT=pair.ROOT
OUT=pair.OUT
def observe(page):
    state=pair.observe(page);samples={}
    def receive(payload):
        try:m=json.loads(payload)
        except (ValueError,TypeError):return
        if m.get('type')!='state':return
        ns=[n for n in m.get('atmosphere',{}).get('npcs',[]) if n.get('social')]
        if len(ns)==2 and all(n['social']['stage']=='chat' for n in ns):
            samples[m['now']]=ns
            if len(samples)>500:samples.pop(next(iter(samples)))
    page.on('websocket',lambda ws:ws.on('framereceived',receive))
    return state,samples

def navigate(page):
    page.bring_to_front()
    page.locator('#storyOpen').click()
    page.locator('#regionOpen').click()
    page.locator('[data-region-tab=residents]').click()
    page.locator('#regionContent .region-card').filter(has_text='铁匠阿岩').get_by_role('button',name='前往居民').click()
    page.wait_for_function("""()=>{const d=banyuDiagnostics();return d.player?.scene==='town'&&d.zoomAllowed&&!d.navigationRunning&&!d.arrivalPending}""",timeout=90000)
    for _ in range(2):
        button=page.locator('#zoomMinusR08')
        if button.is_visible() and not button.evaluate('el=>el.disabled'):button.click()

def screenshot_speech(page,label):
    page.bring_to_front()
    page.wait_for_function("""()=>banyuAmbientSpeech().some(b=>b.key.startsWith('ambient-speech-social-')&&b.readable&&b.text)&&banyuAmbientSpeech().length===1&&!document.querySelector('dialog[open]')""",timeout=340000)
    sample=page.evaluate('banyuAmbientSpeech()')
    page.screenshot(path=str(OUT/f'soul-i-chat-{label}.png'))
    return sample

def run(browser):
    contexts=[browser.new_context(viewport={'width':568,'height':300},device_scale_factor=2,is_mobile=True,has_touch=True,reduced_motion='reduce'),browser.new_context(viewport={'width':900,'height':520},reduced_motion='reduce')]
    for c in contexts:c.add_init_script("localStorage.setItem('banyu-quality476','economy')")
    a,b=[c.new_page() for c in contexts];(sa,ca),(sb,cb)=[observe(p) for p in (a,b)]
    try:
        pair.join(a,'会面验收甲');pair.join(b,'会面验收乙')
        navigate(a);navigate(b)
        shots=[screenshot_speech(a,'landscape'),screenshot_speech(b,'desktop')]
        # Shared server broadcasts use identical timestamps and positions, not client RNG.
        common=set(ca)&set(cb)
        assert common,'no shared chat sample'
        assert all(ca[t]==cb[t] for t in common),'resident state differs across clients'
        for t in common:
            ns=ca[t]
            assert math.dist(*[(n['x'],n['y']) for n in ns])>=56-1e-8
            assert sum(n['social']['speaking'] for n in ns)<=1
        a.bring_to_front()
        mobile.tap_world(a,'smith','npc')
        a.locator('#npcDialog').wait_for(state='visible',timeout=30000)
        # Name and occupation are separate DOM fields; wait for the actual server response.
        a.wait_for_function("""()=>document.querySelector('#npcDialog').open&&document.querySelector('#npcTitle').textContent.startsWith('铁匠')&&document.querySelector('#npcLine').getAttribute('aria-label')!=='正在等待居民回应'""",timeout=5000)
        assert '阿岩' in a.locator('#npcName').inner_text()
        before=sa['latest']['memory60']['revision']
        line=a.locator('#npcLine').get_attribute('aria-label')
        story=a.get_by_role('button',name='听一段岛上小事',exact=True)
        story.click()
        anecdote=a.locator('#npcLine').get_attribute('aria-label')
        assert anecdote and anecdote!=line
        a.screenshot(path=str(OUT/'soul-iv-anecdote-landscape.png'))
        a.locator('#npcBack').click()
        assert a.locator('#npcLine').get_attribute('aria-label')==line
        story.click()
        assert a.locator('#npcLine').get_attribute('aria-label')==anecdote
        a.locator('#npcBack').click()
        assert a.get_by_role('button',name='聊聊自然与生活',exact=True).is_visible()
        a.wait_for_timeout(500)
        assert sa['latest']['memory60']['revision']==before
        assert sb['latest']['memory60']['revision']==before
        print('PASS optional anecdote, repeat, back, no memory write',flush=True)
        a.screenshot(path=str(OUT/'soul-i-dialogue-landscape.png'))
        assert not sa['errors'] and not sb['errors'],(sa['errors'],sb['errors'])
        report={'fixture':False,'environment':'headless Chromium SwiftShader','sharedSamples':len(common),'speech':shots,'samples':[{'now':t,'npcs':ca[t]} for t in sorted(common)[::max(1,len(common)//20)]]}
        (OUT/'soul-i-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        print('PASS real resident meeting, shared server samples, readable bubbles and native touch',len(common),flush=True)
    except Exception:
        for p,label in ((a,'landscape'),(b,'desktop')):
            try:p.screenshot(path=str(OUT/f'soul-i-failure-{label}.png'))
            except Exception:pass
        raise
    finally:
        for c in contexts:c.close()

if __name__=='__main__':
    # The shared helpers use distinct URLs; bind mobile input helpers to this same server.
    mobile.URL=pair.URL
    with tempfile.TemporaryDirectory() as tmp:
        proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8769','--log-level','warning'],cwd=ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'world.db'),'GAME_ALLOWED_ORIGINS':''})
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

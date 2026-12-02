"""R15: two independent browser storage contexts, real Uvicorn and actual UI input.
No direct mutation of game state. Isolated temporary SQLite, no production access.
"""
import os,sys,time,tempfile,subprocess,urllib.request,json,math
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'screenshots'/'v64rebirth';OUT.mkdir(parents=True,exist_ok=True)
URL='http://127.0.0.1:8769'
CODE='PAIR15'
def observe(page):
    state={'latest':None,'slot':None,'welcomes':0,'errors':[]}
    def received(payload):
        try:m=json.loads(payload)
        except (ValueError,TypeError):return
        if m.get('type')=='welcome':
            state['slot']=m['id'];state['welcomes']+=1
        elif m.get('type')=='state':state['latest']=m
    page.on('websocket',lambda ws:ws.on('framereceived',received))
    page.on('pageerror',lambda e:state['errors'].append(str(e)))
    return state
def wait(page,condition,description,seconds=45):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if condition():return
        page.wait_for_timeout(100)
    raise AssertionError(description)
def players(s):return (s['latest'] or {}).get('players',[])
def actor(s,slot):return next((p for p in players(s) if p['id']==slot),None)
def xy(s,slot):
    a=actor(s,slot)
    return (a['x'],a['y']) if a else None
def ready(page):
    page.wait_for_function("banyuDiagnostics().ready&&banyuDiagnostics().connection.connected&&banyuDiagnostics().zoomAllowed&&banyuDiagnostics().cameraZoom>0",timeout=90000)
def join(page,name):
    page.goto(URL,wait_until='domcontentloaded')
    page.wait_for_function("window.banyuDiagnostics?.().build==='bugfix15'")
    page.locator('#duoMode').click();page.locator('#name').fill(name);page.locator('#room').fill(CODE);page.locator('#join').click()
    ready(page)
    if page.locator('#guideClose').is_visible():page.locator('#guideClose').click()
def move(page,own,peer,slot):
    start=xy(own,slot);assert start
    for key in ['d','s','a','w']:
        page.bring_to_front()
        page.keyboard.down(key)
        try:page.wait_for_timeout(850)
        finally:page.keyboard.up(key)
        page.wait_for_timeout(250)
        current=xy(own,slot)
        if current and math.dist(start,current)>8:break
    else:raise AssertionError('real keyboard movement did not change authoritative position')
    wait(page,lambda:xy(peer,slot) is not None and math.dist(start,xy(peer,slot))>8,'partner did not observe movement')
    return round(math.dist(start,xy(own,slot)),2)
def run(browser):
    # Explicit economy mode keeps two simultaneous software GPU contexts manageable.
    contexts=[browser.new_context(viewport={'width':900,'height':520},reduced_motion='reduce') for _ in range(2)]
    for c in contexts:c.add_init_script("localStorage.setItem('banyu-quality476','economy')")
    a,b=[c.new_page() for c in contexts];sa,sb=observe(a),observe(b)
    try:
        join(a,'海边散步的旅人甲');assert sa['slot']==0
        join(b,'一起看风景的旅人乙');assert sb['slot']==1
        wait(a,lambda:len(players(sa))==len(players(sb))==2,'both clients must see both players')
        assert a.locator('#storyTrackAction').inner_text()=='记录'
        a.locator('#storyTrackAction').click()
        wait(a,lambda:(sa['latest'] or {}).get('story_rebirth',{}).get('done')==1 and (sb['latest'] or {}).get('story_rebirth',{}).get('done')==1,'shared story progress not replicated')
        assert (sa['latest'] or {})['world']['coins']==3
        a.screenshot(path=str(OUT/'rebirth-final-shared-a.png'));b.screenshot(path=str(OUT/'rebirth-final-shared-b.png'))
        for page in (a,b):
            page.wait_for_function("window.banyuNameplates?.().length===2",timeout=30000)
            plates=page.evaluate('banyuNameplates()')
            x,y=plates
            assert x['right']<=y['left']+.5 or y['right']<=x['left']+.5 or x['bottom']<=y['top']+.5 or y['bottom']<=x['top']+.5,plates
        a.screenshot(path=str(OUT/'pair-r15-nearby-a.png'));b.screenshot(path=str(OUT/'pair-r15-nearby-b.png'))
        moved_a=move(a,sa,sb,0);moved_b=move(b,sb,sa,1)
        # Read real authoritative state through WebSocket observations, not app internals.
        assert {p['id'] for p in players(sa)}=={0,1}
        a.screenshot(path=str(OUT/'pair-r15-a.png'));b.screenshot(path=str(OUT/'pair-r15-b.png'))
        before=xy(sa,0);welcome_count=sa['welcomes']
        contexts[0].set_offline(True)
        a.wait_for_function("!banyuDiagnostics().connection.connected",timeout=15000)
        wait(b,lambda:len(players(sb))==1,'peer must observe disconnect')
        contexts[0].set_offline(False)
        ready(a)
        wait(a,lambda:sa['welcomes']>welcome_count and len(players(sa))==len(players(sb))==2,'same room did not recover both players')
        assert sa['slot']==0 and sb['slot']==1
        assert math.dist(before,xy(sa,0))<35,'position did not recover within safe tolerance'
        # Return through actual UI and rejoin, preserving the original owner.
        if not a.locator('#returnLobby').is_visible():a.locator('#moreToggle').click()
        a.locator('#returnLobby').click()
        a.wait_for_function("!banyuDiagnostics().renderRunning&&!banyuDiagnostics().connection.connected")
        wait(b,lambda:len(players(sb))==1,'peer did not observe return to lobby')
        a.locator('#join').click();ready(a)
        wait(a,lambda:len(players(sa))==len(players(sb))==2,'rejoin did not recover both players')
        assert sa['slot']==0
        # 120s concurrent idle smoke; not a device thermal or long-run benchmark.
        samples=[]
        for i in range(9):
            if i:a.wait_for_timeout(15000)
            row=[p.evaluate('({perf:banyuPerformance(),connection:banyuDiagnostics().connection,heap:performance.memory?.usedJSHeapSize??null})') for p in [a,b]]
            assert all(v['connection']['connected'] and v['perf'] and v['perf']['samples']>0 for v in row),row
            assert len(players(sa))==len(players(sb))==2
            samples.append(row)
        perf=[v['perf'] for v in samples[-1]]
        for first,last in zip(samples[0],samples[-1]):
            assert last['connection']['reconnects']==first['connection']['reconnects']
            assert last['perf']['textureRGBABytes']<=first['perf']['textureRGBABytes']+64*1024*1024
            assert last['perf']['textureSources']<=first['perf']['textureSources']+32
        assert all(p and p['samples']>0 and p['battleSheets']==0 for p in perf)
        assert not sa['errors'] and not sb['errors'],(sa['errors'],sb['errors'])
        (OUT/'pair-r15-report.json').write_text(json.dumps({'fixture':False,'environment':'headless Chromium / SwiftShader requested','quality':'economy','observationMs':120000,'samples':samples,'movementDistances':[moved_a,moved_b],'slots':[sa['slot'],sb['slot']],'reconnects':a.evaluate('banyuDiagnostics().connection.reconnects'),'performance':perf},indent=2),encoding='utf-8')
        print('PASS two independent browsers: join, movement replication, offline/online, owner and position recovery, lobby return and rejoin',flush=True)
    finally:
        for c in contexts:c.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8769','--log-level','warning'],cwd=ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'world.db'),'GAME_ALLOWED_ORIGINS':''})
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

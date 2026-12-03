"""Real HTTP/WS, native browser history traversal, touch viewports and capability fallback.
UA/viewport/permission simulation is not a real WeChat WebView or native IME test.
"""
import os,sys,time,tempfile,subprocess,urllib.request,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'screenshots'/'v64rebirth';OUT.mkdir(parents=True,exist_ok=True)
URL='http://127.0.0.1:8771'
UA='Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36 MicroMessenger/8.0.60'

def context(browser,w,h,deny=False,native=False):
    c=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=2,is_mobile=True,has_touch=True,user_agent=UA.replace('MicroMessenger/8.0.60','BanyuAndroid/1') if native else UA,reduced_motion='reduce')
    if deny:
        # Only capability rejection is injected; real app state/history/WS remain untouched.
        c.add_init_script("Object.defineProperty(Document.prototype,'fullscreenEnabled',{configurable:true,get:()=>false});Object.defineProperty(Document.prototype,'webkitFullscreenEnabled',{configurable:true,get:()=>false});")
    return c

def snap(p,name):
    p.screenshot(path=str(OUT/f'immersive-{name}.png'),scale='css')

def ready(p):
    p.wait_for_function("banyuDiagnostics().ready&&banyuDiagnostics().connection.connected&&banyuDiagnostics().zoomAllowed",timeout=90000)
    if p.locator('#guideClose').is_visible():p.locator('#guideClose').click()

def back(p,expected):
    before=p.evaluate('banyuImmersiveDiagnostics().backCount')
    native=p.evaluate("banyuImmersiveDiagnostics().mode==='android-shell'")
    if native:assert p.evaluate("window.banyuAndroidBack()") is True
    else:p.go_back(wait_until='commit',timeout=15000)
    p.wait_for_function("n=>banyuImmersiveDiagnostics().backCount>n",arg=before,timeout=15000)
    d=p.evaluate('banyuImmersiveDiagnostics()')
    assert d['lastBack']==expected,(expected,d)
    assert d['guard']==(None if native else 'guard'),d

def login(p,name,room=None):
    p.locator('#duoMode' if room else '#soloMode').click()
    p.locator('#name').fill(name)
    if room:p.locator('#room').fill(room)
    p.locator('#join').click()
    ready(p)

def battle(p):
    if not p.locator('#menuBody').is_visible():p.locator('#menu').click()
    p.locator('[data-mode="dungeon"]').click()

def fighting(p):
    p.wait_for_function("document.querySelector('#battle').dataset.phase==='playing'&&!document.querySelector('#battle').hidden&&document.querySelector('#sceneLoading64').hidden&&!document.querySelector('[data-act=attack]').disabled",timeout=90000)

def confirm(p):
    p.locator('#actionDialog').wait_for(state='visible')
    p.locator('#actionConfirm').click()

def observe_leaves(p):
    sent=[]
    def on_frame(payload):
        try:m=json.loads(payload)
        except (ValueError,TypeError):return
        if m.get('type')=='combat_leave':sent.append(m['type'])
    p.on('websocket',lambda ws:ws.on('framesent',on_frame))
    return sent

def wait_leave(p,sent,n):
    deadline=time.monotonic()+5
    while len(sent)<n and time.monotonic()<deadline:p.wait_for_timeout(50)
    assert len(sent)==n,('combat_leave outbound count',n,len(sent),p.evaluate('banyuImmersiveDiagnostics()'))
    print('PASS exactly one real combat_leave frame per confirmation:',n,flush=True)

def solo(browser,label,w,h,deny,native=False):
    c=context(browser,w,h,deny,native);p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    sent=observe_leaves(p)
    try:
        p.goto(URL+'/healthz');p.goto(URL,wait_until='domcontentloaded')
        p.wait_for_function("typeof banyuImmersiveDiagnostics==='function'")
        if native:assert p.evaluate("typeof window.banyuAndroidBack==='function'")
        else:assert p.evaluate("document.documentElement.classList.contains('wechat-android')")
        # Actual local APK download (no simulated server response); verify against its published manifest.
        apk=p.locator('#androidDownload')
        fallback=p.locator('#androidDownloadFallback');hint=p.locator('#androidDownloadHint')
        if native:assert not apk.is_visible() and not fallback.is_visible() and not hint.is_visible() and not p.locator('#androidDownloadDialog').is_visible()
        else:
            assert apk.is_visible() and apk.get_attribute('aria-controls')=='androidDownloadDialog'
            assert fallback.is_visible() and fallback.get_attribute('href')=='https://github.com/Frica01/banyu/raw/refs/heads/main/downloads/BANYU.apk'
            assert fallback.get_attribute('target')=='_blank' and 'noopener' in fallback.get_attribute('rel').split()
            assert hint.is_visible() and '在浏览器打开' in hint.inner_text()
            p.wait_for_function("""()=>{const e=document.querySelector('#androidDownloadFallback'),r=e.getBoundingClientRect(),a=document.querySelector('#androidDownload').getBoundingClientRect(),j=document.querySelector('#join').getBoundingClientRect();const separate=b=>r.right<=b.left||b.right<=r.left||r.bottom<=b.top||b.bottom<=r.top;return r.width>=44&&r.height>=44&&r.x>=-1&&r.y>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))&&separate(a)&&separate(j)}""",timeout=15000)
            print('PASS manual fallback target and WeChat guidance (UA proxy, not public download)',label,flush=True)
            p.wait_for_function("""()=>{const e=document.querySelector('#androidDownload'),r=e.getBoundingClientRect(),j=document.querySelector('#join').getBoundingClientRect();return r.width>=44&&r.height>=44&&r.x>=-1&&r.y>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))&&(r.right<=j.left||j.right<=r.left||r.bottom<=j.top||j.bottom<=r.top)}""",timeout=15000)
            snap(p,label+'-apk-login')
            dialog=p.locator('#androidDownloadDialog');status=p.locator('#androidDownloadStatus')
            link=p.locator('#androidDownloadLink');backup=p.locator('#androidDownloadBackup')
            retry=p.locator('#androidDownloadRetry');close=p.locator('#androidDownloadClose')
            assert link.get_attribute('href')=='/downloads/BANYU.apk'
            assert backup.get_attribute('href')==fallback.get_attribute('href')
            assert backup.get_attribute('target')=='_blank' and 'noopener' in backup.get_attribute('rel').split()
            # Mock only the error responses; real HEAD and GET below still use Uvicorn.
            if label=='landscape':
                cases=[(404,{},'HTTP 404'),(503,{},'HTTP 503'),
                       (200,{'content-type':'text/html','content-length':'123'},'Content-Type'),
                       (200,{'content-type':'application/vnd.android.package-archive','content-length':'0'},'Content-Length'),
                       (307,{'location':'/downloads/android-update.json'},'跳转')]
                for code,headers,reason in cases:
                    def fail(route):
                        assert route.request.method=='HEAD'
                        route.fulfill(status=code,headers=headers)
                    p.route('**/downloads/BANYU.apk',fail)
                    apk.click()
                    p.wait_for_function("document.querySelector('#androidDownloadStatus').dataset.state==='error'")
                    assert reason in status.inner_text() and not link.is_visible() and retry.is_visible() and backup.is_visible()
                    if code==404:snap(p,label+'-apk-error')
                    close.click();dialog.wait_for(state='hidden')
                    p.unroute('**/downloads/BANYU.apk',fail)
                def network_fail(route):
                    assert route.request.method=='HEAD'
                    route.abort('failed')
                p.route('**/downloads/BANYU.apk',network_fail)
                apk.click();p.wait_for_function("document.querySelector('#androidDownloadStatus').dataset.state==='error'")
                assert '网络请求失败' in status.inner_text() and not link.is_visible() and backup.is_visible()
                p.unroute('**/downloads/BANYU.apk',network_fail)
                trigger=retry
                print('PASS simulated HTTP, MIME, size, redirect and network errors; backup and retry',flush=True)
            else:trigger=apk
            with p.expect_response(lambda r:r.url==URL+'/downloads/BANYU.apk' and r.request.method=='HEAD',timeout=15000) as head:
                trigger.click()
            assert head.value.status==200 and head.value.headers['content-type']=='application/vnd.android.package-archive'
            p.wait_for_function("document.querySelector('#androidDownloadStatus').dataset.state==='ready'")
            assert link.is_visible() and not retry.is_visible() and 'MB' in status.inner_text()
            p.wait_for_function("""()=>{const d=document.querySelector('#androidDownloadDialog').getBoundingClientRect();const fits=r=>r.left>=-1&&r.top>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1;return fits(d)&&['#androidDownloadLink','#androidDownloadBackup','#androidDownloadClose'].every(s=>{const e=document.querySelector(s),r=e.getBoundingClientRect();return fits(r)&&r.width>=34&&r.height>=34&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))})}""")
            snap(p,label+'-apk-ready')
            with p.expect_download(timeout=15000) as d:link.click()
            close.click();dialog.wait_for(state='hidden')
            assert not link.is_visible() and not retry.is_visible()
            download=d.value
            assert download.suggested_filename=='BANYU.apk'
            m=json.loads(urllib.request.urlopen(URL+'/downloads/android-update.json',timeout=5).read())
            data=Path(download.path()).read_bytes()
            assert len(data)==m['size']==int(head.value.headers['content-length']) and hashlib.sha256(data).hexdigest()==m['sha256']
            assert p.locator('#lobby').is_visible() and not p.evaluate('banyuDiagnostics().connection.connected')
            assert not p.evaluate('banyuImmersiveDiagnostics().fullscreen')
            print('PASS actual local APK download, viewport hit target, unchanged login',label,flush=True)
        p.locator('#name').click();p.locator('#name').fill('沉浸验收')
        p.wait_for_function("banyuImmersiveDiagnostics().editing&&banyuImmersiveDiagnostics().guard===null" if native else "banyuImmersiveDiagnostics().editing&&banyuImmersiveDiagnostics().guard==='guard'")
        # Shrinking the emulated viewport is an IME geometry proxy, not a native IME.
        if h>w or native:
            p.set_viewport_size({'width':w,'height':h-120})
            p.wait_for_function("banyuImmersiveDiagnostics().keyboardRaised&&!banyuImmersiveDiagnostics().rotated" if native else "banyuImmersiveDiagnostics().keyboardRaised&&banyuImmersiveDiagnostics().rotated")
            snap(p,label+'-keyboard-proxy')
        back(p,'keyboard')
        assert p.locator('#name').input_value()=='沉浸验收'
        assert not p.evaluate('banyuImmersiveDiagnostics().editing')
        p.set_viewport_size({'width':w,'height':h})
        login(p,'沉浸验收')
        p.wait_for_function("banyuImmersiveDiagnostics().fullscreenAttempt!=='pending'",timeout=15000)
        d=p.evaluate('banyuImmersiveDiagnostics()')
        if native:assert d['mode']=='android-shell' and not d['rotated'] and d['guard'] is None,d
        elif deny:assert d['mode']=='web-viewport' and not d['fullscreen'] and d['fullscreenAttempt']=='unsupported',d
        assert d['fullscreen']==(d['mode']=='native-fullscreen'),d
        snap(p,label+'-home')
        p.locator('#worldMap').click()
        back(p,'dialog');assert not p.locator('#mapDialog').is_visible()
        p.locator('#moreToggle').click()
        back(p,'menu');assert p.locator('#moreToggle').get_attribute('aria-expanded')=='false'
        p.locator('#worldMap').click()
        p.locator('#worldChart [aria-label="神秘森林"]').click();p.locator('#atlasAuto').click()
        p.wait_for_function("banyuDiagnostics().player?.scene==='forest'&&banyuDiagnostics().zoomAllowed",timeout=90000)
        back(p,'home-route')
        p.wait_for_function("banyuDiagnostics().player?.scene==='home'&&banyuDiagnostics().zoomAllowed",timeout=90000)
        battle(p);fighting(p)
        back(p,'expedition');snap(p,label+'-battle-confirm')
        back(p,'dialog');assert not p.locator('#actionDialog').is_visible()
        fighting(p)
        assert len(sent)==0,('cancel sent combat_leave',sent)
        back(p,'expedition');confirm(p)
        wait_leave(p,sent,1)
        p.wait_for_function("banyuDiagnostics().player?.scene==='home'&&banyuDiagnostics().zoomAllowed",timeout=45000)
        back(p,'lobby-confirm');snap(p,label+'-logout-confirm')
        confirm(p)
        p.locator('#lobby').wait_for(state='visible')
        p.wait_for_function("!banyuDiagnostics().connection.connected&&!banyuDiagnostics().renderRunning")
        # Return to the same solo identity before testing actual exit.
        token=p.evaluate("localStorage.getItem('banyu-solo-room-v1')")
        assert token
        p.locator('#join').click();ready(p)
        assert p.evaluate("localStorage.getItem('banyu-solo-room-v1')")==token
        back(p,'lobby-confirm');confirm(p);p.locator('#lobby').wait_for(state='visible')
        if native:
            assert p.evaluate("window.banyuAndroidBack()") is False
            assert p.evaluate("banyuImmersiveDiagnostics().lastBack==='exit'&&banyuImmersiveDiagnostics().guard===null")
        else:
            p.go_back(wait_until='commit',timeout=15000)
            p.wait_for_url('**/healthz',timeout=15000)
        assert not errors,errors
        print('PASS native history keyboard, dialog, menu, forest route, solo combat, logout/rejoin and login exit',label,d,flush=True)
    except Exception:
        print('FAIL solo state',label,p.evaluate('({immersive:banyuImmersiveDiagnostics(),game:banyuDiagnostics(),battle:document.querySelector(\"#battle\").dataset.phase,notice:document.querySelector(\"#notice\").textContent})'), 'combat_leave sent',len(sent),flush=True)
        snap(p,label+'-failure');raise
    finally:c.close()

def duo(browser,native=False):
    label='android-duo' if native else 'duo'
    code='ANDROIDD31' if native else 'IMMERSE31'
    ca=context(browser,568,300,True,native);cb=context(browser,568 if native else 320,300 if native else 568,True,native)
    a,b=ca.new_page(),cb.new_page();errors=[]
    for p in (a,b):p.on('pageerror',lambda e:errors.append(str(e)));p.goto(URL,wait_until='domcontentloaded')
    try:
        login(a,'沉浸甲',code);login(b,'沉浸乙',code)
        a.wait_for_function("banyuNameplates().length===2",timeout=30000)
        battle(a)
        b.locator('#inviteAccept').click()
        a.locator('#inviteReady').click();b.locator('#inviteReady').click()
        fighting(a);fighting(b)
        back(a,'expedition');confirm(a)
        b.locator('#inviteReject').wait_for(state='visible')
        back(b,'invite')
        for p in (a,b):p.locator('#inviteDialog').wait_for(state='hidden');fighting(p)
        back(a,'expedition');confirm(a)
        b.locator('#inviteAccept').wait_for(state='visible')
        # The non-modal invitation must fit the actual physical viewport after CSS rotation.
        # Check the whole dialog, title, message and both response targets, not just visibility.
        b.wait_for_function("""()=>{
          const d=document.querySelector('#inviteDialog'),v=d.getBoundingClientRect();
          const fits=r=>r.width>0&&r.height>0&&r.left>=-1&&r.top>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1;
          return fits(v)&&['#inviteTitle','#inviteText','#inviteAccept','#inviteReject'].every(s=>{
            const e=document.querySelector(s),r=e.getBoundingClientRect();
            return fits(r)&&r.left>=v.left-1&&r.top>=v.top-1&&r.right<=v.right+1&&r.bottom<=v.bottom+1&&(!e.matches('button')||e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)));
          });
        }""",timeout=10000)
        snap(b,label+'-leave-invite')
        b.locator('#inviteAccept').click()
        for p in (a,b):p.wait_for_function("banyuDiagnostics().player?.scene==='home'&&banyuDiagnostics().zoomAllowed",timeout=45000)
        back(a,'lobby-confirm');confirm(a);a.locator('#lobby').wait_for(state='visible')
        assert b.evaluate("banyuDiagnostics().connection.connected&&banyuDiagnostics().player.scene==='home'")
        a.locator('#join').click();ready(a)
        a.wait_for_function("banyuNameplates().length===2",timeout=30000)
        assert not errors,errors
        print('PASS duo native back preserves invite reject/accept, partner connection and rejoin',flush=True)
    except Exception:
        snap(a,label+'-failure-a');snap(b,label+'-failure-b');raise
    finally:ca.close();cb.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8771','--log-level','warning'],cwd=ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'world.db'),'GAME_ALLOWED_ORIGINS':''})
        try:
            for _ in range(100):
                try:urllib.request.urlopen(URL+'/healthz',timeout=.3).close();break
                except Exception:time.sleep(.1)
            else:raise RuntimeError('server unavailable')
            with sync_playwright() as pw:
                browser=pw.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
                try:
                    solo(browser,'landscape',568,300,False)
                    solo(browser,'virtual',320,568,True)
                    duo(browser)
                    solo(browser,'android',568,300,True,True)
                    duo(browser,True)
                finally:browser.close()
        finally:proc.terminate();proc.wait(timeout=10)

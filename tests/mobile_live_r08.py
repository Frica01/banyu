"""Real server, real ES modules, real browser input. No synthetic application snapshot."""
import os,sys,time,tempfile,subprocess,urllib.request,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'screenshots'/'v64rebirth';OUT.mkdir(parents=True,exist_ok=True)
URL='http://127.0.0.1:8768'
def fit(page):
    page.wait_for_function("window.banyuDiagnostics?.().build==='bugfix15'")
    return page.evaluate("""()=>{const l=document.querySelector('#lobby'),r=l.getBoundingClientRect(),v=visualViewport;
      const keys=['#name','#join','#soloMode','#duoMode',...document.querySelector('#duoFields').hidden?[]:['#room','#random']];
      return {fit:l.scrollHeight<=l.clientHeight+1&&l.scrollWidth<=l.clientWidth+1&&keys.every(k=>{const b=document.querySelector(k).getBoundingClientRect();return b.width>0&&b.height>0&&b.left>=r.left-1&&b.right<=r.right+1&&b.top>=r.top-1&&b.bottom<=r.bottom+1&&b.right<=v.width+1&&b.bottom<=v.height+1}),layout:[l.clientWidth,l.clientHeight],visible:[v.width,v.height]};}""")
def wait_zoom(page,original):
    page.wait_for_function("banyuDiagnostics().zoom>1.1&&banyuDiagnostics().cameraZoom>"+str(original*1.08),timeout=20000)
def run(browser,label,w,h,touch):
    page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=2 if touch else 1,is_mobile=touch,has_touch=touch,reduced_motion='reduce')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    try:
        response=page.goto(URL,wait_until='domcontentloaded');assert 'no-cache' in response.headers.get('cache-control','')
        page.wait_for_function("window.banyuDiagnostics?.().build==='bugfix15'")
        assert page.locator('#buildR08').inner_text()=='验收版本 R15'
        if touch:
            for mode in ['duo','solo']:
                page.locator('#'+mode+'Mode').click();result=fit(page);assert result['fit'],(label,mode,result);page.screenshot(path=str(OUT/f'live-r08-{label}-{mode}.png'))
        page.locator('#soloMode').click();page.locator('#name').fill('测试旅人');page.locator('#join').click()
        page.wait_for_function("banyuDiagnostics().ready&&banyuDiagnostics().zoomAllowed&&banyuDiagnostics().cameraZoom>0",timeout=60000)
        original=page.evaluate("banyuDiagnostics().cameraZoom")
        page.locator('#worldMap').click()
        assert page.locator('#mapCloseR09').is_visible()
        close=page.locator('#mapCloseR09').bounding_box()
        assert close['x']>=0 and close['y']>=0 and close['x']+close['width']<=page.viewport_size['width']+1 and close['y']+close['height']<=page.viewport_size['height']+1,(label,close)
        scroll=page.locator('#mapScrollR09')
        assert scroll.evaluate("el=>el.scrollHeight>el.clientHeight")
        if touch:
            r=scroll.bounding_box();cx=r['x']+r['width']/2;cy=r['y']+r['height']/2
            rotated=page.evaluate("banyuDiagnostics().rotated")
            dx,dy=(min(70,r['width']*.3),0) if rotated else (0,-min(70,r['height']*.3))
            cdp=page.context.new_cdp_session(page)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':cx,'y':cy,'id':7}]})
            for i in range(1,6):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':cx+dx*i/5,'y':cy+dy*i/5,'id':7}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            page.wait_for_function("document.querySelector('#mapScrollR09').scrollTop>0",timeout=10000)
        else:
            scroll.hover();page.mouse.wheel(0,300);page.wait_for_function("document.querySelector('#mapScrollR09').scrollTop>0")
        page.locator('#mapCloseR09').click();assert not page.locator('#mapDialog').is_visible()
        page.wait_for_function("banyuDiagnostics().zoomAllowed")
        page.locator('#zoomPlusR08').click();wait_zoom(page,original)
        page.locator('#zoomResetR07').click();page.wait_for_function("banyuDiagnostics().zoom===1")
        # The R11 failure trace showed the first native contact hitting the
        # tutorial guideMap button. Dismiss the optional guide through its real
        # control before testing the unobstructed scene gesture; do not relax
        # the production rejection of button touches.
        if page.locator('#guideClose').is_visible():page.locator('#guideClose').click()
        page.wait_for_function("document.querySelector('#guide').hidden")
        page.wait_for_timeout(250)
        # Locate two visible scene points via real hit testing, excluding HUD controls.
        points=page.evaluate("""()=>{let out=[];for(let y=innerHeight*.25;y<innerHeight*.75;y+=20)for(let x=innerWidth*.2;x<innerWidth*.8;x+=20){const el=document.elementFromPoint(x,y);if(el?.closest('#world')&&!el.closest('button,dialog'))out.push([x,y]);}return out;}""")
        assert points,(label,'no real world hit target')
        if touch:
            # Select a pair with both initial and final positions actually hitting the canvas.
            pair=page.evaluate("""()=>{const hit=(x,y)=>!!document.elementFromPoint(x,y)?.closest('#world');for(let y=innerHeight*.3;y<innerHeight*.7;y+=10)for(let x=innerWidth*.3;x<innerWidth*.7;x+=10){for(const [dx,dy] of [[50,0],[0,50],[30,30]])if([.5,1].every(k=>hit(x-dx*k,y-dy*k)&&hit(x+dx*k,y+dy*k)))return [[x-dx,y-dy],[x+dx,y+dy]];}return null;}""")
            assert pair,(label,'no unobstructed pinch corridor')
            a,b=pair
            # Start close together, move outward to two known unobstructed world points.
            mid=[(a[0]+b[0])/2,(a[1]+b[1])/2]
            def point(p,i,f):return {'x':mid[0]+(p[0]-mid[0])*f,'y':mid[1]+(p[1]-mid[1])*f,'id':i}
            cdp=page.context.new_cdp_session(page)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[point(a,1,.5)]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[point(a,1,.5),point(b,2,.5)]})
            for factor in [.6,.7,.8,.9,1]:cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[point(a,1,factor),point(b,2,factor)]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        else:
            x,y=points[len(points)//2];page.mouse.move(x,y);page.mouse.wheel(0,-220)
        try:wait_zoom(page,original)
        except Exception:
            print('INPUT DIAGNOSTICS',label,json.dumps(page.evaluate('banyuDiagnostics()'),ensure_ascii=False),flush=True)
            page.screenshot(path=str(OUT/f'failed-r10-zoom-{label}.png'));raise
        assert page.evaluate('!!banyuDiagnostics().anchor');page.screenshot(path=str(OUT/f'live-r08-zoom-{label}.png'))
        page.locator('#zoomResetR07').click();page.wait_for_function("banyuDiagnostics().zoom===1&&banyuDiagnostics().anchor===null")
        # Reopen ordinary UI and verify visible return, no keyboard movement
        # through a modal, and no stale zoom state after returning to lobby.
        if not page.locator('#bag').is_visible():page.locator('#menu').click()
        page.locator('#bag').click()
        close=page.locator('#modal .dialog-close-r10 button')
        assert close.is_visible()
        b=close.bounding_box()
        assert b['x']>=0 and b['y']>=0 and b['x']+b['width']<=page.viewport_size['width']+1 and b['y']+b['height']<=page.viewport_size['height']+1,(label,b)
        page.keyboard.down('w');page.keyboard.up('w')
        bag_scroll=page.locator('#modal .dialog-scroll-r11')
        if bag_scroll.evaluate('el=>el.scrollHeight>el.clientHeight+8'):
            if touch:
                r=bag_scroll.bounding_box();cx=r['x']+r['width']/2;cy=r['y']+r['height']/2
                rotated=page.evaluate("banyuDiagnostics().rotated")
                dx,dy=(min(65,r['width']*.3),0) if rotated else (0,-min(65,r['height']*.3))
                cdp=page.context.new_cdp_session(page)
                cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':cx,'y':cy,'id':9}]})
                for i in range(1,6):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':cx+dx*i/5,'y':cy+dy*i/5,'id':9}]})
                cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            else:
                bag_scroll.hover();page.mouse.wheel(0,250)
            page.wait_for_function("document.querySelector('#modal .dialog-scroll-r11').scrollTop>0",timeout=10000)
            assert close.is_visible()
        close.click();assert not page.locator('#modal').is_visible()
        # Check each ordinary modal's geometry without invoking game actions.
        # These are layout probes; the real backpack/map entry above is separate.
        for dialog_id in ['bikeDialog','dateDialog','lifeDialog','collectionDialog','memory60Dialog','memoryDialog','mailDialog','wardrobeDialog','graphicsDialog','journeyDialog','npcDialog']:
            d=page.locator('#'+dialog_id);d.evaluate('el=>el.showModal()')
            try:
                bar=d.locator('.dialog-header-r11');button=bar.locator('button');scroll=d.locator('.dialog-scroll-r11')
                assert button.is_visible() and scroll.is_visible(),(label,dialog_id)
                bounds=button.bounding_box()
                assert bounds['x']>=-1 and bounds['y']>=-1 and bounds['x']+bounds['width']<=page.viewport_size['width']+1 and bounds['y']+bounds['height']<=page.viewport_size['height']+1,(label,dialog_id,bounds)
                assert scroll.evaluate('el=>el.clientHeight>0'),(label,dialog_id)
            finally:d.evaluate('el=>el.close()')
        # Verify returning to the real lobby suspends Phaser; rejoining wakes
        # the same loaded game with no battle atlases in the life scene.
        page.locator('#moreToggle').click()
        if not page.locator('#returnLobby').is_visible():page.locator('#moreToggle').click()
        page.locator('#returnLobby').click()
        page.wait_for_function("!banyuDiagnostics().renderRunning&& !banyuDiagnostics().connection.connected")
        page.locator('#join').click()
        page.wait_for_function("banyuDiagnostics().renderRunning&&banyuDiagnostics().connection.connected&&banyuDiagnostics().zoomAllowed",timeout=60000)
        assert not page.evaluate("performance.getEntriesByType('resource').some(r=>/\\/(rc8-battle-|v59-walk-battle-)/.test(r.name))"),label
        assert not errors,(label,errors)
        print('PASS actual HTTP, module loading, login, input, modal layout, render suspend/resume:',label,flush=True)
    finally:page.close()
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8768','--log-level','warning'],cwd=ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'world.db'),'GAME_ALLOWED_ORIGINS':''})
        try:
            for _ in range(100):
                try:urllib.request.urlopen(URL+'/healthz',timeout=.3).close();break
                except Exception:time.sleep(.1)
            else:raise RuntimeError('server unavailable')
            with sync_playwright() as p:
                browser=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
                try:
                    for label,w,h,touch in [('desktop',1280,720,False),('landscape-small',568,300,True),('portrait-small',320,568,True)]:run(browser,label,w,h,touch)
                finally:browser.close()
        finally:proc.terminate();proc.wait(timeout=10)

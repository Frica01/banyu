"""Login-only real HTTP browser regression against a running Docker/Uvicorn instance."""
import os
from playwright.sync_api import sync_playwright
from immersive_live import context,snap
from apk_download_checks import check_apk

URL=os.environ.get('BANYU_APK_TEST_URL','http://127.0.0.1:8000').rstrip('/')
if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
        try:
            for label,w,h,deny,native in [('landscape',568,300,False,False),('virtual',320,568,True,False),('android',568,300,True,True)]:
                c=context(browser,w,h,deny,native);p=c.new_page();errors=[]
                p.on('pageerror',lambda e:errors.append(str(e)))
                try:
                    p.goto(URL,wait_until='domcontentloaded')
                    p.wait_for_function("typeof banyuImmersiveDiagnostics==='function'")
                    if native:assert p.evaluate("typeof window.banyuAndroidBack==='function'")
                    else:assert p.evaluate("document.documentElement.classList.contains('wechat-android')")
                    check_apk(p,label,native,URL,snap)
                    assert not errors,errors
                    print('PASS APK-only login checks',label,flush=True)
                except Exception:
                    snap(p,label+'-apk-failure');raise
                finally:c.close()
        finally:browser.close()

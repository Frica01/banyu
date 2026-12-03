"""Shared real browser APK assertions: used by standalone and FULL immersive gates."""
import hashlib,json,urllib.request
from pathlib import Path

def check_apk(p,label,native,url,snap):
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
        with p.expect_response(lambda r:r.url==url+'/downloads/BANYU.apk' and r.request.method=='HEAD',timeout=15000) as head:
            trigger.click()
        assert head.value.status==200 and head.value.headers['content-type']=='application/vnd.android.package-archive'
        p.wait_for_function("document.querySelector('#androidDownloadStatus').dataset.state==='ready'")
        assert link.is_visible() and not retry.is_visible() and 'MB' in status.inner_text()
        assert link.get_attribute('href')==url+'/downloads/BANYU.apk'
        p.wait_for_function("""()=>{const d=document.querySelector('#androidDownloadDialog').getBoundingClientRect();const fits=r=>r.left>=-1&&r.top>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1;return fits(d)&&['#androidDownloadLink','#androidDownloadBackup','#androidDownloadClose'].every(s=>{const e=document.querySelector(s),r=e.getBoundingClientRect();return fits(r)&&r.width>=34&&r.height>=34&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))})}""")
        snap(p,label+'-apk-ready')
        with p.expect_download(timeout=15000) as d:link.click()
        close.click();dialog.wait_for(state='hidden')
        assert not link.is_visible() and not retry.is_visible()
        download=d.value
        assert download.suggested_filename=='BANYU.apk' and download.url==url+'/downloads/BANYU.apk'
        m=json.loads(urllib.request.urlopen(url+'/downloads/android-update.json',timeout=5).read())
        data=Path(download.path()).read_bytes()
        assert len(data)==m['size']==int(head.value.headers['content-length']) and hashlib.sha256(data).hexdigest()==m['sha256']
        assert p.locator('#lobby').is_visible() and not p.evaluate('banyuDiagnostics().connection.connected')
        assert not p.evaluate('banyuImmersiveDiagnostics().fullscreen')
        print('PASS actual local APK download, viewport hit target, unchanged login',label,flush=True)

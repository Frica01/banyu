"""Login-only real HTTP browser regression against a running Docker/Uvicorn instance."""
import os,threading,http.client
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from immersive_live import context,snap
from apk_download_checks import check_apk

URL=os.environ.get('BANYU_APK_TEST_URL','http://127.0.0.1:8000').rstrip('/')
@contextmanager
def prefix_proxy():
    """Real HTTP proxy to the running game: root downloads deliberately unavailable."""
    upstream=urlsplit(URL)
    if upstream.scheme!='http' or upstream.path not in ('','/'):
        raise ValueError('prefix regression requires root HTTP test upstream')
    class Proxy(BaseHTTPRequestHandler):
        def do_HEAD(self):self.forward()
        def do_GET(self):self.forward()
        def forward(self):
            req=urlsplit(self.path)
            if req.path.startswith('/downloads/'):
                self.send_error(404);return
            path=req.path
            if path=='/banyu':path='/'
            elif path.startswith('/banyu/'):path=path[len('/banyu'):]
            target=path+('?' + req.query if req.query else '')
            conn=http.client.HTTPConnection(upstream.hostname,upstream.port or 80,timeout=20)
            try:
                conn.request(self.command,target,headers={'Accept-Encoding':'identity'})
                res=conn.getresponse()
                data=res.read()
                self.send_response(res.status)
                for name in ('Content-Type','Content-Length','Content-Disposition','Cache-Control','X-Content-Type-Options','Location'):
                    value=res.getheader(name)
                    if value is not None:self.send_header(name,value)
                self.end_headers()
                if self.command=='GET':self.wfile.write(data)
            finally:conn.close()
        def log_message(self,*args):pass
    server=ThreadingHTTPServer(('127.0.0.1',0),Proxy)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:yield 'http://127.0.0.1:'+str(server.server_port)
    finally:server.shutdown();server.server_close();thread.join(timeout=3)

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
            with prefix_proxy() as proxy:
                for entry,label in [('/banyu/','prefix'),('/banyu','prefix-no-slash'),('/banyu/index.html?room=demo#login','prefix-index')]:
                    c=context(browser,568,300);p=c.new_page();errors=[]
                    p.on('pageerror',lambda e:errors.append(str(e)))
                    try:
                        p.goto(proxy+entry,wait_until='domcontentloaded')
                        p.wait_for_function("typeof banyuImmersiveDiagnostics==='function'")
                        check_apk(p,label,False,proxy+'/banyu',snap)
                        assert not errors,errors
                        print('PASS real prefixed proxy APK HEAD/GET/hash',entry,flush=True)
                    except Exception:
                        snap(p,label+'-apk-failure');raise
                    finally:c.close()
        finally:browser.close()

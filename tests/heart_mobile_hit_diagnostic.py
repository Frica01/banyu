"""Focused read-only diagnostic of original 568x300 combat hit test.
Run original verify_variant_modes unchanged; wrap only its target evaluate
to collect same-tick geometry and preserve the original boolean result."""
import os,sys,time,tempfile,subprocess,urllib.request,json
from pathlib import Path
from playwright.sync_api import sync_playwright,Locator
import mobile_live_r08 as original
samples=[]
base_eval=Locator.evaluate
def capture(self,expression,*args,**kwargs):
    if 'const rects=buttons.map' not in expression or 'r.width>=44' not in expression:
        return base_eval(self,expression,*args,**kwargs)
    wrapped="""el=>{
      const ok=("""+expression+""")(el);
      const buttons=[...el.querySelectorAll('[data-act]')].filter(b=>b.getClientRects().length&&getComputedStyle(b).display!=='none');
      const rects=buttons.map(b=>b.getBoundingClientRect());
      const describe=e=>e?{id:e.id,tag:e.tagName,classes:String(e.className),act:e.dataset?.act,pe:getComputedStyle(e).pointerEvents}:null;
      return {ok,viewport:[innerWidth,innerHeight],visualViewport:[visualViewport.width,visualViewport.height],diagnostics:banyuDiagnostics(),phase:document.querySelector('#battle').dataset.phase,loading:!document.querySelector('#sceneLoading64').hidden,
      buttons:buttons.map((b,i)=>{const r=rects[i],x=r.x+r.width/2,y=r.y+r.height/2,hit=document.elementFromPoint(x,y);return {act:b.dataset.act,rect:r.toJSON(),hit:describe(hit),reachable:b.contains(hit),stack:document.elementsFromPoint(x,y).slice(0,6).map(describe),overlap:rects.flatMap((s,j)=>i!==j&&Math.min(r.right,s.right)-Math.max(r.left,s.left)>1&&Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top)>1?[buttons[j].dataset.act]:[])}})};
    }"""
    sample=base_eval(self,wrapped,*args,**kwargs)
    sample['session']=session
    samples.append(sample)
    (original.OUT/'heart-combat-hit-samples.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2),encoding='utf-8')
    print('HIT_SAMPLE',json.dumps(sample,ensure_ascii=False),flush=True)
    if not sample['ok']:
        try:self.page.screenshot(path=str(original.OUT/f'heart-combat-hit-failure-{session}.png'),scale='css',timeout=10000)
        except Exception as e:print('Failure screenshot unavailable:',str(e),flush=True)
    return sample['ok']
Locator.evaluate=capture
failures=[]
with tempfile.TemporaryDirectory() as tmp:
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8768','--log-level','warning'],cwd=original.ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'world.db'),'GAME_ALLOWED_ORIGINS':''})
    try:
        for _ in range(100):
            try:urllib.request.urlopen(original.URL+'/healthz',timeout=.3).close();break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        with sync_playwright() as p:
            browser=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swshader'])
            try:
                for session in range(1,4):
                    try:original.verify_variant_modes(browser,'landscape-small',568,300,True)
                    except Exception as exc:
                        import traceback;traceback.print_exc();failures.append((session,str(exc)))
            finally:browser.close()
    finally:proc.terminate();proc.wait(timeout=10)
assert samples,'No original combat hit assertion reached'
assert not failures,failures

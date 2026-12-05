"""Timing diagnosis on exact candidate: observe real loading lifecycle, wait for bounded stable presentation, then evaluate the original geometry/hit predicate unchanged. Never alter DOM, mask, input, test data, or product code."""
import os,sys,time,tempfile,subprocess,urllib.request,json
from pathlib import Path
from playwright.sync_api import sync_playwright,Locator,Browser,Page
import mobile_live_r08 as original
samples=[]
root_out=original.OUT
base_eval=Locator.evaluate
base_new_page=Browser.new_page
base_close=Page.close
TRACE=r"""(()=>{
 const trace={events:[],lastMaskChange:performance.now(),maskEpoch:0};
 window.__heartTimingTrace=trace;
 let last="";
 const stamp=(kind,extra={})=>{
   const mask=document.querySelector('#sceneLoading64'), battle=document.querySelector('#battle'), d=window.banyuDiagnostics?.();
   const data={t:performance.now(),kind,loading:mask?!mask.hidden:null,phase:battle?.dataset.phase??null,scene:d?.player?.scene??null,bodyScene:document.body?.dataset.scene??null,renderRunning:d?.renderRunning??null,...extra};
   if(trace.events.length<12000)trace.events.push(data);
   return data;
 };
 const observe=new MutationObserver(records=>{
   for(const r of records){
     if(r.type!=='attributes')continue;
     if(r.target.id==='sceneLoading64'&&r.attributeName==='hidden'&&r.oldValue!==r.target.getAttribute('hidden')){
       trace.lastMaskChange=performance.now();trace.maskEpoch++;
       stamp('mask-mutation',{oldHidden:r.oldValue!==null,newHidden:r.target.hidden,epoch:trace.maskEpoch});
     }else if((r.target.id==='battle'&&r.attributeName==='data-phase')||(r.target===document.body&&r.attributeName==='data-scene')){
       stamp('state-mutation',{attribute:r.attributeName,old:r.oldValue,new:r.target.getAttribute(r.attributeName)});
     }
   }
 });
 observe.observe(document,{subtree:true,attributes:true,attributeOldValue:true,attributeFilter:['hidden','data-phase','data-scene']});
 function frame(){
   const mask=document.querySelector('#sceneLoading64'),b=document.querySelector('#battle'),d=window.banyuDiagnostics?.();
   const sig=JSON.stringify([mask?.hidden,b?.dataset.phase,d?.player?.scene,d?.renderRunning,d?.connection?.connected]);
   if(sig!==last){last=sig;stamp('frame-change');}
   requestAnimationFrame(frame);
 }
 requestAnimationFrame(frame);
})()"""
def new_page(self,*args,**kwargs):
    page=base_new_page(self,*args,**kwargs)
    page.add_init_script(TRACE)
    return page
def close_page(self,*args,**kwargs):
    try:
        trace=self.evaluate("window.__heartTimingTrace || null")
        (original.OUT/'scene-lifecycle.json').write_text(json.dumps(trace,ensure_ascii=False,indent=2),encoding='utf-8')
    except Exception as exc:
        print('TRACE_UNAVAILABLE',str(exc),flush=True)
    return base_close(self,*args,**kwargs)
Browser.new_page=new_page
Page.close=close_page
def capture(self,expression,*args,**kwargs):
    if 'const rects=buttons.map' not in expression or 'r.width>=44' not in expression:
        return base_eval(self,expression,*args,**kwargs)
    # Readiness is independent of geometry/hit-testing: one bounded observation
    # window, then the original assertion executes once in the same JS turn.
    wrapped="""async el=>{
      const started=performance.now(),trace=window.__heartTimingTrace;
      if(!trace)throw Error('Missing scene lifecycle observer');
      const condition=()=>{
        const d=banyuDiagnostics(),mask=document.querySelector('#sceneLoading64'),battle=document.querySelector('#battle'),attack=document.querySelector('[data-act=attack]');
        return !!(d.ready&&d.renderRunning&&d.connection.connected&&d.player?.scene?.startsWith('dungeon:')&&mask?.hidden&&battle&&!battle.hidden&&battle.dataset.phase==='playing'&&attack&&!attack.disabled);
      };
      const initiallyReady=condition();let since=null,scene=null,epoch=null;
      const readiness=await new Promise(resolve=>{
        let ended=false,raf=0;
        const finish=stable=>{if(ended)return;ended=true;clearTimeout(timer);cancelAnimationFrame(raf);resolve({stable,waitMs:performance.now()-started,stableMs:since===null?0:performance.now()-since,initiallyReady,epoch:trace.maskEpoch});};
        const timer=setTimeout(()=>finish(false),12000);
        function tick(){
          const now=performance.now(),key=banyuDiagnostics().player?.scene;
          if(!condition()){since=null;scene=null;epoch=null;}
          else if(since===null||scene!==key||epoch!==trace.maskEpoch){since=now;scene=key;epoch=trace.maskEpoch;}
          else if(now-since>=600&&now-trace.lastMaskChange>=600){finish(true);return;}
          raf=requestAnimationFrame(tick);
        }
        raf=requestAnimationFrame(tick);
      });
      const ok=("""+expression+""")(el);
      const buttons=[...el.querySelectorAll('[data-act]')].filter(b=>b.getClientRects().length&&getComputedStyle(b).display!=='none');
      const rects=buttons.map(b=>b.getBoundingClientRect());
      const describe=e=>e?{id:e.id,tag:e.tagName,classes:String(e.className),act:e.dataset?.act,pe:getComputedStyle(e).pointerEvents}:null;
      return {ok:ok&&readiness.stable&&condition(),originalPredicate:ok,readiness,viewport:[innerWidth,innerHeight],visualViewport:[visualViewport.width,visualViewport.height],diagnostics:banyuDiagnostics(),phase:document.querySelector('#battle').dataset.phase,loading:!document.querySelector('#sceneLoading64').hidden,
      buttons:buttons.map((b,i)=>{const r=rects[i],x=r.x+r.width/2,y=r.y+r.height/2,hit=document.elementFromPoint(x,y);return {act:b.dataset.act,rect:r.toJSON(),hit:describe(hit),reachable:b.contains(hit),stack:document.elementsFromPoint(x,y).slice(0,6).map(describe),overlap:rects.flatMap((s,j)=>i!==j&&Math.min(r.right,s.right)-Math.max(r.left,s.left)>1&&Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top)>1?[buttons[j].dataset.act]:[])}})};
    }"""
    sample=base_eval(self,wrapped,*args,**kwargs)
    sample['session']=session
    samples.append(sample)
    (root_out/'heart-combat-hit-samples.json').write_text(json.dumps(samples,ensure_ascii=False,indent=2),encoding='utf-8')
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
                    original.OUT=root_out/f'session-{session}'
                    original.OUT.mkdir(parents=True,exist_ok=True)
                    try:original.verify_variant_modes(browser,'landscape-small',568,300,True)
                    except Exception as exc:
                        import traceback;traceback.print_exc();failures.append((session,str(exc)))
            finally:browser.close()
    finally:proc.terminate();proc.wait(timeout=10)
assert not failures,failures
assert len(samples)==9 and all(s['ok'] and s['originalPredicate'] and s['readiness']['stable'] for s in samples), 'Original assertions or stable presentation missing'
print('PASS 9 original hit predicates after stable presentation and 3 full variant sessions',flush=True)

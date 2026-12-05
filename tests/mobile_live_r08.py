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
def swipe_scroll(page,scroll,physical=False,reverse=False,start_selector=None):
    # Start from an actual hit-tested child rather than an empty scrollbar.
    if start_selector:
        # Geometry setup only; the asserted scroll below must come from real touch.
        editor=scroll.locator(start_selector)
        editor.evaluate("el=>el.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})")
    elif not reverse:scroll.evaluate('el=>el.scrollTop=0')
    page.wait_for_timeout(120)
    r=scroll.bounding_box();rotated=page.evaluate("banyuDiagnostics().rotated")
    axis='x' if rotated and not physical else 'y'
    sign=(-1 if reverse else 1) if axis=='x' else (1 if reverse else -1)
    extent=r['width'] if axis=='x' else r['height']
    distance=min(85,extent*.35)
    if start_selector:
        # The rotated textarea may be near either physical edge. Choose a valid
        # direction and distance from actual hit testing and remaining scroll room.
        probe=scroll.evaluate("""(el,args)=>{
          const [axis,selector]=args,r=el.getBoundingClientRect(),field=el.querySelector(selector);
          if(!field)return null;
          const f=field.getBoundingClientRect(),max=el.scrollHeight-el.clientHeight;
          for(const length of [85,60,40,24,16])for(const rev of [false,true]){
            const remaining=rev?el.scrollTop:max-el.scrollTop;
            if(remaining<Math.min(12,length))continue;
            const sign=axis==='x'?(rev?-1:1):(rev?1:-1);
            for(let y=Math.max(r.top+4,f.top+3,8);y<=Math.min(r.bottom-4,f.bottom-3,innerHeight-8);y+=3)
              for(let x=Math.max(r.left+4,f.left+3,8);x<=Math.min(r.right-4,f.right-3,innerWidth-8);x+=3){
                const ex=x+(axis==='x'?length*sign:0),ey=y+(axis==='y'?length*sign:0);
                if(ex<Math.max(r.left+3,4)||ex>Math.min(r.right-3,innerWidth-4)||ey<Math.max(r.top+3,4)||ey>Math.min(r.bottom-3,innerHeight-4))continue;
                if(document.elementFromPoint(x,y)?.closest(selector)===field)return {points:[x,y],distance:length,sign,reverse:rev};
              }
          }return null;
        }""",[axis,start_selector])
        assert probe,('no visible editor drag corridor',start_selector,scroll.evaluate("""(el,s)=>({scrollTop:el.scrollTop,max:el.scrollHeight-el.clientHeight,field:el.querySelector(s)?.getBoundingClientRect().toJSON(),panel:el.getBoundingClientRect().toJSON()})""",start_selector))
        points=probe['points'];distance=probe['distance'];sign=probe['sign'];reverse=probe['reverse']
        print('EDITOR SWIPE',start_selector,probe,flush=True)
    else:
        # Text fields are valid drag origins. Native pickers and sliders retain their gestures.
        points=scroll.evaluate("""(el,args)=>{const [axis,d,selector]=args,r=el.getBoundingClientRect();for(let y=Math.max(r.top+12,24);y<Math.min(r.bottom-12,innerHeight-24);y+=10)for(let x=Math.max(r.left+12,24);x<Math.min(r.right-12,innerWidth-24);x+=10){const ex=x+(axis==='x'?d:0),ey=y+(axis==='y'?d:0);if(ex<r.left+3||ex>r.right-3||ey<r.top+3||ey>r.bottom-3)continue;const hit=document.elementFromPoint(x,y);if(!hit||!el.contains(hit)||hit.closest('input[type=range],input[type=color],input[type=file],input[type=date],input[type=time],[contenteditable],.design53-plan')||selector&&!hit.closest(selector))continue;let nested=false;for(let p=hit;p&&p!==el;p=p.parentElement)if(p.scrollHeight>p.clientHeight+1&&/^(auto|scroll|overlay)$/.test(getComputedStyle(p).overflowY))nested=true;if(!nested)return [x,y];}return null;}""",[axis,distance*sign,start_selector])
        assert points,('no swipe target',r)
    x,y=points;before=scroll.evaluate('el=>el.scrollTop')
    cdp=page.context.new_cdp_session(page)
    try:
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':31}]})
        for i in range(1,7):
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+(distance*sign*i/6 if axis=='x' else 0),'y':y+(distance*sign*i/6 if axis=='y' else 0),'id':31}]})
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    finally:cdp.detach()
    try:
        page.wait_for_function('([el,before,reverse])=>reverse?el.scrollTop<before-2:el.scrollTop>before+2',arg=[scroll.element_handle(),before,reverse],timeout=5000)
    except Exception:
        print('SCROLL FAILURE',scroll.evaluate("el=>({dialog:el.closest('dialog')?.id,id:el.id,top:el.scrollTop,client:el.clientHeight,height:el.scrollHeight,touch:getComputedStyle(el).touchAction})"),'before',before,'start',points,'axis',axis,'trace',page.evaluate('banyuScrollDiagnostics()'),flush=True);raise

def settle_camera(page):
    page.wait_for_function("""()=>new Promise(resolve=>{const a=banyuDiagnostics().cameraCenter;requestAnimationFrame(()=>requestAnimationFrame(()=>{const b=banyuDiagnostics().cameraCenter;resolve(a&&b&&Math.hypot(a[0]-b[0],a[1]-b[1])<.35)}));})""",timeout=8000)

def find_world_hit(page,key=None,kind=None,ground=False):
    page.wait_for_function("!banyuDiagnostics().arrivalPending&&document.querySelector('#arrivalBanner').hidden",timeout=12000)
    wait_camera_stable(page)
    # Real canvas point with clearance from visible HUD, not just a hitbox edge.
    return page.evaluate("""({key,kind,ground})=>{
      const matches=h=>h&&(ground?!h.target&&h.walkable&&h.distance>65&&h.distance<160:h.target?.key===key&&(!kind||h.target.type===kind));
      const obstacles=[...document.querySelectorAll('#hud button,#hud input,#hud select,#hud a,#zoomControlsR08,.hud-panel,#ambientStatus,#menuBody,#moreActions,.topbar,#arrivalBanner,#navigationStrip')].filter(e=>e.getClientRects().length&&getComputedStyle(e).visibility==='visible').map(e=>e.getBoundingClientRect());
      const clear=(x,y)=>!!document.elementFromPoint(x,y)?.closest('#world')&&!obstacles.some(b=>x>=b.left-10&&x<=b.right+10&&y>=b.top-10&&y<=b.bottom+10);
      const hits=[];
      for(let y=24;y<innerHeight-24;y+=6)for(let x=24;x<innerWidth-24;x+=6){
        if(!clear(x,y))continue;const h=banyuMobileHit(x,y);if(!matches(h))continue;
        const score=[[4,0],[-4,0],[0,4],[0,-4],[8,0],[-8,0],[0,8],[0,-8]].filter(([dx,dy])=>clear(x+dx,y+dy)&&matches(banyuMobileHit(x+dx,y+dy))).length;
        hits.push([x,y,h,score]);
      }
      hits.sort((a,b)=>b[3]-a[3]||(ground?Math.abs(a[2].distance-100)-Math.abs(b[2].distance-100):a[2].distance-b[2].distance));return hits[0]||null;
    }""",{'key':key,'kind':kind,'ground':ground})

def expose_world_target(page,key,kind):
    # Use real camera controls to reveal obscured landmarks, never inject state.
    if find_world_hit(page,key,kind):return
    if page.locator('#areaToggle').is_visible() and page.locator('#areaToggle').get_attribute('aria-expanded')=='true':
        page.locator('#areaToggle').click()
        if find_world_hit(page,key,kind):return
    for _ in range(3):
        minus=page.locator('#zoomMinusR08')
        # Native button state: avoid Playwright's erroneous aria-readonly query.
        if minus.evaluate('el=>{if(!(el instanceof HTMLButtonElement))throw Error("expected zoom button");return el.disabled}'):break
        minus.click()
        if find_world_hit(page,key,kind):return
    for zoom_in in (False,True):
        if zoom_in:
            page.locator('#zoomResetR07').click()
            page.locator('#zoomPlusR08').click()
            if find_world_hit(page,key,kind):return
        for vx,vy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)]:
            corridor=page.evaluate("""([vx,vy])=>{
              const d=Math.min(95,Math.min(innerWidth,innerHeight)*.32),dx=vx*d,dy=vy*d;
              for(let y=18;y<innerHeight-18;y+=10)for(let x=18;x<innerWidth-18;x+=10)
                if([0,.25,.5,.75,1].every(k=>!!document.elementFromPoint(x+dx*k,y+dy*k)?.closest('#world')))return [x,y,dx,dy];
              return null;
            }""",[vx,vy])
            if not corridor:continue
            x,y,dx,dy=corridor
            cdp=page.context.new_cdp_session(page)
            try:
                cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':51}]})
                for i in range(1,7):
                    cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+dx*i/6,'y':y+dy*i/6,'id':51}]})
                cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            finally:cdp.detach()
            if find_world_hit(page,key,kind):return
    raise AssertionError(('target not exposed by actual camera controls',key,kind,page.evaluate('banyuDiagnostics()')))

def wait_camera_stable(page):
    # A zoom reset updates requested zoom/anchor synchronously but the camera
    # eases toward its new centre across render frames. Select a real screen
    # target only once the rendered camera and player have stopped changing.
    page.wait_for_function("""()=>{
      const d=banyuDiagnostics(),p=d.player,c=d.cameraCenter;
      if(!c||!p||!d.zoomAllowed){window.__cameraProbe=null;return false;}
      const v=[...c,d.cameraZoom,p.x,p.y];
      const old=window.__cameraProbe;
      const same=old&&v.every((n,i)=>Math.abs(n-old.v[i])<.12);
      window.__cameraProbe={v,n:same?old.n+1:0};
      return window.__cameraProbe.n>=8;
    }""",timeout=10000)
    page.evaluate("delete window.__cameraProbe")

def tap_world(page,key=None,kind=None,ground=False):
    wait_camera_stable(page)
    if not ground:expose_world_target(page,key,kind)
    hit=find_world_hit(page,key,kind,ground)
    if not hit and not ground:
        # Re-expose after a moving resident or a late camera settle, rather than
        # accepting a hit from an earlier screen. Keep all native hit checks.
        expose_world_target(page,key,kind)
        hit=find_world_hit(page,key,kind,ground)
    assert hit,('no visible world target',key,kind,ground,page.evaluate('banyuDiagnostics().player'))
    assert page.evaluate("([x,y])=>!!document.elementFromPoint(x,y)?.closest('#world')",hit[:2]),('HUD changed before touch',hit)
    print('WORLD TOUCH',key,kind,ground,hit,flush=True)
    seq=page.evaluate('banyuDiagnostics().input.lastTap?.sequence||0')
    page.touchscreen.tap(hit[0],hit[1])
    page.wait_for_timeout(180)
    page.wait_for_function('seq=>(banyuDiagnostics().input.lastTap?.sequence||0)>seq',arg=seq,timeout=5000)
    actual=page.evaluate('banyuDiagnostics().input.lastTap')
    assert actual and (actual['target'] is None if ground else actual['target'] and actual['target']['key']==key and actual['target']['type']==kind),('actual touch target mismatch',hit,actual)
    assert actual['valid'],actual
    return hit[2]

def verify_navigation(browser,label,w,h,touch):
    # Separate fresh real sessions for screenshot/stop and modal/manual actions.
    # Do not force a fixed coordinate behind scenery or change simulation speed.
    def open_room(phase):
        page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=2 if touch else 1,is_mobile=touch,has_touch=touch,reduced_motion='reduce')
        page.goto(URL,wait_until='domcontentloaded')
        page.locator('#soloMode').click();page.locator('#name').fill('导航验收');page.locator('#join').click()
        page.wait_for_function("banyuDiagnostics().ready&&banyuDiagnostics().zoomAllowed",timeout=60000)
        if page.locator('#guideClose').is_visible():page.locator('#guideClose').click()
        page.locator('#worldMap').click()
        page.locator('#worldChart [aria-label="'+('失落遗迹' if phase=='capture' else '海滨小镇')+'"]').click()
        page.locator('#atlasStart').click()
        page.wait_for_function("banyuDiagnostics().zoomAllowed&&banyuDiagnostics().navigationTarget!==null&&/\\d+ 米/.test(document.querySelector('#navDirection').textContent)",timeout=5000)
        return page
    active="banyuDiagnostics().navigationRunning&&!banyuDiagnostics().navigationHeld&&!document.querySelector('#tapStop').hidden"
    paused="!banyuDiagnostics().navigationRunning&&banyuDiagnostics().navigationTarget==='town'&&document.querySelector('#tapStop').hidden"
    def click_stop(page,stop):
        # Native input and postcondition: Playwright locator.click can time out
        # after the actual event has already stopped the walk and hidden its button.
        b=stop.bounding_box();assert b,(label,'stop is not visible')
        x,y=b['x']+b['width']/2,b['y']+b['height']/2
        assert stop.evaluate('(el,p)=>el.contains(document.elementFromPoint(...p))',[x,y]),(label,'stop is covered')
        if touch:page.touchscreen.tap(x,y)
        else:page.mouse.click(x,y)
        page.wait_for_function(paused,timeout=5000)
    for phase in ('capture','stop','cancel','modal','scene'):
        page=open_room(phase);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        stop=page.locator('#tapStop')
        try:
            if phase=='capture':
                # Capture the current physical viewport, not queued screencast frames
                # from the map dialog. Screenshot and later control clicks use separate rooms.
                page.locator('#navWalk').click()
                page.wait_for_function(active,timeout=5000)
                assert ' 米 · ' in page.locator('#navDirection').text_content(),(label,'distance unit')
                if touch:assert page.locator('#navCompact').is_visible() and ' 米' in page.locator('#navCompact').inner_text(),(label,'compact navigation missing')
                overlap=stop.evaluate("""el=>{const a=el.getBoundingClientRect();return [...document.querySelectorAll('#navigationStrip,#zoomControlsR08,#interact,#companionToggle,#storyTracker,#notice,#guide,#companionPanel,.hud-panel')].filter(e=>e!==el&&e.getClientRects().length&&getComputedStyle(e).visibility==='visible').filter(e=>{const b=e.getBoundingClientRect();return Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1}).map(e=>e.id)}""")
                assert not overlap,(label,'stop overlaps HUD',overlap)
                assert page.evaluate("""()=>{const a=document.querySelector('#navigationStrip').getBoundingClientRect(),b=document.querySelector('#zoomControlsR08').getBoundingClientRect();return Math.min(a.right,b.right)-Math.max(a.left,b.left)<=1||Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)<=1}"""),(label,'zoom overlaps route HUD')
                assert page.evaluate(active),(label,'navigation ended before screenshot')
                # The long multi-gate route avoids the old short town leg race.
                # Playwright's CSS-scale viewport capture removes the unused CDP
                # device-scale framebuffer margins seen in the actual mobile PNGs.
                # A route can cross a portal while software Chromium is capturing.
                # Only accept a frame if the route remains active on the same fully
                # presented scene, with no loading overlay before or after capture.
                presented=active+"&&banyuDiagnostics().zoomAllowed&&document.querySelector('#sceneLoading64').hidden"
                frame=None
                for _ in range(4):
                    page.wait_for_function(presented,timeout=10000)
                    scene=page.evaluate('banyuDiagnostics().player.scene')
                    candidate=page.screenshot(timeout=10000,scale='css')
                    if page.evaluate("(scene)=>banyuDiagnostics().navigationRunning&&!banyuDiagnostics().navigationHeld&&banyuDiagnostics().zoomAllowed&&document.querySelector('#sceneLoading64').hidden&&!document.querySelector('#tapStop').hidden&&banyuDiagnostics().player.scene===scene",scene):
                        frame=candidate
                        break
                assert frame is not None,(label,'no fully presented active navigation screenshot')
                (OUT/f'nav-stop-{label}.png').write_bytes(frame)
            elif phase=='stop':
                page.locator('#navWalk').click()
                page.wait_for_function(active,timeout=5000)
                click_stop(page,stop)
                assert page.locator('#navCancel').is_visible(),(label,'stop lost route')
                page.locator('#navWalk').click(timeout=3000)
                page.wait_for_function(active,timeout=5000)
                click_stop(page,stop)
            elif phase=='cancel':
                # Fresh long route: test a real click on the moving distance HUD.
                # Do not force a click or accept natural arrival as cancellation.
                page.locator('#navWalk').click()
                page.wait_for_function(active,timeout=5000)
                cancel=page.locator('#navCancel')
                before=cancel.bounding_box()
                distance=page.locator('#navDirection').text_content()
                page.wait_for_function("(old)=>banyuDiagnostics().navigationRunning&&document.querySelector('#navDirection').textContent!==old",arg=distance,timeout=2500)
                after=cancel.bounding_box()
                assert before and after and all(abs(before[k]-after[k])<=1 for k in ('x','y','width','height')),(label,'navigation button shifted on distance update',before,after)
                assert page.evaluate("banyuDiagnostics().navigationRunning&&banyuDiagnostics().navigationTarget==='town'&&banyuDiagnostics().player.scene==='home'"),(label,'route ended before cancel')
                cancel.click(timeout=3000)
                page.wait_for_function("!banyuDiagnostics().navigationRunning&&banyuDiagnostics().navigationTarget===null&&document.querySelector('#tapStop').hidden",timeout=5000)
                assert page.evaluate("banyuDiagnostics().player.scene==='home'"),(label,'natural arrival is not cancellation')
            elif phase=='modal':
                page.locator('#navWalk').click()
                page.wait_for_function(active,timeout=5000)
                page.locator('#zoomPlusR08').click(timeout=3000)
                assert page.evaluate('banyuDiagnostics().navigationRunning'),(label,'zoom cancelled navigation')
                page.locator('#storyOpen').click(timeout=3000)
                page.wait_for_function("banyuDiagnostics().navigationRunning&&banyuDiagnostics().navigationHeld&&document.querySelector('#storyDialog').open",timeout=5000)
                assert not stop.is_visible(),(label,'stop overlaps dialog')
                page.wait_for_timeout(350)
                before=page.evaluate('banyuDiagnostics().player')
                page.wait_for_timeout(400)
                assert page.evaluate("p=>{const q=banyuDiagnostics().player;return q.scene===p.scene&&Math.hypot(q.x-p.x,q.y-p.y)<8}",before),(label,'modal did not pause motion')
                page.locator('#storyDialog .dialog-close-r10 button').click()
                page.wait_for_function(active,timeout=5000)
                assert page.evaluate("banyuDiagnostics().navigationTarget==='town'"),(label,'modal lost route')
                page.keyboard.press('a')
                page.wait_for_function(paused,timeout=5000)
            else:
                page.locator('#navWalk').click()
                page.wait_for_function(active,timeout=5000)
                hit=page.evaluate("""()=>{for(let y=innerHeight*.25;y<innerHeight*.75;y+=20)for(let x=innerWidth*.15;x<innerWidth*.85;x+=20){const h=banyuMobileHit(x,y);if(h?.walkable&&!h.target&&h.distance>35)return [x,y];}return null}""")
                assert hit,(label,'no real ground hit')
                if touch:page.touchscreen.tap(*hit)
                else:page.mouse.click(*hit)
                page.wait_for_function("!banyuDiagnostics().navigationRunning&&banyuDiagnostics().navigationTarget==='town'",timeout=5000)
            assert not errors,(label,errors)
            print('PASS real navigation',phase,label,flush=True)
        except Exception:
            page.screenshot(path=str(OUT/f'nav-failure-{phase}-{label}.png'))
            print('NAV FAILURE',phase,label,json.dumps(page.evaluate('window.banyuDiagnostics?.()'),ensure_ascii=False),flush=True)
            raise
        finally:page.close()

COMBAT_TIMING_TRACE=r"""(()=>{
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
def stable_combat_hit(locator,expression,label,mode):
    # Only wait on scene readiness, never on the hit predicate. Original
    # predicate executes exactly once, with unchanged thresholds and hit-test.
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
    sample=locator.evaluate(wrapped)
    sample.update(label=label,mode=mode)
    (OUT/f'combat-hit-{mode}-{label}.json').write_text(json.dumps(sample,ensure_ascii=False,indent=2),encoding='utf-8')
    print('COMBAT_TIMING',json.dumps({k:sample[k] for k in ('label','mode','ok','readiness','loading')},ensure_ascii=False),flush=True)
    if not sample['ok']:
        try:locator.page.screenshot(path=str(OUT/f'combat-hit-failure-{mode}-{label}.png'),scale='css',timeout=10000)
        except Exception as exc:print('Failure screenshot unavailable:',str(exc),flush=True)
    return sample['ok']

def verify_variant_modes(browser,label,w,h,touch):
    # Real connected solo player, normal handbook selection and start/return.
    # No synthetic snapshots, forced combat state or injected player locations.
    ua={'user_agent':'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36 MicroMessenger/8.0.60'} if touch else {}
    page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=2 if touch else 1,is_mobile=touch,has_touch=touch,reduced_motion='reduce',**ua)
    try:
        if touch:page.add_init_script(COMBAT_TIMING_TRACE)
        page.goto(URL,wait_until='domcontentloaded')
        page.locator('#soloMode').click();page.locator('#name').fill('秘境验收');page.locator('#join').click()
        page.wait_for_function("banyuDiagnostics().ready&&banyuDiagnostics().zoomAllowed",timeout=60000)
        if page.locator('#guideClose').is_visible():page.locator('#guideClose').click()
        def handbook():
            if not page.locator('#menuBody').is_visible():page.locator('#menu').click()
        def choose(key,value):
            source=page.locator('#'+key)
            if touch:
                trigger=page.locator('#'+key+'Choice');trigger.click()
                page.locator('#expeditionChoiceOptions [data-value="'+value+'"]').click()
            else:source.select_option(value)
            assert source.input_value()==value,(label,key,value)
        common_centers=None
        centers_js="""()=>Object.fromEntries(['attack','skill','ultimate','dash'].map(a=>{
            const r=document.querySelector('[data-act='+a+']').getBoundingClientRect();
            return [a,[r.x+r.width/2,r.y+r.height/2]];
        }))"""
        for mode,title,first in [('endless','无尽守护','无尽守护'),('trial','首领试炼','铁壁领主'),('treasure','秘境寻宝','')]:
            handbook();choose('difficulty','casual');choose('expeditionRoute',mode)
            assert page.locator('#routeSpecialTitle').inner_text()==title
            start=page.locator('[data-mode="dungeon"]');start.scroll_into_view_if_needed()
            page.screenshot(path=str(OUT/f'expedition-{mode}-menu-{label}.png'),scale='css')
            start.click()
            page.wait_for_function("document.querySelector('#battle').dataset.phase==='playing'&&!document.querySelector('#battle').hidden&&document.querySelector('#sceneLoading64').hidden&&banyuDiagnostics().renderRunning",timeout=90000)
            page.wait_for_function("!document.querySelector('[data-act=attack]').disabled&&document.querySelector('#sceneLoading64').hidden",timeout=30000)
            status=page.locator('#expeditionModeStatus');status.wait_for(state='visible')
            if first:assert first in page.locator('#battleTitle').inner_text()
            assert ('水晶' if mode=='endless' else '首领试炼' if mode=='trial' else '宝匣') in status.inner_text()
            if touch:
                centers=page.evaluate(centers_js)
                if common_centers is None:common_centers=centers
                else:assert all(abs(centers[k][i]-common_centers[k][i])<=1 for k in centers for i in (0,1)),(label,mode,'shared combat centers shifted')
                assert page.locator('#controls .skills [data-act]:visible').count()==4
                assert stable_combat_hit(page.locator('#controls .skills'),"""el=>{
                  const buttons=[...el.querySelectorAll('[data-act]')].filter(b=>b.getClientRects().length&&getComputedStyle(b).display!=='none');
                  const rects=buttons.map(b=>b.getBoundingClientRect());
                  return rects.every((r,i)=>r.width>=44&&r.height>=44&&r.left>=0&&r.top>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1&&buttons[i].contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))&&rects.every((s,j)=>i===j||Math.min(r.right,s.right)-Math.max(r.left,s.left)<=1||Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top)<=1));
                }""",label,mode),(label,'combat buttons overlap or are not reachable')
            assert page.locator('#lobby').is_hidden()
            if touch:
                assert page.locator('#notice').evaluate("""el=>{const r=el.getBoundingClientRect(),rot=banyuDiagnostics().rotated;return el.hidden||((rot?r.height:r.width)<=Math.min(300,(rot?innerHeight:innerWidth)*.46)+2&&(rot?r.width:r.height)<=40&&getComputedStyle(el.closest('#messageStack')).pointerEvents==='none')}"""),(label,'oversized battle notice')
            page.screenshot(path=str(OUT/f'expedition-{mode}-battle-{label}.png'),scale='css')
            page.locator('[data-act="attack"]').click()
            leave=page.locator('#battleHome' if touch else '#leave');assert leave.is_visible()
            leave.click()
            page.wait_for_function("banyuDiagnostics().zoomAllowed&&banyuDiagnostics().player?.scene==='home'&&banyuDiagnostics().connection.connected",timeout=30000)
            assert page.locator('#lobby').is_hidden()
            print('PASS actual expedition mode entry, four-key HUD and return:',mode,label,flush=True)
        if touch:
            handbook()
            start=page.locator('[data-mode="defense"]');start.scroll_into_view_if_needed();start.click()
            page.wait_for_function("document.body.dataset.scene==='defense'&&document.querySelector('#battle').dataset.phase==='playing'&&!document.querySelector('[data-act=attack]').disabled&&document.querySelector('#sceneLoading64').hidden",timeout=90000)
            assert page.locator('#controls .skills [data-act]:visible').count()==6
            centers=page.evaluate(centers_js)
            assert all(abs(centers[k][i]-common_centers[k][i])<=1 for k in centers for i in (0,1)),(label,'defense moved shared keys')
            def assert_layout():
                assert page.evaluate("""()=>{
                  const visible=e=>e&&e.getClientRects().length&&getComputedStyle(e).display!=='none';
                  const items=[...document.querySelectorAll('#controls .skills [data-act]'),...document.querySelectorAll('#battle,#battleMap,#notice,#towerToggle,#joystickZone')].filter(visible);
                  const r=items.map(e=>e.getBoundingClientRect());
                  const overlap=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1;
                  return r.every((a,i)=>a.left>=-1&&a.top>=-1&&a.right<=innerWidth+1&&a.bottom<=innerHeight+1&&r.every((b,j)=>i===j||!overlap(a,b)))
                    &&items.filter(e=>e.matches('[data-act],#towerToggle')).every(e=>{const b=e.getBoundingClientRect();return b.width>=40&&b.height>=40&&e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))});
                }"""),(label,'defense HUD overlap or blocked input')
            def assert_crystal():
                page.wait_for_function("""()=>{
                  const a=window.banyuDefenseCrystalBounds?.();if(!a)return false;
                  const visible=e=>e.getClientRects().length&&getComputedStyle(e).display!=='none';
                  const hud=[...document.querySelectorAll('#controls .skills [data-act],#battle,#battleMap,#notice,#towerToggle,#towerActions')].filter(visible);
                  const overlap=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1;
                  return a.left>=0&&a.top>=0&&a.right<=innerWidth+1&&a.bottom<=innerHeight+1&&hud.every(e=>!overlap(a,e.getBoundingClientRect()));
                }""",timeout=10000)
            assert page.locator('#towerActions').is_hidden()
            assert_layout()
            assert_crystal()
            page.screenshot(path=str(OUT/f'mobile-defense-fixed-{label}.png'),scale='css')
            page.locator('#towerToggle').click()
            assert page.locator('#towerActions').is_visible()
            assert page.locator('#towerToggle').get_attribute('aria-expanded')=='true'
            assert page.locator('#towerKindChoice').is_visible()
            page.locator('#towerKindChoice').click()
            page.locator('#expeditionChoiceOptions [data-value="cannon"]').click()
            assert page.locator('#towerKind').input_value()=='cannon'
            assert page.locator('#build').inner_text().find('3 物资')>=0
            assert page.locator('#towerActions').evaluate("""el=>{
              const a=el.getBoundingClientRect();
              const all=['#towerKindChoice','#build','#sellTower','#upgradeTower'].map(s=>document.querySelector(s));
              return el.scrollHeight<=el.clientHeight+1&&el.scrollWidth<=el.clientWidth+1&&all.every(e=>{
                const r=e.getBoundingClientRect();return r.width>=40&&r.height>=39&&r.left>=a.left-1&&r.right<=a.right+1&&r.top>=a.top-1&&r.bottom<=a.bottom+1&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
              });
            }"""),(label,'tower operations clipped or require scrolling')
            assert_crystal()
            page.screenshot(path=str(OUT/f'mobile-defense-tools-{label}.png'),scale='css')
            page.locator('#towerToggle').click()
            assert page.locator('#towerActions').is_hidden()
            if w>h:
                # Simulated native inset injection: geometry test, not a device/fullscreen claim.
                page.evaluate("""()=>{const e=document.documentElement;e.dataset.banyuEdge='1';for(const [k,v] of Object.entries({left:40,right:12,top:0,bottom:16}))e.style.setProperty('--banyu-native-'+k,v+'px')}""")
                assert_layout()
                assert_crystal()
                assert page.evaluate("""()=>{const w=document.querySelector('#world').getBoundingClientRect(),b=document.querySelector('#battle').getBoundingClientRect(),a=document.querySelector('[data-act=attack]').getBoundingClientRect();return Math.abs(w.width-innerWidth)<=1&&Math.abs(w.height-innerHeight)<=1&&b.left>=39&&a.right<=innerWidth-11&&a.bottom<=innerHeight-15}"""),(label,'native safety shrank world or missed HUD')
                page.screenshot(path=str(OUT/f'mobile-defense-insets-{label}.png'),scale='css')
                page.evaluate("""()=>{const e=document.documentElement;delete e.dataset.banyuEdge;for(const k of ['left','right','top','bottom'])e.style.removeProperty('--banyu-native-'+k)}""")
            page.locator('#battleHome').click()
            page.wait_for_function("banyuDiagnostics().zoomAllowed&&banyuDiagnostics().player?.scene==='home'&&banyuDiagnostics().connection.connected",timeout=30000)
            print('PASS defense shared centers, separate tower panel and safe HUD:',label,flush=True)
    finally:
        try:
            if touch:
                trace=page.evaluate("window.__heartTimingTrace || null")
                (OUT/f'combat-lifecycle-{label}.json').write_text(json.dumps(trace,ensure_ascii=False,indent=2),encoding='utf-8')
        finally:page.close()

def run(browser,label,w,h,touch):
    ua={'user_agent':'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/132.0.0.0 Mobile Safari/537.36 MicroMessenger/8.0.60'} if label=='landscape-small' else {}
    page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=2 if touch else 1,is_mobile=touch,has_touch=touch,reduced_motion='reduce',**ua)
    errors=[];frames=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('websocket',lambda ws:ws.on('framesent',lambda payload:frames.append(payload)))
    try:
        response=page.goto(URL,wait_until='domcontentloaded');assert 'no-cache' in response.headers.get('cache-control','')
        page.wait_for_function("window.banyuDiagnostics?.().build==='bugfix15'")
        assert page.locator('#buildR08').inner_text()=='验收版本 R15'
        if touch:
            for mode in ['duo','solo']:
                page.locator('#'+mode+'Mode').click();result=fit(page);assert result['fit'],(label,mode,result);page.screenshot(path=str(OUT/f'live-r08-{label}-{mode}.png'))
        page.locator('#soloMode').click();page.locator('#name').fill('测试旅人');page.locator('#join').click()
        page.wait_for_function("banyuDiagnostics().ready&&banyuDiagnostics().zoomAllowed&&banyuDiagnostics().cameraZoom>0",timeout=60000)
        page.wait_for_function("banyuDiagnostics().musicPlaying&&banyuDiagnostics().musicDuration>40",timeout=10000)
        mini=page.locator('#lifeMiniMap');mini.wait_for(state='visible',timeout=10000)
        assert page.locator('#lifeMapCanvas').evaluate("c=>{const a=c.getContext('2d').getImageData(0,0,c.width,c.height).data;return a.some((v,i)=>i%4===3&&v>0)}"),(label,'blank local map')
        assert mini.evaluate("el=>{const a=el.getBoundingClientRect();return ['#storyTracker','.topbar'].every(s=>{const e=document.querySelector(s),b=e.getBoundingClientRect();return !e.getClientRects().length||Math.min(a.right,b.right)-Math.max(a.left,b.left)<=1||Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)<=1})}"),(label,'local map overlaps task/topbar')
        page.screenshot(path=str(OUT/f'life-minimap-{label}.png'))
        mini.click();assert page.locator('#mapDialog').is_visible();page.locator('#mapCloseR09').click()
        if not page.locator('#bgmToggle').is_visible():page.locator('#moreToggle').click()
        page.locator('#bgmToggle').click()
        assert not page.evaluate('banyuDiagnostics().musicPlaying') and page.locator('#bgmToggle').get_attribute('aria-pressed')=='false'
        # The existing More menu closes after every button action; reopen through the real UI.
        if not page.locator('#bgmToggle').is_visible():page.locator('#moreToggle').click()
        page.locator('#bgmToggle').click()
        page.wait_for_function('banyuDiagnostics().musicPlaying',timeout=10000)
        if page.locator('#moreToggle').get_attribute('aria-expanded')=='true':page.locator('#moreToggle').click()
        original=page.evaluate("banyuDiagnostics().cameraZoom")
        assert page.locator('#storyOpen').is_visible() and page.locator('#storyTracker').is_visible()
        assert page.locator('#storyTrackHint').is_visible() and page.locator('#storyTrackHint').inner_text()
        page.locator('#storyOpen').click();page.locator('#storyQuiet').click()
        assert page.locator('#storyTracker').is_hidden() and page.locator('#storyQuiet').get_attribute('aria-pressed')=='true'
        page.locator('#storyDialog .dialog-close-r10 button').click()
        page.locator('#storyOpen').click();page.locator('#storyQuiet').click()
        assert page.locator('#storyTracker').is_visible()
        page.screenshot(path=str(OUT/f'living-world-iii-task-{label}.png'))
        page.locator('#storyDialog .dialog-close-r10 button').click()
        page.screenshot(path=str(OUT/f'rebirth-final-first-minute-{label}.png'))
        page.locator('#storyOpen').click();assert page.locator('#storyDialog').is_visible()
        assert page.locator('#storySteps .story-step').count()==6
        action=page.locator('#storyClaim') if page.locator('#storyClaim').is_visible() else page.locator('#storyGo')
        bounds=action.bounding_box()
        assert bounds and bounds['x']>=-1 and bounds['y']>=-1 and bounds['x']+bounds['width']<=w+1 and bounds['y']+bounds['height']<=h+1,(label,'story action outside viewport',bounds)
        assert page.locator('#storyDialog > #storyActions').count()==1,(label,'story actions not fixed')
        page.screenshot(path=str(OUT/f'rebirth-i-story-{label}.png'))
        if not page.locator('#storyClaim').is_visible():
            page.locator('#storyGo').click()
            page.wait_for_function("document.querySelector('#storyTrackAction').textContent==='记录'",timeout=30000)
            page.locator('#storyOpen').click()
        page.locator('#storyClaim').click()
        page.wait_for_function("document.querySelector('#storyProgress').value===1&&document.querySelector('#storySteps .story-step[data-status=current] strong')?.textContent==='海岸的第一份收获'",timeout=10000)
        assert page.locator('#storySteps .story-step[data-status=done]').count()==1
        page.locator('#regionOpen').click();page.locator('#regionDialog').wait_for(state='visible')
        assert page.locator('#regionDialog > #regionTabs').count()==1
        page.locator('[data-region-tab=prosperity]').click();assert page.locator('#regionContent [data-milestone]').count()==15
        page.locator('[data-milestone=arrival]').get_by_role('button',name='领取 4金币').click()
        page.locator('[data-milestone=arrival][data-claimed=true]').wait_for(state='visible',timeout=10000)
        page.screenshot(path=str(OUT/f'rebirth-vi-growth-{label}.png'))
        page.locator('[data-region-tab=explore]').click();assert page.locator('#regionContent [data-region]').count()==9
        page.screenshot(path=str(OUT/f'rebirth-iv-regions-{label}.png'))
        page.locator('#regionDialog .dialog-close-r10 button').click()
        page.wait_for_function('banyuDiagnostics().zoomAllowed')
        for _ in range(14):
            if page.locator('#zoomPlusR08').is_disabled():break
            page.locator('#zoomPlusR08').click()
        assert page.evaluate('banyuDiagnostics().zoom===3') and page.locator('#zoomPlusR08').is_disabled()
        page.wait_for_function('v=>banyuDiagnostics().cameraZoom>=v*2.8',arg=original,timeout=20000)
        page.screenshot(path=str(OUT/f'rebirth-i-zoom300-{label}.png'))
        page.locator('#zoomResetR07').click();page.wait_for_function('banyuDiagnostics().zoom===1')
        if touch:
            assert page.locator('#moreActions #todayR02').count()==1
            assert page.locator('#moreActions #dateOpen').count()==1
            assert page.locator('#worldMap').is_visible()
            assert page.locator('.topbar').evaluate("el=>getComputedStyle(el).flexWrap==='nowrap'")
            assert page.locator('.topbar').evaluate('el=>el.offsetTop<=Math.max(2,parseFloat(getComputedStyle(el).top)+1)'),(label,'topbar not at safe top')
            if label=='landscape-small':assert page.evaluate("document.documentElement.classList.contains('wechat-android')")
            page.screenshot(path=str(OUT/f'home-top-ux2-{label}.png'),scale='css')
        page.locator('#worldMap').click()
        assert page.locator('#worldChart g[data-fog=true]').count()>0
        assert page.locator('#mapScrollR09').is_hidden(),(label,'atlas opens with details already shown')
        assert page.locator('#worldChart').evaluate("el=>{const b=el.getBoundingClientRect(),d=document.querySelector('#mapDialog').getBoundingClientRect();return b.width*b.height>=d.width*d.height*.55}"),(label,'atlas does not occupy main area')
        assert page.locator('#worldChart').evaluate("el=>{const a=el.getBoundingClientRect(),b=document.querySelector('#mapZoomTools').getBoundingClientRect();return Math.min(a.right,b.right)-Math.max(a.left,b.left)<=1||Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)<=1}"),(label,'map zoom controls cover map')
        assert page.locator('#worldChart [aria-label="海岸牧场"]').evaluate("el=>{const b=el.getBoundingClientRect();return el.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}"),(label,'farm node not tappable')
        page.screenshot(path=str(OUT/f'rebirth-iv-fog-{label}.png'),scale='css')
        page.locator('#atlasZoomIn').click();assert page.locator('#worldChart').evaluate("el=>el.viewBox.baseVal.width<440")
        chart=page.locator('#worldChart');b=chart.bounding_box();cx=b['x']+b['width']/2;cy=b['y']+b['height']/2
        before=chart.get_attribute('viewBox')
        if touch:
            cdp=page.context.new_cdp_session(page)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':cx-20,'y':cy,'id':71},{'x':cx+20,'y':cy,'id':72}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':cx-36,'y':cy,'id':71},{'x':cx+36,'y':cy,'id':72}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});cdp.detach()
        else:
            page.mouse.move(cx,cy);page.mouse.wheel(0,-150)
        page.wait_for_function('(before)=>document.querySelector("#worldChart").getAttribute("viewBox")!==before',arg=before)
        assert page.locator('#mapScrollR09').is_hidden(),(label,'map gesture selected a node')
        before=chart.get_attribute('viewBox')
        if touch:
            cdp=page.context.new_cdp_session(page);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':cx,'y':cy,'id':73}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':cx+24,'y':cy+20,'id':73}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});cdp.detach()
        else:
            page.mouse.move(cx,cy);page.mouse.down();page.mouse.move(cx+24,cy+20,steps=4);page.mouse.up()
        page.wait_for_function('(before)=>document.querySelector("#worldChart").getAttribute("viewBox")!==before',arg=before)
        page.locator('#atlasZoomReset').click();assert chart.get_attribute('viewBox')=='0 0 440 244'
        page.locator('#worldChart [aria-label="海滨小镇"]').click();assert page.locator('#mapPreview h3').inner_text()=='海滨小镇'
        page.screenshot(path=str(OUT/f'atlas-detail-ux2-{label}.png'),scale='css')
        page.locator('#mapListToggle').click()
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
        if touch:
            scroll.evaluate('el=>el.scrollTop=0')
            swipe_scroll(page,scroll,physical=rotated)
            swipe_scroll(page,scroll,physical=rotated,reverse=True)
            assert page.locator('#mapDialog').is_visible()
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
        if touch:
            assert page.locator('#moreActions #ambientAudio').count()==1,(label,'ambient audio not relocated')
            assert not page.locator('#joystick').is_visible(),(label,'life joystick visible')
            page.screenshot(path=str(OUT/f'mobile-life-{label}.png'))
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
        assert page.evaluate('!!banyuDiagnostics().anchor')
        if touch:
            # A one-finger scene drag at zoomed scale must update the anchor,
            # without issuing a nonzero world move or opening a modal.
            corridor=page.evaluate("""()=>{for(let y=innerHeight*.2;y<innerHeight*.8;y+=12)for(let x=innerWidth*.2;x<innerWidth*.8;x+=12){const dx=innerWidth>innerHeight?42:0,dy=innerWidth>innerHeight?0:42;if([0,.5,1].every(k=>document.elementFromPoint(x+dx*k,y+dy*k)?.closest('#world')))return [x,y,dx,dy];}return null;}""")
            assert corridor,(label,'no pan corridor')
            x,y,dx,dy=corridor;old=page.evaluate("banyuDiagnostics().input.pan||0");frame_start=len(frames)
            camera_before=page.evaluate('banyuDiagnostics().cameraCenter')
            cdp=page.context.new_cdp_session(page)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':12}]})
            for i in range(1,6):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+dx*i/5,'y':y+dy*i/5,'id':12}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});cdp.detach()
            page.wait_for_function("(old)=>(banyuDiagnostics().input.pan||0)>old",arg=old)
            page.wait_for_timeout(250)
            # Reverse a clamped edge drag and require actual camera movement.
            if page.evaluate('p=>Math.hypot(banyuDiagnostics().cameraCenter[0]-p[0],banyuDiagnostics().cameraCenter[1]-p[1])<1',camera_before):
                cdp=page.context.new_cdp_session(page)
                cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x+dx,'y':y+dy,'id':13}]})
                for i in range(1,6):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+dx*(1-i/5),'y':y+dy*(1-i/5),'id':13}]})
                cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});cdp.detach()
            page.wait_for_function('p=>Math.hypot(banyuDiagnostics().cameraCenter[0]-p[0],banyuDiagnostics().cameraCenter[1]-p[1])>1',arg=camera_before,timeout=5000)
            assert page.evaluate("!document.querySelector('dialog[open]')&&document.querySelector('#tapStop').hidden"),(label,'pan became click')
            recent=[json.loads(f) for f in frames[frame_start:] if isinstance(f,str) and '"move"' in f]
            assert not any(m.get('dx',0) or m.get('dy',0) for m in recent if m.get('type')=='move'),(label,'camera drag moved player')
        page.screenshot(path=str(OUT/f'live-r08-zoom-{label}.png'))
        page.locator('#zoomResetR07').click();page.wait_for_function("banyuDiagnostics().zoom===1&&banyuDiagnostics().anchor===null")
        if touch:
            before=page.evaluate('banyuDiagnostics().player')
            tap_world(page,ground=True)
            page.wait_for_function("p=>{const q=banyuDiagnostics().player;return Math.hypot(q.x-p.x,q.y-p.y)>25}",arg=before,timeout=15000)
            page.wait_for_function("document.querySelector('#tapStop').hidden",timeout=30000)
            assert not page.locator('dialog[open]').count(),(label,'ground tap opened dialog')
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
        page.wait_for_function('banyuDiagnostics().zoomAllowed',timeout=5000)
        page.locator('#zoomControlsR08').wait_for(state='visible',timeout=5000)
        assert page.locator('#zoomControlsR08').is_visible(),(label,'zoom controls not restored after modal')
        # Check each ordinary modal's geometry without invoking game actions.
        # These are layout probes; the real backpack/map entry above is separate.
        scroll_probes=0
        if touch:assert not page.locator('#joystick').is_visible(),(label,'life joystick visible')
        for dialog_id in ['actionDialog','bikeDialog','dateDialog','lifeDialog','collectionDialog','memory60Dialog','memoryDialog','mailDialog','wardrobeDialog','graphicsDialog','journeyDialog','npcDialog']:
            d=page.locator('#'+dialog_id);d.evaluate('el=>el.showModal()')
            try:
                bar=d.locator('.dialog-header-r11');button=bar.locator('button');scroll=d.locator('.dialog-scroll-r11')
                assert button.is_visible() and scroll.is_visible(),(label,dialog_id)
                if touch:
                    assert d.evaluate('el=>el.offsetWidth>el.offsetHeight'),(label,dialog_id,'not a logical landscape',d.evaluate('el=>({w:el.offsetWidth,h:el.offsetHeight,logical:getComputedStyle(document.documentElement).getPropertyValue("--r08-lw")})'))
                    box=d.bounding_box();rotated=page.evaluate('banyuDiagnostics().rotated')
                    assert (box['height']>box['width'] if rotated else box['width']>box['height']),(label,dialog_id,box)
                bounds=button.bounding_box()
                assert bounds['x']>=-1 and bounds['y']>=-1 and bounds['x']+bounds['width']<=page.viewport_size['width']+1 and bounds['y']+bounds['height']<=page.viewport_size['height']+1,(label,dialog_id,bounds)
                assert scroll.evaluate('el=>el.clientHeight>0'),(label,dialog_id)
                assert bar.locator('.dialog-title-r11').inner_text().strip(),(label,dialog_id,'missing header title')
                if touch and scroll.evaluate('el=>el.scrollHeight>el.clientHeight+20'):
                    print('SCROLL PROBE',label,dialog_id,flush=True)
                    if dialog_id=='memoryDialog' and page.evaluate('banyuDiagnostics().rotated'):
                        # Reproduce the exact previous failure: drag from the empty textarea itself.
                        before_trace=page.evaluate('banyuScrollDiagnostics()')
                        swipe_scroll(page,scroll,start_selector='#memoryText')
                        trace=page.evaluate('banyuScrollDiagnostics()')
                        assert trace['start']>before_trace['start'] and trace['move']>before_trace['move'] and trace['last']['hitId']=='memoryText',trace
                        # A separate real tap still focuses the editor without saving anything.
                        editor=d.locator('#memoryText');editor.scroll_into_view_if_needed();editor.tap()
                        assert editor.evaluate('el=>document.activeElement===el'),(label,'textarea lost tap-to-edit')
                        page.keyboard.type('mobile check');assert editor.input_value()=='mobile check'
                        editor.fill('');editor.evaluate('el=>el.blur()')
                    elif dialog_id=='mailDialog' and page.evaluate('banyuDiagnostics().rotated'):
                        # Drag from the new game-owned gift trigger; no native picker or value change.
                        gift=d.locator('#mailGift');trigger=d.locator('#mailGiftChoice');value=gift.input_value()
                        before_trace=page.evaluate('banyuScrollDiagnostics()')
                        swipe_scroll(page,scroll,start_selector='#mailGiftChoice')
                        trace=page.evaluate('banyuScrollDiagnostics()')
                        assert trace['start']>before_trace['start'] and trace['move']>before_trace['move'] and trace['last']['hitId']=='mailGiftChoice',trace
                        assert gift.input_value()==value and not page.locator('#expeditionChoiceDialog').is_visible(),(label,'swipe opened picker')
                        trigger.scroll_into_view_if_needed();trigger.tap()
                        picker=page.locator('#expeditionChoiceDialog')
                        assert picker.is_visible() and not gift.is_visible()
                        page.locator('#expeditionChoiceOptions [data-value="flower"]').click()
                        assert gift.input_value()=='flower' and d.evaluate('el=>el.open')
                        trigger.tap();page.locator('#expeditionChoiceOptions [data-value="'+value+'"]').click()
                        assert gift.input_value()==value and d.evaluate('el=>el.open')
                        print('PASS rotated gift trigger drag and landscape choice:',label,flush=True)
                    else:swipe_scroll(page,scroll)
                    scroll_probes+=1
            except Exception:
                page.screenshot(path=str(OUT/f'mobile-failure-{label}-{dialog_id}.png'))
                raise
            finally:
                d.evaluate('el=>el.close()');page.wait_for_timeout(100)
        # A source-less picker is intentionally rejected by the game. Verify the guard,
        # then open it via real option triggers (not an empty showModal probe).
        page.locator('#expeditionChoiceDialog').evaluate('el=>el.showModal()')
        page.locator('#expeditionChoiceDialog').wait_for(state='hidden')
        if not touch:
            owner=page.locator('#bikeDialog');owner.evaluate('el=>el.showModal()')
            assert page.locator('#bikeColor').is_visible() and not page.locator('#bikeColorChoice').is_visible(),(label,'desktop native choice regression')
            owner.evaluate('el=>el.close()')
        if touch:
            # Open each picker through its real source; no save/apply actions.
            def pick(key,value,screen=False):
                source=page.locator('#'+key);trigger=page.locator('#'+key+'Choice')
                trigger.click()
                picker=page.locator('#expeditionChoiceDialog')
                assert picker.is_visible() and not source.is_visible(),(label,key)
                assert picker.evaluate('el=>el.offsetWidth>el.offsetHeight'),(label,key,'not landscape')
                b=picker.bounding_box()
                assert b['x']>=-1 and b['y']>=-1 and b['x']+b['width']<=w+1 and b['y']+b['height']<=h+1,(label,key,b)
                bar=picker.locator('.dialog-header-r11');close=bar.locator('button');scroll=picker.locator('.dialog-scroll-r11')
                assert close.is_visible() and scroll.is_visible() and scroll.evaluate('el=>el.clientHeight>0'),(label,key,'picker scroll/header')
                assert bar.locator('.dialog-title-r11').inner_text().strip(),(label,key,'picker title')
                bounds=close.bounding_box()
                assert bounds['x']>=-1 and bounds['y']>=-1 and bounds['x']+bounds['width']<=w+1 and bounds['y']+bounds['height']<=h+1,(label,key,bounds)
                if screen:page.screenshot(path=str(OUT/f'all-options-{key}-{label}.png'))
                page.locator('#expeditionChoiceOptions [data-value="'+value+'"]').click()
                assert source.input_value()==value and not picker.is_visible(),(label,key)
            for dialog_id,options in [('bikeDialog',[('bikeColor','rose')]),('graphicsDialog',[('graphicsMode','canvas'),('graphicsQuality476','economy'),('graphicsDetail','high')]),('mailDialog',[('mailGift','shell')])]:
                owner=page.locator('#'+dialog_id);owner.evaluate('el=>el.showModal()')
                for key,value in options:
                    old_value=page.locator('#'+key).input_value()
                    pick(key,value,True);assert owner.is_visible()
                    pick(key,old_value)
                key=options[0][0];source=page.locator('#'+key);before=source.input_value()
                page.locator('#'+key+'Choice').click()
                page.locator('#expeditionChoiceDialog .dialog-close-r10 button').click()
                assert source.input_value()==before and owner.is_visible(),(label,key,'cancel mutated value or parent')
                owner.evaluate('el=>el.close()')
            # Dynamic clothing select uses the actual wardrobe renderer.
            page.locator('#look').evaluate('el=>el.click()')
            page.locator('#wardrobeCustomTab').click()
            hair=page.locator('#wardrobeControls60 select[data-appearance=hair]')
            hair.wait_for(state='attached')
            hair.locator('xpath=following-sibling::button[1]').click()
            assert page.locator('#expeditionChoiceDialog').is_visible()
            page.screenshot(path=str(OUT/f'all-options-wardrobe-{label}.png'))
            page.locator('#expeditionChoiceOptions [data-value="bob"]').click()
            assert hair.input_value()=='bob'
            page.locator('#wardrobeDialog').evaluate('el=>el.close()')
        assert not page.evaluate("performance.getEntriesByType('resource').some(r=>/\\/(rc8-battle-|v59-walk-battle-)/.test(r.name))"),label
        if touch:
            # Real handbook and solo expedition. Observe outgoing movement from actual touch,
            # not synthetic combat snapshots or direct calls into game logic.
            assert scroll_probes>=1,(label,'no overflowing ordinary dialog tested')
            page.locator('#menu').click() if not page.locator('#menuBody').is_visible() else None
            menu=page.locator('#menuBody')
            assert menu.evaluate('el=>el.scrollHeight>el.clientHeight+20')
            swipe_scroll(page,menu)
            # The three handbook selectors use the same landscape dialog and preserve native values.
            for key,choice,original in [('soloRole','ranger','vanguard'),('difficulty','casual','normal'),('expeditionRoute','random','standard')]:
                trigger=page.locator('#'+key+'Choice')
                assert trigger.is_visible() and not page.locator('#'+key).is_visible(),(label,key)
                trigger.click()
                dialog=page.locator('#expeditionChoiceDialog')
                assert dialog.is_visible()
                box=dialog.bounding_box()
                assert box['x']>=-1 and box['y']>=-1 and box['x']+box['width']<=w+1 and box['y']+box['height']<=h+1,(label,key,box)
                page.locator('#expeditionChoiceOptions [data-value="'+choice+'"]').click()
                assert page.locator('#'+key).input_value()==choice
                if key=='expeditionRoute':
                    assert page.locator('#routeVariant').is_visible()
                    trigger.click()
                    page.screenshot(path=str(OUT/f'final-patch-route-{label}.png'))
                    page.locator('#expeditionChoiceOptions [data-value="'+original+'"]').click()
                else:
                    trigger.click()
                    page.locator('#expeditionChoiceOptions [data-value="'+original+'"]').click()
            for mode in ['dungeon','defense']:
                thumb=page.locator('[data-mode="'+mode+'"] img')
                page.wait_for_function("mode=>{const i=document.querySelector('[data-mode='+mode+'] img');return i.complete&&i.naturalWidth>0&&i.getBoundingClientRect().width>=38}",arg=mode)
                thumb.scroll_into_view_if_needed()
                expected='v51-thumb-ruins.webp' if mode=='dungeon' else 'crystal.webp'
                assert thumb.get_attribute('src').endswith(expected),(label,mode,'wrong preview asset')
                page.screenshot(path=str(OUT/f'final-patch-thumb-{mode}-{label}.png'))
            page.locator('[data-mode="dungeon"]').click()
            page.wait_for_function("document.body.classList.contains('battle-mobile')&&!document.querySelector('[data-act=attack]').disabled&&document.querySelector('#sceneLoading64').hidden&&banyuPerformance()?.battleSheets===10",timeout=90000)
            if menu.is_visible():page.locator('#menu').click()
            for key in ['#worldMap','#todayR02','#dateOpen','#collectionOpen','#expeditions','#ambientStatus']:
                assert not page.locator(key).is_visible(),(label,'combat HUD life control visible',key)
            assert page.locator('#battleDetails').is_visible()
            assert page.locator('#battleHome').is_visible() and page.locator('#battleHome').evaluate('el=>!el.disabled'),(label,'return home hidden in combat')
            assert page.locator('#lifeMiniMap').is_hidden()
            assert page.locator('#controls .skills [data-act]:visible').count()==4,(label,'mobile expedition does not have four combat buttons')
            for ability in ('attack','skill','ultimate','dash'):
                key=page.locator('[data-act='+ability+']');assert key.is_visible() and key.evaluate("el=>getComputedStyle(el).borderTopLeftRadius==='50%'"),(label,ability,'not circular')
            assert page.locator('#battle').evaluate("el=>{const a=el.getBoundingClientRect(),b=document.querySelector('#battleMap').getBoundingClientRect();return Math.min(a.right,b.right)-Math.max(a.left,b.left)<=1||Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)<=1}"),(label,'radar overlaps battle HUD')
            assert page.locator('#battle').evaluate("el=>{const a=el.getBoundingClientRect(),e=document.querySelector('#notice'),b=e.getBoundingClientRect();return !e.getClientRects().length||Math.min(a.right,b.right)-Math.max(a.left,b.left)<=1||Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)<=1}"),(label,'notice overlaps battle HUD')
            assert page.locator('[data-act=attack]').evaluate("el=>{const a=el.getBoundingClientRect();return [...document.querySelectorAll('#controls [data-act]:not([hidden])')].filter(b=>b!==el&&b.getClientRects().length).every(b=>{const r=b.getBoundingClientRect();return a.width>r.width&&a.height>r.height})}"),(label,'attack must be largest')
            assert page.locator('#battle').evaluate('el=>el.offsetTop<=8&&el.offsetWidth>el.offsetHeight*2'),(label,'battle HUD not a top ribbon')
            page.screenshot(path=str(OUT/f'mobile-four-keys-{label}.png'),scale='css')
            assert page.locator('.battle-heading').evaluate("el=>{const a=el.getBoundingClientRect();return [...el.querySelectorAll('h2,button:not([hidden])')].every(c=>{const b=c.getBoundingClientRect();return b.left>=a.left-1&&b.right<=a.right+1&&b.top>=a.top-1&&b.bottom<=a.bottom+1})}"),(label,'battle heading row overflow')
            assert page.locator('#partyBars .member-hp').first.inner_text(),(label,'HP not visible')
            assert page.locator('#battle').evaluate("el=>!el.querySelector('.member-hp').matches('[hidden]')"),(label,'HP hidden')
            pad=page.locator('#joystick');zone=page.locator('#joystickZone');z=zone.bounding_box();r=pad.bounding_box()
            assert min(r['width'],r['height'])>=119,(label,r)
            assert pad.evaluate("el=>getComputedStyle(el).opacity==='0'")
            assert not page.locator('#autoGate').is_visible(),(label,'auto route during battle')
            assert zone.evaluate("""el=>{const b=el.getBoundingClientRect();return el.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}"""),(label,'joystick zone covered')
            attack=page.locator('[data-act="attack"]')
            assert attack.evaluate("""el=>{const b=el.getBoundingClientRect();return b.width>=50&&b.height>=50&&el.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}"""),(label,'attack covered or too small')
            rotated=page.evaluate('banyuDiagnostics().rotated')
            cdp=page.context.new_cdp_session(page);x=z['x']+z['width']/2;y=z['y']+z['height']/2
            dx,dy=(0,r['height']*.28) if rotated else (r['width']*.28,0)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':41}]})
            page.wait_for_function("document.querySelector('#joystickZone').classList.contains('active')")
            active=pad.bounding_box()
            assert abs(active['x']-r['x'])+abs(active['y']-r['y'])>5,(label,'wheel did not float')
            page.screenshot(path=str(OUT/f'final-patch-floating-{label}.png'))
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+dx,'y':y+dy,'id':41}]})
            page.wait_for_function("Math.abs(new DOMMatrix(getComputedStyle(document.querySelector('#stick')).transform).m41)>12")
            ar=attack.bounding_box();ax=ar['x']+ar['width']/2;ay=ar['y']+ar['height']/2
            dual_start=len(frames)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x+dx,'y':y+dy,'id':41},{'x':ax,'y':ay,'id':42}]})
            # Wait for actual WS traffic, not a fixed 400ms on a loaded software-rendered runner.
            deadline=time.monotonic()+3
            while time.monotonic()<deadline:
                dual=[json.loads(f) for f in frames[dual_start:] if isinstance(f,str)]
                if any(m.get('type')=='combat_move' and m.get('dx',0)>.3 for m in dual) and any(m.get('type')=='combat_aim' and m.get('hold') for m in dual):break
                page.wait_for_timeout(50)
            dual=[json.loads(f) for f in frames[dual_start:] if isinstance(f,str)]
            assert any(m.get('type')=='combat_move' and m.get('dx',0)>.3 for m in dual),(label,'second finger stopped movement')
            assert any(m.get('type')=='combat_aim' and m.get('hold') for m in dual),(label,'attack hold lost')
            assert all(abs(pad.bounding_box()[k]-active[k])<=1 for k in ('x','y','width','height')),(label,'second finger moved joystick origin')
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});cdp.detach()
            assert any(isinstance(f,str) and 'combat_attack' in f for f in frames),(label,'no simultaneous attack')
            page.wait_for_timeout(300)
            moves=[json.loads(f) for f in frames if isinstance(f,str) and 'combat_move' in f]
            assert any(m.get('dx',0)>.3 for m in moves),(label,'no combat movement sent')
            assert moves and abs(moves[-1].get('dx',1))<.01 and abs(moves[-1].get('dy',1))<.01,(label,'movement did not release')
            page.wait_for_function("getComputedStyle(document.querySelector('#stick')).transform==='none'&&!document.querySelector('#joystickZone').classList.contains('active')")
            cdp=page.context.new_cdp_session(page)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':43}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x-dx,'y':y-dy,'id':43}]})
            page.wait_for_function("Math.abs(new DOMMatrix(getComputedStyle(document.querySelector('#stick')).transform).m41)>12",timeout=5000)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchCancel','touchPoints':[]});cdp.detach()
            page.wait_for_function("getComputedStyle(document.querySelector('#stick')).transform==='none'")
            page.screenshot(path=str(OUT/f'mobile-combat-{label}.png'))
            page.locator('#battleHome').click()
            page.wait_for_function("!document.body.classList.contains('battle-mobile')&&banyuDiagnostics().zoomAllowed",timeout=30000)
            assert page.locator('#worldMap').is_visible(),(label,'life HUD not restored')
            assert page.locator('#lobby').is_hidden() and page.evaluate("banyuDiagnostics().player.scene==='home'&&banyuDiagnostics().connection.connected"),(label,'returned to login instead of home')
            assert not page.locator('#joystick').is_visible(),(label,'joystick did not hide after expedition')
            print('PASS mobile scroll probes, handbook, real expedition joystick:',label,scroll_probes,flush=True)
            # The original common flower bed uses action, not garden44's menu.
            tap_world(page,'garden','action')
            page.wait_for_function("()=>{const p=banyuDiagnostics().player;return p.scene==='home'&&Math.hypot(p.x-360,p.y-420)<=110&&document.querySelector('#tapStop').hidden}",timeout=30000)
            page.screenshot(path=str(OUT/f'feedback-common-garden-{label}.png'))
            # Scenic seat uses the actual solo world mode and server anchor.
            tap_world(page,'scenic','atmosphere')
            page.wait_for_function("()=>{const p=banyuDiagnostics().player;return p.scene==='home'&&Math.hypot(p.x-460,p.y-310)<2&&document.querySelector('#tapStop').hidden}",timeout=30000)
            page.screenshot(path=str(OUT/f'feedback-solo-seat-{label}.png'))
            tap_world(page,'merchant','life')
            page.wait_for_function("document.querySelector('#lifeDialog').open",timeout=30000)
            page.locator('#lifeDialog .dialog-close-r10 button').click()
            page.wait_for_function('banyuDiagnostics().zoomAllowed',timeout=5000)
            # Natural timing: no fabricated message, clock or renderer state.
            page.wait_for_function("banyuAmbientSpeech().some(b=>b.key==='ambient-speech-home-merchant'&&b.text&&b.width>0&&b.height>0&&b.readable)",timeout=45000)
            assert page.evaluate("banyuAmbientSpeech().length===1&&banyuAmbientSpeech()[0].readable&&!document.querySelector('dialog[open]')")
            page.screenshot(path=str(OUT/f'feedback-npc-speech-{label}.png'))
            tap_world(page,'garden44','life')
            page.wait_for_function("document.querySelector('#lifeDialog').open",timeout=30000)
            assert page.evaluate("()=>{const p=banyuDiagnostics().player;return p.scene==='home'&&[[570,200],[530,270],[570,270],[610,270]].some(([x,y])=>Math.hypot(p.x-x,p.y-y)<=60)}"),(label,'object tap moved away from garden')
            assert page.locator('#lifeDialog .dialog-title-r11').inner_text()==page.locator('#lifeTitle').inner_text(),(label,'stale life title')
            page.screenshot(path=str(OUT/f'mobile-object-{label}.png'))
            page.locator('#lifeDialog .dialog-close-r10 button').click()
            page.wait_for_function('banyuDiagnostics().zoomAllowed',timeout=5000)
            page.locator('#zoomControlsR08').wait_for(state='visible',timeout=5000)
            assert page.locator('#zoomControlsR08').is_visible(),(label,'life modal did not restore controls')
            # Prepare NPC test through real map navigation, never mutate game state.
            page.locator('#worldMap').click()
            page.locator('#worldChart [aria-label="神秘森林"]').click()
            page.locator('#atlasStart').click()
            page.locator('#navWalk').click()
            page.wait_for_function("banyuDiagnostics().player?.scene==='forest'&&banyuDiagnostics().zoomAllowed",timeout=30000)
            tap_world(page,'walker','npc')
            page.wait_for_function("document.querySelector('#npcDialog').open&&document.querySelector('#npcOptions').children.length>0",timeout=30000)
            assert '小岚' in page.locator('#npcName').inner_text()
            assert ' · ' in page.locator('#npcTitle').inner_text(),(label,'missing live resident routine')
            assert page.locator('#npcLine').get_attribute('aria-label'),(label,'missing resident greeting')
            page.screenshot(path=str(OUT/f'living-world-ii-dialogue-{label}.png'))
            page.locator('#npcRegionStory').get_by_role('button',name='听听居民的故事').click()
            page.locator('#npcRegionStory').get_by_text('小岚的林间笔记').wait_for(state='visible')
            page.locator('#npcRegionStory').get_by_role('button',name='领取故事委托').click()
            page.wait_for_function("document.querySelector('#npcRegionStory').textContent.includes('已领取')",timeout=10000)
            page.screenshot(path=str(OUT/f'rebirth-iv-resident-{label}.png'))
            assert any(isinstance(f,str) and '"npc_dialogue"' in f and 'walker' in f for f in frames)
            assert page.locator('#npcDialog .dialog-title-r11').inner_text()==page.locator('#npcName').inner_text(),(label,'stale NPC title')
            page.screenshot(path=str(OUT/f'mobile-npc-{label}.png'))
            page.locator('#npcDialog .dialog-close-r10 button').click()
            page.wait_for_function('banyuDiagnostics().zoomAllowed',timeout=5000)
            page.locator('#zoomControlsR08').wait_for(state='visible',timeout=5000)
            assert page.locator('#zoomControlsR08').is_visible(),(label,'NPC modal did not restore controls')
            # Forest -> home -> town must cross two real authoritative land gates without another click.
            page.locator('#worldMap').click()
            page.locator('#worldChart [aria-label="海滨小镇"]').click()
            start_frames=len(frames)
            page.locator('#atlasAuto').click()
            page.wait_for_function("banyuDiagnostics().player?.scene==='town'&&banyuDiagnostics().zoomAllowed",timeout=60000)
            entries=[json.loads(x) for x in frames[start_frames:] if isinstance(x,str) and '"type":"navigation"' in x and '"action":"enter"' in x]
            assert [x.get('destination') for x in entries]==['home','town'],(label,entries)
            page.wait_for_function("document.querySelector('#tapStop').hidden&&document.querySelector('#navWalk').textContent==='自动前往'",timeout=5000)
            page.screenshot(path=str(OUT/f'rebirth-i-town-{label}.png'))
            # Starting a new journey then pressing a manual direction must cancel auto without losing the route.
            page.locator('#worldMap').click();page.locator('#worldChart [aria-label="神秘森林"]').click();page.locator('#atlasAuto').click()
            page.wait_for_function("!document.querySelector('#tapStop').hidden&&document.querySelector('#navWalk').textContent==='暂停寻路'",timeout=10000)
            page.keyboard.press('a')
            page.wait_for_function("document.querySelector('#tapStop').hidden&&document.querySelector('#navWalk').textContent==='自动前往'",timeout=5000)
            page.locator('#navCancel').click()
            assert page.locator('#navCancel').is_hidden(),(label,'cancel did not clear route')
            page.locator('#worldMap').click()
            page.locator('#mapListToggle').click()
            page.locator('#mapDestinations .map-destination').filter(has_text='海岸家园').get_by_role('button',name='快旅').click()
            page.wait_for_function("banyuDiagnostics().player?.scene==='home'&&banyuDiagnostics().zoomAllowed",timeout=30000)
            page.wait_for_function("!banyuDiagnostics().arrivalPending&&document.querySelector('#arrivalBanner').hidden",timeout=12000)
            assert page.evaluate('banyuDiagnostics().zoom===1&&banyuDiagnostics().anchor===null'),(label,'scene change retained camera anchor')
            # After a real round trip, move again, reopen the garden, and return
            # to unobstructed ground input. No injected positions or UI state.
            before=page.evaluate('banyuDiagnostics().player')
            tap_world(page,ground=True)
            page.wait_for_function("p=>{const q=banyuDiagnostics().player;return Math.hypot(q.x-p.x,q.y-p.y)>25}",arg=before,timeout=15000)
            page.wait_for_function("document.querySelector('#tapStop').hidden",timeout=30000)
            tap_world(page,'garden44','life')
            page.wait_for_function("document.querySelector('#lifeDialog').open",timeout=30000)
            assert page.evaluate("()=>{const p=banyuDiagnostics().player;return p.scene==='home'&&[[570,200],[530,270],[570,270],[610,270]].some(([x,y])=>Math.hypot(p.x-x,p.y-y)<=60)}"),(label,'object tap moved away from garden')
            page.screenshot(path=str(OUT/f'mobile-life-roundtrip-{label}.png'))
            page.locator('#lifeDialog .dialog-close-r10 button').click()
            page.wait_for_function('banyuDiagnostics().zoomAllowed',timeout=5000)
            assert not page.locator('dialog[open]').count() and not page.locator('#joystick').is_visible()
            print('PASS actual ground movement, object and NPC dialogue, roundtrip and repeat life interaction:',label,flush=True)
        # Verify returning to the real lobby suspends Phaser; rejoining wakes
        # the same loaded game with no battle atlases in the life scene.
        page.locator('#moreToggle').click()
        if not page.locator('#returnLobby').is_visible():page.locator('#moreToggle').click()
        page.locator('#returnLobby').click()
        page.wait_for_function("!banyuDiagnostics().renderRunning&& !banyuDiagnostics().connection.connected&&!banyuDiagnostics().musicPlaying")
        page.locator('#join').click()
        page.wait_for_function("banyuDiagnostics().renderRunning&&banyuDiagnostics().connection.connected&&banyuDiagnostics().zoomAllowed",timeout=60000)
        page.wait_for_function('banyuDiagnostics().musicPlaying',timeout=10000)
        assert '1/6' in page.locator('#storyOpen').get_attribute('aria-label'),(label,'story progress lost after reconnect')

        # Real connected home district: no fixture or teleport, actual map route and farm panel.
        page.locator('#worldMap').click();page.locator('#worldChart [aria-label="海岸牧场"]').click();page.locator('#atlasAuto').click()
        page.wait_for_function("banyuDiagnostics().player?.scene==='coastfarm'&&banyuDiagnostics().zoomAllowed",timeout=60000)
        page.screenshot(path=str(OUT/f'rebirth-ii-farm-{label}.png'))
        # LIVING WORLD I: capture actual world after the arrival banner, not a concept image.
        page.wait_for_function("!banyuDiagnostics().arrivalPending&&document.querySelector('#arrivalBanner').hidden",timeout=12000)
        page.screenshot(path=str(OUT/f'living-world-ii-farm-{label}.png'))
        if not page.locator('#farmOpen').is_visible():page.locator('#moreToggle').click()
        page.locator('#farmOpen').click();assert page.locator('#farmDialog').is_visible()
        assert page.locator('#farmDialog > #farmTabs').count()==1
        page.locator('#farmContent [data-farm=chicken]').get_by_role('button',name='自动前往').click()
        page.wait_for_function("(()=>{const p=banyuDiagnostics().player;return p.scene==='coastfarm'&&Math.hypot(p.x-350,p.y-320)<=55&&document.querySelector('#tapStop').hidden})()",timeout=30000)
        if not page.locator('#farmOpen').is_visible():page.locator('#moreToggle').click()
        page.locator('#farmOpen').click()
        chicken=page.locator('#farmContent [data-farm=chicken]')
        chicken.get_by_role('button',name='投喂').click()
        page.wait_for_function("document.querySelector('#farmContent [data-farm=chicken]').textContent.includes('成长中')",timeout=10000)
        page.screenshot(path=str(OUT/f'rebirth-ii-feed-{label}.png'))
        page.locator('[data-farm-tab=catalogue]').click();assert page.locator('.farm-catalogue article').count()==12
        assert page.locator('.farm-catalogue article[data-found=true]').count()==3
        page.screenshot(path=str(OUT/f'rebirth-iii-catalogue-{label}.png'))
        page.locator('[data-farm-tab=trade]').click();assert page.locator('#farmContent [data-farm=chicken]').get_by_role('button',name='出售1份').is_disabled()
        page.screenshot(path=str(OUT/f'rebirth-iii-trade-{label}.png'))
        page.locator('[data-farm-tab=quests]').click();assert page.locator('#farmContent [data-farm=fisher]').count()==1
        assert page.locator('#farmContent [data-farm=order-chicken]').count()==1
        page.screenshot(path=str(OUT/f'rebirth-ii-quests-{label}.png'))
        page.locator('#farmDialog .dialog-close-r10 button').click()
        # New district through the authoritative farm gate; discover a real landmark via journal navigation.
        page.locator('#worldMap').click();page.locator('#worldChart [aria-label="隐秘海湾"]').click();page.locator('#atlasAuto').click()
        page.wait_for_function("banyuDiagnostics().player?.scene==='hiddenbay'&&banyuDiagnostics().zoomAllowed",timeout=60000)
        page.screenshot(path=str(OUT/f'rebirth-v-bay-{label}.png'))
        page.locator('#storyOpen').click();page.locator('#regionOpen').click();page.locator('#regionDialog').wait_for(state='visible')
        page.locator('[data-region-tab=wild]').click();assert page.locator('#regionContent [data-secret]').count()==12
        page.locator('[data-secret=bay_arch]').get_by_role('button',name='寻找线索').click()
        page.wait_for_function("(()=>{const p=banyuDiagnostics().player;return p.scene==='hiddenbay'&&Math.hypot(p.x-480,p.y-240)<=55&&document.querySelector('#tapStop').hidden})()",timeout=30000)
        page.locator('#storyOpen').click();page.locator('#regionOpen').click();page.locator('#regionDialog').wait_for(state='visible');page.locator('[data-region-tab=wild]').click()
        page.locator('[data-secret=bay_arch]').get_by_role('button',name='调查').click()
        page.locator('[data-secret=bay_arch][data-found=true]').wait_for(state='visible',timeout=10000)
        page.screenshot(path=str(OUT/f'rebirth-v-secret-{label}.png'))
        assert page.locator('[data-secret=bay_arch]').get_by_role('button',name='调查').count()==0,(label,'claimed landmark still rewardable')
        page.screenshot(path=str(OUT/f'living-world-iv-catalogue-{label}.png'))
        page.locator('#regionDialog .dialog-close-r10 button').click()
        page.locator('#worldMap').click();page.locator('#worldChart [aria-label="听风竹林"]').click();page.locator('#atlasAuto').click()
        page.wait_for_function("banyuDiagnostics().player?.scene==='bamboo'&&banyuDiagnostics().zoomAllowed",timeout=90000)
        page.screenshot(path=str(OUT/f'rebirth-v-bamboo-{label}.png'))
        # LIVING WORLD I: capture actual world after the arrival banner, not a concept image.
        page.wait_for_function("!banyuDiagnostics().arrivalPending&&document.querySelector('#arrivalBanner').hidden",timeout=12000)
        page.screenshot(path=str(OUT/f'living-world-v-bamboo-{label}.png'))
        page.locator('#worldMap').click();page.locator('#worldChart [aria-label="失落遗迹"]').click();page.locator('#atlasAuto').click()
        page.wait_for_function("banyuDiagnostics().player?.scene==='lostruins'&&banyuDiagnostics().zoomAllowed",timeout=60000)
        page.screenshot(path=str(OUT/f'rebirth-v-ruins-{label}.png'))
        page.locator('#worldMap').click();page.locator('#worldChart [aria-label="海岸家园"]').click();page.locator('#atlasAuto').click()
        page.wait_for_function("banyuDiagnostics().player?.scene==='home'&&banyuDiagnostics().zoomAllowed",timeout=90000)
        if touch:
            samples=[]
            for i in range(7):
                if i:page.wait_for_timeout(15000)
                snap=page.evaluate("""()=>({renderer:banyuPerformance(),connected:banyuDiagnostics().connection.connected,reconnects:banyuDiagnostics().connection.reconnects,heap:performance.memory?.usedJSHeapSize??null})""")
                samples.append(snap)
                assert snap['connected'] and snap['renderer'] and snap['renderer']['samples']>0,(label,'mobile soak disconnected or renderer inactive',snap)
            (OUT/f'mobile-soak-{label}.json').write_text(json.dumps({'environment':'headless Chromium software rendering','durationMs':90000,'samples':samples},indent=2),encoding='utf-8')
            first,last=samples[0]['renderer'],samples[-1]['renderer']
            assert last['textureRGBABytes']<=first['textureRGBABytes']+64*1024*1024,(label,'texture estimate grew unexpectedly')
            assert last['textureSources']<=first['textureSources']+32,(label,'texture sources grew unexpectedly')
            assert samples[-1]['reconnects']==samples[0]['reconnects'],(label,'unexpected reconnect in soak')
            print('PASS 90s mobile idle soak:',label,flush=True)
        assert not errors,(label,errors)
        print('PASS actual HTTP, module loading, login, input, modal layout, render suspend/resume:',label,flush=True)
    except Exception:
        page.screenshot(path=str(OUT/f'mobile-failure-{label}.png'))
        print('MOBILE FAILURE',label,json.dumps(page.evaluate('window.banyuDiagnostics?.()'),ensure_ascii=False),flush=True)
        raise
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
                    failures=[]
                    for label,w,h,touch in [('landscape-small',568,300,True),('portrait-small',320,568,True),('desktop',1280,720,False)]:
                        for probe in (verify_navigation,run,verify_variant_modes):
                            try:probe(browser,label,w,h,touch)
                            except Exception as exc:
                                import traceback;traceback.print_exc();failures.append((label,probe.__name__,str(exc)))
                    assert not failures,failures
                finally:browser.close()
        finally:proc.terminate();proc.wait(timeout=10)

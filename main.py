import asyncio, json, math, os, re, secrets, sqlite3, time, random
from pathlib import Path
from contextlib import closing
from activities import migrate, handle, tick
import combat
import adventure
import life
import town
import exploration
import party
import navigation
import atmosphere
import companionship
import homecoming
import dates57
import collections58
import together59
import house60
import decor60
import yard60
import appearance60
import pets60
import hearth60
import memories60
import story_rebirth
import coastfarm
import region_journey
import wildjourney
import prosperity
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

ROOT=Path(__file__).parent
DB=Path(os.getenv('GAME_DB',str(ROOT/'data'/'world.db')))
DB.parent.mkdir(parents=True,exist_ok=True)
@asynccontextmanager
async def lifespan(app):
    # Prepare the persistent schema before declaring the service ready.
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS worlds (code TEXT PRIMARY KEY, state TEXT NOT NULL)')
        db.execute('SELECT code, state FROM worlds LIMIT 1').fetchone()
    async def loop():
        while True:
            await asyncio.sleep(.08)
            for r in list(rooms.values()):
                async with r['lock']:
                    fight = r.get('combat')
                    t=time.time()
                    date_before=bool(r.get('date57'));dates57.active(r)
                    date_changed=date_before and not r.get('date57')
                    home_update=bool(r['players']) and homecoming.sync(r['world'],t)
                    if home_update:save(r)
                    pending=bool(r.get('invite'))
                    legacy_settled=settle_legacy(r,t)
                    if legacy_settled:save(r)
                    advance_invite(r,t)
                    if fight and combat.step(r,t):
                        if fight.get('phase')=='won' and not fight.get('journal33'):
                            fight['journal33']=True;exploration.record(r['world'],'combat','共同通关'+('地下遗迹' if fight['mode']=='dungeon' else '守卫水晶'),t)
                        save(r)
                    exploration.cleanup_fishing(r,t)
                    party_update,party_save=party.step(r,t)
                    if party_save:save(r)
                    if companionship.tick(r,t,walkable):save(r)
                    ambient_update=atmosphere.step(r,t,walkable)
                    pose_changed=False
                    for actor in r['players'].values():
                        before=actor.get('lifePose');life.clear_stale_pose(r,actor,t);pose_changed|=bool(before and not actor.get('lifePose'))
                    if pose_changed or date_changed or home_update or legacy_settled or pending or fight or r.get('combat') or party_update or (ambient_update and t-r.get('last_broadcast',0)>=.24): await broadcast(r)
    task=asyncio.create_task(loop())
    app.state.simulation_task=task
    try: yield
    finally:
        task.cancel()
        try: await task
        except asyncio.CancelledError: pass
app=FastAPI(title='伴屿 Together Isle',lifespan=lifespan)
rooms={}
TRAIL=[(360,310),(480,210),(720,258),(850,240),(850,480)]
spots={'garden':(360,420),'fish':(850,480),'park':(850,200),'home':(360,210),'bridge':(600,340)}

def load(code):
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS worlds (code TEXT PRIMARY KEY, state TEXT NOT NULL)')
        row=db.execute('SELECT state FROM worlds WHERE code=?',(code,)).fetchone()
    return dict({'furniture': [], 'profiles': {}}, **json.loads(row[0])) if row else {'furniture':[], 'profiles':{}, 'coins':0,'plants':[],'decor':0,'bridge':0,'pet':0,'owners':{},'events':[]}

def save(r):
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('INSERT OR REPLACE INTO worlds VALUES (?,?)',(r['code'],json.dumps(r['world'],ensure_ascii=False)))

def room(code):
    fresh=code not in rooms
    if fresh: rooms[code]={'code':code,'world':migrate(load(code)),'players':{},'sockets':{},'lock':asyncio.Lock(),'race':None,'activity':None,'bond':None}
    life.data(rooms[code]['world']);life.home_data(rooms[code]['world']);life.flower_data(rooms[code]['world']);life.design_data(rooms[code]['world']);town.data(rooms[code]['world']);exploration.data(rooms[code]['world']);exploration.pet_data(rooms[code]['world']);party.data(rooms[code]['world'])
    if fresh:collections58.sync(rooms[code]['world']);together59.data(rooms[code]['world']);house60.data(rooms[code]['world']);decor60.data(rooms[code]['world']);yard60.data(rooms[code]['world']);pets60.data(rooms[code]['world']);hearth60.data(rooms[code]['world']);memories60.data(rooms[code]['world'])
    return rooms[code]

def state(r, viewer=None, timestamp=None, shared=None):
    timestamp=time.time() if timestamp is None else timestamp
    # Common state is assembled once per broadcast. Viewer-only fields are projected
    # without mutating that common snapshot; puzzle symbols must never reach slot 1.
    if shared is None:
        shared={'type':'state','memory60':memories60.summary(r['world']),'collections58':collections58.snapshot(r,timestamp),'dates57':dates57.snapshot(r,timestamp,walkable),'homecoming':None,'world':{k:v for k,v in r['world'].items() if k not in ('owners','profiles','home56','appearance60','memories60')},'players':[{k:v for k,v in p.items() if k not in ('last','cool')} for p in r['players'].values()],'race':r['race'],'activity':r.get('activity'),'bond':r.get('bond'),'combat':r.get('combat'),'invite':r.get('invite'),'party':r.get('party'),'navigation':navigation.snapshot(r),'secrets':navigation.secret_snapshot(r,timestamp),'atmosphere':atmosphere.snapshot(r,timestamp),'now':timestamp,'exploration':{'voyage':r.get('voyage33'),'fishing':r.get('fishing33',{}),'event':exploration.event(timestamp)}}
    result=dict(shared)
    result['homecoming']=homecoming.snapshot(r['world'],viewer)
    result['story_rebirth']=story_rebirth.snapshot(r,viewer)
    result['coastfarm']=coastfarm.snapshot(r['world'],timestamp)
    result['region_journey']=region_journey.snapshot(r['world'])
    result['wildjourney']=wildjourney.snapshot(r['world'],timestamp)
    result['prosperity']=prosperity.snapshot(r['world'],timestamp)
    if viewer==1 and result['activity'] and result['activity']['kind']=='puzzle':
        result['activity']={k:v for k,v in result['activity'].items() if k!='symbols'}
    return result

async def broadcast(r):
    timestamp=time.time();r['last_broadcast']=timestamp
    sockets=list(r['sockets'].items())
    if not sockets:return
    shared=state(r,None,timestamp)
    async def deliver(token,ws):
        try: await asyncio.wait_for(ws.send_json(state(r,r['players'][token]['id'],timestamp,shared)),.35)
        except Exception: pass
    # A slow client cannot delay delivery to the other player indefinitely.
    await asyncio.gather(*(deliver(token,ws) for token,ws in sockets))

@app.get('/healthz')
def health():
    from fastapi.responses import JSONResponse
    task=getattr(app.state,'simulation_task',None)
    if task is None or task.done():
        return JSONResponse({'status':'unavailable'},status_code=503)
    try:
        # mode=rw prevents a missing database from silently being recreated.
        with closing(sqlite3.connect(DB.resolve().as_uri()+'?mode=rw',uri=True,timeout=1)) as db:
            db.execute('SELECT code, state FROM worlds LIMIT 1').fetchone()
        return {'status':'ok'}
    except sqlite3.Error:
        return JSONResponse({'status':'unavailable'},status_code=503)

def event(r,msg):
    r['world']['events']=(r['world']['events']+[msg])[-8:]

def notify(r,text):
    event(r,text);save(r)

def settle_legacy(r,t):
    """Finish legacy challenges by server time, even without client input."""
    changed=False
    expired=tick(r,t)
    if expired:event(r,expired);changed=True
    race=r.get('race')
    if race and t>=race['end']:
        score=sum(race['scores']);r['world']['coins']+=score
        event(r,f'星星挑战结束，共获得 {score} 金币');r['race']=None;changed=True
    return changed

def legacy_blocked(r,kind):
    if kind=='move':return bool(r.get('combat'))
    return bool(r.get('combat') or r.get('party')) and kind in (
        'action','explore','trail_check','decorate','remove_decor','interior','interior_remove',
        'activity_start','activity_input','activity_leave','star','album')

def idle_move(kind,vector,changed,r):
    return kind=='move' and vector==(0,0) and not changed and not r.get('party')

def new_invite(r,p,kind,t):
    if r.get('date57'):return '请先结束当前约会'
    if len(r['players'])!=2 or r.get('invite'): return '已有邀请或伙伴不在线'
    if kind in ('dungeon','defense') and any(life.scene(q)!='home' for q in r['players'].values()):return '请两位旅人先回到海岸'
    if kind.startswith('party_') and not party.ready(r):return '请两人一起到游乐园广场'
    if r.get('party'):return '请先结束当前游乐园挑战'
    if kind=='sail' and not town.can_sail(r):return '请两位旅人一起靠近小镇码头'
    if kind=='leave':
        if not r.get('combat'):return '没有正在进行的远征'
    elif r.get('combat') or r.get('activity') or r.get('race'):return '请先结束当前挑战'
    if kind in companionship.MODES or kind=='ride':
        q=next(q for q in r['players'].values() if q['id']!=p['id'])
        if not companionship.available(r,p,q) or (kind=='ride' and life.scene(p) not in companionship.BIKE_SCENES):return '请靠近伙伴'
        if r.get('bond'):return '请先结束当前同行'
        if kind in companionship.MODES and not companionship.mode_allowed(kind,life.scene(p)):return '晚安拥抱请在卧室进行'
    r['invite']={'id':secrets.token_hex(8),'kind':kind,'by':p['id'],'name':p['name'],'phase':'pending','until':t+15,'roles':{'0':'vanguard','1':'support'},'ready':{'0':False,'1':False}}
    return '已发出邀请'

def invite_action(r,p,m,t):
    inv=r.get('invite'); i=p['id']; k=m.get('type')
    if k=='date_invite':
        key=m.get('spot')
        if life.solo(r):return dates57.start(r,key,t,walkable) or '开始独自赏景'
        if not dates57.seats(r,key,walkable):return '请两人先抵达约会点并结束其他互动'
        return new_invite(r,p,'date_'+key,t)
    if k=='party_invite':
        mode=m.get('mode')
        if mode=='random':mode=random.choice(list(party.NAMES))
        if not isinstance(mode,str) or mode not in party.NAMES:return '未知小游戏'
        if life.solo(r):
            if life.busy(r) or not party.start(r,mode,t):return '请先到游乐园广场并结束其他活动'
            return '个人挑战开始'
        return new_invite(r,p,'party_'+mode,t)
    if k=='town_invite':
        dest=m.get('destination')
        if dest is not None and (not isinstance(dest,str) or dest not in exploration.ISLANDS):return '未知海岛'
        if life.solo(r):
            if life.busy(r) or r.get('bond') or not town.launch(r,p['id']):return '请先结束活动并靠近码头'
            exploration.begin(r,dest);return '独自出海，享受海风'
        msg=new_invite(r,p,'sail',t)
        if r.get('invite') is not inv and r.get('invite'):r['invite']['destination']=dest
        return msg
    if k=='combat_start':
        mode=m.get('mode')
        if mode not in ('dungeon','defense'):return '未知副本'
        difficulty=m.get('difficulty')
        if difficulty is not None and (not isinstance(difficulty,str) or difficulty not in adventure.DIFFICULTIES or mode!='dungeon'):return '未知难度'
        route=m.get('route')
        if route is not None and (not isinstance(route,str) or route not in adventure.ROUTE_MODES or not difficulty or mode!='dungeon'):return '未知远征路线'
        if life.solo(r):
            role=m.get('role','vanguard')
            if not isinstance(role,str) or role not in combat.ROLES:return '未知职业'
            if life.busy(r) or not combat.start(r,mode,t,{str(i):role},difficulty,route):return '请先回到海岸并结束其他活动'
            return '个人远征开始'
        old=r.get('invite');msg=new_invite(r,p,mode,t)
        if not old and r.get('invite') and difficulty:
            r['invite']['difficulty']=difficulty;r['invite']['route']=route or 'standard'
        return msg
    if k=='combat_leave':
        if life.solo(r) and r.get('combat'):
            adventure.settle_endless(r,t,'retreated');r['combat']=None;return '已返回个人小岛'
        if r.get('combat') and r['combat']['phase']!='playing':r['combat']=None;return '已返回家园'
        return new_invite(r,p,'leave',t)
    if k=='interaction':
        kind=m.get('action')
        if kind=='stop':
            if life.scene(p)=='sea':return '请先返回港口'
            riding=(r.get('bond') or {}).get('mode')=='ride'
            r['bond']=None;return '已下车，慢慢欣赏风景' if riding else '结束双人同行'
        if kind in ('ride_style','ride_swap'):return companionship.bike_action(r,p,m)
        if kind=='ride' and life.solo(r):
            if inv:return '请先结束当前邀请'
            return companionship.bike_start(r,p,t,walkable) or '开始独自骑行'
        if not isinstance(kind,str) or (kind not in companionship.MODES and kind!='ride'):return None
        if inv and inv['kind']==kind and inv['by']!=i and inv['phase']=='pending':
            m={'type':'invite_accept','id':inv['id']};k=m['type']
        else:return new_invite(r,p,kind,t)
    if not inv or m.get('id')!=inv['id'] or t>=inv['until']:return None
    if k=='invite_cancel' and (i==inv['by'] or inv['phase']!='pending'):
        r['invite']=None;return '已取消邀请'
    if k=='invite_reject' and i!=inv['by'] and inv['phase']=='pending':r['invite']=None;return '伙伴拒绝了邀请'
    if k=='invite_accept' and i!=inv['by'] and inv['phase']=='pending':
        if len(r['players'])!=2:return None
        if inv['kind'] in ('dungeon','defense'):
            if r.get('combat') or r.get('activity') or r.get('race'):r['invite']=None;return '已有挑战，邀请失效'
            inv['phase']='ready';inv['until']=t+60;return '请选择职业并准备'
        if inv['kind']=='leave':adventure.settle_endless(r,t,'retreated');r['combat']=None
        elif inv['kind'].startswith('party_'):
            if not party.start(r,inv['kind'][6:],t):r['invite']=None;return '请两人重新到广场集合'
        elif inv['kind']=='sail':
            if not town.launch(r,inv['by']):r['invite']=None;return '请两位旅人一起靠近码头'
            exploration.begin(r,inv.get('destination'))
        elif inv['kind'].startswith('date_'):
            error=dates57.start(r,inv['kind'][5:],t,walkable)
            if error:r['invite']=None;return error
        elif inv['kind'] in companionship.MODES:
            error=companionship.start(r,inv['by'],inv['kind'],t,walkable)
            if error:r['invite']=None;return error
        elif inv['kind']=='ride':
            leader=next(q for q in r['players'].values() if q['id']==inv['by'])
            error=companionship.bike_start(r,leader,t,walkable)
            if error:r['invite']=None;return error
        r['invite']=None;return '双方确认成功'
    if inv['phase']=='ready':
        slot=str(i)
        if k=='invite_role' and m.get('role') in combat.ROLES:inv['roles'][slot]=m['role'];inv['ready'][slot]=False
        elif k=='invite_ready':
            inv['ready'][slot]=not inv['ready'][slot]
            if all(inv['ready'].values()):inv['phase']='countdown';inv['until']=t+3
    return None

def advance_invite(r,t):
    inv=r.get('invite')
    if not inv or t<inv['until']:return
    r['invite']=None
    if inv['phase']=='countdown' and combat.start(r,inv['kind'],t,inv['roles'],inv.get('difficulty'),inv.get('route')):notify(r,'远征开始！')
    else:notify(r,'邀请已失效')

def resume_combat(r,slot,t):
    g=r.get('combat')
    if not g:return
    a=g['actors'].get(str(slot))
    if a:a['online']=True;a['hold']=False;a['dx']=a['dy']=0
    if g.get('pausedAt') and len(r['players'])==life.required_players(r) and g['phase']=='playing':
        delta=t-g.pop('pausedAt');g['last']=t;g['end']+=delta;g['next']+=delta;g['started']+=delta
        for a in g['actors'].values():
            for k in ('attack',*combat.COOLDOWNS,'shield','dashUntil','regenAt'):
                if a[k]>0:a[k]+=delta
            a['buffs']={k:v+delta for k,v in a['buffs'].items()};a['hold']=False;a['dx']=a['dy']=0;a.pop('pose',None);a.pop('hurtUntil',None)
        for e in g['enemies']:
            e['next']+=delta
            if e.get('slowUntil'):e['slowUntil']+=delta
            if e.get('cast'):e['cast']['until']+=delta
            if e.get('link'):e['link']['until']+=delta
            if e.get('linkCooldown'):e['linkCooldown']+=delta
        if g.get('sigils'):g['sigils']['until']+=delta
        for tower in g['towers']:tower['next']+=delta
        g['fx']=[]

def walkable(x,y,w):
    l,top,r,bottom=navigation.HOME_BOUNDS
    cx,cy,rx,ry=navigation.HOME_ELLIPSE
    if not (l<=x<=r and top<=y<=bottom) or ((x-cx)/rx)**2+((y-cy)/ry)**2>1: return False
    if 285<x<435 and 145<y<227: return False
    if ((x-902)/79)**2+((y-480)/50)**2<1 and x>861: return False
    if not w['bridge'] and 575<x<625 and 310<y<370: return False
    return True

def near(p,spot): return math.hypot(p['x']-spots[spot][0],p['y']-spots[spot][1])<110

# Keep safe land positions for reconnects during the current server process.
# Never resume a transient voyage, arena or disconnected combat position.
def remember_position(r,p):
    cache=r.setdefault('resume45',{})
    cache.pop(p['id'],None)
    if r.get('combat') or r.get('party') or r.get('race') or r.get('activity'):return
    if life.scene(p) in ('home','interior','town','forest','mountain','cave',yard60.SCENE,coastfarm.SCENE,*wildjourney.NAMES,*house60.ROOMS):
        cache[p['id']]=(life.scene(p),p['x'],p['y'])

def restore_position(r,p,t):
    saved=r.get('resume45',{}).pop(p['id'],None)
    if not saved or r.get('combat'):return
    scene,x,y=saved;w=r['world']
    if not navigation.unlocked(w,scene):return
    valid=walkable(x,y,w) if scene=='home' else life.walkable(w,x,y) if scene=='interior' else house60.walkable(w,scene,x,y) if scene in house60.ROOMS else yard60.walkable(w,x,y) if scene==yard60.SCENE else town.walkable(x,y) if scene=='town' else navigation.walkable(scene,x,y) if scene in navigation.OBSTACLES else False
    if valid:p.update(scene=scene,x=x,y=y,portal_at=t+1.2)

def detach_player_r13(r,token,ws,t):
    """Room lock must be held. A stale socket cannot detach a replacement."""
    if r['sockets'].get(token) is not ws:return False
    p=r['players'].get(token)
    if p is None:
        r['sockets'].pop(token,None);return True
    slot=p['id']
    if r.get('party'):party.cancel(r,t);save(r)
    if life.scene(p) in ('sea','island'):town.land(r);exploration.clear(r)
    dates57.stop(r);remember_position(r,p)
    r['sockets'].pop(token,None);r['players'].pop(token,None)
    r['bond']=None;r['activity']=None;r['invite']=None
    g=r.get('combat')
    if g and g['phase']=='playing':
        g.setdefault('pausedAt',t)
        a=g['actors'].get(str(slot))
        if a:a['online']=False;a['hold']=False;a['dx']=a['dy']=0
    return True

def origin_allowed(origin,configured=None):
    """Optional exact browser origin allowlist. Not an authentication mechanism."""
    if configured is None:configured=os.getenv('GAME_ALLOWED_ORIGINS','')
    allowed={v.strip() for v in configured.split(',') if v.strip()}
    return not allowed or origin in allowed

@app.websocket('/ws/{code}')
async def play(ws:WebSocket,code:str):
    if not origin_allowed(ws.headers.get('origin')):
        await ws.close(code=1008);return
    await ws.accept(); code=code.upper(); token=None; r=None
    try:
        solo=re.fullmatch('S-[A-F0-9]{32}',code) is not None
        if not solo and not re.fullmatch('[A-Z0-9]{6,12}',code):
            await ws.send_json({'type':'error','message':'房间码格式错误'}); return
        hello=await asyncio.wait_for(ws.receive_json(),10)
        if not isinstance(hello,dict):
            await ws.send_json({'type':'error','message':'登录消息格式错误'});return
        token=hello.get('token','')
        if not isinstance(token,str) or not re.fullmatch('[a-f0-9]{32}',token): token=secrets.token_hex(16)
        if hello.get('mode','duo')!=('solo' if solo else 'duo'):
            await ws.send_json({'type':'error','message':'入口与存档模式不匹配'});return
        r=room(code)
        async with r['lock']:
            mode='solo' if solo else 'duo'
            if r['world'].get('mode',mode)!=mode:
                await ws.send_json({'type':'error','message':'存档模式不匹配'});return
            owners=r['world']['owners']
            if token not in owners and len(owners)>=(1 if solo else 2):
                await ws.send_json({'type':'error','message':'个人小岛已有主人' if solo else '此家园已有两位主人'}); return
            r['world']['mode']=mode
            returning=token in owners
            slot=owners.setdefault(token,len(owners))
            if token in r['sockets']:
                old=r['sockets'][token]
                detach_player_r13(r,token,old,time.time())
                try:await asyncio.wait_for(old.close(code=4001),.35)
                except Exception:pass
            name=str(hello.get('name') or ('旅人'+str(slot+1)))[:12]
            p={'id':slot,'name':name,'x':330+slot*65,'y':310,'look':r['world']['profiles'].get(str(slot),slot) if collections58.look_allowed(r['world'],r['world']['profiles'].get(str(slot),slot)) else slot,'emote':'','emoteUntil':0,'last':time.monotonic(),'fishUntil':0,'cool':0,'scene':'home'}
            appearance60.attach(r['world'],p);restore_position(r,p,time.time());r['players'][token]=p;r['sockets'][token]=ws;navigation.mark(r,p);resume_combat(r,slot,time.time());homecoming.sync(r['world'],time.time());save(r)
            await ws.send_json({'type':'welcome','id':slot,'token':token,'mode':mode,'returning':returning});await broadcast(r)
        while True:
            m=await ws.receive_json()
            if not isinstance(m,dict):continue
            # Copy an authorized snapshot under the room lock; transfer outside it.
            # This keeps large optional exports off the shared broadcast path.
            if m.get('type')=='memory60' and m.get('action')=='export':
                request=m.get('request');request=request if type(request) is int else None
                async with r['lock']:
                    if r['sockets'].get(token)!=ws:break
                    p=r['players'][token];t=time.time();payload=None
                    if t>=p.get('export60_at',0):
                        p['export60_at']=t+10;payload=memories60.export_shared(r['world'],t)
                await asyncio.wait_for(ws.send_json({'type':'memory60_export','request':request,'data':payload}),5)
                continue
            async with r['lock']:
                if r['sockets'].get(token)!=ws: break
                p=r['players'][token];w=r['world']; t=time.time(); kind=m.get('type'); changed=False; msg=None; move_vector=None
                if homecoming.sync(w,t):
                    save(r);await broadcast(r)
                if kind=='ping':
                    await asyncio.wait_for(ws.send_json({'type':'pong'}),.35);continue
                if kind in ('date_invite','combat_start','combat_leave','interaction','invite_accept','invite_reject','invite_cancel','invite_ready','invite_role','town_invite','party_invite'):
                    msg=invite_action(r,p,m,t)
                elif isinstance(kind,str) and kind.startswith('combat_'):
                    result=combat.input_action(r,p,m,t)
                    if result and kind in ('combat_upgrade_gear','combat_equip','combat_unequip','combat_salvage','combat_talent'):
                        changed=True;msg={'combat_upgrade_gear':'装备强化成功','combat_equip':'已穿戴装备','combat_unequip':'已卸下装备','combat_salvage':'已分解装备','combat_talent':'已选择职业流派'}[kind]
                elif kind=='memory60':
                    request=m.get('request');request=request if type(request) is int else None
                    if m.get('action')=='list':
                        result=memories60.view(w,p['id'],m,t)
                        await asyncio.wait_for(ws.send_json({'type':'memory60_page','request':request,'data':result}),.35)
                    else:
                        if t<p.get('memory60_at',0):updated,result=False,'请稍后再试'
                        else:
                            p['memory60_at']=t+.15
                            updated,result=memories60.handle(r,p,m,t)
                        if updated:save(r)
                        await asyncio.wait_for(ws.send_json({'type':'memory60_result','request':request,'ok':updated,'message':result}),.35)
                        if updated:await broadcast(r)
                    continue
                elif kind=='hearth60':
                    updated,result=hearth60.handle(r,p,m,t)
                    if updated:save(r)
                    await asyncio.wait_for(ws.send_json({'type':'hearth60_result','ok':updated,'message':result}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='pets60':
                    updated,result=pets60.handle(r,p,m,t)
                    if updated:collections58.sync(w,t,p);save(r)
                    await asyncio.wait_for(ws.send_json({'type':'pets60_result','ok':updated,'message':result}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='appearance60':
                    updated,result=appearance60.handle(r,p,m,t)
                    if updated:save(r)
                    await asyncio.wait_for(ws.send_json({'type':'appearance60_result','ok':updated,'message':result}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='yard60':
                    updated,result=yard60.handle(r,p,m,t)
                    if updated and m.get('action') not in ('seat','leave_seat'):collections58.sync(w,t,p);save(r)
                    await asyncio.wait_for(ws.send_json({'type':'yard60_result','ok':updated,'message':result}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='decor60':
                    updated,result=decor60.handle(r,p,m,t)
                    if updated:collections58.sync(w,t,p);save(r)
                    await asyncio.wait_for(ws.send_json({'type':'decor60_result','ok':updated,'message':result}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='house60':
                    updated,result=house60.handle(r,p,m,t)
                    if updated and m.get('action')!='use':
                        collections58.sync(w,t,p);save(r)
                    await asyncio.wait_for(ws.send_json({'type':'house60_result','ok':updated,'message':result}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='together59':
                    updated,result=together59.handle(r,p,m,t)
                    if updated:save(r)
                    await asyncio.wait_for(ws.send_json({'type':'together59_result','ok':updated,'message':result}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='collection58':
                    updated,result=collections58.handle(r,p,m,t)
                    if updated:save(r)
                    await asyncio.wait_for(ws.send_json({'type':'collection58_result','ok':updated,'message':result}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='date57':
                    msg=dates57.handle(r,p,m,t)
                elif kind=='homecoming':
                    updated,result=homecoming.handle(r,p,m,t)
                    if updated:save(r)
                    await asyncio.wait_for(ws.send_json({'type':'home56_result','action':m.get('action'),'ok':updated,'message':result}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='mail':
                    msg=companionship.mail(r,p,m,t)
                elif kind=='memory':
                    msg=companionship.memory(r,p,m,t)
                elif kind=='npc_dialogue':
                    # Private response, no room event or save for read-only dialogue.
                    if t<p.get('dialogue_at',0):continue
                    p['dialogue_at']=t+.25
                    request=m.get('request')
                    await asyncio.wait_for(ws.send_json({'type':'npc_dialogue','request':request if type(request) is int else None,**atmosphere.conversation(r,p,m.get('npc'),t)}),.35)
                    continue
                elif kind=='atmosphere':
                    observed=w.get('ecology48',{}).get('observed',{});seen=len(observed)
                    target=m.get('target');repeat=m.get('action')=='observe' and isinstance(target,str) and target in observed and target in atmosphere.WILDLIFE
                    msg=atmosphere.handle(r,p,m,t,walkable)
                    if repeat:
                        # Existing scene/time/distance/cooldown checks still run. No shared event, save or skill reward for revisits.
                        if msg:await asyncio.wait_for(ws.send_json({'type':'atmosphere_repeat','message':msg}),.35)
                        continue
                    if len(w.get('ecology48',{}).get('observed',{}))>seen:prosperity.record(w,p,'explore')
                elif kind=='prosperity':
                    if t<p.get('prosperity_at',0):
                        await asyncio.wait_for(ws.send_json({'type':'prosperity_result','ok':False,'message':'请稍后再试'}),.35)
                        continue
                    p['prosperity_at']=t+.25
                    updated,msg=prosperity.handle(r,p,m,t)
                    if updated:save(r)
                    await asyncio.wait_for(ws.send_json({'type':'prosperity_result','ok':updated,'message':msg}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='wildjourney':
                    if t<p.get('wildjourney_at',0):
                        await asyncio.wait_for(ws.send_json({'type':'wildjourney_result','ok':False,'message':'请稍后再试'}),.35)
                        continue
                    p['wildjourney_at']=t+.25
                    updated,msg=wildjourney.handle(r,p,m,t)
                    if updated:
                        if m.get('action')=='discover':prosperity.record(w,p,'explore')
                        save(r)
                    await asyncio.wait_for(ws.send_json({'type':'wildjourney_result','ok':updated,'message':msg}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='region_journey':
                    action=m.get('action')
                    if not isinstance(action,str) or action not in ('hear','accept','complete','chapter_claim','region_claim'):continue
                    limits=p.setdefault('region_journey_limits',{})
                    if t<limits.get(action,0):
                        await asyncio.wait_for(ws.send_json({'type':'region_journey_result','ok':False,'message':'请稍后再试'}),.35)
                        continue
                    limits[action]=t+.25
                    updated,msg=region_journey.handle(r,p,m,t)
                    if updated:
                        if action=='complete':prosperity.record(w,p,'resident')
                        save(r)
                    await asyncio.wait_for(ws.send_json({'type':'region_journey_result','ok':updated,'message':msg}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='coastfarm':
                    if t<p.get('coastfarm_at',0):continue
                    p['coastfarm_at']=t+.25
                    updated,msg=coastfarm.handle(r,p,m,t)
                    if updated:
                        if m.get('action') in ('collect','breed'):prosperity.record(w,p,'farm')
                        if m.get('action')=='discover':prosperity.record(w,p,'explore')
                        save(r)
                    await asyncio.wait_for(ws.send_json({'type':'coastfarm_result','ok':updated,'message':msg}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='story_rebirth':
                    if t<p.get('story_rebirth_at',0):continue
                    p['story_rebirth_at']=t+.4
                    updated,msg=story_rebirth.handle(r,p,m)
                    if updated:save(r)
                    await asyncio.wait_for(ws.send_json({'type':'story_rebirth_result','ok':updated,'message':msg}),.35)
                    if updated:await broadcast(r)
                    continue
                elif kind=='navigation':
                    msg=navigation.handle(r,p,m,t,walkable)
                elif kind=='party':
                    msg=party.handle(r,p,m,t)
                elif kind=='town':
                    old_scene=life.scene(p);old_voyages=town.data(w)['voyages'];msg=town.handle(r,p,m,t)
                    if town.data(w)['voyages']>old_voyages:exploration.record(w,'treasure','共同发现漂流宝箱',t)
                    if old_scene=='sea' and life.scene(p)=='town':exploration.clear(r)
                elif kind=='exploration':
                    msg=exploration.handle(r,p,m,t)
                elif kind=='life':
                    cooked=w.get('life',{}).get('cooked',0)
                    msg=life.handle(r,p,m,t) if life.scene(p) in ('home','interior') or (life.scene(p)=='kitchen60' and m.get('action') in ('cook','meal')) else '请先回到家园'
                    if w.get('life',{}).get('cooked',0)>cooked:prosperity.record(w,p,'cook')
                elif legacy_blocked(r,kind):
                    if kind=='move':continue
                    msg='请先结束当前战斗或游乐园挑战'
                elif life.scene(p)!='home' and kind in ('action','explore','trail_check','decorate','remove_decor','interior','interior_remove','activity_start','star'):
                    msg='请先回到海岸'
                elif kind=='move':
                    previous=(p['x'],p['y'])
                    now=time.monotonic(); dt=min(.15,max(0,now-p['last']));p['last']=now
                    move_vector=combat.vec(m.get('dx',0),m.get('dy',0))
                    if move_vector is None:continue
                    dx,dy=move_vector
                    if math.isfinite(dx) and math.isfinite(dy) and (dx or dy):p.pop('scenic',None);p.pop('lifePose',None);dates57.stop(r)
                    paired=math.isfinite(dx) and math.isfinite(dy) and companionship.move(r,p,dx,dy,dt,walkable)
                    if r.get('bond') and r['bond'].get('mode') in ('ride','sail') and r['bond'].get('leader')!=p['id']: dx=dy=0
                    if paired:pass
                    elif math.isfinite(dx) and math.isfinite(dy) and life.scene(p)=='park':
                        party.movement(r,p,dx,dy,dt,t)
                    elif math.isfinite(dx) and math.isfinite(dy):
                        n=max(1,math.hypot(dx,dy));speed=240 if (r.get('bond') or {}).get('mode')=='sail' else 270 if (r.get('bond') or {}).get('mode')=='ride' else 210
                        l,top,right,bottom=navigation.HOME_BOUNDS if life.scene(p)=='home' else (175,145,1025,555)
                        nx=max(l,min(right,p['x']+dx/n*speed*dt));ny=max(top,min(bottom,p['y']+dy/n*speed*dt))
                        valid=(lambda x,y:life.walkable(w,x,y)) if life.scene(p)=='interior' else (lambda x,y:house60.walkable(w,life.scene(p),x,y)) if life.scene(p) in house60.ROOMS else (lambda x,y:yard60.walkable(w,x,y)) if life.scene(p)==yard60.SCENE else (lambda x,y:town.walkable(x,y,life.scene(p))) if life.scene(p) in ('town','sea') else (lambda x,y:exploration.walkable(r,x,y)) if life.scene(p)=='island' else (lambda x,y:navigation.walkable(life.scene(p),x,y)) if life.scene(p) in navigation.OBSTACLES else (lambda x,y:walkable(x,y,w))
                        ride=(r.get('bond') or {}).get('mode') in ('ride','sail')
                        if valid(nx,p['y']) and (not ride or valid(nx+22,p['y'])): p['x']=nx
                        if valid(p['x'],ny) and (not ride or valid(p['x']+22,ny)): p['y']=ny
                        if (dx or dy) and math.dist(previous,(p['x'],p['y']))>.1:p['facing']=[(p['x']-previous[0])/math.dist(previous,(p['x'],p['y'])),(p['y']-previous[1])/math.dist(previous,(p['x'],p['y']))]
                    bond=r.get('bond')
                    if life.scene(p)!='park' and math.isfinite(dx) and math.isfinite(dy) and bond and bond.get('mode')=='sail' and bond.get('leader')==p['id']:
                        for q in r['players'].values():
                            if q is not p and life.scene(q)==life.scene(p) and valid(p['x']+22,p['y']): q['x'],q['y']=p['x']+22,p['y']
                    if m.get('autoPortal') is True and math.isfinite(dx) and math.isfinite(dy) and (dx or dy):
                        msg=navigation.auto(r,p,t,walkable,previous)
                elif kind in ('activity_start','activity_leave','activity_input','explore','interaction','album','interior','interior_remove'):
                    msg='请两位旅人先回到海岸' if kind in ('activity_start','interior','interior_remove') and any(life.scene(q)!='home' for q in r['players'].values()) else '请先结束当前战斗或邀请' if kind=='activity_start' and (r.get('combat') or r.get('invite')) else handle(r,p,m,t);changed=bool(msg)
                elif kind=='trail_check' and t>=p['cool']:
                    p['cool']=t+.5
                    trail=w.setdefault('trail',{'step':0,'completed':0})
                    step=trail['step']; gx,gy=TRAIL[step]
                    if len(r['players'])!=life.required_players(r) or not all(life.scene(q)=='home' and math.hypot(q['x']-gx,q['y']-gy)<=65 for q in r['players'].values()):
                        msg='两位旅人需要一起抵达路标'
                    else:
                        trail['step']+=1;changed=True
                        if trail['step']==len(TRAIL):
                            trail['step']=0;trail['completed']+=1;exploration.record(w,'trail','独自完成海岸徒步' if life.solo(r) else '共同完成海岸徒步',t)
                            if trail['completed']==1:
                                w['coins']+=20;msg='共同走完海岸徒步路线，首次奖励 20 金币！'
                            else: msg='再次共同走完海岸徒步路线！'
                        else: msg=f'共同到达路标 {trail["step"]}/{len(TRAIL)}'
                elif kind=='look':
                    # Explicit wardrobe index is validated; legacy clients retain their four-style cycle.
                    if 'index' not in m:index=(p['look']+1)%4
                    else:index=m['index']
                    if collections58.look_allowed(w,index) and not r.get('combat') and not r.get('party'):
                        if p['look']!=index:p['look']=index;w['profiles'][str(p['id'])]=index;changed=True
                        if appearance60.classic(w,p):changed=True
                elif kind=='decorate' and t>=p['cool']:
                    p['cool']=t+.5; item=m.get('item'); x=m.get('x'); y=m.get('y')
                    if item in ('bench','lamp','flowers') and type(x) in (int,float) and type(y) in (int,float) and 240<=x<=490 and 255<=y<=330:
                        x=round(x/10)*10;y=round(y/10)*10
                        if w['coins']>=5 and len(w['furniture'])<24 and all(math.hypot(x-f['x'],y-f['y'])>=28 for f in w['furniture']):
                            w['coins']-=5;w['furniture'].append({'item':item,'x':x,'y':y});changed=True;msg='放置了新的家园装饰'
                        else: msg='需要 5 金币、空余位置及装饰栏位'
                elif kind=='remove_decor' and t>=p['cool']:
                    p['cool']=t+.5; i=m.get('index')
                    if type(i) is int and 0<=i<len(w['furniture']):
                        w['furniture'].pop(i);w['coins']+=5;changed=True;msg='收回装饰，返还 5 金币'
                elif kind=='emote':
                    p['emote']=str(m.get('value','💛')) if m.get('value') in ['💛','👋','✨','🎉','💤'] else '💛';p['emoteUntil']=t+3
                elif kind=='action' and t>=p['cool']:
                    p['cool']=t+.5; a=m.get('action')
                    if a=='garden' and near(p,'garden'):
                        ripe=next((v for v in w['plants'] if t>=v),None)
                        if ripe is not None:
                            d=life.data(w)
                            if d['herbs']>=99:msg='香草库存已满，请先烹饪或出售；花朵保留'
                            else:w['plants'].remove(ripe);w['coins']+=5;d['herbs']+=1;msg='收获花朵与香草，+5 金币';changed=True
                        elif len(w['plants'])<6: w['plants'].append(t+18);msg='种下一朵花，18 秒后成熟';changed=True
                        else: msg='花圃正在生长'
                    elif a=='fish' and near(p,'fish'):
                        if life.data(w)['fish']>=99:p['fishUntil']=0;msg='鲜鱼库存已满，请先烹饪或出售'
                        elif not p['fishUntil'] or t>=p['fishUntil']+2.5: p['fishUntil']=t+2+random.random()*2;msg='等待鱼儿咬钩，提示出现后收杆'
                        elif t<p['fishUntil']: p['fishUntil']=0;msg='太早收杆，鱼儿游走了'
                        elif t<p['fishUntil']+2.5: p['fishUntil']=0;w['coins']+=4;d=life.data(w);d['fish']=min(99,d['fish']+1);prosperity.record(w,p,'fish');msg='钓到鲜鱼，+4 金币';changed=True
                    elif a=='home' and near(p,'home'):
                        if w['coins']>=10 and w['decor']<3: w['coins']-=10;w['decor']+=1;msg='家园升级了！';changed=True
                        else: msg='家园升级需要 10 金币（最多 3 级）'
                    elif a=='pet' and near(p,'home'):
                        if w['coins']>=3: w['coins']-=3;w['pet']+=1;msg='喂养了共同的小猫';changed=True
                        else: msg='喂猫需要 3 金币'
                    elif a=='bridge' and near(p,'bridge'):
                        if len(r['players'])==life.required_players(r) and all(life.scene(q)=='home' and near(q,'bridge') for q in r['players'].values()) and not w['bridge']:
                            w['bridge']=1;w['coins']+=12;msg='修好了彩虹桥！+12 金币' if life.solo(r) else '两人齐心修好了彩虹桥！+12 金币';changed=True
                        else: msg='需要两位旅人同时来到桥边（仅奖励一次）'
                    elif a=='park' and near(p,'park'):
                        if len(r['players'])==2 and all(life.scene(q)=='home' and near(q,'park') for q in r['players'].values()) and not r['race'] and not r['activity'] and not r.get('combat') and not r.get('invite'):
                            r['race']={'start':t+3,'end':t+23,'scores':[0,0],'target':[random.randint(0,4),random.randint(0,4)]};msg='星星挑战即将开始！'
                        else: msg='请两人一起到游乐园，且没有进行中的挑战'
                    else: msg='请走近对应区域'
                elif kind=='star' and r['race']:
                    g=r['race'];i=p['id']
                    if g['start']<=t<g['end'] and t>=p['cool'] and m.get('index')==g['target'][i]:
                        g['scores'][i]+=1;g['target'][i]=(g['target'][i]+random.randint(1,4))%5;p['cool']=t+.25
                dates57.active(r)
                for actor in r['players'].values():life.clear_stale_pose(r,actor,t)
                if settle_legacy(r,t):changed=True
                if msg: event(r,p['name']+'：'+msg);changed=True
                exploration.cleanup_fishing(r,t)
                if navigation.mark(r,p):changed=True
                if changed and collections58.sync(w,t,p):changed=True
                if changed: save(r)
                if kind not in ('combat_move','combat_aim') and not idle_move(kind,move_vector,changed,r): await broadcast(r)
    except (WebSocketDisconnect, asyncio.TimeoutError, ValueError, TypeError, KeyError): pass
    finally:
        if r and token and r['sockets'].get(token)==ws:
            async with r['lock']:
                if detach_player_r13(r,token,ws,time.time()):
                    await broadcast(r)
        try: await ws.close()
        except Exception: pass

class CachedArtFiles(StaticFiles):
    """Public immutable-in-content during a normal play session; revalidate after one hour."""
    async def get_response(self,path,scope):
        response=await super().get_response(path,scope)
        if path.startswith('art/') and response.status_code in (200,304):
            response.headers['Cache-Control']='public, max-age=3600'
        elif path in ('','.','index.html') or path.endswith(('.js','.css')) or response.headers.get('content-type','').startswith('text/html'):
            # The entry document must not pin a previous asset query string.
            response.headers['Cache-Control']='no-cache, must-revalidate'
        return response

# Only the stable public download bundle may be served; never mount a key or build directory.
_ANDROID_DOWNLOADS={
    'BANYU.apk':'application/vnd.android.package-archive',
    'BANYU-SHA256.txt':'text/plain',
    'android-update.json':'application/json',
}
@app.api_route('/downloads/{filename}',methods=['GET','HEAD'],include_in_schema=False)
def android_download(filename:str):
    if filename not in _ANDROID_DOWNLOADS:
        raise HTTPException(status_code=404)
    headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}
    directory=ROOT/'downloads'
    # If an older/non-bundled installation has no complete release, use the fixed official HTTPS source.
    if not all((directory/name).is_file() for name in _ANDROID_DOWNLOADS):
        return RedirectResponse('https://raw.githubusercontent.com/Frica01/banyu/main/downloads/'+filename,status_code=307,headers=headers)
    return FileResponse(directory/filename,media_type=_ANDROID_DOWNLOADS[filename],
                        filename=filename if filename!='android-update.json' else None,headers=headers)

app.mount('/',CachedArtFiles(directory=ROOT/'static',html=True),name='static')

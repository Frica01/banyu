"""3.4: server-authoritative cooperative and competitive park games."""
import math, random, secrets
import exploration, life

ENTRY=(850,200); EXIT=(245,505); LOBBY=(600,365)
NAMES={'kitchen':'双人餐厅','race':'环岛竞速','arena':'宝石竞技','puzzle':'默契遗迹'}
STATIONS={'tomato':(285,245),'wheat':(430,245),'cut':(585,245),'stove':(750,245),'serve':(900,245),'counter':(600,405)}
CHECKPOINTS=[(850,190),(950,350),(850,505),(350,505),(250,350),(350,190)]
PLATES=[(360,300),(840,300)]; CRATE=(600,300); GOAL=(600,490)
GEMS=[(350,255),(600,235),(850,255),(410,440),(790,440),(600,370)]

def data(w):
    d=w.setdefault('party',{});d.setdefault('records',{});d.setdefault('history',[]);return d

def near(p,point,r=70):return math.hypot(p['x']-point[0],p['y']-point[1])<=r

def players(r):return list(r['players'].values())

def ready(r):return len(players(r))==life.required_players(r) and all(p.get('scene')=='park' and near(p,LOBBY,100) for p in players(r)) and not r.get('party')

def walkable(x,y):return 195<=x<=1005 and 170<=y<=545

def lobby(r):
    for p in players(r):
        if p.get('scene')=='park':p.update(x=LOBBY[0]+p['id']*40-20,y=LOBBY[1])
    r.pop('party',None);r['bond']=None

def start(r,mode,t):
    if mode not in NAMES or not ready(r):return False
    solo=life.solo(r)
    g={'id':secrets.token_hex(6),'mode':mode,'phase':'countdown','start':t+3,'end':t+3+{'kitchen':120,'race':100,'arena':60,'puzzle':90}[mode], 'scores':[0,0],'cool':{},'result':None}
    g['solo']=solo
    if solo:g['end']+=30
    r['party']=g;r['bond']=None
    for p in players(r):p.update(x=560+p['id']*80,y=460)
    if mode=='kitchen':g.update(orders=[random.choice(['tomato','wheat']) for _ in range(2 if solo else 4)],served=0,held={'0':None,'1':None},counter=None)
    if mode=='race':
        g.update(cars={str(p['id']):{'vx':0.,'vy':0.,'checkpoint':0,'laps':0,'boost':0,'boost_at':0,'brake':0,'dx':0.,'dy':0.,'input_at':t,'finished':None} for p in players(r)},last=t,pickups=[{'x':950,'y':430,'ready':t+3},{'x':350,'y':505,'ready':t+3}])
        for p in players(r):p.update(x=520+p['id']*60,y=190)
    if mode=='arena':g.update(gems=[dict(x=x,y=y) for x,y in GEMS],hazards=[],next_bomb=t+7,stun={},slide={str(p['id']):{'vx':0.,'vy':0.} for p in players(r)})
    if mode=='puzzle':g.update(open=False,crate={'x':CRATE[0],'y':CRATE[1]},carriers=[],delivered=False,plates=[] )
    return True

def finish(r,t,success,winner=None):
    g=r.get('party')
    if not g or g['phase']=='done':return False
    g.update(phase='done',result={'success':success,'winner':winner,'seconds':max(0,round(t-g['start'],1)),'reward':0})
    d=data(r['world']);rec=d['records'].setdefault(g['mode'],{'played':0,'completed':0,'best':None,'wins':[0,0]});rec['played']+=1
    if success:
        rec['completed']+=1
        score=g['result']['seconds'];rec['best']=score if rec['best'] is None else min(rec['best'],score)
        if winner is not None:rec['wins'][winner]+=1
        # Competitive and cooperative rewards are shared, never taken from the loser.
        r['world']['coins']+=5;g['result']['reward']=5
        exploration.record(r['world'],'party',('独自完成'+{'kitchen':'小餐厅','race':'环岛计时','arena':'宝石收集','puzzle':'机关遗迹'}[g['mode']] if g.get('solo') else '共同完成'+NAMES[g['mode']]),t)
    d['history']=(d['history']+[dict(mode=g['mode'],at=int(t),**g['result'])])[-20:]
    return True

def cancel(r,t):
    if r.get('party') and r['party']['phase']!='done':finish(r,t,False)
    lobby(r)

def race_input(r,p,dx,dy,t):
    c=r['party']['cars'][str(p['id'])];c.update(dx=dx,dy=dy,input_at=t)

def movement(r,p,dx,dy,dt,t):
    """Handle all park movement; active race integrates velocity on the server tick."""
    g=r.get('party');n=max(1,math.hypot(dx,dy));dx/=n;dy/=n
    if g and g['phase']!='done':
        if g['phase']!='playing':return
        if g['mode']=='race':race_input(r,p,dx,dy,t);return
        if g['mode']=='arena' and g['stun'].get(str(p['id']),0)>t:return
    if g and g['mode']=='arena' and g['phase']=='playing':
        v=g['slide'][str(p['id'])];a=min(1,dt*(6 if dx or dy else 2.8));v['vx']+=(dx*220-v['vx'])*a;v['vy']+=(dy*220-v['vy'])*a
        p['x']=max(195,min(1005,p['x']+v['vx']*dt));p['y']=max(170,min(545,p['y']+v['vy']*dt));return
    speed=160 if g and g['mode']=='puzzle' and g['carriers'] else 210
    p['x']=max(195,min(1005,p['x']+dx*speed*dt));p['y']=max(170,min(545,p['y']+dy*speed*dt))

def step(r,t):
    """Return (broadcast, persist) even on timer expiry with no client messages."""
    g=r.get('party')
    if not g or g['phase']=='done':return False,False
    if g['phase']=='countdown':
        if t<g['start']:return True,False
        g['phase']='playing'
        if g['mode']=='race':g['last']=g['start']
    mode=g['mode'];ps=players(r)
    if len(ps)!=(1 if g.get('solo') else 2):return True,finish(r,t,False)
    if t>=g['end']:
        if mode=='arena' and g.get('solo'):return True,finish(r,t,g['scores'][0]>=10)
        if mode=='arena':return True,finish(r,t,True,None if g['scores'][0]==g['scores'][1] else int(g['scores'][1]>g['scores'][0]))
        return True,finish(r,t,False)
    if mode=='race':
        dt=min(.12,max(0,t-g['last']));g['last']=t
        for p in ps:
            c=g['cars'][str(p['id'])]
            if c['finished'] is not None:continue
            dx,dy=(c['dx'],c['dy']) if t-c['input_at']<.3 else (0,0)
            # Directional steering, acceleration and friction; off-track sand slows the kart.
            on_track=p['y']<=235 or p['y']>=460 or p['x']<=315 or p['x']>=885
            vmax=(320 if t<c['boost'] else 245) if on_track else 95
            braking=t<c['brake'];vmax*=.35 if braking else 1
            a=min(1,dt*(8 if braking else 4 if dx or dy else 2.4));c['vx']+=(dx*vmax-c['vx'])*a;c['vy']+=(dy*vmax-c['vy'])*a
            nx=p['x']+c['vx']*dt;ny=p['y']+c['vy']*dt
            if not 195<=nx<=1005:c['vx']=0
            if not 170<=ny<=545:c['vy']=0
            p['x']=max(195,min(1005,nx));p['y']=max(170,min(545,ny))
            for item in g['pickups']:
                if t>=item['ready'] and near(p,(item['x'],item['y']),30):
                    item['ready']=t+10;c['boost_at']=t
            if near(p,CHECKPOINTS[c['checkpoint']],58):
                c['checkpoint']+=1
                if c['checkpoint']==len(CHECKPOINTS):
                    c['checkpoint']=0;c['laps']+=1;g['scores'][p['id']]=c['laps']
                    if c['laps']>=2:c['finished']=t;return True,finish(r,t,True,None if g.get('solo') else p['id'])
    elif mode=='arena':
        if t>=g['next_bomb']:
            p=random.choice(ps);g['hazards'].append({'x':p['x'],'y':p['y'],'at':t+1.2});g['next_bomb']=t+3.5
        for h in list(g['hazards']):
            if t>=h['at']:
                for p in ps:
                    if near(p,(h['x'],h['y']),78):g['stun'][str(p['id'])]=t+1;g['scores'][p['id']]=max(0,g['scores'][p['id']]-1)
                g['hazards'].remove(h)
        for p in ps:
            if g['stun'].get(str(p['id']),0)>t:continue
            for gem in list(g['gems']):
                if near(p,(gem['x'],gem['y']),24):
                    g['scores'][p['id']]+=1;g['gems'].remove(gem);g['gems'].append({'x':random.randint(275,925),'y':random.randint(210,495)})
                    if g['scores'][p['id']]>=10:return True,finish(r,t,True,None if g.get('solo') else p['id'])
    elif mode=='puzzle':
        if g.get('solo'):
            p=ps[0]
            for i,plate in enumerate(PLATES):
                if near(p,plate,45) and i not in g['plates']:g['plates'].append(i)
            g['open']=len(g['plates'])==2
            if g['carriers']:
                g['crate']={'x':p['x'],'y':p['y']}
                if near(p,GOAL,42):g['delivered']=True;return True,finish(r,t,True)
            return True,False
        if not g['open'] and any(all(near(p,PLATES[i],45) for p,i in zip(ps,perm)) for perm in [(0,1),(1,0)]):g['open']=True
        if len(g['carriers'])==2:
            a,b=ps
            if math.hypot(a['x']-b['x'],a['y']-b['y'])>100:g['carriers']=[]
            else:
                g['crate']={'x':(a['x']+b['x'])/2,'y':(a['y']+b['y'])/2}
                if near(g['crate'],GOAL,42):g['delivered']=True;return True,finish(r,t,True)
    return True,False

def handle(r,p,m,t):
    a=m.get('action');g=r.get('party');scene=p.get('scene','home')
    if a=='enter':
        if scene!='home' or not near(p,ENTRY,100) or any(r.get(k) for k in ('combat','invite','activity','race')):return '请先到海岸游乐园入口并结束挑战'
        if g:return '伙伴正在挑战'
        p.update(scene='park',x=245+p['id']*35,y=505);r['bond']=None;return '抵达欢乐游乐园'
    if scene!='park':return '请先进入游乐园'
    if a=='exit':
        if g or r.get('invite') or not near(p,EXIT,85):return '请先结束游戏并靠近出口'
        p.update(scene='home',x=850+p['id']*35,y=225);r['bond']=None;return '返回海岸'
    if a=='cancel' and g and g.get('solo'):
        cancel(r,t);return '已结束本次挑战'
    if a=='return':
        if g and g['phase']=='done':lobby(r);return '返回游乐园广场'
        return '本局尚未结束'
    if not g or g['phase']!='playing' or t>=g['end']:return None
    slot=str(p['id']);mode=g['mode']
    if t<g['cool'].get(slot,0):return None
    g['cool'][slot]=t+.25
    if mode=='race' and a=='brake':
        g['cars'][slot]['brake']=t+.65;return None
    if mode=='race' and a=='boost':
        c=g['cars'][slot]
        if t<c['boost_at']:return '加速正在冷却'
        c['boost']=t+1.6;c['boost_at']=t+7;return None
    if mode=='arena' and a=='push':
        if g.get('solo'):return None
        q=next(q for q in players(r) if q is not p);dx=q['x']-p['x'];dy=q['y']-p['y'];n=math.hypot(dx,dy)
        if n<=65 and g['stun'].get(slot,0)<=t:
            n=max(n,1);q['x']=max(195,min(1005,q['x']+dx/n*80));q['y']=max(170,min(545,q['y']+dy/n*80));g['stun'][str(q['id'])]=t+.35;g['slide'][str(q['id'])]={'vx':dx/n*180,'vy':dy/n*180};g['cool'][slot]=t+2
        return None
    if mode=='puzzle' and a=='use':
        if not g['open']:return '依次踩亮两块踏板' if g.get('solo') else '两人分别站上机关踏板'
        if slot in g['carriers']:g['carriers']=[];return '放下宝箱'
        if not near(p,(g['crate']['x'],g['crate']['y']),65):return '靠近宝箱后一起搬运'
        if any(not near(q,(g['crate']['x'],g['crate']['y']),65) for q in players(r) if str(q['id']) in g['carriers']):g['carriers']=[]
        g['carriers'].append(slot)
        if g.get('solo'):return '把宝箱搬到出口'
        return '等待伙伴一起搬运' if len(g['carriers'])==1 else '一起把宝箱搬到出口'
    if mode=='kitchen' and a=='use':
        station=min(STATIONS,key=lambda s:math.hypot(p['x']-STATIONS[s][0],p['y']-STATIONS[s][1]));held=g['held'][slot]
        if not near(p,STATIONS[station],65):return '请靠近操作台'
        if station in ('tomato','wheat') and held is None:g['held'][slot]={'food':station,'stage':'raw','by':p['id']};return '取出食材'
        if station=='cut' and held and held['stage']=='raw':held['stage']='cut';return '切菜完成'
        if station=='counter':
            if held and g['counter'] is None:g['counter']=held;g['held'][slot]=None;return '食材已放到交接台'
            if held is None and g['counter']:g['held'][slot]=g['counter'];g['counter']=None;return '已取走食材'
        if station=='stove' and held and held['stage']=='cut' and (g.get('solo') or held['by']!=p['id']):held.update(stage='cooking',ready=t+3);return '开始烹饪，3秒后出锅'
        if station=='stove' and held and held['stage']=='cooking' and t>=held['ready']:held['stage']='cooked';return '出锅完成'
        if station=='serve' and held and held['stage']=='cooked' and held['food']==g['orders'][g['served']]:
            g['served']+=1;g['scores'][p['id']]+=1;g['held'][slot]=None
            if g['served']==len(g['orders']):finish(r,t,True)
            return '订单完成！'
        return '检查订单与食材状态，切好后烹饪' if g.get('solo') else '检查订单与食材状态，切好的食材需交给伙伴烹饪'
    if mode=='kitchen' and a=='discard':g['held'][slot]=None;return '已清空手中食材'
    return None

"""3.5 world connections. Only the server may change a player's scene."""
import math, random
import life, town, party
import exploration
import house60
import yard60
import coastfarm
import wildjourney

NAMES={'home':'海岸家园','interior':'共同客厅','town':'海滨小镇','park':'欢乐游乐园','forest':'神秘森林','mountain':'冒险山脉','sea':'双人海域','island':'探索海岛','cave':'萤石洞窟'}
# Home perimeter expanded without relocating any historical gate, NPC or saved object.
HOME_BOUNDS=(120,115,1080,585)
HOME_ELLIPSE=(600,338,510,270)
# Each entry is an actual world-space gate and an arrival safely outside the return gate.
GATES={
 'home':{'interior':((360,245),(600,445)),'town':((910,335),(310,505)),'park':((850,200),(310,505)),'forest':((490,410),(310,505))},
 'interior':{'home':((600,505),(360,305))},
 'town':{'home':((240,505),(845,335)),'mountain':((970,290),(875,265))},
 'park':{'home':((245,505),(850,270))},
 'forest':{'home':((245,505),(490,465)),'mountain':((940,265),(310,505)),'cave':((865,460),(310,505))},
 'mountain':{'forest':((245,505),(875,265)),'town':((940,265),(905,290))},
 'cave':{'forest':((245,505),(800,460))},
}
OBSTACLES={'forest':[(440,235,45),(685,380,48),(790,205,35)],'mountain':[(420,230,48),(655,385,52),(795,185,37)],'cave':[(450,260,38),(650,390,43),(795,205,34)]}
SAFE={'home':(360,310),'interior':(600,505),'town':(320,505),'park':(320,505),'forest':(320,505),'mountain':(320,505),'cave':(320,505)}
EXPLORE={'forest':(600,300),'mountain':(600,300)}

NAMES.update(house60.ROOMS)
NAMES[yard60.SCENE]='四季小院'
NAMES[coastfarm.SCENE]='海岸牧场'
OBSTACLES[coastfarm.SCENE]=coastfarm.OBSTACLES
SAFE[coastfarm.SCENE]=coastfarm.ARRIVAL
NAMES.update(wildjourney.NAMES)
OBSTACLES.update(wildjourney.OBSTACLES)
SAFE.update(wildjourney.SAFE)

def gates(w):
    out={k:dict(v) for k,v in GATES.items()}
    out['home'][yard60.SCENE]=((700,395),yard60.ARRIVAL)
    out[yard60.SCENE]={'home':(yard60.ENTRY,(700,450))}
    out['home'][coastfarm.SCENE]=(coastfarm.GATE,coastfarm.ARRIVAL)
    out[coastfarm.SCENE]={'home':(coastfarm.ENTRY,coastfarm.RETURN)}
    for src,dst,point,arrival,back,return_point in wildjourney.LINKS:
        out.setdefault(src,{})[dst]=(point,arrival)
        out.setdefault(dst,{})[src]=(back,return_point)
    for key,edge in house60.GATES.items():
        if house60.open_room(w,key):
            out['interior'][key]=edge
            out[key]={'interior':(house60.DOOR,house60.RETURN[key])}
    return out

def visited(w,p):
    return w.setdefault('navigation',{}).setdefault(str(p['id']),['home'])

def mark(r,p):
    scene=life.scene(p);v=visited(r['world'],p)
    if scene in (*SAFE,*house60.ROOMS,yard60.SCENE) and scene not in v:v.append(scene);return True
    return False

SECRETS={
 'clue':('forest',(320,245),'古树刻痕','沿古树的刻痕发现了隐藏洞口'),
 'falls':('mountain',(270,265),'山涧瀑布','发现山间隐藏的瀑布'),
 'cache':('cave',(865,300),'萤石宝藏','共同开启萤石宝箱'),
}
ENCOUNTERS=[('forest',(765,480),'迷途的旅人'),('mountain',(740,480),'山风中的信笺'),('cave',(520,450),'闪烁的萤石')]

def secrets_data(w):return w.setdefault('secrets41',{'found':[],'last_event':-1,'events':0})

def unlocked(w,scene):
    if scene in house60.ROOMS:return house60.open_room(w,scene)
    if scene=='cave':return 'clue' in w.get('secrets41',{}).get('found',[])
    return scene!='mountain' or 'mountain' in w.get('unlocked',[])

def encounter(t):
    cycle=int(t//600);scene,point,name=random.Random(cycle ^ 0xBA41).choice(ENCOUNTERS)
    return {'cycle':cycle,'scene':scene,'point':point,'name':name,'until':(cycle+1)*600}

def secret_snapshot(r,t):
    d=r['world'].get('secrets41',{});found=d.get('found',[]);ev=encounter(t)
    return {'found':found,'total':len(SECRETS),'points':[{'id':k,'scene':s,'point':xy,'name':n,'found':k in found} for k,(s,xy,n,_) in SECRETS.items() if s!='cave' or unlocked(r['world'],'cave')], 'event':dict(ev,claimed=d.get('last_event',-1)==ev['cycle']) if unlocked(r['world'],ev['scene']) else None,'events':d.get('events',0)}

def discover(r,p,key,t):
    if life.busy(r):return '请先结束当前挑战或邀请'
    w=r['world'];d=secrets_data(w);src=life.scene(p)
    if key=='encounter':
        ev=encounter(t)
        if not unlocked(w,ev['scene']) or src!=ev['scene'] or not life.close(p,ev['point'],70):return '请靠近当前探索事件'
        if d['last_event']==ev['cycle']:return '本次探索事件已记录'
        d['last_event']=ev['cycle'];d['events']+=1;exploration.record(w,'discovery','偶遇 · '+ev['name'],t,scene=src)
        return '记录了'+ev['name']+' · 无须等待下一次'
    if not isinstance(key,str) or key not in SECRETS:return '未知探索地点'
    scene,point,name,description=SECRETS[key]
    if src!=scene or not unlocked(w,scene) or not life.close(p,point,70):return '请走近探索地点'
    if key in d['found']:return '已经发现'+name
    if key=='cache' and not exploration.both(r,scene,point,80):return '请伙伴一起抵达萤石宝箱'
    d['found'].append(key);exploration.record(w,'discovery',description,t,scene=scene)
    if key=='cache':w['coins']=w.get('coins',0)+12;w['materials']=w.get('materials',0)+3
    return description+(' · 解锁萤石洞窟' if key=='clue' else ' · 12金币及3材料' if key=='cache' else '')


def walkable(scene,x,y):
    return 195<=x<=1005 and 170<=y<=545 and all(math.hypot(x-a,y-b)>rad+12 for a,b,rad in OBSTACLES[scene])

def snapshot(r):
    w=r['world'];edges=[]
    for src,targets in gates(w).items():
        for dst,(point,_) in targets.items():
            if 'cave' in (src,dst) and not unlocked(w,'cave'):continue
            edges.append({'from':src,'to':dst,'point':point,'kind':'walk','locked':not unlocked(w,dst)})
    edges += [{'from':'town','to':'sea','point':town.DOCK,'kind':'sail'}, {'from':'sea','to':'town','point':town.HARBOR,'kind':'dock'}, {'from':'sea','to':'island','point':(540,395),'kind':'land'}, {'from':'island','to':'sea','point':(290,480),'kind':'embark'}]
    return {'names':{k:v for k,v in NAMES.items() if k not in ('cave',*house60.ROOMS) or unlocked(w,k)},'edges':edges,'busy':life.busy(r),'obstacles':OBSTACLES,'geometry':geometry(r)}

def change(r,p,dst,t,valid_home,automatic=False):
    src=life.scene(p);edge=gates(r['world']).get(src,{}).get(dst)
    if not edge:return '此处没有通往该区域的道路'
    if life.busy(r):return '请先结束当前挑战或邀请'
    if not unlocked(r['world'],dst):return '先调查古树刻痕，解锁洞窟' if dst=='cave' else '先在森林调查路标，解锁山脉'
    point,arrival=edge
    if not life.close(p,point,27 if automatic else 85):return '请沿导航走到入口'
    if automatic and t<p.get('portal_at',0):return None
    # Separate travel ends a land-only bond rather than teleporting a partner.
    x,y=arrival
    if dst in wildjourney.NAMES and not walkable(dst,x,y):return '出口暂不可通行'
    if dst=='home' and not valid_home(x,y,r['world']):return '出口暂不可通行'
    if dst=='interior' and not life.walkable(r['world'],x,y):
        x,y=600,470
        if not life.walkable(r['world'],x,y):return '出口暂不可通行'
    if dst==yard60.SCENE and not yard60.walkable(r['world'],x,y):return '小院入口暂不可通行'
    if dst in house60.ROOMS and not house60.walkable(r['world'],dst,x,y):return '房门暂不可通行'
    p.update(scene=dst,x=x,y=y,portal_at=t+1.2,fishUntil=0);r['bond']=None;p.pop('lifePose',None);p.pop('scenic',None);mark(r,p)
    return '抵达'+NAMES[dst]

def auto(r,p,t,valid_home,previous=None):
    if life.busy(r) or t<p.get('portal_at',0):return None
    for dst,(point,_) in gates(r['world']).get(life.scene(p),{}).items():
        if unlocked(r['world'],dst) and life.close(p,point,27) and (previous is None or math.hypot(previous[0]-point[0],previous[1]-point[1])>27):return change(r,p,dst,t,valid_home,True)
    return None

def handle(r,p,m,t,valid_home):
    a=m.get('action');dst=m.get('destination');src=life.scene(p);w=r['world']
    if a=='discover':return discover(r,p,m.get('target'),t)
    if a=='enter':return change(r,p,dst,t,valid_home) if isinstance(dst,str) else '未知区域'
    if life.busy(r):return '请先结束当前挑战或邀请'
    if a=='travel':
        if src=='cave' or dst=='cave' or src in wildjourney.NAMES or isinstance(dst,str) and dst in wildjourney.NAMES:return '探索新区需沿入口步行往返'
        if src not in SAFE or not isinstance(dst,str) or dst not in SAFE:return '海上及岛屿需要共同返航，不能快速旅行'
        if dst not in visited(w,p) or not unlocked(w,dst):return '请先实际到访该区域'
        if dst==src:return '已经在这里'
        if t<p.get('portal_at',0):return '请稍后再旅行'
        x,y=SAFE[dst];p.update(scene=dst,x=x,y=y,portal_at=t+1.2,fishUntil=0);r['bond']=None;return '快速抵达'+NAMES[dst]
    if a=='survey':
        if src not in EXPLORE or not life.close(p,EXPLORE[src],75):return '请走近探索路标'
        if t<p.get('survey_at',0):return '请稍后再次调查'
        p['survey_at']=t+12
        found='森林古道地图' if src=='forest' else '山顶观景纪念'
        discoveries=w.setdefault('discoveries',[])
        if found in discoveries:return '已经记录这处风景'
        discoveries.append(found);w['materials']=w.get('materials',0)+1;w['coins']=w.get('coins',0)+3
        if src=='forest' and 'mountain' not in w['unlocked']:w['unlocked'].append('mountain')
        return '发现'+found+(' · 解锁冒险山脉' if src=='forest' else '')
    return '未知旅行操作'


def geometry(r):
    """Read-only collision geometry for client route planning. Server checks stay authoritative."""
    w=r['world'];v=r.get('voyage33') or {};kind=v.get('island','fern')
    if kind not in exploration.ISLANDS:kind='fern'
    out={s:{'bounds':[195,170,1005,545],'circles':[(x,y,rad+12) for x,y,rad in obs]} for s,obs in OBSTACLES.items()}
    out['park']={'bounds':[195,170,1005,545],'circles':[]}
    out['town']={'bounds':[195,170,1005,545],'circles':town.BUILDINGS}
    out['sea']={'bounds':[210,145,990,535],'circles':[(x,y,rad+20) for x,y,rad in town.ISLANDS]}
    out['island']={'bounds':[175,130,1005,545],'polygon':exploration.ISLAND_OUTLINE,'circles':[(x,y,rad+12) for x,y,rad in exploration.ISLANDS[kind][1]]}
    out['interior']={'bounds':[315,225,885,525],'circles':[( *life.furniture_position(f),30) for f in w.get('interior',[]) if f['item']!='rug' and type(f.get('slot')) is int and 0<=f['slot']<len(life.SLOTS)]}
    for key in house60.ROOMS:
        if house60.open_room(w,key):out[key]=house60.geometry(w,key)
    out[yard60.SCENE]=yard60.geometry(w)
    out['home']={'bounds':list(HOME_BOUNDS),'ellipse':list(HOME_ELLIPSE), 'rects':[[285,145,435,227]]+([] if w.get('bridge') else [[575,310,625,370]]),'pond':[902,480,79,50,861]}
    return out

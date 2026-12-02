"""3.3: authoritative coastal exploration, fishing and shared travel journal.
Transient voyages/fishing belong to the room; collections live in the existing JSON save.
"""
import math, random, secrets
import town, life

LANDINGS=((540,395),(830,445))
ISLAND_EXIT=(290,480)
ISLAND_CACHE=(820,260)
ISLAND_HERBS=(465,365)
FISH_SPOT=(710,450)
EVENT_SPOT=(760,395)
ISLANDS={'fern':('蕨语岛',[(440,240,40),(690,345,46)]),'amber':('琥珀湾',[(520,245,45),(690,410,44)]),'moon':('月影礁',[(475,245,45),(760,370,42)])}
FISH={'silver':('银鳞鱼',6,0),'coral':('珊瑚鲈',9,1),'star':('星光鳐',14,2)}
EVENTS=[('lantern','海风灯会',5,0),('merchant','旅行商人',4,1),('meteor','星光降临',3,2)]


def data(w):
    d=w.setdefault('exploration',{})
    for k,v in {'islands':{},'fish':{},'journal':[],'event_claim':-1,'event_count':0,'pet_species':'cat','pet_follow':None}.items():d.setdefault(k,v)
    return d


# One shared companion: changing its appearance does not reset existing memories.
PET_SPECIES={'cat':'小猫','dog':'小狗','rabbit':'小兔','fox':'小狐狸'}
PET_PERSONALITIES={'gentle':'温柔','playful':'活泼','curious':'好奇','quiet':'安静'}
PET_NESTS={'mint':'薄荷小窝','rose':'蔷薇小窝','sand':'暖阳小窝'}
PET_FINDS={'shell':'海风贝壳','flower':'小野花','leaf':'四叶草','stone':'圆圆石'}
PET_SEARCH_SECONDS=600

def pet_data(w):
    d=data(w).setdefault('pet54',{})
    for k,v in {'personality':'gentle','nest':'mint','finds':{},'search':None,'searches':0,'plays':0}.items():d.setdefault(k,v)
    return d

def pet_stage(w):
    n=life.data(w)['pet_affection']
    return 3 if n>=30 else 2 if n>=10 else 1 if n>=3 else 0

def pet_near(r,p):
    pet=r.get('ambient_pet')
    return bool(pet and pet['scene']==life.scene(p) and life.close(p,(pet['x'],pet['y']),90))

def pet_action(r,p,m,t):
    w=r['world'];ex=data(w);d=pet_data(w);a=m.get('action');home=life.scene(p)=='interior' and life.close(p,life.PET,95)
    if a in ('pet_play','pet_touch'):
        if not pet_near(r,p) and not (home and not r.get('ambient_pet')):return '请靠近宠物'
        ld=life.data(w)
        if t<ld.get('pet_at',0):return '小伙伴正在休息，稍后再一起玩'
        ld['pet_at']=t+20;ld['pet_affection']+=1;ld['pet_visits']+=1
        if a=='pet_play':d['plays']+=1
        r['pet_play_until']=t+5;p['emote']='♥';p['emoteUntil']=t+3
        from together59 import complete
        complete(w,p,'pet',t)
        record(w,'pet',('陪' if a=='pet_play' else '轻轻摸了摸')+ld['pet_name']+('玩了一会儿' if a=='pet_play' else ''),t,player=p['id'],scene=life.scene(p))
        return '一起玩耍 · 留下一点温暖' if a=='pet_play' else '轻轻摸了摸小伙伴'
    if not home:return '请回小屋的宠物角'
    if a in ('pet_personality','pet_nest'):
        field,choices=('personality',PET_PERSONALITIES) if a=='pet_personality' else ('nest',PET_NESTS)
        value=m.get(field)
        if not isinstance(value,str) or value not in choices:return '请选择有效的宠物设置'
        d[field]=value;return '已更新'+choices[value]
    if a=='pet_search':
        if d['search']:return '已有一份小惊喜在路上或等待查看'
        d['search']={'ready':t+PET_SEARCH_SECONDS,'kind':list(PET_FINDS)[d['searches']%len(PET_FINDS)],'by':p['id']}
        d['searches']+=1;return '小伙伴开始寻找小物件，十分钟后回来看看吧'
    if a=='pet_collect':
        pending=d['search']
        if not pending or t<pending['ready']:return '小惊喜还没准备好'
        kind=pending['kind'];d['finds'][kind]=min(999,d['finds'].get(kind,0)+1);d['search']=None
        record(w,'pet','小伙伴找到了'+PET_FINDS[kind],t,player=p['id']);return '收到了'+PET_FINDS[kind]+' · 共同收藏'
    return '未知宠物操作'

def record(w,kind,title,t,**extra):
    d=data(w);entry=dict(kind=kind,title=title,at=int(t),**extra)
    from memories60 import record as archive_record
    archive_record(w,entry)
    d['journal'].append(entry);d['journal']=d['journal'][-80:]


def event(t):
    cycle=int(t//300);key,name,coins,materials=random.Random(cycle ^ 0xBA330).choice(EVENTS)
    return dict(cycle=cycle,key=key,name=name,coins=coins,materials=materials,until=(cycle+1)*300)


def begin(r,destination=None):
    first=destination if destination in ISLANDS else random.choice(list(ISLANDS))
    second=random.choice([k for k in ISLANDS if k!=first])
    # random.choice may be mocked in legacy tests; keep the two destinations distinct.
    if second==first:second=next(k for k in ISLANDS if k!=first)
    r['voyage33']={'id':secrets.token_hex(6),'island':first,'destinations':[first,second], 'shore':None,'collected':False,'herbs':False,'stops':{}}
    r.pop('fishing33',None)


def clear(r):
    r.pop('voyage33',None);r.pop('fishing33',None)


def voyage(r):return r.get('voyage33')


ISLAND_OUTLINE=[(185,240),(220,175),(285,150),(410,160),(537,130),(650,150),(760,145),(900,180),(980,245),(990,396),(945,490),(835,525),(700,535),(535,520),(400,535),(265,520),(205,475),(180,380)]

def walkable(r,x,y):
    v=voyage(r);kind=v['island'] if v else 'fern'
    # The accessible land is inside the rendered coastline, not its bounding box.
    outline=ISLAND_OUTLINE
    inside=False
    for (ax,ay),(bx,by) in zip(outline,outline[1:]+outline[:1]):
        if (ay>y)!=(by>y) and x<(bx-ax)*(y-ay)/(by-ay)+ax:inside=not inside
    return inside and all(math.hypot(x-a,y-b)>rad+12 for a,b,rad in ISLANDS[kind][1])


def both(r,scene,point,radius=85):
    return len(r['players'])==life.required_players(r) and all(life.scene(q)==scene and town.close(q,point,radius) for q in r['players'].values())


def cleanup_fishing(r,t):
    for slot,f in list(r.get('fishing33',{}).items()):
        p=next((q for q in r['players'].values() if str(q['id'])==slot),None)
        if not p or life.scene(p)!='sea' or not town.close(p,FISH_SPOT,95) or t>f['expires']:
            r['fishing33'].pop(slot,None)


def handle(r,p,m,t):
    w=r['world'];d=data(w);a=m.get('action');scene=life.scene(p);v=voyage(r)
    if life.busy(r):return '请先结束挑战或邀请'
    if t<p.get('explore33_at',0):return None
    p['explore33_at']=t+.15
    if a=='land':
        if not v or scene!='sea' or (r.get('bond') or {}).get('mode')!='sail':return '请先双人出海'
        shore=next((i for i,xy in enumerate(LANDINGS) if both(r,'sea',xy,68)),None)
        if shore is None:return '请两人共同靠近岛屿登陆点'
        if v['shore'] is not None:
            v.setdefault('stops',{})[v['island']]={k:v.get(k,False) for k in ('visited','collected','herbs')}
        v['island']=v.get('destinations',[v['island'],v['island']])[shore]
        v.update({k:v.get('stops',{}).get(v['island'],{}).get(k,False) for k in ('visited','collected','herbs')})
        v['shore']=shore;r['bond']=None;r.pop('fishing33',None)
        for q in r['players'].values():q.update(scene='island',x=ISLAND_EXIT[0]+q['id']*35,y=ISLAND_EXIT[1])
        key=v['island'];info=d['islands'].setdefault(key,{'visits':0,'cache_at':0})
        if not v.get('visited'):
            info['visits']+=1;v['visited']=True;record(w,'island','共同登陆'+ISLANDS[key][0],t)
        return '抵达'+ISLANDS[key][0]
    if a=='embark':
        if not v or scene!='island' or v['shore'] is None or not both(r,'island',ISLAND_EXIT):return '请两人共同回到登陆点'
        x,y=LANDINGS[v['shore']];r['bond']={'mode':'sail','leader':p['id']}
        for q in r['players'].values():q.update(scene='sea',x=x+(0 if q is p else 22),y=y)
        return '共同登船，继续航行'
    if a in ('island_cache','island_herbs'):
        if not v or scene!='island':return '请先登陆岛屿'
        key=v['island'];info=d['islands'][key]
        if a=='island_cache':
            if not both(r,'island',ISLAND_CACHE):return '请两人一起抵达遗迹宝箱'
            if v['collected'] or t<info['cache_at']:return '宝箱已经开启，等待刷新'
            v['collected']=True;info['cache_at']=t+600;w['coins']+=12;w['materials']+=3
            record(w,'treasure',ISLANDS[key][0]+' · 共同开启遗迹宝箱',t);return '发现遗迹宝藏 · +12金币 +3材料'
        if not town.close(p,ISLAND_HERBS,85):return '请靠近岛屿植物'
        if v['herbs']:return '本次航程已采集'
        if life.data(w)['herbs']>96:return '香草储物箱已满'
        v['herbs']=True;life.data(w)['herbs']+=3;return '采集海岛香草 ×3'
    if a=='event':
        e=event(t)
        if not both(r,'town',EVENT_SPOT):return '请两人一起到小镇活动广场'
        if d['event_claim']>=e['cycle']:return '本轮世界事件已经参与'
        d['event_claim']=e['cycle'];d['event_count']+=1;w['coins']+=e['coins'];w['materials']+=e['materials'];record(w,'event','共同参加'+e['name'],t);return f"{e['name']} · +{e['coins']}金币 +{e['materials']}材料"
    if a in ('pet_play','pet_touch','pet_personality','pet_nest','pet_search','pet_collect'):return pet_action(r,p,m,t)
    if a in ('pet_follow','pet_species'):
        if not (scene=='interior' and town.close(p,life.PET,95)) and not (a=='pet_follow' and pet_near(r,p)):return '请在小屋靠近宠物'
        if a=='pet_species':
            species=m.get('species')
            if not isinstance(species,str) or species not in PET_SPECIES:return '请选择有效的宠物外观'
            if species=='fox' and not d['islands']:return '探索海岛后解锁小狐狸'
            d['pet_species']=species;return '已选择'+PET_SPECIES[species]
        owner=d['pet_follow']
        if owner is not None and owner!=p['id'] and any(q['id']==owner for q in r['players'].values()):return '宠物正在跟随伙伴，请由伙伴结束跟随'
        d['pet_follow']=None if owner==p['id'] else p['id'];return '宠物留在小屋' if owner==p['id'] else '宠物开始跟随你'
    if a in ('cast','hook','reel','rest','cancel_fish'):
        cleanup_fishing(r,t)
        if not v or scene!='sea' or not town.close(p,FISH_SPOT,95):return '请将船驶到海钓点'
        sessions=r.setdefault('fishing33',{});slot=str(p['id']);f=sessions.get(slot)
        if a=='cancel_fish':sessions.pop(slot,None);return '已收起鱼竿'
        if a=='cast':
            if f:return '鱼竿已经抛出'
            bite=t+random.uniform(2,4);sessions[slot]={'phase':'wait','bite':bite,'expires':bite+3};return '抛竿成功，等待咬钩'
        if not f:return '请先抛竿'
        if a=='hook':
            if f['phase']!='wait':return '已经进入收线阶段'
            if t<f['bite']:sessions.pop(slot);return '提竿过早，鱼跑了'
            f.update(phase='reel',progress=0,tension=15,last=t,expires=t+24);return '鱼儿上钩！交替收线和放线'
        if f['phase']!='reel':return '请先在咬钩时提竿'
        if t-f['last']<.65:return '动作太快，请稍等'
        f['last']=t
        if a=='rest':f['tension']=max(0,f['tension']-35);return '放松鱼线'
        f['tension']+=30
        if f['tension']>=100:sessions.pop(slot);return '鱼线张力过大，鱼儿逃脱'
        f['progress']+=1
        if f['progress']<4:return '继续收线，注意张力'
        key=random.choices(list(FISH),weights=[65,28,7])[0];label,coins,materials=FISH[key];d['fish'][key]=d['fish'].get(key,0)+1
        life.data(w)['fish']=min(99,life.data(w)['fish']+1);w['coins']+=coins;w['materials']+=materials;sessions.pop(slot);record(w,'fish','钓到'+label,t,player=p['id']);return '成功钓到'+label+f' · +{coins}金币 +{materials}材料'
    return '未知探索操作'

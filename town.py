"""Server-authoritative town, shared farm, workshop and cooperative coastal voyage."""
import math
import secrets
import adventure
import life

ENTRY=(910,335)
EXIT=(240,505)
FORGE=(350,300)
MARKET=(650,300)
DOCK=(870,460)
PLOTS=[(x,y) for y in (400,470) for x in (420,540,660)]
BUILDINGS=[(350,220,48),(650,220,48),(870,235,46)]
CROPS={'herb':('香草',1,45,'herbs',2),'tomato':('番茄',2,75,'tomatoes',2),'wheat':('小麦',2,100,'wheat',3)}
CRAFT={'weapon':('海滨锻刃',18,5,{'attack':6}),'armor':('潮纹护甲',18,5,{'hp':12}),'charm':('海晶护符',16,4,{'heal':6})}
HARBOR=(260,475)
ISLANDS=[(540,265,90),(830,340,72)]
TREASURE=(735,175)
COOLDOWN=600

def data(w):
    d=w.setdefault('town',{})
    for k,v in {'plots':{},'tomatoes':0,'wheat':0,'harvests':0,'crafted':0,'voyages':0,'cache_at':0}.items():d.setdefault(k,v)
    return d

def close(p,xy,r=85):return math.hypot(p['x']-xy[0],p['y']-xy[1])<=r

def walkable(x,y,scene='town'):
    if scene=='sea':return 210<=x<=990 and 145<=y<=535 and all(math.hypot(x-a,y-b)>rad+20 for a,b,rad in ISLANDS)
    return 195<=x<=1005 and 170<=y<=545 and all(math.hypot(x-a,y-b)>rad for a,b,rad in BUILDINGS)

def can_sail(r):return len(r['players'])==life.required_players(r) and all(q.get('scene')=='town' and close(q,DOCK,85) for q in r['players'].values())

def launch(r,leader):
    if not can_sail(r):return False
    r['bond']={'mode':'sail','leader':leader}
    for p in r['players'].values():p.update(scene='sea',x=HARBOR[0]+(0 if p['id']==leader else 22),y=HARBOR[1])
    return True

def land(r):
    for p in r['players'].values():
        if p.get('scene') in ('sea','island'):p.update(scene='town',x=DOCK[0]-30+p['id']*40,y=DOCK[1])
    r['bond']=None

def handle(r,p,m,t):
    w=r['world'];d=data(w);a=m.get('action');scene=p.get('scene','home')
    if any(r.get(k) for k in ('combat','activity','race','invite','party')):return '请先结束挑战或邀请'
    if t<p.get('town_at',0):return None
    p['town_at']=t+.25
    if a=='enter':
        if scene!='home' or not close(p,ENTRY):return '请走到小镇路口'
        p.update(scene='town',x=240+p['id']*40,y=505);r['bond']=None;return '抵达海滨小镇'
    if a=='exit':
        if scene!='town' or not close(p,EXIT):return '请走到海岸出口'
        p.update(scene='home',x=890+p['id']*35,y=335);r['bond']=None;return '回到海岸家园'
    if scene=='sea':
        if a=='dock':
            if not close(p,HARBOR,85):return '请将船驶回港口'
            land(r);return '共同返航'
        if a=='cache':
            if not all(q.get('scene')=='sea' and close(q,TREASURE,85) for q in r['players'].values()) or len(r['players'])!=life.required_players(r):return '请靠近漂流宝箱'
            if t<d['cache_at']:return '这片海域暂时没有新宝箱'
            d['cache_at']=t+COOLDOWN;d['voyages']+=1;w['coins']+=8;w['materials']+=2;return '共同发现漂流宝箱 · +8金币 +2材料'
        return '请先返航'
    if scene!='town':return '请先进入海滨小镇'
    if a in ('plant','water','harvest'):
        i=m.get('plot')
        if type(i) is not int or not 0<=i<len(PLOTS) or not close(p,PLOTS[i],100):return '请靠近有效田地'
        key=str(i);crop=d['plots'].get(key)
        if a=='plant':
            kind=m.get('crop')
            if crop or not isinstance(kind,str) or kind not in CROPS:return '田地已占用或种子无效'
            label,cost,seconds,_,_=CROPS[kind]
            if w['coins']<cost:return '金币不足'
            w['coins']-=cost;d['plots'][key]={'crop':kind,'ready':t+seconds,'watered':False};return '播种'+label
        if not crop:return '田地尚未播种'
        label,_,seconds,resource,amount=CROPS[crop['crop']]
        if a=='water':
            if crop['watered'] or t>=crop['ready']:return '这块田不需要再浇水'
            crop['watered']=True;crop['ready']=max(t,crop['ready']-seconds*.25);return '浇水完成 · 缩短生长时间'
        if t<crop['ready']:return '作物尚未成熟'
        inventory=w.setdefault('life',{}) if resource=='herbs' else d
        if inventory.get(resource,0)+amount>99:return '储物箱已满，请先使用或出售'
        inventory[resource]=inventory.get(resource,0)+amount;d['plots'].pop(key);d['harvests']+=1;return f'收获{label} ×{amount}'
    if a=='sell':
        if not close(p,MARKET):return '请靠近集市'
        resource=m.get('resource'); prices={'tomatoes':3,'wheat':2,'herbs':2,'fish':3}
        if not isinstance(resource,str) or resource not in prices:return '未知商品'
        inventory=w.setdefault('life',{}) if resource in ('herbs','fish') else d
        if inventory.get(resource,0)<1:return '库存不足'
        inventory[resource]-=1;w['coins']+=prices[resource];return f'出售成功 · +{prices[resource]}金币'
    if a=='craft':
        if not close(p,FORGE):return '请靠近铁匠工坊'
        slot=m.get('slot')
        if not isinstance(slot,str) or slot not in CRAFT:return '未知装备图纸'
        name,coins,materials,stats=CRAFT[slot];pr=adventure.profile(w,p['id'])
        if len(pr['items'])>=adventure.CAPACITY:return '个人装备背包已满'
        if w['coins']<coins or w['materials']<materials:return '制作资源不足'
        w['coins']-=coins;w['materials']-=materials;pr['items'].append({'id':secrets.token_hex(8),'slot':slot,'rarity':'rare','name':name,'stats':dict(stats)});d['crafted']+=1;return '锻造完成：'+name
    return '未知小镇操作'

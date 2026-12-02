"""REBIRTH II: a connected home district, shared starter husbandry and discoveries."""
import life

SCENE='coastfarm'
GATE=(230,340)
RETURN=(290,340)
ENTRY=(600,505)
ARRIVAL=(600,450)
OBSTACLES=[(350,235,50),(650,260,78),(875,380,65),(920,205,32)]
TARGETS={
    'chicken':dict(name='海风鸡舍',point=[350,320],kind='animal',species='鸡',count=2,product='鸡蛋'),
    'duck':dict(name='芦苇鸭塘',point=[650,365],kind='animal',species='鸭',count=2,product='鸭蛋'),
    'fish':dict(name='潮汐鱼池',point=[775,380],kind='animal',species='鱼',count=3,product='养殖鱼'),
    'board':dict(name='居民委托栏',point=[575,405],kind='board'),
    'shell':dict(name='潮间贝壳',point=[250,430],kind='discovery',desc='在潮间草地发现带有海风纹路的贝壳。'),
    'light':dict(name='旧灯塔',point=[900,270],kind='discovery',desc='褪色的灯塔上刻着岛屿最早的航海记号。'),
    'meadow':dict(name='香草草甸',point=[485,220],kind='discovery',desc='发现一片散发清香的野生草甸。'),
}
ANIMALS=('chicken','duck','fish')
GROWTH=90
CAP=99

def data(w):
    return w.setdefault('coastfarm',{'animals':{k:{'ready_at':0,'stock':0,'cycles':0} for k in ANIMALS},'found':[]})

def snapshot(w,t):
    d=w.get('coastfarm',{})
    return {'scene':SCENE,'targets':[dict(id=k,**v) for k,v in TARGETS.items()],
            'animals':{k:{'ready_at':d.get('animals',{}).get(k,{}).get('ready_at',0),
                          'stock':d.get('animals',{}).get(k,{}).get('stock',0),
                          'cycles':d.get('animals',{}).get(k,{}).get('cycles',0)} for k in ANIMALS},
            'found':list(d.get('found',[])),'growth':GROWTH}

def handle(r,p,m,t):
    key=m.get('target');action=m.get('action')
    if not isinstance(key,str) or key not in TARGETS:return False,'未知牧场地点'
    target=TARGETS[key]
    if life.scene(p)!=SCENE or life.busy(r) or r.get('bond') or not life.close(p,target['point'],65):
        return False,'请结束挑战或同行，并走近对应地点'
    w=r['world']
    if target['kind']=='discovery' and action=='discover':
        if key in w.get('coastfarm',{}).get('found',[]):return False,'已经记录'+target['name']
        data(w)['found'].append(key)
        from exploration import record
        record(w,'discovery',target['desc'],t,scene=SCENE,player=p['id'])
        return True,'全新发现 · '+target['name']
    if key not in ANIMALS or action not in ('feed','collect'):return False,'未知牧场操作'
    v=w.get('coastfarm',{}).get('animals',{}).get(key,{})
    ready=v.get('ready_at',0)
    if action=='feed':
        if ready:return False,'正在成长或等待收获'
        if v.get('stock',0)>=CAP:return False,'产物储存已满'
        data(w)['animals'][key]['ready_at']=t+GROWTH
        return True,'已投喂'+target['species']+' · 90秒后可收获'
    if not ready or t<ready:return False,'还没有成熟'
    if v.get('stock',0)>=CAP:return False,'产物储存已满'
    v=data(w)['animals'][key];v['ready_at']=0;v['stock']+=1;v['cycles']+=1
    return True,'收获'+target['product']+' ×1'

"""REBIRTH III: shared husbandry, bounded breeding, catalogue and resource economy."""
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
MAX_LEVEL=3
MATURE_SECONDS=180
BREED_COST=2
VARIETIES={
    'chicken':(('white','海风白鸡'),('brown','栗羽鸡'),('gold','金羽鸡')),
    'duck':(('reed','芦苇鸭'),('silver','银翅鸭'),('gold','金冠鸭')),
    'fish':(('silver','银鳞鱼'),('red','绯鳞鱼'),('gold','金锦鱼')),
}
SALE={'chicken':3,'duck':4,'fish':5}
ORDERS={'chicken':('小镇早餐',3,12),'duck':('渔夫的便当',3,15),'fish':('海岸鱼汤',3,18)}
RECIPES={'farm_egg':('牧场蛋汤','chicken','fresh'),'farm_duck':('香草鸭蛋羹','duck','hearty'),'farm_fish':('潮汐鱼汤','fish','hearty')}

def initial_animals(key):
    return [{'id':i+1,'variety':VARIETIES[key][0][0],'born_at':0,'mature_at':0} for i in range(TARGETS[key]['count'])]

def view_group(w,key):
    v=w.get('coastfarm',{}).get('animals',{}).get(key,{})
    return {'ready_at':v.get('ready_at',0),'stock':v.get('stock',0),'cycles':v.get('cycles',0),
            'level':v.get('level',1),'births':v.get('births',0),
            'members':v.get('members',initial_animals(key))}

def group(w,key):
    v=data(w)['animals'].setdefault(key,{})
    for k,value in view_group(w,key).items():v.setdefault(k,value)
    return v

def capacity(key,level):
    return TARGETS[key]['count']+(level-1)*2

def expand_cost(level):
    return 12*level

def adult_count(v,t):
    return sum(a['mature_at']<=t for a in v['members'])

def catalogue(w):
    found=set(w.get('coastfarm',{}).get('found',[]))
    out=[]
    for key,entries in VARIETIES.items():
        owned={a['variety'] for a in view_group(w,key)['members']}
        for i,(code,name) in enumerate(entries):
            out.append({'id':key+'-'+code,'name':name if code in owned else '未知'+TARGETS[key]['species']+'品种',
                        'kind':'animal','species':key,'rarity':('常见','少见','珍稀')[i],'found':code in owned,
                        'hint':('初始伙伴','培育后有机会发现','每第三次成功繁殖可发现')[i]})
    for key,target in TARGETS.items():
        if target['kind']=='discovery':
            out.append({'id':key,'name':target['name'],'kind':'landmark','rarity':'地标','found':key in found,
                        'hint':target['desc'] if key in found else '前往地点调查'})
    return out

def cook(w,recipe):
    label,key,meal=RECIPES[recipe]
    v=view_group(w,key);d=w.get('life',{})
    if v['stock']<1 or d.get('herbs',0)<1:return '食材不足'
    if d.get('meals',{}).get(meal,0)>=20:return '餐盒已满'
    group(w,key)['stock']-=1
    d=life.data(w);d['herbs']-=1;d['meals'][meal]=d['meals'].get(meal,0)+1;d['cooked']+=1
    return '完成'+label+' · 下次远征可享用'

def data(w):
    return w.setdefault('coastfarm',{'animals':{k:{'ready_at':0,'stock':0,'cycles':0} for k in ANIMALS},'found':[]})

def snapshot(w,t):
    d=w.get('coastfarm',{})
    animals={}
    for key in ANIMALS:
        v=view_group(w,key);level=v['level']
        animals[key]={**v,'members':[dict(a,adult=a['mature_at']<=t) for a in v['members']],
                      'adults':adult_count(v,t),'capacity':capacity(key,level),
                      'expand_cost':expand_cost(level) if level<MAX_LEVEL else 0,
                      'breed_cost':BREED_COST,'sale':SALE[key]}
    return {'scene':SCENE,'targets':[dict(id=k,**v) for k,v in TARGETS.items()],
            'animals':animals,'found':list(d.get('found',[])),'growth':GROWTH,
            'catalogue':catalogue(w),'max_level':MAX_LEVEL,
            'orders':[dict(id=k,name=name,need=need,reward=reward,status=d.get('orders',{}).get(k,'new')) for k,(name,need,reward) in ORDERS.items()]}

def handle(r,p,m,t):
    key=m.get('target');action=m.get('action')
    if not isinstance(key,str) or key not in TARGETS:return False,'未知牧场地点'
    target=TARGETS[key]
    point=TARGETS['board']['point'] if action in ('sell','order_accept','order_complete') and key in ANIMALS else target['point']
    if life.scene(p)!=SCENE or life.busy(r) or r.get('bond') or not life.close(p,point,65):
        return False,'请结束挑战或同行，并走近对应地点'
    w=r['world']
    if target['kind']=='discovery' and action=='discover':
        if key in w.get('coastfarm',{}).get('found',[]):return False,'已经记录'+target['name']
        data(w)['found'].append(key)
        from exploration import record
        record(w,'discovery',target['desc'],t,scene=SCENE,player=p['id'])
        return True,'全新发现 · '+target['name']
    if key not in ANIMALS:return False,'未知牧场操作'
    v=view_group(w,key);ready=v['ready_at'];adults=adult_count(v,t)
    if action=='expand':
        level=v['level'];cost=expand_cost(level)
        if level>=MAX_LEVEL:return False,'已达到最大容量'
        if w.get('coins',0)<cost:return False,'金币不足'
        group(w,key)['level']+=1;w['coins']-=cost
        return True,'牧场扩容 · '+str(capacity(key,level+1))+'只 / 尾'
    if action=='breed':
        if adults<2 or len(v['members'])>=capacity(key,v['level']):return False,'需要两只成年动物及空余容量'
        if v['stock']<BREED_COST:return False,'需要两份养殖产物'
        v=group(w,key);v['stock']-=BREED_COST;v['births']+=1
        # Every third birth is rare; intermediate births introduce the uncommon variety.
        code,name=VARIETIES[key][2 if v['births']%3==0 else 1]
        first=not any(a['variety']==code for a in v['members'])
        v['members'].append({'id':len(v['members'])+1,'variety':code,'born_at':t,'mature_at':t+MATURE_SECONDS})
        return True,('全新发现 · ' if first else '新生伙伴 · ')+name+' · 3分钟后成年'
    if action=='sell':
        amount=m.get('amount',1)
        if type(amount) is not int or amount not in (1,5):return False,'请选择出售1份或5份'
        if v['stock']<amount:return False,'产物不足'
        group(w,key)['stock']-=amount;w['coins']=w.get('coins',0)+SALE[key]*amount
        return True,'出售'+target['product']+' ×'+str(amount)+' · +'+str(SALE[key]*amount)+'金币'
    if action in ('order_accept','order_complete'):
        status=w.get('coastfarm',{}).get('orders',{}).get(key,'new');name,need,reward=ORDERS[key]
        if action=='order_accept':
            if status!='new':return False,'委托已领取'
            data(w).setdefault('orders',{})[key]='active';return True,'接受供货委托 · '+name
        if status!='active' or v['stock']<need:return False,'请先领取委托并备齐产物'
        group(w,key)['stock']-=need;data(w).setdefault('orders',{})[key]='done';w['coins']=w.get('coins',0)+reward
        return True,'交付'+name+' · +'+str(reward)+'金币'
    if action not in ('feed','collect'):return False,'未知牧场操作'
    if adults<1:return False,'等待幼年动物成长'

    if action=='feed':
        if ready:return False,'正在成长或等待收获'
        if v.get('stock',0)>=CAP:return False,'产物储存已满'
        group(w,key)['ready_at']=t+GROWTH
        return True,'已投喂'+target['species']+' · 90秒后可收获'
    if not ready or t<ready:return False,'还没有成熟'
    if v.get('stock',0)>=CAP:return False,'产物储存已满'
    v=group(w,key);amount=min(CAP-v['stock'],max(1,adults//2));v['ready_at']=0;v['stock']+=amount;v['cycles']+=1
    return True,'收获'+target['product']+' ×'+str(amount)

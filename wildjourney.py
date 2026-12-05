"""REBIRTH V: connected outdoor districts, discoveries and bounded rotating events."""
import random
import life

NAMES={'bamboo':'听风竹林','lostruins':'失落遗迹','hiddenbay':'隐秘海湾'}
OBSTACLES={
 'bamboo':[(340,240,34),(690,350,42),(865,210,34)],
 'lostruins':[(355,235,42),(620,325,48),(875,240,40)],
 'hiddenbay':[(350,230,35),(680,330,62),(870,235,32)],
}
SAFE={k:(320,505) for k in NAMES}
LINKS=(
 ('forest','bamboo',(985,435),(320,505),(245,505),(925,435)),
 ('bamboo','lostruins',(950,315),(320,505),(245,505),(885,315)),
 ('coastfarm','hiddenbay',(960,485),(320,505),(245,505),(895,485)),
)
# id: scene, point, name, kind, visibility, reward, journal text
TARGETS={
 'bamboo_bell':('bamboo',(485,230),'风铃古亭','landmark','always',3,'竹叶间传来旧风铃的声音。'),
 'bamboo_deer':('bamboo',(810,410),'白斑竹鹿','animal','day',4,'一只白斑竹鹿在竹影间停留。'),
 'bamboo_cache':('bamboo',(550,480),'竹根木匣','treasure','always',7,'在竹根旁发现一只旧木匣。'),
 'ruins_tablet':('lostruins',(470,260),'潮纹石碑','landmark','always',3,'石碑刻着岛屿失落的潮汐历法。'),
 'ruins_moth':('lostruins',(790,390),'月光蝶','animal','night',4,'月光蝶从遗迹的石缝飞出。'),
 'ruins_cache':('lostruins',(920,420),'双星宝匣','treasure','always',12,'两颗石钮同时亮起，古老宝匣终于开启。'),
 'bay_arch':('hiddenbay',(480,240),'海蚀拱门','landmark','always',3,'海浪雕刻出天然石拱。'),
 'bay_kingfisher':('hiddenbay',(820,390),'蓝羽翠鸟','animal','clear',4,'蓝羽翠鸟在海面掠过。'),
 'bay_cache':('hiddenbay',(530,465),'潮汐宝匣','treasure','always',7,'退潮后露出珍藏多年的海岸纪念。'),
}
EVENTS={
 'bottle':('hiddenbay',(410,440),'漂流瓶','发现一封寄往远方的信。',4),
 'merchant':('bamboo',(785,265),'巡游商人','旅商留下了旅途纪念与小礼物。',5),
 'letter':('lostruins',(750,475),'遗失信件','从旧驿站找到一封未寄出的信。',4),
}
PERIOD=600
HINT={'always':'随时可探索','day':'清晨、白昼或黄昏','night':'夜晚出现','clear':'晴天出现'}

def data(w):
    d=w.setdefault('wildjourney',{})
    for k,v in (('found',[]),('event_types',[]),('last_cycle',-1),('events',0)):d.setdefault(k,v)
    return d
def visible(rule,t):
    from atmosphere import clock
    c=clock(t)
    return rule=='always' or rule=='day' and c['phase']!='night' or rule=='night' and c['phase']=='night' or rule=='clear' and c['weather']=='clear'
def event(t):
    cycle=int(t//PERIOD);key=random.Random(cycle^0xBA65).choice(tuple(EVENTS));scene,point,name,line,reward=EVENTS[key]
    return dict(id=key,scene=scene,point=point,name=name,line=line,reward=reward,cycle=cycle,until=(cycle+1)*PERIOD)
def snapshot(w,t):
    d=w.get('wildjourney',{});found=d.get('found',[]);seen=d.get('event_types',[]);ev=event(t)
    ev['claimed']=d.get('last_cycle',-1)>=ev['cycle']
    targets=[dict(id=k,scene=s,point=p,name=name,kind=kind,visible=visible(rule,t),hint=HINT[rule],found=k in found,shared=k=='ruins_cache') for k,(s,p,name,kind,rule,reward,line) in TARGETS.items()]
    catalogue=[dict(id=q['id'],scene=q['scene'],name=q['name'] if q['found'] or q['kind']=='landmark' else '未知'+('生物' if q['kind']=='animal' else '宝藏'),kind=q['kind'],found=q['found'],hint=q['hint']) for q in targets]
    catalogue.extend(dict(id=k,scene=s,name=name if k in seen else '未知偶遇',kind='event',found=k in seen,hint='随世界事件轮换') for k,(s,p,name,line,reward) in EVENTS.items())
    return dict(names=NAMES,targets=targets,event=ev,catalogue=catalogue,events=d.get('events',0))
def handle(r,p,m,t):
    w=r['world'];key=m.get('target');action=m.get('action')
    if not isinstance(key,str) or life.busy(r) or r.get('bond'):return False,'请结束挑战或同行'
    d=w.get('wildjourney',{})
    if action=='event':
        ev=event(t)
        if key!=ev['id'] or type(m.get('cycle')) is not int or m['cycle']!=ev['cycle']:return False,'偶遇已轮换，请查看最新线索'
        if life.scene(p)!=ev['scene'] or not life.close(p,ev['point'],70):return False,'请走近偶遇地点'
        if d.get('last_cycle',-1)>=ev['cycle']:return False,'本次偶遇已记录'
        d=data(w);d['last_cycle']=ev['cycle'];d['events']+=1
        if key not in d['event_types']:d['event_types'].append(key)
        w['coins']=w.get('coins',0)+ev['reward']
        import exploration
        exploration.record(w,'discovery','偶遇 · '+ev['name'],t,scene=ev['scene'])
        return True,ev['line']+' · +'+str(ev['reward'])+'金币'
    if action!='discover' or key not in TARGETS:return False,'未知探索目标'
    scene,point,name,kind,rule,reward,line=TARGETS[key]
    if life.scene(p)!=scene or not life.close(p,point,70):return False,'请走近探索地点'
    if not visible(rule,t):return False,'此生物暂未出现 · '+HINT[rule]
    if key in d.get('found',[]):
        # An already collected animal is a read-only encounter, not a new discovery.
        if kind=='animal':return False,'再次观察'+name+' · '+line+'（已收录，无重复奖励）'
        return False,'已经发现'+name
    import exploration
    if key=='ruins_cache' and not exploration.both(r,scene,point,85):return False,'双人房间需两位旅人共同抵达；单人可独自开启'
    data(w)['found'].append(key);w['coins']=w.get('coins',0)+reward
    exploration.record(w,'discovery',line,t,scene=scene)
    return True,'全新发现 · '+name+' · +'+str(reward)+'金币'

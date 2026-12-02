"""Shared, optional regional narratives and commissions; read-only projections."""
import atmosphere
import navigation
import life
import coastfarm
import story_rebirth
import wildjourney

RESIDENTS={
 'vendor':('小满的第一篮收成','小满记得岛上第一次丰收时，居民把最好的食物留给远行的人。她想重建那座交换收成的集市。','晨市的新鲜鸡蛋','交付2份牧场鸡蛋','farm','chicken',2,9),
 'fisher':('阿潮的归航灯','阿潮的父亲曾在海雾里循着灯塔回家。每次整理渔具，他都会记起那个亮着灯的夜晚。','留给归航者的鱼','交付2份养殖鱼','farm','fish',2,13),
 'smith':('阿岩的旧铁砧','阿岩的铁砧来自旧工坊。他希望修好被海风侵蚀的器具，让老工坊再次响起锤声。','修复旧工坊','交付3份材料','world','materials',3,12),
 'walker':('小岚的林间笔记','小岚曾沿古道寻找失落的地图。如今她把遇见的动植物记下来，希望下一位旅人也能发现这些奇迹。','为林间笔记添页','采集过林间香草','fact','forest_herb',1,7),
 'guide':('向导的山间约定','向导与朋友约定每年去看瀑布。后来朋友远行，他仍记得山风、溪水与那条回家的路。','山风带来的消息','发现山涧瀑布并交付2份香草','falls','herbs',2,10),
}
REGIONS={
 'home':('海岸家园',('visit','arrival','fish')),
 'coastfarm':('海岸牧场',('visit','shell','light','meadow')),
 'town':('海滨小镇',('visit','vendor_story','fisher_story','smith_story','vendor_order','fisher_order','smith_order')),
 'forest':('神秘森林',('visit','forest_map','clue','rabbit','forest_herb','walker_story','walker_order')),
 'mountain':('冒险山脉',('visit','falls','bird','mountain_herb','guide_story','guide_order')),
 'cave':('萤石洞窟',('visit','cave_ore','cache')),
}
REGIONS.update({k:(name,('visit',)+tuple(id for id,q in wildjourney.TARGETS.items() if q[0]==k)) for k,name in wildjourney.NAMES.items()})
NAMES={'visit':'抵达区域','arrival':'初见小屋','fish':'第一份鲜鱼','shell':'潮间贝壳','light':'旧灯塔','meadow':'香草草甸','forest_map':'森林古道地图','clue':'古树刻痕','rabbit':'林兔','forest_herb':'林间香草','falls':'山涧瀑布','bird':'山雀','mountain_herb':'山野香草','cave_ore':'洞窟矿晶','cache':'萤石宝藏'}
NAMES.update({k:q[2] for k,q in wildjourney.TARGETS.items()})
STEPS=(
 dict(id='lighthouse',title='归航的灯',desc='调查海岸牧场的旧灯塔，找到航海记号。',scene='coastfarm',point=[900,270],radius=55,label='旧灯塔',reward=5,fact='light'),
 dict(id='market',title='人间烟火',desc='听商人小满讲述第一次丰收的故事。',scene='town',point=[650,300],radius=55,label='商人小满',npc='vendor',reward=5,fact='vendor_story'),
 dict(id='forest_letter',title='古道的来信',desc='找到旅人小岚，听完她的林间笔记。',scene='forest',point=[320,350],radius=55,label='旅人小岚',npc='walker',reward=5,fact='walker_story'),
 dict(id='mountain_promise',title='山风的约定',desc='与山野向导交谈，了解瀑布旁的约定。',scene='mountain',point=[320,350],radius=55,label='山野向导',npc='guide',reward=6,fact='guide_story'),
 dict(id='crystal',title='山海之间的回声',desc='在萤石洞窟采集矿晶，记录古道的故事。',scene='cave',point=[550,295],radius=55,label='洞窟矿晶',reward=8,fact='cave_ore'),
)
def stored(w):
    d=w.get('region_journey',{})
    return d if isinstance(d,dict) else {}
def data(w):
    d=w.setdefault('region_journey',{})
    for k,v in (('stories',[]),('orders',{}),('rewards',[]),('chapter2',0)):d.setdefault(k,v)
    return d
def progress(w):
    n=stored(w).get('chapter2',0)
    return max(0,min(len(STEPS),n)) if type(n) is int else 0
def facts(w):
    d=stored(w);eco=w.get('ecology48',{});out=set()
    out.update(w.get('wildjourney',{}).get('found',[]));out.update(w.get('coastfarm',{}).get('found',[]));out.update(w.get('secrets41',{}).get('found',[]))
    out.update(eco.get('observed',{}));out.update(eco.get('gathered',{}))
    out.update(k+'_story' for k in d.get('stories',[]))
    out.update(k+'_order' for k,v in d.get('orders',{}).items() if v=='done')
    if story_rebirth.progress(w)>=1:out.add('arrival')
    if story_rebirth.progress(w)>=2 or w.get('life',{}).get('fish',0)>0 or eco.get('quests',{}).get('fisher')=='done':out.add('fish')
    if '森林古道地图' in w.get('discoveries',[]) or 'mountain' in w.get('unlocked',[]):out.add('forest_map')
    return out
def visited(w):
    return {'home'}|{s for v in w.get('navigation',{}).values() if isinstance(v,list) for s in v}
def ready_order(w,key):
    _,_,_,_,kind,item,n,_=RESIDENTS[key]
    if kind=='farm':return coastfarm.view_group(w,item)['stock']>=n
    if kind=='fact':return item in facts(w)
    if kind=='falls' and 'falls' not in facts(w):return False
    return (w if kind=='world' else w.get('life',{})).get(item,0)>=n
def snapshot(w):
    d=stored(w);known=facts(w);vis=visited(w);regions=[];people=[]
    for key,(name,items) in REGIONS.items():
        entries=[]
        for item in items:
            done=key in vis if item=='visit' else item in known
            if item.endswith('_story'):label=RESIDENTS[item[:-6]][0] if done else '居民的故事'
            elif item.endswith('_order'):label=RESIDENTS[item[:-6]][2] if done else '居民委托'
            else:label=NAMES[item]
            entries.append(dict(id=item,label=label,done=done))
        regions.append(dict(id=key,name=name,visited=key in vis,unlocked=navigation.unlocked(w,key),items=entries,done=sum(q['done'] for q in entries),total=len(entries),reward=5+len(entries),claimed=key in d.get('rewards',[])))
    for key,(title,line,order,need,*_,reward) in RESIDENTS.items():
        heard=key in d.get('stories',[])
        people.append(dict(id=key,title=title,line=line if heard else None,heard=heard,order=order,need=need,reward=reward,status=d.get('orders',{}).get(key,'new'),ready=ready_order(w,key)))
    n=progress(w);unlocked=story_rebirth.progress(w)==len(story_rebirth.STEPS);current=STEPS[n] if n<len(STEPS) else None
    return dict(chapter=dict(title='第二卷 · 山海有约',unlocked=unlocked,done=n,total=len(STEPS),steps=STEPS,current=current,ready=bool(unlocked and current and current['fact'] in known)),regions=regions,residents=people)
def handle(r,p,m,t):
    w=r['world'];action=m.get('action');key=m.get('target')
    if not isinstance(key,str) or life.busy(r) or r.get('bond'):return False,'请结束挑战或同行后继续旅程'
    if action=='chapter_claim':
        n=progress(w)
        if story_rebirth.progress(w)!=len(story_rebirth.STEPS) or n>=len(STEPS) or key!=STEPS[n]['id'] or STEPS[n]['fact'] not in facts(w):return False,'尚未满足当前剧情目标'
        data(w)['chapter2']=n+1;w['coins']=w.get('coins',0)+STEPS[n]['reward']
        return True,'完成旅程 · '+STEPS[n]['title']
    if action=='region_claim':
        region=next((q for q in snapshot(w)['regions'] if q['id']==key),None)
        if not region or region['claimed'] or region['done']!=region['total']:return False,'尚未完成区域探索或已经领取'
        data(w)['rewards'].append(key);w['coins']=w.get('coins',0)+region['reward']
        return True,'区域探索完成 · '+region['name']+' · +'+str(region['reward'])+'金币'
    if key not in RESIDENTS or action not in ('hear','accept','complete'):return False,'未知居民旅程'
    npc=next((q for q in atmosphere.npc_positions(t) if q['id']==key),None)
    if not npc or life.scene(p)!=npc['scene'] or not navigation.unlocked(w,npc['scene']) or not life.close(p,(npc['x'],npc['y']),85):return False,'请走近对应居民'
    title,line,order,need,kind,item,amount,reward=RESIDENTS[key]
    d=stored(w);heard=key in d.get('stories',[]);status=d.get('orders',{}).get(key,'new')
    if action=='hear':
        if heard:return False,'故事已记录'
        data(w)['stories'].append(key);return True,'新故事 · '+title
    if not heard:return False,'先听听居民的故事'
    if action=='accept':
        if status!='new':return False,'委托已经领取'
        data(w)['orders'][key]='active';return True,'接受委托 · '+order
    if status!='active' or not ready_order(w,key):return False,'请先接受委托并备齐条件'
    if kind=='farm':coastfarm.group(w,item)['stock']-=amount
    elif kind!='fact':(w if kind=='world' else life.data(w))[item]-=amount
    data(w)['orders'][key]='done';w['coins']=w.get('coins',0)+reward
    return True,'完成委托 · '+order+' · +'+str(reward)+'金币'

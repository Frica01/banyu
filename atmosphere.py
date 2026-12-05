"""Shared world clock, ambient actors, and optional non-reward scenic moments."""
import math, random
import life, town, navigation, exploration, pets60

DAY=300
WEATHER=240
# SOUL II: six existing 5-minute island days per season, no saved state.
SEASON_DAYS=6
SEASONS=('spring','summer','autumn','winter')
SEASON_LINES={
 'spring':('春日的花开了，工坊外也有一点花香。','春天的集市有了新颜色。','春潮慢慢来，海风很柔和。','春天的林间有新芽。','山路旁的小花又开了。'),
 'summer':('夏天炉边暖，歇会儿喝杯水。','夏日树荫下歇脚很舒服。','夏日海风适合慢慢听。','夏日绿荫最适合散步。','夏日山风吹过树梢。'),
 'autumn':('秋日暖阳照在工坊门前。','秋天的篮子旁落了几片金叶。','秋日的海风带来凉意。','秋叶铺在小径边，慢慢看。','秋日山色像一幅画。'),
 'winter':('冬日炉火正暖，路上慢慢走。','冬日的集市也有温暖的问候。','冬日海风凉，记得暖暖手。','冬日林间很安静。','冬日山风清冽，沿路标慢慢走。'),
}
SEASON_NPCS=('smith','vendor','fisher','walker','guide')

# SOUL IV: authored anecdotes, not events that write progress.
# Each resident has a bright, quiet and wet-weather anecdote. A second line
# reflects the actual island season; no timed unlock, reward or new actor.
RESIDENT_ANECDOTES={
 'smith':('有回小满的篮子提手坏了，我顺手修了。后来她带来一壶茶。','我喜欢收工后把小锤子放回原处。炉边安静下来，一天也就圆满了。','下雨时总想起师傅的话：好工具要慢慢养，日子也是。'),
 'vendor':('我以前把最好看的番茄摆在最前面。现在也会给晚来的客人留一个。','收摊后有时会给邻居送一篮剩下的蔬果。空篮子拿回来，心里倒是满满的。','雨天集市的人少一些，正适合把旧竹篮修一修。'),
 'fisher':('第一次学打结时我把绳子绕成一团。后来才懂，慢一点反而不容易乱。','收好渔网之后，我最喜欢坐在岸边听水声。海也有自己的休息时间。','雾雨天让我想起老船长常说的话：看不清远方，就先照顾好身边的人。'),
 'walker':('我在笔记里留过一张落叶书签。它不值钱，却让我记起那天散步的心情。','走过好多次同一条小径，才发现熟悉的地方也能看出新意。','有一回躲雨时，我听了好久叶子上的水声。那次没有走很远，却很开心。'),
 'guide':('以前总想走到最高处才算旅行。现在路过一块舒服的石头，也愿意停一停。','山间的路标不只指向远方，也提醒我们记得回家。','雨雾中的山路最适合放慢脚步。不必赶路，安全回去就是好旅行。'),
}
NATURE_ANECDOTES={
 'rabbit':('林兔在草边停留。轻轻看看，不必打扰它。','林兔在草边停留。熟悉的小访客也值得再看一眼。'),
 'bird':('山雀在枝头停歇。给它留一点安静的空间。','山雀在枝头停歇。停下脚步，留意这片林间的宁静。'),
 'firefly':('点点微光照亮林间。让小小的光留在夜色里。','点点微光照亮林间。不必追逐，静静看看就好。'),
 'snail':('蜗牛沿湿润的石边慢慢前行。不着急，它有自己的节奏。','蜗牛沿湿润的石边慢慢前行。雨后的世界也有自己的小旅行。'),
}

def resident_anecdote(key,c):
    variant=2 if c['weather'] in ('rain','mist') else 1 if c['phase'] in ('dusk','night') else 0
    season=c['season'] if c.get('season') in SEASONS else season_for_day(c.get('day',0))
    return RESIDENT_ANECDOTES[key][variant]+' '+SEASON_LINES[season][SEASON_NPCS.index(key)]

def nature_anecdote(key,c):
    # Shared deterministic selection; all variants remain revisitable.
    return NATURE_ANECDOTES[key][(c['day']+SEASONS.index(c['season']))%2]

def season_for_day(day):
    return SEASONS[(day//SEASON_DAYS)%len(SEASONS)]

OUTDOORS={'home','town','forest','mountain','island','sea','park'}
SCENIC={'home':(460,310,'海岸长椅'),'forest':(600,450,'林间营火'),'mountain':(560,450,'山间观景台')}
NPCS={
 'town':[
 ('smith','铁匠阿岩','warden-alt',[(350,300),(390,320),(350,345)],'铁匠铺随时欢迎你，带上冒险材料来打造装备吧。'),
 ('vendor','商人小满','mystic-alt',[(650,300),(710,310),(650,345)],'农场的收获可以在集市换成金币，也可以留给厨房。'),
 ('fisher','渔夫阿潮','warden',[(810,480),(870,490),(910,485)],'两个人一起出海，记得共同返航。')],
 'forest':[('walker','旅人小岚','mystic',[(320,350),(365,390),(400,420)],'东北古道通往山脉，西北的古树刻痕似乎藏着另一个秘密。')],
 'mountain':[('guide','山野向导','warden-alt',[(320,350),(365,390),(400,420)],'风景不必匆忙看完，西北的山涧藏着瀑布。')],
}

def clock(t):
    day=int(t//DAY); hour=(t%DAY)/DAY*24
    phase='dawn' if 5<=hour<8 else 'day' if 8<=hour<17 else 'dusk' if 17<=hour<20 else 'night'
    cycle=int(t//WEATHER);weather=random.Random(cycle^0xBA36).choices(['clear','rain','mist'],[65,22,13])[0]
    return {'day':day,'dayDuration':DAY,'season':season_for_day(day),'hour':hour,'phase':phase,'weather':weather,'weatherUntil':(cycle+1)*WEATHER}

NPC_JOBS={'smith':'锻造','vendor':'整理货物','fisher':'整理渔具','walker':'林间漫步','guide':'查看山路'}
RAIN_SCENES={'home','town','forest','mountain','island','park','yard60','coastfarm','bamboo','lostruins','hiddenbay'}

# LIVING WORLD II: deterministic, shared resident routines. Each excursion is a
# closed polyline around the original service anchor; weather never jumps positions.
NPC_PLANS={
    'smith':(86,111,215,244,0),
    'vendor':(64,94,203,236,0),
    'fisher':(54,84,220,251,26),
    'walker':(77,119,198,246,0),
    'guide':(70,108,208,240,0),
}
NPC_MOMENTS={
    'smith':('锻造器具','巡看工坊','收拾铁砧','喝茶歇息','铁器怕潮，先把工具收好。','薄雾里，炉边最暖。'),
    'vendor':('整理货物','看看晨市','清点收成','坐下歇脚','雨点来了，把篮子盖好。','慢一点，别踩湿石板。'),
    'fisher':('整理渔具','查看海潮','收绳归岸','听海歇息','今天先理好缆绳。','雾里要留意归航灯。'),
    'walker':('记录林间笔记','循着小径散步','带着笔记归来','安静读书','雨后的叶子有新故事。','薄雾中的古树真安静。'),
    'guide':('查看山路','巡看路标','沿山路返回','歇脚看山','雨天留意湿滑的小径。','雾散前，沿路标慢慢走。'),
}
NPC_DAY_LINES={
    'smith':('手头的器具快修好了。','看看工坊附近的石路。','今天的锤声该停一停了。','坐会儿，炉火还暖着。'),
    'vendor':('这篮收成看着真新鲜。','晨市总有些小惊喜。','把今天的收成记下来。','歇会儿，明天也有集市。'),
    'fisher':('这张网要仔细理一理。','听听海潮再决定出海。','该把缆绳收好了。','坐下来听一会儿海吧。'),
    'walker':('今天的林间笔记又多了一页。','慢慢走，留心脚边的叶子。','把路上的发现带回去。','读几页书，也是一种旅行。'),
    'guide':('山路的路标要仔细看。','沿着小径走就不容易迷路。','天色晚了，慢慢下山。','看山不必赶时间。'),
}


# SOUL I: a shared, repeatable visit during the two residents' work hours.
# No saved state, rewards, new entity, or change to shops and quests.
SOCIAL_MEETING={'smith':((350,300),(472,335),'vendor',1), 'vendor':((650,300),(528,335),'smith',-1)}
SOCIAL_DIALOGUES=(('小满，今天的集市忙吗？','刚整理好，出来透口气。','海风吹着，真舒服。','嗯，慢慢过日子就好。'),('小满，篮子修好了。','多谢阿岩，下回请你喝茶。','别急，路上慢慢走。','好，待会儿回集市。'))

def resident_meeting(key,t):
    plan=SOCIAL_MEETING.get(key);sec=t%DAY
    if not plan or not 125<=sec<177:return None
    anchor,spot,partner,face=plan
    if sec<141:stage='approach';u=(sec-125)/16
    elif sec<161:stage='chat';u=1
    else:stage='return';u=(177-sec)/16
    x,y=(a+(b-a)*u for a,b in zip(anchor,spot))
    social={'partner':partner,'stage':stage,'face':face,'speaking':False,'line':''}
    if stage=='chat':
        turn=int((sec-141)//5);speaking=(turn%2==0)==(key=='smith')
        social['speaking']=speaking and (sec-141)%5<3.7
        if social['speaking']:social['line']=SOCIAL_DIALOGUES[int(t//DAY)%len(SOCIAL_DIALOGUES)][turn]
    return x,y,social


def npc_positions(t):
    weather=clock(t).get('weather','clear');sec=t%DAY;out=[]
    for scene,entries in NPCS.items():
        for key,name,asset,route,line in entries:
            start,arrive,finish,home,late=NPC_PLANS[key]
            if late and sec<late:begin,end,activity=0,late,'return'
            elif sec<start or sec>=home:begin,end,activity=0,DAY,'rest'
            elif sec<arrive:begin,end,activity=start,arrive,'walk'
            elif sec<finish:begin,end,activity=arrive,finish,'work'
            else:begin,end,activity=finish,home,'return'
            moving=activity in ('walk','return');ax,ay=route[0];x,y=ax,ay
            if moving:
                # Keep the resident within 42 world units of the old anchor.
                # Interactions remain available in every phase, including rain/night.
                local=[(ax+(px-ax)*.38,ay+(py-ay)*.38) for px,py in route]
                path=local+local[-2::-1];u=(sec-begin)/(end-begin)*(len(path)-1)
                k=min(len(path)-2,int(u));f=u-k;a,b=path[k],path[k+1]
                x,y=a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f
            meeting=resident_meeting(key,t)
            social=None
            if meeting:
                x,y,social=meeting
                activity={'approach':'walk','chat':'work','return':'return'}[social['stage']]
                moving=activity in ('walk','return')
            i={'work':0,'walk':1,'return':2,'rest':3}[activity]
            moments=NPC_MOMENTS[key];label=moments[i];speech=NPC_DAY_LINES[key][i]
            if social:
                label={'approach':'去和朋友打招呼','chat':'与朋友闲聊','return':'道别后回去'}[social['stage']]
                speech={'approach':'去和朋友打个招呼。','chat':'忙里偷闲，聊几句。','return':'聊得真开心，该回去了。'}[social['stage']]
            if weather=='rain':label='雨中'+label;speech=moments[4]
            elif weather=='mist':label='雾中'+label;speech=moments[5]
            out.append(dict(id=key,name=name,scene=scene,asset=asset,x=x,y=y,moving=moving,line=line,
                            routine=activity,routineLabel=label,routineLine=speech,umbrella=weather=='rain',social=social))
    return out

def valid(r,s,x,y,home_valid):
    if s=='yard60':return navigation.yard60.walkable(r['world'],x,y)
    if s=='home':return home_valid(x,y,r['world'])
    if s=='interior':return life.walkable(r['world'],x,y)
    if s in navigation.house60.ROOMS:return navigation.house60.walkable(r['world'],s,x,y)
    if s=='town':return town.walkable(x,y)
    if s=='island':return exploration.walkable(r,x,y)
    if s in navigation.OBSTACLES:return navigation.walkable(s,x,y)
    return False

def step(r,t,home_valid):
    """One shared pet, bounded movement and collision checks. Not part of saved progress."""
    if not r['players']:return False
    previous=r.get('ambient_at');dt=min(.5,max(0,t-previous)) if previous is not None else 0
    if previous is not None and t-previous<.24:return False
    r['ambient_at']=t
    ex=exploration.data(r['world']);profile=exploration.pet_data(r['world']);personality=profile['personality'];owner=next((p for p in r['players'].values() if p['id']==ex['pet_follow']),None)
    scene=life.scene(owner) if owner and life.scene(owner) in {'home','town','interior','forest','mountain','island','cave','bedroom','kitchen60','yard60'} else 'interior'
    following=owner is not None and scene==life.scene(owner) and not r.get('combat')
    if r.get('combat'):scene='interior';following=False
    pet=r.get('ambient_pet'); anchor=(owner['x'],owner['y']) if following else (480,475)
    if not pet or pet['scene']!=scene:
        pet={'scene':scene,'x':anchor[0],'y':anchor[1],'mode':'rest'};r['ambient_pet']=pet
    if following:
        dist=math.hypot(pet['x']-anchor[0],pet['y']-anchor[1]);
        if dist>60:target=anchor;mode='follow';speed=165
        else:
            phase=t%24
            target=(anchor[0]+math.cos(t*.45)*32,anchor[1]+math.sin(t*.45)*28);mode='play' if phase<{'gentle':9,'playful':16,'curious':12,'quiet':4}.get(personality,9) else 'rest';speed=55
    else:
        radius={'gentle':32,'playful':48,'curious':58,'quiet':16}.get(personality,32)
        target=(480+math.cos(t*.25)*radius,475+math.sin(t*.25)*radius*.55);mode='wander' if t%32<{'gentle':15,'playful':24,'curious':22,'quiet':7}.get(personality,15) else 'rest';speed=35
        nearby=[p for p in r['players'].values() if life.scene(p)=='interior' and life.close(p,anchor,120)]
        if nearby and clock(t).get('phase','day')!='night':
            guest=min(nearby,key=lambda p:math.dist((p['x'],p['y']),(pet['x'],pet['y'])))
            if math.dist((pet['x'],pet['y']),(guest['x'],guest['y']))>40:target=(guest['x'],guest['y']);mode='greet';speed=65
        elif clock(t).get('phase','day')=='night':target=anchor;mode='wander' if math.dist((pet['x'],pet['y']),anchor)>8 else 'rest'
    if t<r.get('pet_play_until',0):mode='play';target=(pet['x'],pet['y'])
    if not valid(r,scene,pet['x'],pet['y'],home_valid):
        candidates=[anchor,(480,475),(600,505),(360,310)];point=next((p for p in candidates if valid(r,scene,*p,home_valid)),None)
        if point:pet['x'],pet['y']=point
    if mode!='rest':
        dx,dy=target[0]-pet['x'],target[1]-pet['y'];d=math.hypot(dx,dy);scale=min(1,speed*dt/max(d,.001));nx=pet['x']+dx*scale;ny=pet['y']+dy*scale
        if valid(r,scene,nx,pet['y'],home_valid):pet['x']=nx
        if valid(r,scene,pet['x'],ny,home_valid):pet['y']=ny
    pet['mode']=mode
    pets60.step(r,t,dt,lambda room,scene,x,y:valid(room,scene,x,y,home_valid),clock(t).get('phase','day'))
    for p in r['players'].values():
        life.clear_stale_pose(r,p,t)
        if p.get('umbrella') and (life.scene(p) not in RAIN_SCENES or clock(t)['weather']!='rain' or any(r.get(k) for k in ('combat','activity','race','invite','party'))):p.pop('umbrella',None)
        if p.get('scenic') and (life.busy(r) or r.get('bond') or p['scenic']!=life.scene(p) or not life.close(p,SCENIC[p['scenic']][:2],50)):p.pop('scenic',None)
    return bool(r['players'])

def snapshot(r,t):
    npcs=npc_positions(t)
    return {**clock(t),'npcs':npcs,'ecology':ecology_snapshot(r['world'],t,npcs),'pet':r.get('ambient_pet'),'pets60':pets60.snapshot(r),'scenic':{k:{'x':x,'y':y,'name':n} for k,(x,y,n) in SCENIC.items()}}

def handle(r,p,m,t,home_valid):
    if m.get('action')=='umbrella':
        if t<p.get('umbrella_at',0):return None
        p['umbrella_at']=t+.5
        if p.pop('umbrella',None):return '收起雨伞'
        if any(r.get(k) for k in ('combat','activity','race','invite','party')) or life.scene(p) not in RAIN_SCENES or clock(t)['weather']!='rain':return '只有雨天户外休闲时可以撑伞'
        p['umbrella']=True;return '撑起雨伞 · 伙伴也撑伞并靠近时可共伞'
    if life.busy(r) or r.get('bond'):return '请先结束当前挑战或同行'
    if t<p.get('ambient_action_at',0):return None
    p['ambient_action_at']=t+.5;scene=life.scene(p);action=m.get('action')
    if action in ('gather','observe','quest_accept','quest_complete'):return ecology_handle(r,p,m,t)
    if action=='talk':
        npc=next((n for n in npc_positions(t) if n['id']==m.get('npc') and n['scene']==scene),None)
        if not npc or not life.close(p,(npc['x'],npc['y']),85):return '请走近居民再交谈'
        return npc['name']+'：'+npc['routineLine']+' '+npc['line']
    if action=='scenic':
        if p.pop('scenic',None):return '继续旅行'
        spot=SCENIC.get(scene)
        if not spot or not life.close(p,spot[:2],65):return '请靠近观景地点'
        x,y,name=spot;pos=(x if life.solo(r) else x+(-21 if p['id']==0 else 21),y)
        if not valid(r,scene,*pos,home_valid):return '这里暂时无法休息'
        p.update(x=pos[0],y=pos[1],scenic=scene)
        if len(r['players'])==2 and all(q.get('scenic')==scene and life.scene(q)==scene and life.close(q,(x,y),50) for q in r['players'].values()):
            days=r['world'].setdefault('scenic_days',{});day=int(t//DAY)
            if days.get(scene)!=day:days[scene]=day;exploration.record(r['world'],'scenic','一起在'+name+'休息',t)
            return '一起在'+name+'休息 · 已记录共同回忆'
        return '在'+name+'静静休息' if life.solo(r) else '在'+name+'休息，等待伙伴'
    return '未知环境互动'

# 4.8: optional shared nature discoveries. Fixed IDs keep existing save data stable.
RESOURCES={
    'forest_herb':('forest',(520,365),'林间香草','herbs',2),
    'mountain_herb':('mountain',(780,340),'山野香草','herbs',2),
    'cave_ore':('cave',(550,295),'洞窟矿晶','materials',1),
}
WILDLIFE={
    'rabbit':('forest',(755,295),'林兔','always'),
    'bird':('mountain',(550,220),'山雀','day'),
    'firefly':('forest',(520,475),'萤火虫','night'),
    'snail':('mountain',(835,425),'雨后蜗牛','rain'),
}
# NPC, title, requirements (stock consumed, or species discovery preserved), coins, materials
QUESTS={
    'walker':('林间的朋友','观察林兔','wildlife','rabbit',1,4,1),
    'guide':('山间小信使','观察山雀','wildlife','bird',1,4,1),
    'smith':('山野锻材','交付2份材料','world','materials',2,8,0),
    'vendor':('香草小篮','交付2份香草','life','herbs',2,6,0),
    'fisher':('码头的晚餐','交付1条鲜鱼','life','fish',1,5,0),
}
RESOURCE_COOLDOWN=120

def ecology_data(w):
    d=w.setdefault('ecology48',{})
    for k in ('gathered','observed','quests'):d.setdefault(k,{})
    return d

def wildlife_visible(condition,c):
    return condition=='always' or condition=='day' and c['phase'] in ('dawn','day','dusk') or condition=='night' and c['phase']=='night' or condition=='rain' and c['weather']=='rain'

def ecology_snapshot(w,t,npcs=None):
    d=w.get('ecology48',{});c=clock(t);npcs=npcs if npcs is not None else npc_positions(t)
    resources=[dict(id=k,scene=s,point=xy,name=n,readyAt=d.get('gathered',{}).get(k,0)+RESOURCE_COOLDOWN if k in d.get('gathered',{}) else 0,amount=amount) for k,(s,xy,n,stock,amount) in RESOURCES.items() if navigation.unlocked(w,s)]
    wildlife=[dict(id=k,scene=s,point=xy,name=n,condition=condition,visible=wildlife_visible(condition,c) and navigation.unlocked(w,s),seen=k in d.get('observed',{})) for k,(s,xy,n,condition) in WILDLIFE.items()]
    quests=[]
    for n in npcs:
        if n['id'] not in QUESTS:continue
        key=n['id'];title,need,kind,item,amount,coins,mats=QUESTS[key];status=d.get('quests',{}).get(key,'new')
        stock= w.get('life',{}).get(item,0) if kind=='life' else w.get(item,0) if kind=='world' else int(item in d.get('observed',{}))
        quests.append(dict(id=key,npc=n['name'],scene=n['scene'],title=title,need=need,status=status,ready=stock>=amount,coins=coins,materials=mats))
    return dict(resources=resources,wildlife=wildlife,quests=quests)

def ecology_handle(r,p,m,t):
    w=r['world'];d=ecology_data(w);key=m.get('target');action=m.get('action');scene=life.scene(p)
    if not isinstance(key,str):return '未知生态目标'
    if action=='gather':
        if key not in RESOURCES:return '未知资源'
        s,xy,name,stock,amount=RESOURCES[key]
        if scene!=s or not navigation.unlocked(w,s) or not life.close(p,xy,65):return '请走近资源点'
        if key in d['gathered'] and t<d['gathered'][key]+RESOURCE_COOLDOWN:return '资源正在自然恢复'
        bag=life.data(w) if stock=='herbs' else w
        if stock=='herbs' and bag.get(stock,0)+amount>99:return '香草储物箱已满'
        bag[stock]=bag.get(stock,0)+amount;d['gathered'][key]=t;life.mark_pose(p,'gather',t,1.3)
        return f'采集{name} · +{amount}'
    if action=='observe':
        if key not in WILDLIFE:return '未知动物'
        s,xy,name,condition=WILDLIFE[key]
        if scene!=s or not navigation.unlocked(w,s) or not life.close(p,xy,65):return '请走近观察地点'
        c=clock(t)
        if not wildlife_visible(condition,c):return '动物暂未出现，随缘下次再来'
        if key in d['observed']:
            moment=nature_anecdote(key,c)
            return '再次观察'+name+' · '+moment+'（已收录，无重复奖励）'
        d['observed'][key]=t;exploration.record(w,'wildlife','发现'+name,t,scene=s)
        return '共同图鉴收录'+name
    if action not in ('quest_accept','quest_complete') or key not in QUESTS:return '未知生态互动'
    npc=next(n for n in npc_positions(t) if n['id']==key)
    if scene!=npc['scene'] or not navigation.unlocked(w,scene) or not life.close(p,(npc['x'],npc['y']),85):return '请走近委托居民'
    title,need,kind,item,amount,coins,mats=QUESTS[key];status=d['quests'].get(key,'new')
    if status=='done':return '已完成该委托'
    if action=='quest_accept':
        if status=='active':return '委托已接受，无需重复领取'
        d['quests'][key]='active';return '接受委托：'+title+' · 无期限'
    if status!='active':return '请先接受委托'
    bag=life.data(w) if kind=='life' else w
    if kind=='wildlife':
        if item not in d['observed']:return '尚未满足观察条件'
    else:
        if bag.get(item,0)<amount:return '尚未备齐委托物资'
        bag[item]-=amount
    d['quests'][key]='done';w['coins']=w.get('coins',0)+coins;w['materials']=w.get('materials',0)+mats
    exploration.record(w,'quest','共同完成委托 · '+title,t,scene=scene)
    return f'完成{title} · +{coins}金币'+(f' +{mats}材料' if mats else '')

# 5.0: private, authored conversations. Reading never changes inventory or quests.
DIALOGUES={
 'walker':('林间旅人','我喜欢沿着林间小径慢慢走。', '森林中央的路标记录着通往山脉的古道；西北古树还有刻痕。', '入夜后，营火附近有机会遇到萤火虫。', 'mountain'),
 'guide':('山野向导','山里的风景值得慢慢看。','东北的山道通往海滨小镇，西南可以回森林。','白天留意山雀，雨天留意蜗牛。','town'),
 'smith':('铁匠','每一件装备都有自己的故事。','在铁匠工坊可以用材料打造装备；远征也能获得材料。','洞窟矿晶是共享资源，采集后会慢慢恢复。','town'),
 'vendor':('集市商人','今天的集市也有许多新鲜收获。','小镇农田可以种小麦和番茄，收获可出售或用于烹饪。','香草可以在森林和山野采集，也可以在家园种花收获。','home'),
 'fisher':('码头渔夫','海风总能带来新的故事。','两位旅人要一起到码头并确认出海；返航也需要照顾伙伴。','航线会遇到不同海岛，具体登陆点以本次航线为准。','sea'),
}

def conversation(r,p,key,t):
    if not isinstance(key,str) or key not in DIALOGUES:return {'error':'未知居民'}
    if life.busy(r) or r.get('bond'):return {'error':'请先结束当前挑战或同行'}
    npc=next((n for n in npc_positions(t) if n['id']==key),None)
    if not npc or npc['scene']!=life.scene(p) or not life.close(p,(npc['x'],npc['y']),85):return {'error':'请走近居民再交谈'}
    title,base,road,nature,dest=DIALOGUES[key];c=clock(t)
    seasonal=SEASON_LINES[season_for_day(int(t//DAY))][SEASON_NPCS.index(key)]
    greeting={'dawn':'早安，今天想去哪里？','day':'你好呀，旅人。','dusk':'天色渐暖，慢慢走。','night':'夜深了，路上小心。'}[c['phase']]
    if c['weather']=='rain':greeting='下雨了，沿途小心。'
    elif c['weather']=='mist':greeting='今天有薄雾，慢慢看路。'
    if key=='fisher' and life.solo(r):road='一个人也能出海；到码头确认航线，探索后记得返航。'
    together=any(q['id']!=p['id'] and life.scene(q)==npc['scene'] and life.close(q,(npc['x'],npc['y']),110) for q in r['players'].values())
    quest=next(q for q in ecology_snapshot(r['world'],t,[npc])['quests'] if q['id']==key)
    context='你们一起来了，真好。' if together else '一个人散步也很不错。'
    if quest['status']=='done':context+=' 谢谢你们上次的帮忙。'
    elif quest['status']=='active':context+=' 上次的委托不用着急。'
    return {'npc':key,'name':npc['name'],'asset':npc['asset'],'scene':npc['scene'],'title':title,'routine':npc['routineLabel'],'line':greeting+' '+npc['routineLine']+' '+context+' '+base,'topics':[{'label':'附近有什么好去处？','line':road,'destination':dest},{'label':'聊聊自然与生活','line':nature+' '+seasonal}], 'anecdote':resident_anecdote(key,c), 'quest':quest}

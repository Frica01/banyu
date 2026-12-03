"""Expedition layouts and persistent personal loot. No client-owned item stats."""
import random
import secrets
import math

SLOTS = {'weapon':'武器','armor':'防具','charm':'饰品'}
RARITIES = {'common':'普通','rare':'稀有','epic':'史诗'}
DIFFICULTIES = {'casual': (.75, 35, 5), 'normal': (1, 50, 7), 'hard': (1.35, 75, 10)}
TALENTS = {
    'vanguard': {'assault':('破阵', {'attack':5}), 'guardian':('铁壁', {'hp':22})},
    'ranger': {'marksman':('鹰眼', {'attack':5}), 'scout':('巡风', {'hp':16})},
    'arcanist': {'flame':('烈焰', {'attack':6}), 'frost':('霜甲', {'hp':18})},
    'support': {'mercy':('慈悲', {'heal':8}), 'inspire':('战歌', {'attack':5})},
}
ROOMS = [('入口守卫','fight'),('精英回廊','elite'),('静谧营地','rest'),('领主圣殿','boss')]
GATE = {'x':500,'y':120,'radius':90}
CAPACITY = 24
# Existing named loot and crafted items participate without a save migration.
SETS = {
    'relic': ('遗迹', ('遗迹兵器','遗迹护甲','遗迹护符'), {2:{'attack':3},3:{'hp':12}}),
    'star': ('星旅', ('晨星兵器','旅人护甲','星辉护符'), {2:{'hp':12},3:{'heal':5}}),
    'tide': ('海潮', ('海滨锻刃','潮纹护甲','海晶护符'), {2:{'heal':4},3:{'attack':3}}),
}
ROUTES = [ROOMS, [ROOMS[0],ROOMS[2],('伏击回廊','elite'),ROOMS[3]],
          [ROOMS[0],('秘法回廊','elite'),ROOMS[2],ROOMS[3]]]
ROUTE_MODES=('standard','random','endless','trial','treasure')
TREASURE_CACHE_COINS=2
TRIAL_ROOMS=[('铁壁领主','boss'),('回息营地','rest'),('风暴领主','boss'),('星火营地','rest'),('星陨领主','boss')]
TREASURE_ROUTES=[
    [('寻宝前庭','fight'),('伏击回廊','elite'),('遗物营地','rest'),('宝库守卫','boss')],
    [('寻宝前庭','fight'),('遗物营地','rest'),('秘法回廊','elite'),('宝库守卫','boss')],
    [('秘藏回廊','elite'),('遗物营地','rest'),('寻宝前庭','fight'),('宝库守卫','boss')],
]
def route_rooms(a):
    mode=a.get('routeMode','standard')
    if mode=='trial':return TRIAL_ROOMS
    if mode=='treasure':return TREASURE_ROUTES[a.get('variant',0)]
    if mode=='endless':return [('无尽守护','fight')]
    return ROUTES[a.get('variant',0)]

def begin(g,difficulty,route,t):
    mode=route or 'standard'
    variant=random.randrange(len(TREASURE_ROUTES if mode=='treasure' else ROUTES)) if mode in ('random','treasure') else 0
    a={'difficulty':difficulty,'layout':random.randrange(3),'variant':variant,'routeMode':mode}
    a['route']=[name for name,_ in route_rooms(a)]
    g['adventure']=a;g['combos']=0
    g['end']=t+(540 if difficulty=='casual' else 420)
    if mode=='endless':
        # Same four-key dungeon actor protocol; no tower menu. A bounded session
        # avoids immortal rooms and a capped payout avoids runaway economy.
        a.update(index=0,name='无尽守护',kind='fight',gateOpen=False,ready=[],gate=dict(GATE),cleared=0)
        g.update(end=t+720,wave=0,obstacles=[],enemies=[],shots=[],fx=[],next=t,base=100)
        for i,actor in enumerate(g['actors'].values()):
            actor.update(x=440+i*120,y=440)
        spawn_endless(g,t)
    else:
        if mode=='trial':g['end']=t+(660 if difficulty=='casual' else 540)
        if mode=='treasure':a['cachesFound']=0
        enter(g,0,t)

def spawn_endless(g,t):
    a=g['adventure'];g['wave']+=1;wave=g['wave']
    count=min(7,3+(wave-1)//2)
    if g.get('solo'):count=max(2,count-1)
    mult=DIFFICULTIES[a['difficulty']][0]*(.75 if g.get('solo') else 1)
    scale=1+min(4,(wave-1)*.12)
    for i in range(count):
        boss=wave%5==0 and i==count//2
        hp=round((230 if boss else 36)*mult*scale)
        # Layout seeds previously produced identical wave positions. Rotate
        # three bounded, non-overlapping formation patterns; keep HP, count
        # and enemy speeds unchanged.
        formation=(a['layout']+wave-1)%3
        if formation==0:y=115+(i%2)*45
        elif formation==1:y=115+(i%2)*90
        else:y=115+round(75*abs(i-(count-1)/2)/max(1,(count-1)/2))
        g['enemies'].append(dict(id=f'endless-{wave}-{i}',x=125+i*125,y=y,hp=hp,max=hp,boss=boss,breed='boss' if boss else ('runner','guard','caster')[(i+wave)%3],next=t+1,cast=None))
    g['next']=t+2;a['betweenWaves']=False

def update_endless(g,t):
    a=g['adventure']
    if any(e['hp']>0 for e in g['enemies']):return
    if a['cleared']<g['wave']:
        a['cleared']=g['wave'];a['betweenWaves']=True;g['shots']=[];g['next']=t+3
        for actor in g['actors'].values():
            if actor['hp']<=0:actor['hp']=max(1,round(actor['max']*.2))
            elif g['wave']%3==0:actor['hp']=min(actor['max'],actor['hp']+round(actor['max']*.1))
        if g['wave']%3==0:g['base']=min(100,g['base']+8)
    elif t>=g['next']:spawn_endless(g,t)

def settle_endless(r,t,result):
    g=r.get('combat');a=(g or {}).get('adventure') or {}
    if a.get('routeMode')!='endless' or g.get('endlessSettled'):return False
    g['endlessSettled']=True;w=r['world'];cleared=a['cleared'];milestones=min(3,cleared//3)
    _,coins,materials=DIFFICULTIES[a['difficulty']]
    payout={'coins':milestones*(coins//3),'materials':milestones*max(1,materials//3),'loot':{}}
    w['coins']+=payout['coins'];w['materials']+=payout['materials'];g['reward']=payout
    records=w.setdefault('expeditionRecords',{}).setdefault('endless',{})
    key=a['difficulty']+('Solo' if g.get('solo') else 'Duo')
    records[key]=max(records.get(key,0),cleared)
    w['lastCombat']={'mode':'dungeon','routeMode':'endless','result':result,'waves':cleared,'stats':g['stats'],'seconds':round(max(0,t-g['started']),1),'reward':payout}
    return True

def collect_cache(g):
    a=g['adventure'];cache=a.get('cache')
    if not cache or cache['taken'] or not a['gateOpen']:return False
    actors=list(g['actors'].values())
    if not actors or not all(v['hp']>0 and math.hypot(v['x']-cache['x'],v['y']-cache['y'])<=cache['radius'] for v in actors):return False
    cache['taken']=True;a['cachesFound']+=1;return True

def set_bonuses(p):
    equipped=[i for i in p['items'] if p['equipped'].get(i['slot'])==i['id']]
    result={'attack':0,'hp':0,'heal':0}
    for _,names,thresholds in SETS.values():
        count=len({i['slot'] for i in equipped if i['name'] in names})
        for threshold,bonus in thresholds.items():
            if count>=threshold:
                for key,value in bonus.items():result[key]+=value
    return result


def profile(w, slot):
    return w.setdefault('adventureProfiles', {}).setdefault(str(slot), {'items':[], 'equipped':{}, 'talents':{}})

def stats(w, slot, role):
    p=profile(w,slot); result={'attack':0,'hp':0,'heal':0}
    for item in p['items']:
        if p['equipped'].get(item['slot'])==item['id']:
            for k,v in item['stats'].items():result[k]+=v
    for k,v in TALENTS[role].get(p['talents'].get(role), ('',{}))[1].items():result[k]+=v
    for k,v in set_bonuses(p).items():result[k]+=v
    return result

def roll(difficulty, rng=random):
    slot=rng.choice(tuple(SLOTS)); rarity=rng.choices(list(RARITIES), weights={'casual':[82,17,1],'normal':[65,30,5],'hard':[35,48,17]}[difficulty])[0]
    scale={'common':1,'rare':2,'epic':3}[rarity]
    if slot=='weapon': attrs={'attack':rng.randint(2,4)*scale}
    elif slot=='armor':attrs={'hp':rng.randint(5,8)*scale}
    else:attrs={rng.choice(['attack','heal','hp']):rng.randint(2,4)*scale}
    name=rng.choice({'weapon':['晨星兵器','遗迹兵器'],'armor':['旅人护甲','遗迹护甲'],'charm':['海晶护符','星辉护符','遗迹护符']}[slot])
    return {'id':secrets.token_hex(8),'slot':slot,'rarity':rarity,'name':name,'stats':attrs}

def reward(w,g):
    if g.get('reward') is not None:return g['reward']
    a=g['adventure'];_,coins,materials=DIFFICULTIES[a['difficulty']]
    if a.get('routeMode')=='treasure':coins+=TREASURE_CACHE_COINS*a.get('cachesFound',0);materials+=a.get('cachesFound',0)
    if a.get('routeMode')=='trial':coins+=10;materials+=2
    w['coins']+=coins;w['materials']+=materials
    loot={}
    for slot in g['actors']:
        p=profile(w,slot);item=roll(a['difficulty']);overflow=len(p['items'])>=CAPACITY
        if overflow:w['materials']+=3
        else:p['items'].append(item)
        loot[slot]={**item,'overflow':overflow}
    w['adventureClears']=w.get('adventureClears',0)+1
    g['reward']={'coins':coins,'materials':materials+3*sum(i['overflow'] for i in loot.values()),'loot':loot}
    return g['reward']

def manage(r,p,m):
    if r.get('combat') or r.get('invite') or r.get('activity') or r.get('race') or r.get('party'):return False
    w=r['world'];pr=profile(w,p['id']);kind=m.get('type')
    if kind=='combat_talent':
        role=m.get('role');talent=m.get('talent')
        if not isinstance(role,str) or role not in TALENTS or not isinstance(talent,str) or talent not in TALENTS[role]:return False
        pr['talents'][role]=talent;return True
    item=next((i for i in pr['items'] if i['id']==m.get('item')),None)
    if not item:return False
    slot=item['slot']
    if kind=='combat_equip':pr['equipped'][slot]=item['id'];return True
    if kind=='combat_unequip' and pr['equipped'].get(slot)==item['id']:pr['equipped'].pop(slot);return True
    if kind=='combat_salvage' and pr['equipped'].get(slot)!=item['id']:
        pr['items'].remove(item);w['materials']+= {'common':1,'rare':2,'epic':4}[item['rarity']];return True
    return False

def enter(g,index,t):
    a=g['adventure'];name,kind=route_rooms(a)[index];a.update(index=index,name=name,kind=kind,gateOpen=kind=='rest',ready=[],gate=dict(GATE));g.pop('sigils',None);a.pop('cache',None)
    if a.get('routeMode')=='treasure' and index<len(a['route'])-1:a['cache']={'x':500,'y':335,'radius':62,'taken':False}
    # Room layouts vary between runs but all preserve entrance, exit and spawn clearance.
    layouts=[[(250,310,32),(750,310,32)],[(360,260,30),(650,370,34)],[(210,370,34),(790,250,30)]]
    g['obstacles']=[dict(x=x,y=y,radius=r) for x,y,r in layouts[(a['layout']+index)%3]] if kind!='rest' else []
    g['enemies']=[];g['shots']=[];g['fx']=[];g['next']=t;g['wave']={'fight':1,'elite':2,'rest':2,'boss':3}[kind]
    for i,actor in enumerate(g['actors'].values()):
        actor.update(x=440+i*120,y=470,dx=0,dy=0,input=t,hold=False,locked=None,dashUntil=0)
        if kind=='rest':actor['hp']=min(actor['max'],actor['hp']+round(actor['max']*.35)) if actor['hp']>0 else round(actor['max']*.25)
    if kind=='rest':return
    mult=DIFFICULTIES[a['difficulty']][0];count={'fight':4,'elite':5,'boss':3}[kind]
    if g.get('solo'):count=max(2,count-2);mult*=.75
    for i in range(count):
        boss=kind=='boss' and i==0;trial=a.get('routeMode')=='trial';hp=round(((220+index*20 if trial else 260) if boss else 55 if kind=='elite' else 38)*mult)
        g['enemies'].append(dict(id=f'room{index}-{i}',x=180+i*125,y=150+(i%2)*35,hp=hp,max=hp,boss=boss,breed='boss' if boss else (('runner','runner','guard') if name=='伏击回廊' else ('caster','guard','caster') if name=='秘法回廊' else ('runner','guard','caster'))[i%3],next=t+1,cast=None,**({'trialStyle':('iron' if index==0 else 'storm' if index==2 else 'star')} if boss and trial else {})))

def confirm(g,slot,index,t):
    a=g['adventure'];actor=g['actors'][str(slot)]
    if type(index) is not int or index!=a['index'] or index>=len(route_rooms(a))-1 or not a['gateOpen'] or actor['hp']<=0 or math.hypot(actor['x']-GATE['x'],actor['y']-GATE['y'])>GATE['radius']:return False
    if slot not in a['ready']:a['ready'].append(slot)
    if len(a['ready'])==len(g['actors']) and all(v['hp']>0 and math.hypot(v['x']-GATE['x'],v['y']-GATE['y'])<=GATE['radius'] for v in g['actors'].values()):enter(g,index+1,t)
    return True

def update(g):
    a=g['adventure'];a['ready']=[i for i in a['ready'] if g['actors'][str(i)]['hp']>0 and math.hypot(g['actors'][str(i)]['x']-GATE['x'],g['actors'][str(i)]['y']-GATE['y'])<=GATE['radius']]
    final=a['index']==len(route_rooms(a))-1
    if not any(e['hp']>0 for e in g['enemies']) and not final:
        if not a['gateOpen']:
            # Revive a downed partner after clearing a room; both must travel to exit.
            for actor in g['actors'].values():
                if actor['hp']<=0 and any(v['hp']>0 for v in g['actors'].values()):actor['hp']=max(1,round(actor['max']*.2))
        a['gateOpen']=True;g['shots']=[]
    if a.get('routeMode')=='treasure':collect_cache(g)
    return final and a['kind']=='boss' and not any(e['hp']>0 for e in g['enemies'])

def advance_at_gate(g,t):
    """Authoritative proximity transition. A lone partner cannot pull the other through."""
    a=g.get('adventure')
    if not a or g['phase']!='playing' or g.get('pausedAt') or not a['gateOpen'] or a['index']>=len(route_rooms(a))-1:
        return False
    actors=g['actors']
    a['ready']=[v['id'] for v in actors.values() if v['hp']>0 and math.hypot(v['x']-GATE['x'],v['y']-GATE['y'])<=GATE['radius']]
    if actors and len(a['ready'])==len(actors):
        enter(g,a['index']+1,t)
        return True
    return False

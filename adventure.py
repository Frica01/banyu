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
    a=g['adventure'];_,coins,materials=DIFFICULTIES[a['difficulty']];w['coins']+=coins;w['materials']+=materials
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
    a=g['adventure'];name,kind=ROUTES[a.get('variant',0)][index];a.update(index=index,name=name,kind=kind,gateOpen=kind=='rest',ready=[],gate=dict(GATE));g.pop('sigils',None)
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
        boss=kind=='boss' and i==0;hp=round((260 if boss else 55 if kind=='elite' else 38)*mult)
        g['enemies'].append(dict(id=f'room{index}-{i}',x=180+i*125,y=150+(i%2)*35,hp=hp,max=hp,boss=boss,breed='boss' if boss else (('runner','runner','guard') if name=='伏击回廊' else ('caster','guard','caster') if name=='秘法回廊' else ('runner','guard','caster'))[i%3],next=t+1,cast=None))

def confirm(g,slot,index,t):
    a=g['adventure'];actor=g['actors'][str(slot)]
    if type(index) is not int or index!=a['index'] or index>=len(ROOMS)-1 or not a['gateOpen'] or actor['hp']<=0 or math.hypot(actor['x']-GATE['x'],actor['y']-GATE['y'])>GATE['radius']:return False
    if slot not in a['ready']:a['ready'].append(slot)
    if len(a['ready'])==len(g['actors']) and all(v['hp']>0 and math.hypot(v['x']-GATE['x'],v['y']-GATE['y'])<=GATE['radius'] for v in g['actors'].values()):enter(g,index+1,t)
    return True

def update(g):
    a=g['adventure'];a['ready']=[i for i in a['ready'] if g['actors'][str(i)]['hp']>0 and math.hypot(g['actors'][str(i)]['x']-GATE['x'],g['actors'][str(i)]['y']-GATE['y'])<=GATE['radius']]
    if not any(e['hp']>0 for e in g['enemies']) and a['kind']!='boss':
        if not a['gateOpen']:
            # Revive a downed partner after clearing a room; both must travel to exit.
            for actor in g['actors'].values():
                if actor['hp']<=0 and any(v['hp']>0 for v in g['actors'].values()):actor['hp']=max(1,round(actor['max']*.2))
        a['gateOpen']=True;g['shots']=[]
    return a['kind']=='boss' and not any(e['hp']>0 for e in g['enemies'])

def advance_at_gate(g,t):
    """Authoritative proximity transition. A lone partner cannot pull the other through."""
    a=g.get('adventure')
    if not a or g['phase']!='playing' or g.get('pausedAt') or not a['gateOpen'] or a['index']>=len(ROOMS)-1:
        return False
    actors=g['actors']
    a['ready']=[v['id'] for v in actors.values() if v['hp']>0 and math.hypot(v['x']-GATE['x'],v['y']-GATE['y'])<=GATE['radius']]
    if actors and len(a['ready'])==len(actors):
        enter(g,a['index']+1,t)
        return True
    return False

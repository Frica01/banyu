"""Server-authoritative combat. Positions, projectiles, effects and rewards are server owned."""
import math
import heapq
import adventure
import life
import random

GEAR_CAP = 5
RETURN_DELAY = 6
ROLES = {
    'vanguard': {'hp': 130, 'damage': 21, 'range': 105, 'interval': .55, 'speed': 190},
    'ranger': {'hp': 95, 'damage': 19, 'range': 440, 'interval': .42, 'speed': 205},
    'arcanist': {'hp': 90, 'damage': 25, 'range': 400, 'interval': .72, 'speed': 190},
    'support': {'hp': 105, 'damage': 14, 'range': 380, 'interval': .6, 'speed': 195},
}
TOWERS = {
    'arrow': {'cost': 2, 'range': 180, 'interval': .8, 'damage': 12},
    'cannon': {'cost': 3, 'range': 205, 'interval': 1.5, 'damage': 20},
    'frost': {'cost': 2, 'range': 165, 'interval': 1.1, 'damage': 7},
    'life': {'cost': 2, 'range': 170, 'interval': 2, 'damage': 0},
}
COOLDOWNS = {'skill': 6, 'skill2': 9, 'skill3': 13, 'ultimate': 30, 'dash': 2}

def gear_level(w, slot): return w.get('gear', {}).get(str(slot), 0)

def upgrade(r,p,t):
    if r.get('combat') or r.get('invite'): return False
    w=r['world']; gear=w.setdefault('gear',{}); key=str(p['id']); level=gear.get(key,0)
    cost=15*(level+1); materials=2*(level+1)
    if level>=GEAR_CAP or w['coins']<cost or w['materials']<materials:return False
    w['coins']-=cost;w['materials']-=materials;gear[key]=level+1
    return True

def distance(a,b): return math.hypot(a['x']-b['x'],a['y']-b['y'])
def vec(x,y):
    try: x,y=float(x),float(y)
    except (TypeError,ValueError,OverflowError): return None
    if not math.isfinite(x) or not math.isfinite(y): return None
    n=math.hypot(x,y); return (x/max(1,n),y/max(1,n))
def direction(a,b):
    d=max(.001,distance(a,b));return ((b['x']-a['x'])/d,(b['y']-a['y'])/d)
# Shared world-space circular collision bodies, also sent to the client.
PILLARS = [{'x':250,'y':310,'radius':32}, {'x':750,'y':310,'radius':32}]

def body_radius(a): return 26 if a.get('boss') else 16

def clear_point(g,x,y,radius=16):
    return 65<=x<=935 and 85<=y<=555 and all(math.hypot(x-o['x'],y-o['y'])>=o['radius']+radius for o in g.get('obstacles',[]))

def wall_hit(g,a,x,y,radius=0):
    hits=[u for o in g.get('obstacles',[]) if (u:=segment_hit(a,x,y,o,o['radius']+radius)) is not None]
    return min(hits,default=None)

def move(a,dx,dy,g=None):
    g=g or {};r=body_radius(a)
    # Substeps prevent fast dashes tunneling and allow sliding along walls.
    count=max(1,math.ceil(math.hypot(dx,dy)/6))
    for _ in range(count):
        x=max(65,min(935,a['x']+dx/count));y=max(85,min(555,a['y']+dy/count))
        if clear_point(g,x,a['y'],r):a['x']=x
        if clear_point(g,a['x'],y,r):a['y']=y

def route_direction(g,a,b):
    r=body_radius(a)
    if wall_hit(g,a,b['x'],b['y'],r) is None:return direction(a,b)
    # A small visibility graph around each pillar, with clearance for the body.
    nodes=[a,b]
    for o in g.get('obstacles',[]):
        for i in range(12):
            angle=i*math.tau/12;reach=(o['radius']+r+3)/math.cos(math.pi/12)
            x=o['x']+reach*math.cos(angle);y=o['y']+reach*math.sin(angle)
            if clear_point(g,x,y,r):nodes.append({'x':x,'y':y})
    queue=[(0,0,-1)];best={0:0}
    while queue:
        cost,i,first=heapq.heappop(queue)
        if cost>best[i]:continue
        if i==1:return direction(a,nodes[first])
        for j,v in enumerate(nodes):
            if j==i or wall_hit(g,nodes[i],v['x'],v['y'],r) is not None:continue
            c=cost+distance(nodes[i],v)
            if c<best.get(j,float('inf')):
                best[j]=c;heapq.heappush(queue,(c,j,j if i==0 else first))
    return (0,0)

def stat(g,slot,key,value):
    if slot is None:return
    stats=g.get('stats',{}).get(str(slot))
    if stats is not None:stats[key]+=value

def fx(g,kind,a,t,duration=.35,**kw):
    g['fx'].append(dict(x=a['x'],y=a['y'],kind=kind,until=t+duration,duration=duration,**kw))
def buff(a,name,t,duration): a['buffs'][name]=t+duration
def active(a,name,t): return a.get('buffs',{}).get(name,0)>t

def start(r,mode,t,roles=None,difficulty=None,route=None):
    if route is not None and (not isinstance(route,str) or route not in adventure.ROUTE_MODES or mode!='dungeon' or not isinstance(difficulty,str) or difficulty not in adventure.DIFFICULTIES):return False
    if mode not in ('dungeon','defense') or any(p.get('scene','home')!='home' for p in r['players'].values()) or len(r['players'])!=life.required_players(r) or r.get('combat') or r.get('activity') or r.get('race'): return False
    solo=life.solo(r)
    actors={}
    for player in r['players'].values():
        slot=player['id'];role=(roles or {}).get(str(slot),'vanguard' if slot==0 else 'support')
        if role not in ROLES: return False
        bonus=adventure.stats(r['world'],slot,role)
        meal=r['world'].get('life',{}).get('next_meal')
        if meal=='hearty':bonus['hp']+=12
        elif meal=='fresh':bonus['attack']+=3
        hp=ROLES[role]['hp']+bonus['hp']
        if solo:hp=round(hp*1.25)
        actors[str(slot)]={'id':slot,'role':role,'x':320+slot*120,'y':440,'hp':hp,'max':hp,'dx':0,'dy':0,'input':t,'attack':0,**dict.fromkeys(COOLDOWNS,0),'shield':0,'dir':[0,-1],'gear':gear_level(r['world'],slot),'buffs':{},'barrier':0,'dashUntil':0,'dashDir':[0,0],'hold':False,'aim':None,'locked':None,'regenAt':0,'online':True,'bonus':bonus}
    r['world'].get('life',{}).pop('next_meal',None)
    r['bond']=None
    r['combat']={'mode':mode,'phase':'playing','wave':0,'enemies':[],'shots':[],'fx':[],'base':100,'towers':[],'supply':6,'end':t+180,'last':t,'next':t,'actors':actors,'shotSeq':0,'obstacles':[dict(o) for o in PILLARS] if mode=='dungeon' else [],'started':t,'stats':{k:dict(damage=0,healing=0,taken=0,absorbed=0,kills=0) for k in actors}}
    r['combat']['solo']=solo
    if solo:r['combat']['end']+=60;r['combat']['supply']=8
    if mode=='dungeon' and isinstance(difficulty,str) and difficulty in adventure.DIFFICULTIES:
        adventure.begin(r['combat'],difficulty,route,t)
    return True

def hit(g,e,damage,t,source=None):
    if e['hp']<=0:return
    actor=g.get('actors',{}).get(str(source))
    # Only actual hits in an expedition can create or consume a link.
    linked=False
    if g.get('adventure') and not g.get('solo') and actor and actor['hp']>0 and damage>0 and t>=e.get('linkCooldown',0):
        mark=e.get('link')
        if mark and mark['until']>t and mark['slot']!=source:
            linked=True;damage*=1.25;e.pop('link',None);e['linkCooldown']=t+2.5;g['combos']=g.get('combos',0)+1
            pair={actor['role'],mark['role']}
            if 'vanguard' in pair and not e.get('boss') and e.get('cast'):
                e['cast']=None;e['next']=max(e.get('next',0),t+1.2)
            if {'ranger','arcanist'}<=pair:e['slowUntil']=max(e.get('slowUntil',0),t+2.5)
            if 'support' in pair:
                for a in g['actors'].values():
                    if a['hp']>0:heal(g,a,4,t,source=next((v['id'] for v in g['actors'].values() if v['role']=='support' and v['hp']>0),source))
            fx(g,'link',e,t,.75,radius=45)
        elif not mark or mark['until']<=t:e['link']={'slot':source,'role':actor['role'],'until':t+3}
    ward=g.get('sigils')
    if e.get('boss') and (any(v.get('summonedBy')==e['id'] and v['hp']>0 for v in g['enemies']) or (ward and ward['boss']==e['id'])):
        damage*=.3
    damage=min(e['hp'],max(1 if linked else 0,round(damage)));e['hp']-=damage;stat(g,source,'damage',damage);stat(g,source,'kills',int(e['hp']==0));fx(g,'hit',e,t,damage=damage)

# A one-time, time-limited boss ward. Each pad must be occupied by a different living player.
def update_sigils(g,e,t):
    if not g.get('adventure') or not e.get('boss'):return
    ward=g.get('sigils')
    if not e.get('sigilsDone') and e['hp']<=e['max']*.75:
        e['sigilsDone']=True;casual=g['adventure']['difficulty']=='casual'
        ward=g['sigils']={'boss':e['id'],'until':t+(16 if casual else 12),'pads':[{'x':340,'y':470,'radius':50},{'x':660,'y':470,'radius':50}],'ready':[]}
        if g.get('solo'):ward['pads']=[{'x':500,'y':470,'radius':50}]
        # Existing attacks are canceled during the puzzle so players can move safely.
        e['cast']=None;g['shots']=[s for s in g['shots'] if not s['enemy']]
    if not ward or ward['boss']!=e['id']:return
    actors=[a for a in g['actors'].values() if a['hp']>0]
    ready=ward['ready']=[[a['id'] for a in actors if distance(a,p)<=p['radius']] for p in ward['pads']]
    if t<ward['until'] and (bool(ready[0]) if g.get('solo') else any(i!=j for i in ready[0] for j in ready[1])):
        g.pop('sigils');e['next']=t+2;e['slowUntil']=t+3;fx(g,'link',e,t,1,radius=90)
        g['wardsBroken']=g.get('wardsBroken',0)+1
    elif t>=ward['until']:
        g.pop('sigils');e['next']=t+2;g['wardsMissed']=g.get('wardsMissed',0)+1
        for a in actors:hurt(g,a,8 if g['adventure']['difficulty']=='casual' else 16,t)
        fx(g,'blast',e,t,.65,radius=110)

def hurt(g,a,damage,t):
    if a['hp']<=0 or t<a['shield']:return
    if g.get('solo'):damage*=.8
    if active(a,'guard',t):damage*=.7
    absorbed=min(a.get('barrier',0),damage);a['barrier']-=absorbed;stat(g,a.get('id'),'absorbed',absorbed);damage=round(damage-absorbed)
    if damage:
        damage=min(a['hp'],damage);a['hp']-=damage;a['hurtUntil']=t+.15;stat(g,a.get('id'),'taken',damage);fx(g,'hurt',a,t,damage=damage)
    if a['hp']==0:a['hold']=False;a['dx']=a['dy']=0

def heal(g,a,amount,t,revive=False,source=None):
    if a['hp']<=0 and not revive:return
    amount=min(a['max']-a['hp'],amount)
    if amount>0:a['hp']+=amount;stat(g,source,'healing',amount);fx(g,'heal_gain',a,t,.65,amount=amount)

def damage(a,t,base):return round((base+a['gear']*3+a.get('bonus',{}).get('attack',0))*(1.2 if active(a,'power',t) else 1))

def target(g,a,reach):
    return min((e for e in g['enemies'] if e['hp']>0 and distance(a,e)<=reach),key=lambda e:distance(a,e),default=None)

def shoot(g,a,aim,t,amount,reach=440,speed=540,radius=12,enemy=False,slow=False):
    if not aim or math.hypot(*aim)<.01:return
    n=math.hypot(*aim);dx,dy=aim[0]/n,aim[1]/n;g['shotSeq']+=1
    g['shots'].append({'id':g['shotSeq'],'x':a['x'],'y':a['y'],'dx':dx,'dy':dy,'speed':speed,'remaining':reach,'damage':amount,'radius':radius,'enemy':enemy,'slow':slow,'role':None if enemy else a.get('role'),'source':None if enemy else a.get('id')})

def basic_attack(g,a,t,aim=None):
    a['pose']={'kind':'attack','until':t+.24,'duration':.24}
    role=ROLES[a['role']];reach=role['range'];enemy=next((e for e in g['enemies'] if e['id']==a.get('locked') and e['hp']>0 and distance(a,e)<=reach),None) or target(g,a,reach)
    if aim is None:aim=direction(a,enemy) if enemy else a['dir']
    if math.hypot(*aim)<.01:aim=a['dir']
    a['dir']=list(aim);amount=damage(a,t,role['damage'])
    if a['role']=='vanguard':
        fx(g,'slash',a,t,toX=a['x']+aim[0]*reach,toY=a['y']+aim[1]*reach)
        candidates=[e for e in g['enemies'] if e['hp']>0 and distance(a,e)<=reach and sum(x*y for x,y in zip(aim,direction(a,e)))>=.35 and wall_hit(g,a,e['x'],e['y']) is None]
        if candidates:hit(g,min(candidates,key=lambda e:distance(a,e)),amount,t,a.get('id'))
    else:
        shoot(g,a,aim,t,amount,reach,speed=690 if a['role']=='ranger' else 520);fx(g,'fire',a,t,.18)

def area(g,a,t,reach,amount,slow=False):
    fx(g,'cleave',a,t,.55,radius=reach)
    for e in g['enemies']:
        if e['hp']>0 and distance(a,e)<=reach:
            hit(g,e,damage(a,t,amount),t,a.get('id'))
            if slow:e['slowUntil']=t+3

def cast_skill(g,a,t,field,aim=None):
    a['pose']={'kind':'cast','until':t+.38,'duration':.38}
    role=a['role']; allies=[b for b in g['actors'].values() if distance(a,b)<=320]; aim=aim or (direction(a,target(g,a,450)) if target(g,a,450) else a['dir'])
    if aim and math.hypot(*aim)>.01:a['dir']=list(aim)
    if role=='support':
        fx(g,'heal',a,t,.65,radius=320)
        for b in allies:
            if field=='skill':heal(g,b,32+a['gear']*3+a.get('bonus',{}).get('heal',0),t,source=a['id']);b['regenSource']=a['id'];buff(b,'regen',t,5);b['regenAt']=t+1
            elif field=='skill2':b['barrier']=30;buff(b,'barrier',t,8);buff(b,'guard',t,6)
            elif field=='skill3':buff(b,'power',t,8);buff(b,'haste',t,6);b['buffs'].pop('slow',None)
            elif field=='ultimate':heal(g,b,45+a.get('bonus',{}).get('heal',0),t,revive=True,source=a['id']);b['regenSource']=a['id'];buff(b,'regen',t,6);b['regenAt']=t+1
        return
    if role=='vanguard':
        if field=='skill':area(g,a,t,165,44)
        elif field=='skill2':a['dashDir']=list(aim);a['dashUntil']=t+.24;a['shield']=t+.3;area(g,a,t,115,26)
        elif field=='skill3':buff(a,'taunt',t,5);buff(a,'guard',t,6);fx(g,'heal',a,t,.6,radius=150)
        else:buff(a,'power',t,10);buff(a,'guard',t,10);area(g,a,t,200,65)
    elif role=='ranger':
        if field=='skill':
            angle=math.atan2(aim[1],aim[0])
            for spread in (-.22,0,.22):shoot(g,a,(math.cos(angle+spread),math.sin(angle+spread)),t,damage(a,t,20),460,690)
        elif field=='skill2':a['dashDir']=[-aim[0],-aim[1]];a['dashUntil']=t+.22;a['shield']=t+.3;shoot(g,a,aim,t,damage(a,t,28),460,690,slow=True)
        elif field=='skill3':shoot(g,a,aim,t,damage(a,t,52),560,800,18)
        else:
            point={'x':a['x']+aim[0]*200,'y':a['y']+aim[1]*200,'gear':a['gear'],'buffs':a['buffs'],'id':a['id'],'bonus':a.get('bonus',{})};area(g,point,t,155,70,True)
    else:
        if field=='skill':shoot(g,a,aim,t,damage(a,t,56),450,440,27)
        elif field=='skill2':area(g,a,t,200,30,True)
        elif field=='skill3':area(g,a,t,245,48)
        else:area(g,a,t,285,80,True)

def input_action(r,p,m,t):
    g=r.get('combat');k=m.get('type')
    if k=='combat_upgrade_gear':return upgrade(r,p,t)
    if k in ('combat_equip','combat_unequip','combat_salvage','combat_talent'):return adventure.manage(r,p,m)
    if not g or g['phase']!='playing' or g.get('pausedAt'):return False
    a=g['actors'][str(p['id'])]
    if a['hp']<=0:return False
    if k=='combat_gate':return bool(g.get('adventure')) and adventure.confirm(g,p['id'],m.get('room'),t)
    if k=='combat_move':
        v=vec(m.get('dx',0),m.get('dy',0))
        if v is None:return False
        a['dx'],a['dy']=v;a['input']=t
        if math.hypot(*v)>.01:a['dir']=list(v)
        return True
    if k=='combat_lock':
        selected=m.get('target')
        if selected is not None and not any(e['id']==selected and e['hp']>0 for e in g['enemies']):return False
        a['locked']=selected;return True
    if k=='combat_aim':
        a['hold']=m.get('hold') is True;a['holdAt']=t
        a['aim']=vec(m.get('ax',0),m.get('ay',0)) if m.get('manual') is True else None
        return True
    if k=='combat_build':
        kind=m.get('kind','arrow')
        if not isinstance(kind,str) or kind not in TOWERS:return False
        cost=TOWERS[kind]['cost']
        if g['mode']!='defense' or g['supply']<cost or len(g['towers'])>=3:return False
        x=round(a['x']/60)*60;y=round(a['y']/60)*60
        if y<180 or y>480 or any(math.hypot(x-v['x'],y-v['y'])<100 for v in g['towers']):return False
        g['supply']-=cost;g['towers'].append({'x':x,'y':y,'next':t,'level':1,'kind':kind,'owner':a['id']});return True
    if k=='combat_upgrade_tower':
        if g['mode']!='defense' or g['supply']<2:return False
        candidates=[v for v in g['towers'] if distance(a,v)<90 and v.get('level',1)<3]
        if not candidates:return False
        tower=min(candidates,key=lambda v:distance(a,v));tower['level']+=1;g['supply']-=2;return True
    if k=='combat_sell_tower':
        if g['mode']!='defense':return False
        tower=min((v for v in g['towers'] if distance(a,v)<90),key=lambda v:distance(a,v),default=None)
        if tower is None:return False
        g['towers'].remove(tower);g['supply']+=(TOWERS[tower.get('kind','arrow')]['cost']+2*(tower['level']-1))//2
        return True
    field=k.removeprefix('combat_')
    if field not in ('attack',*COOLDOWNS) or t<a[field]:return False
    aim=vec(m.get('ax',0),m.get('ay',0)) if m.get('manual') is True else None
    a[field]=t+(ROLES[a['role']]['interval'] if field=='attack' else COOLDOWNS[field])
    if field=='dash':a['pose']={'kind':'dash','until':t+.22,'duration':.22};a['dashDir']=list(a['dir']);a['dashUntil']=t+.22;a['shield']=t+.35;fx(g,'dash',a,t,.4)
    elif field=='attack':basic_attack(g,a,t,aim)
    else:cast_skill(g,a,t,field,aim)
    return True

def segment_hit(s,x,y,target,radius):
    dx=x-s['x'];dy=y-s['y'];n=dx*dx+dy*dy
    ox=s['x']-target['x'];oy=s['y']-target['y'];c=ox*ox+oy*oy-radius*radius
    if c<=0:return 0
    if not n:return None
    b=ox*dx+oy*dy;disc=b*b-n*c
    if disc<0:return None
    u=(-b-math.sqrt(disc))/n
    return u if 0<=u<=1 else None

def step_shots(g,t,dt):
    kept=[]
    for s in g['shots']:
        travel=min(s['remaining'],s['speed']*dt);x=s['x']+s['dx']*travel;y=s['y']+s['dy']*travel
        targets=g['actors'].values() if s['enemy'] else g['enemies']; hits=[]
        for a in targets:
            if a['hp']<=0:continue
            u=segment_hit(s,x,y,a,s['radius']+(26 if a.get('boss') else 18))
            if u is not None:hits.append((u,a))
        wall=wall_hit(g,s,x,y,s['radius'])
        if wall is not None and (not hits or wall<=min(h[0] for h in hits)):
            fx(g,'wall_hit',{'x':s['x']+(x-s['x'])*wall,'y':s['y']+(y-s['y'])*wall},t,.2)
            continue
        if hits:
            _,a=min(hits,key=lambda v:v[0])
            if s['enemy']:hurt(g,a,s['damage'],t)
            else:hit(g,a,s['damage'],t,s.get('source'))
            if s['slow'] and not s['enemy']:a['slowUntil']=t+3
        elif travel<s['remaining'] and 30<=x<=970 and 50<=y<=590:
            s.update(x=x,y=y,remaining=s['remaining']-travel);kept.append(s)
    g['shots']=kept

def boss_stage(g,e,t):
    stage=3 if e['hp']<=e['max']*.25 else 2 if e['hp']<=e['max']*.6 else 1
    old=e.get('stage',1);e['stage']=max(old,stage)
    if stage>=2 and not e.get('summoned'):
        e['summoned']=True
        for i,offset in enumerate((-85,85)):
            g['enemies'].append({'id':f"{e['id']}-ward-{i}",'x':max(65,min(935,e['x']+offset)), 'y':max(85,min(555,e['y']+30)), 'hp':38,'max':38,'boss':False,'breed':'guard','next':t+1,'cast':None,'summonedBy':e['id']})
        for v in g['enemies'][-2:]:
            if not clear_point(g,v['x'],v['y']):
                for dx,dy in [(0,65),(0,-65),(65,0),(-65,0),(0,100),(0,-100)]:
                    if clear_point(g,v['x']+dx,v['y']+dy):v['x']+=dx;v['y']+=dy;break
        fx(g,'heal',e,t,.8,radius=125)
    return e['stage']

def resolve_cast(g,e,cast,alive,t):
    kind=cast.get('kind','circle')
    if kind=='charge':
        move(e,cast['x']-e['x'],cast['y']-e['y'],g)
        for a in alive:
            if distance(a,e)<cast['radius'] and wall_hit(g,e,a['x'],a['y']) is None:hurt(g,a,14,t)
        fx(g,'blast',e,t,.45,radius=cast['radius'])
    elif kind=='volley':
        angle=math.atan2(cast['dy'],cast['dx'])
        for spread in (-.48,-.24,0,.24,.48):
            shoot(g,e,(math.cos(angle+spread),math.sin(angle+spread)),t,16,650,340,13,enemy=True)
        fx(g,'fire',e,t,.3)
    else:
        for a in alive:
            if distance(a,cast)<cast['radius']:hurt(g,a,24 if e['boss'] else 10,t)
        fx(g,'blast',cast,t,.4,radius=cast['radius'])
    e['cast']=None;e['next']=t+(1.4 if e.get('stage')==3 else 2.4 if e['boss'] else 1.2)

def step_towers(g,t):
    for tower in g['towers']:
        kind=tower.get('kind','arrow');cfg=TOWERS[kind];level=tower.get('level',1)
        if t<tower['next']:continue
        if kind=='life':
            allies=[a for a in g['actors'].values() if 0<a['hp']<a['max'] and distance(tower,a)<=cfg['range']]
            if allies:
                for a in allies:heal(g,a,8+4*(level-1),t,source=tower.get('owner'))
                fx(g,'heal',tower,t,.5,radius=cfg['range']);tower['next']=t+cfg['interval']
            continue
        targets=[e for e in g['enemies'] if e['hp']>0 and distance(tower,e)<cfg['range']]
        if not targets:continue
        e=min(targets,key=lambda e:distance(tower,e));amount=cfg['damage']+6*(level-1)
        if kind=='cannon':
            for v in g['enemies']:
                if distance(v,e)<=75:hit(g,v,amount,t,tower.get('owner'))
            fx(g,'blast',e,t,.45,radius=75)
        else:
            hit(g,e,amount,t,tower.get('owner'))
            if kind=='frost':e['slowUntil']=max(e.get('slowUntil',0),t+2.2)
            fx(g,'fire',tower,t,.25,toX=e['x'],toY=e['y'])
        tower['next']=t+cfg['interval']

def step(r,t):
    g=r.get('combat')
    if not g:return False
    if g['phase']!='playing':
        if t>=g['returnAt']:r['combat']=None
        return False
    if g.get('pausedAt'):
        if t-g['pausedAt']>=30:
            g['phase']='lost';g['returnAt']=t+RETURN_DELAY
            if adventure.settle_endless(r,t,'lost'):return True
        return False
    endless=(g.get('adventure') or {}).get('routeMode')=='endless'
    dt=min(.12,max(0,t-g['last']));g['last']=t;g['fx']=[f for f in g['fx'] if f['until']>t];g['enemies']=[e for e in g['enemies'] if e['hp']>0]
    if g.get('sigils') and not any(e['id']==g['sigils']['boss'] for e in g['enemies']):g.pop('sigils',None)
    if not g.get('adventure') and not g['enemies'] and t>=g['next'] and g['wave']<3:
        g['wave']+=1;w=g['wave']
        if w>1 and g['mode']=='defense':g['supply']+=2
        for i in range(max(2,(3+w if g['mode']=='defense' else 2+w)-(2 if g.get('solo') else 0))):
            boss=w==3 and i==0;hp=230 if boss else 30+w*8
            if g.get('solo'):hp=round(hp*.75)
            g['enemies'].append({'id':f'{w}-{i}','x':180+i*125,'y':110+(i%2)*35,'hp':hp,'max':hp,'boss':boss,'next':t+1,'breed':'boss' if boss else ('runner','guard','caster')[i%3],'cast':None})
        g['next']=t+2
    for a in g['actors'].values():
        a['buffs']={k:v for k,v in a['buffs'].items() if v>t}
        if not active(a,'barrier',t):a['barrier']=0
        if a['hp']<=0:continue
        if active(a,'regen',t) and t>=a['regenAt']:heal(g,a,5,t,source=a.get('regenSource'));a['regenAt']=t+1
        if a['dashUntil']>t:move(a,a['dashDir'][0]*550*dt,a['dashDir'][1]*550*dt,g)
        elif t-a['input']<.35:
            speed=ROLES[a['role']]['speed']*(1.25 if active(a,'haste',t) else 1);move(a,a['dx']*speed*dt,a['dy']*speed*dt,g)
        if a['hold'] and t-a.get('holdAt',0)<.35 and t>=a['attack']:
            a['attack']=t+ROLES[a['role']]['interval'];basic_attack(g,a,t,a['aim'])
    step_shots(g,t,dt)
    alive=[a for a in g['actors'].values() if a['hp']>0];base={'x':500,'y':520}
    for e in list(g['enemies']):
        if e['hp']<=0:continue
        update_sigils(g,e,t)
        if g.get('sigils',{}).get('boss')==e['id']:continue
        stage=boss_stage(g,e,t) if e['boss'] else 0
        target_a=min(alive,key=lambda a:distance(a,e)-(180 if active(a,'taunt',t) else 0)) if alive else base
        if (g['mode']=='defense' or endless) and distance(e,target_a)>105:target_a=base
        cast=e.get('cast')
        if cast:
            if t>=cast['until']:
                resolve_cast(g,e,cast,alive,t)
            continue
        d=distance(e,target_a);speed=(45 if e['boss'] else {'runner':104,'guard':43,'caster':64}.get(e['breed'],66))*(.55 if e.get('slowUntil',0)>t else 1)
        if e['boss'] and target_a is not base and d<(460 if stage>=2 else 210) and t>=e['next']:
            e['cycle']=e.get('cycle',0)+1
            if (stage>=2 and e['cycle']%2) or (e.get('trialStyle')=='storm' and e['cycle']%2):
                dx,dy=direction(e,target_a);e['cast']={'kind':'volley','x':e['x'],'y':e['y'],'dx':dx,'dy':dy,'radius':0,'until':t+.85,'duration':.85}
            else:
                radius=(120 if e.get('trialStyle')=='iron' else 100) if stage==1 else (145 if e.get('trialStyle')=='star' else 135)
                e['cast']={'kind':'circle','x':target_a['x'],'y':target_a['y'],'radius':radius,'until':t+1.1,'duration':1.1}
            continue
        if g.get('adventure') and e['breed']=='runner' and target_a is not base and 95<d<175 and t>=e['next'] and wall_hit(g,e,target_a['x'],target_a['y'],body_radius(e)) is None:
            e['cast']={'kind':'charge','x':target_a['x'],'y':target_a['y'],'radius':48,'until':t+.85,'duration':.85};continue
        if e['breed']=='caster' and target_a is not base and d<280 and wall_hit(g,e,target_a['x'],target_a['y']) is None:
            if t>=e['next']:shoot(g,e,direction(e,target_a),t,10,340,280,12,enemy=True);e['next']=t+1.65
            if d<155:dx,dy=direction(e,target_a);move(e,-dx*speed*dt,-dy*speed*dt,g)
        elif d>32:dx,dy=route_direction(g,e,target_a);move(e,dx*min(d-32,speed*dt),dy*min(d-32,speed*dt),g)
        elif t>=e['next']:
            if target_a is base:g['base']=max(0,g['base']-6);e['next']=t+1.1
            else:e['cast']={'x':target_a['x'],'y':target_a['y'],'radius':42,'until':t+.45,'duration':.45}
    step_towers(g,t)
    failed=not any(a['hp']>0 for a in g['actors'].values()) or g['base']<=0 or t>=g['end']
    if endless:
        if not failed:adventure.update_endless(g,t);return False
        g['phase']='lost';g['returnAt']=t+18;g['shots']=[];g.pop('sigils',None)
        return adventure.settle_endless(r,t,'lost')
    success=adventure.update(g) if g.get('adventure') else g['wave']==3 and not any(e['hp']>0 for e in g['enemies'])
    if not success and not failed and g.get('adventure'):
        adventure.advance_at_gate(g,t)
    if success or failed:
        g.pop('sigils',None)
        g['phase']='won' if success and not failed else 'lost';g['returnAt']=t+(18 if g.get('adventure') else RETURN_DELAY);g['shots']=[]
        w=r['world'];w['lastCombat']={'mode':g['mode'],'result':g['phase'],'stats':g['stats'],'seconds':round(t-g['started'],1)}
        if g.get('adventure'):
            a=g['adventure'];w['lastCombat'].update(combos=g.get('combos',0),wardsBroken=g.get('wardsBroken',0),wardsMissed=g.get('wardsMissed',0),routeMode=a.get('routeMode','standard'),cachesFound=a.get('cachesFound',0))
        if g['phase']=='won':
            if g.get('adventure'):
                w['lastCombat']['reward']=adventure.reward(w,g)
            else:w['coins']+=35;w['materials']+=5
            w['wins'][g['mode']]=w['wins'].get(g['mode'],0)+1
        return True
    return False

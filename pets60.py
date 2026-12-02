"""Alpha 5: two optional independent companions alongside the legacy pet.
Persistent profiles; runtime locations and following never enter SQLite.
"""
import math
import exploration, life, house60

SPECIES=exploration.PET_SPECIES
NAMES={'cat':'团团','dog':'豆豆','rabbit':'棉棉','fox':'栗栗'}
ROOMS={'interior':(480,475),'bedroom':(420,470),'kitchen60':(420,470),'yard60':(550,455)}
LIMIT=2


def data(w):
    return w.setdefault('pets60',{'revision':0,'next_id':1,'pets':[]})


def rooms(w):
    return [s for s in ROOMS if s not in house60.ROOMS or house60.open_room(w,s)]


def note(w,p,title,t):
    from homecoming import partner_note
    partner_note(w,p,'pet',title,t)
    exploration.record(w,'pet',title,t,scene=life.scene(p),player=p['id'])


def handle(r,p,m,t):
    w=r['world'];d=data(w);a=m.get('action');scene=life.scene(p)
    if life.busy(r) or r.get('bond'):return False,'请先结束同行或挑战'
    if t<p.get('pets60_at',0):return False,'请稍后再操作'
    p['pets60_at']=t+.18
    if type(m.get('revision')) is not int or m['revision']!=d['revision']:return False,'小伙伴资料已更新，请再试一次'
    if a=='adopt':
        k=m.get('species');name=m.get('name','')
        if scene!='interior':return False,'请先回共同客厅领养'
        if not isinstance(k,str) or k not in SPECIES or k=='fox' and not exploration.data(w)['islands']:return False,'请选择已解锁的小伙伴'
        if len(d['pets'])>=LIMIT:return False,'小家最多三位毛茸茸的伙伴（含原来的宠物）'
        if not isinstance(name,str) or len(name.strip())>12:return False,'名字最多12个字'
        name=name.strip() or NAMES[k]
        f={'id':d['next_id'],'species':k,'name':name,'personality':'gentle','nest':'mint','accessory':'classic','affection':0,'plays':0,'adopted':int(t),'last':0,'finds':{},'gift':None,'milestones':[]}
        d['next_id']+=1;d['pets'].append(f);r.setdefault('pets60_runtime',{})[f['id']]={'scene':'interior','x':480+(-34 if f['id']%2 else 34),'y':475,'mode':'rest','follow':None,'switch_at':t+35};title='领养了'+name+' · '+SPECIES[k];note(w,p,title,t)
    else:
        key=m.get('id');f=next((q for q in d['pets'] if type(key) is int and q['id']==key),None)
        if f is None:return False,'找不到这位小伙伴'
        v=r.get('pets60_runtime',{}).get(key);near=bool(v and v['scene']==scene and life.close(p,(v['x'],v['y']),95))
        if a in ('touch','play','follow','gift') and not near:return False,'请先走近这位小伙伴'
        if a in ('touch','play'):
            if t<f['last']+20:return False,'小伙伴正在休息，稍后再玩'
            f['last']=t;f['affection']+=1;f['plays']+=int(a=='play');v['play_until']=t+5;v['mode']='play';p['emote']='♥';p['emoteUntil']=t+3
            from together59 import complete
            complete(w,p,'pet',t)
            n=f['affection'];title='陪'+f['name']+'玩了一会儿' if a=='play' else '轻轻摸了摸'+f['name']
            exploration.record(w,'pet',title,t,scene=scene,player=p['id'])
            if n in (3,10,30):
                f['milestones'].append({'count':n,'at':int(t),'by':p['id']});note(w,p,f['name']+'留下了第'+str(n)+'次陪伴纪念',t)
            if not f['gift'] and (n==3 or n%10==0):
                kinds=list(exploration.PET_FINDS);f['gift']=kinds[(key+sum(f['finds'].values()))%len(kinds)];note(w,p,f['name']+'带回来一份小心意',t)
        elif a=='follow':
            owner=v.get('follow')
            if owner is not None and owner!=p['id']:return False,'正在陪伴另一位旅人'
            v['follow']=None if owner==p['id'] else p['id'];title='自由活动' if owner==p['id'] else '跟随你 · '+f['name']
        elif a=='gift':
            k=f['gift']
            if not k:return False,'还没有小心意'
            f['gift']=None;f['finds'][k]=min(999,f['finds'].get(k,0)+1)
            shared=exploration.pet_data(w)['finds'];shared[k]=min(999,shared.get(k,0)+1)
            title=f['name']+'送来了'+exploration.PET_FINDS[k];note(w,p,title,t)
        elif a in ('name','personality','nest','accessory'):
            if scene!='interior' and not near:return False,'请回客厅或走近小伙伴'
            value=m.get('value')
            choices={'personality':exploration.PET_PERSONALITIES,'nest':exploration.PET_NESTS,'accessory':{'classic':'不佩戴','rose':'莓果领巾','ocean':'海盐领巾','lavender':'紫藤领巾','honey':'暖杏领巾'}}
            if a=='name':
                if not isinstance(value,str) or not 1<=len(value.strip())<=12:return False,'名字须为1至12个字'
                value=value.strip()
            elif not isinstance(value,str) or value not in choices[a]:return False,'请选择有效设置'
            if a=='accessory' and value in ('rose','ocean') and 'pet_'+value not in w.get('collection58',{}).get('owned',{}):return False,'请先解锁共同领巾收藏'
            if f[a]==value:return False,'已经是这个设置'
            f[a]=value;title='更新了'+f['name']+'的小档案'
        else:return False,'未知宠物操作'
    d['revision']+=1
    return True,title


def step(r,t,dt,valid,phase):
    """Bounded collision-checked motion inside rooms; discrete scene transitions."""
    w=r['world'];profiles=w.get('pets60',{}).get('pets',[]);rt=r.setdefault('pets60_runtime',{});available=rooms(w)
    for f in profiles:
        key=f['id'];v=rt.setdefault(key,{'scene':'interior','x':550+key*40,'y':475,'mode':'rest','follow':None,'switch_at':0})
        owner=next((p for p in r['players'].values() if p['id']==v.get('follow')),None)
        if owner is None or life.scene(owner) not in available+['home'] or r.get('combat'):v['follow']=None;owner=None
        active=[p for p in r['players'].values() if life.scene(p) in available]
        if owner:scene=life.scene(owner)
        elif r.get('combat'):scene='interior'
        elif t>=v['switch_at']:
            # Pets prefer occupied rooms in daylight; independent phases allow different rooms.
            occupied=list(dict.fromkeys(life.scene(p) for p in active));pool=occupied+available if phase!='night' else ['interior']+(['bedroom'] if 'bedroom' in available else [])
            scene=pool[(int(t//40)+key-1)%len(pool)];v['switch_at']=t+35+key*4
        else:scene=v['scene'] if v['scene'] in available else 'interior'
        ax,ay=ROOMS.get(scene,(360,420));ax+=(-34 if key%2 else 34)
        if scene!=v['scene'] or not valid(r,scene,v['x'],v['y']):
            points=[(ax,ay),(550,455),(650,455),(400,470),(750,470),(600,505),(600,440)]
            if owner:points.insert(0,(owner['x']+(-32 if key%2 else 32),owner['y']+22))
            point=next((xy for xy in points if valid(r,scene,*xy)),None)
            if point is None:continue
            v.update(scene=scene,x=point[0],y=point[1])
        if t<v.get('play_until',0):target=(v['x'],v['y']);mode='play';speed=0
        elif owner:target=(owner['x']+(-35 if key%2 else 35),owner['y']+25);mode='follow';speed=92
        elif phase=='night':target=(ax,ay);mode='rest' if math.dist((v['x'],v['y']),target)<10 else 'wander';speed=35
        else:
            radius={'gentle':32,'playful':55,'curious':65,'quiet':18}[f['personality']];target=(ax+math.cos(t*.22+key)*radius,ay+math.sin(t*.22+key)*radius*.5);mode='wander';speed=36
            guests=[p for p in active if life.scene(p)==scene and life.close(p,(v['x'],v['y']),130)]
            if guests and (t+key*4)%28<14:
                guest=min(guests,key=lambda p:math.dist((p['x'],p['y']),(v['x'],v['y'])));target=(guest['x']+(-30 if key%2 else 30),guest['y']+24);mode='greet';speed=60
            elif (t+key*4)%32>22:mode='sun' if scene=='yard60' else 'rest';speed=0
        if speed:
            dx,dy=target[0]-v['x'],target[1]-v['y'];scale=min(1,speed*dt/max(math.hypot(dx,dy),.001));nx=v['x']+dx*scale;ny=v['y']+dy*scale
            if all(valid(r,scene,v['x']+(nx-v['x'])*i/4,v['y']) for i in range(1,5)):v['x']=nx
            if all(valid(r,scene,v['x'],v['y']+(ny-v['y'])*i/4) for i in range(1,5)):v['y']=ny
        v['mode']=mode
    if phase!='night' and (t//8)%3==0:
        for i,a in enumerate(rt.values()):
            for b in list(rt.values())[i+1:]:
                if a['scene']==b['scene'] and all(q['mode'] in ('wander','rest','sun','greet','social') and q.get('follow') is None for q in (a,b)) and math.dist((a['x'],a['y']),(b['x'],b['y']))<65:a['mode']=b['mode']='social'


def snapshot(r):
    rt=r.get('pets60_runtime',{})
    return [{**{k:v[k] for k in ('scene','x','y','mode','follow')},'id':f['id'],'name':f['name'],'species':f['species'],'affection':f['affection'],'accessory':f['accessory'],'nest':f['nest'],'gift':bool(f['gift'])} for f in r['world'].get('pets60',{}).get('pets',[]) if (v:=rt.get(f['id']))]

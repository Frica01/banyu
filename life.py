"""Shared home, local merchant and meals; state remains in the existing world JSON."""
import math
from collections import deque

def solo(r):return r.get('world',{}).get('mode')=='solo'
def required_players(r):return 1 if solo(r) else 2

# Preserve IDs 0–8 for all old saves; append six intermediate positions.
SLOTS = [(x,y) for y in (270,350,430) for x in (420,600,780)] + [(x,y) for y in (270,350,430) for x in (510,690)]
DOOR=(600,505)
ENTRANCE=(360,245)
SHOP=(780,260)
PET=(480,475)
MEMORY_TREE=(570,200)
FLOWER_BEDS=((530,270),(570,270),(610,270))
FLOWERS={'daisy':'雏菊','rose':'玫瑰','lavender':'薰衣草','tulip':'郁金香','sunflower':'向日葵','hydrangea':'绣球','blush':'蜜桃玫瑰','moon':'月光绣球'}
FLOWER_SECONDS={'daisy':120,'rose':120,'lavender':120,'tulip':900,'sunflower':7200,'hydrangea':28800,'blush':86400,'moon':172800}
FLOWER_CROSSES={'blush':('rose','tulip'),'moon':('lavender','hydrangea')}

def flower_data(w):
    d=w.setdefault('garden55',{})
    for k,v in {'stems':{},'unlocked':[],'discovered':[],'bouquets':{},'display':None,'changes':[]}.items():d.setdefault(k,v)
    return d

def flower_note(w,p,title,t):
    d=flower_data(w);d['changes']=(d['changes']+[{'by':p['id'],'title':title,'at':int(t)}])[-16:]
    from exploration import record
    record(w,'home',title,t,player=p['id'],scene=scene(p))
    from homecoming import partner_note
    partner_note(w,p,'flower',title,t)
    return title

def flower_action(r,p,m,t):
    w=r['world'];d=flower_data(w);a=m.get('action');kind=m.get('flower');beds=home_data(w)['flowers']
    garden=scene(p)=='home' and any(close(p,xy,85) for xy in FLOWER_BEDS)
    indoors=scene(p)=='interior'
    if not (garden or indoors):return '请靠近花园或进入小屋'
    if a=='flower_harvest':
        i=m.get('bed')
        if not garden or type(i) is not int or not 0<=i<len(FLOWER_BEDS) or not close(p,FLOWER_BEDS[i],85):return '请靠近有效花园位置'
        f=beds.get(str(i))
        if not f or f['ready']>t:return '花朵还没有开放'
        kind=f['kind']
        if kind not in FLOWERS:return '未知花卉'
        if d['stems'].get(kind,0)>97:return '花材已满，请先制作花束'
        del beds[str(i)];d['stems'][kind]=d['stems'].get(kind,0)+2
        if kind not in d['discovered']:d['discovered'].append(kind)
        from together59 import complete
        complete(w,p,'flower',t)
        mark_pose(p,'gather',t,1.3);return flower_note(w,p,'采摘'+FLOWERS[kind]+' · 2枝',t)
    if a=='flower_show' and kind is None:
        if not indoors:return '请进入小屋布置花束'
        old=d['display']
        if not old:return '尚未摆放花束'
        if d['bouquets'].get(old,0)>=99:return '花束库存已满'
        d['bouquets'][old]=d['bouquets'].get(old,0)+1;d['display']=None
        return flower_note(w,p,'收起花束',t)
    if not isinstance(kind,str) or kind not in FLOWERS:return '请选择有效花卉'
    if a=='flower_cross':
        if not garden:return '请靠近花园培育新品种'
        if kind not in FLOWER_CROSSES:return '没有此杂交配方'
        if kind in d['unlocked']:return '已解锁此品种'
        parents=FLOWER_CROSSES[kind]
        if any(d['stems'].get(k,0)<1 for k in parents):return '需要两种亲本花材各一枝'
        for k in parents:d['stems'][k]-=1
        d['unlocked'].append(kind);return flower_note(w,p,'培育新品种 · '+FLOWERS[kind],t)
    if a=='flower_craft':
        if d['stems'].get(kind,0)<2:return '需要同种花材2枝'
        if d['bouquets'].get(kind,0)>=99:return '花束库存已满'
        d['stems'][kind]-=2;d['bouquets'][kind]=d['bouquets'].get(kind,0)+1
        return flower_note(w,p,'制作'+FLOWERS[kind]+'花束',t)
    if a=='flower_show':
        if not indoors:return '请进入小屋布置花束'
        if d['display']==kind:return '已摆放此花束'
        if d['bouquets'].get(kind,0)<1:return '请先制作花束'
        old=d['display']
        if old and d['bouquets'].get(old,0)>=99:return '旧花束库存已满'
        d['bouquets'][kind]-=1
        if old:d['bouquets'][old]=d['bouquets'].get(old,0)+1
        d['display']=kind;return flower_note(w,p,'在小屋摆放'+FLOWERS[kind]+'花束',t)
    if a=='flower_gift':
        if d['bouquets'].get(kind,0)<1:return '请先制作花束'
        text=m.get('text','')
        if not isinstance(text,str) or len(text.strip())>100:return '留言最多100字'
        import companionship
        result=companionship.mail(r,p,{'action':'send','gift':'flower','text':'亲手种植的'+FLOWERS[kind]+'花束。'+text.strip()},t)
        if result!='心意已寄出，伙伴离线也可以收到':return result
        d['bouquets'][kind]-=1;return flower_note(w,p,'寄出'+FLOWERS[kind]+'花束',t)
    return '未知花园操作'

TREE_SECONDS=600

# Slot is a persistent identity; optional pos is a world-space placement.
STARTER53=('rug','sofa','plant')
THEMES53={'classic':'暖木原色','sage':'薄荷小屋','rose':'奶油蔷薇'}

def design_data(w):
    d=w.setdefault('home53',{})
    d.setdefault('starter',list(STARTER53));d.setdefault('theme','classic');d.setdefault('changes',[]);d.setdefault('revision',0)
    return d

def furniture_position(f):
    return tuple(f.get('pos',SLOTS[f['slot']]))

def design_change(w,p,title,t):
    d=design_data(w);d['revision']+=1
    d['changes']=(d['changes']+[{'by':p['id'],'title':title,'at':int(t)}])[-16:]
    from homecoming import partner_note
    partner_note(w,p,'home',title,t)
    return title

def design_valid(r,pieces,candidate):
    # Fixed kitchen, pet corner and doorway remain reachable. Validate the full
    # prospective layout before mutating anything, including both players.
    solid=[furniture_position(f) for f in pieces if f['item']!='rug']
    import house60
    if candidate['item']!='rug' and any(math.dist(furniture_position(candidate),house60.GATES[k][0])<55 for k in house60.ROOMS if house60.open_room(r['world'],k)):return False
    if any(math.dist(a,b)<65 for i,a in enumerate(solid) for b in solid[i+1:]):return False
    if candidate['item']!='rug' and any(math.dist(furniture_position(candidate),q)<55 for q in ((600,505),(575,505),(625,505),(600,470),(600,445),(805,240),(480,475))):return False
    players=[(q['x'],q['y']) for q in r['players'].values() if scene(q)=='interior']
    if candidate['item']!='rug' and any(math.dist(furniture_position(candidate),q)<35 for q in players):return False
    # Ten-unit flood fill with segment checks to prevent diagonal shortcuts.
    def free(x,y):return 315<=x<=885 and 225<=y<=525 and all(math.hypot(x-a,y-b)>30 for a,b in solid)
    start=(600,505);seen={start};queue=deque([start])
    while queue:
        x,y=queue.popleft()
        for dx,dy in ((10,0),(-10,0),(0,10),(0,-10)):
            q=(x+dx,y+dy)
            if q not in seen and free(*q) and free(x+dx/2,y+dy/2):seen.add(q);queue.append(q)
    def reachable(pt):
        return any(math.dist(pt,q)<=15 and all(free(pt[0]+(q[0]-pt[0])*i/5,pt[1]+(q[1]-pt[1])*i/5) for i in range(6)) for q in seen)
    return all(reachable(pt) for pt in players) and all(any(math.dist(pt,q)<=65 for q in seen) for pt in ((805,240),(480,475)))

def release_furniture(r,slot):
    for q in r['players'].values():
        if scene(q)=='interior' and (q.get('lifePose') or {}).get('slot')==slot:q.pop('lifePose',None)

def store_piece(w,pieces,f):
    name,coins,materials=FURNITURE[f['item']];pieces.remove(f)
    if f.get('starter'):
        d=design_data(w)
        d['starter'].append(f['item'])
    else:w['coins']+=coins;w['materials']+=materials
    return name

def design_action(r,p,m,t):
    w=r['world'];d=design_data(w);a=m.get('action');pieces=w['interior']
    if scene(p)!='interior' or r.get('bond'):return '请先进入小屋并结束同行'
    # Reject stale edits instead of silently overwriting the partner's changes.
    if type(m.get('revision')) is not int or m['revision']!=d['revision']:return '家园已更新，请重新选择'
    if a=='layout_material':
        if w['coins']<5:return '需要5金币，可通过种花、钓鱼等生活玩法获得'
        w['coins']-=5;w['materials']+=1;return design_change(w,p,'兑换1份家居材料',t)
    if a=='layout_theme':
        theme=m.get('theme')
        if not isinstance(theme,str) or theme not in THEMES53:return '无效小屋主题'
        if theme==d['theme']:return '已是当前主题'
        d['theme']=theme;return design_change(w,p,'更换小屋主题 · '+THEMES53[theme],t)
    slot=m.get('slot');f=next((v for v in pieces if type(slot) is int and v['slot']==slot),None)
    if a=='layout_store':
        if not f:return '家具不存在'
        if f.get('supper60'):return '请先收拾餐桌上的料理'
        release_furniture(r,slot);return design_change(w,p,'收起'+store_piece(w,pieces,f),t)
    x,y=m.get('x'),m.get('y')
    if type(x) is not int or type(y) is not int or x%10 or y%10 or not (350<=x<=850 and 260<=y<=450):return '请选择有效布置网格'
    if a=='layout_move':
        if not f:return '家具不存在'
        candidate={**f,'pos':[x,y]}
        if furniture_position(f)==(x,y):return '家具已在此处'
        new=[candidate if v is f else v for v in pieces]
    elif a=='layout_place':
        item=m.get('item');starter=m.get('starter') is True
        if not isinstance(item,str) or item not in FURNITURE:return '无效家具'
        slot=next((i for i in range(len(SLOTS)) if not any(v['slot']==i for v in pieces)),None)
        if slot is None:return '小屋家具已满（15件）'
        name,coins,materials=FURNITURE[item]
        if starter and item not in d['starter']:return '此入门家具已使用'
        if not starter and (w['coins']<coins or w['materials']<materials):return f'需要{coins}金币、{materials}材料'
        candidate={'slot':slot,'item':item,'pos':[x,y]}
        if starter:candidate['starter']=True
        new=pieces+[candidate]
    else:return '未知布置操作'
    # Rugs are nonblocking but must not stack with other rugs.
    if candidate['item']=='rug' and any(v is not candidate and v['item']=='rug' and math.dist(furniture_position(v),(x,y))<65 for v in new):return '地毯位置重叠'
    if not design_valid(r,new,candidate):return '请留出通道、生活区域及伙伴位置'
    if a=='layout_move':
        f['pos']=[x,y];release_furniture(r,slot);title='移动'+FURNITURE[f['item']][0]
    else:
        if starter:d['starter'].remove(item)
        else:w['coins']-=coins;w['materials']-=materials
        pieces.append(candidate);title='布置'+name
    return design_change(w,p,title,t)

def home_data(w):
    d=w.setdefault('home44',{})
    for k,v in {'tree':{'contributors':[],'planted_at':None,'watered_by':[]},'flowers':{},'display':None}.items():d.setdefault(k,v)
    return d

def collection(w):
    ex=w.get('exploration',{}); found=w.get('secrets41',{}).get('found',[])
    return {**({'island':'远航纪念'} if ex.get('islands') else {}),**({'fish':'海钓纪念'} if ex.get('fish') else {}),**({'cave':'萤石纪念'} if 'cache' in found else {})}

def home_action(r,p,m,t):
    w=r['world'];d=home_data(w);a=m.get('action');tree=d['tree'];slot=p['id']
    if a in ('tree_plant','tree_water'):
        if scene(p)!='home' or not close(p,MEMORY_TREE,85):return '请靠近共同纪念树'
        if a=='tree_plant':
            if tree['planted_at'] is not None:return '纪念树已经种下'
            if slot in tree['contributors']:return '你已准备树苗，等待伙伴'
            tree['contributors'].append(slot)
            if len(tree['contributors'])==required_players(r):
                tree['planted_at']=t
                from exploration import record
                record(w,'home','种下我的纪念树' if solo(r) else '共同种下纪念树',t)
                return '我的纪念树已种下 · 离线也会生长' if solo(r) else '共同纪念树已种下 · 离线也会生长'
            return '已准备树苗，伙伴下次上线可以一起完成'
        if tree['planted_at'] is None or t>=tree['planted_at']+TREE_SECONDS-60*len(tree['watered_by']):return '纪念树尚未种下或已长成'
        if slot in tree['watered_by']:return '你已为纪念树浇过水'
        tree['watered_by'].append(slot);mark_pose(p,'water',t,1.5)
        return '为纪念树浇水 · 提前60秒成长' if solo(r) else '为共同纪念树浇水 · 提前60秒成长'
    if a in ('flower_plant','flower_clear'):
        i=m.get('bed');flower=m.get('flower')
        if scene(p)!='home' or type(i) is not int or not 0<=i<len(FLOWER_BEDS) or not close(p,FLOWER_BEDS[i],85):return '请靠近有效花园位置'
        key=str(i)
        if a=='flower_clear':
            if key not in d['flowers']:return '此处没有花卉'
            del d['flowers'][key];return '已清理花园位置'
        if not isinstance(flower,str) or flower not in FLOWERS or key in d['flowers']:return '请选择空花园和有效花卉'
        if flower in FLOWER_CROSSES and flower not in flower_data(w)['unlocked']:return '请先培育此品种'
        d['flowers'][key]={'kind':flower,'ready':t+FLOWER_SECONDS[flower]};mark_pose(p,'gather',t,1.3)
        from homecoming import partner_note
        partner_note(w,p,'flower','伙伴种下了'+FLOWERS[flower],t)
        from exploration import record
        record(w,'home','种下'+FLOWERS[flower],t,player=p['id'],scene=scene(p))
        return '种下'+FLOWERS[flower]+' · 离线也会生长'
    if a=='display':
        item=m.get('item');shelves=[f for f in w['interior'] if f['item']=='bookshelf' and close(p,furniture_position(f),100)]
        if scene(p)!='interior' or not shelves:return '请靠近藏书柜'
        if item is not None and (not isinstance(item,str) or item not in collection(w)):return '尚未解锁这件纪念品'
        d['display']=item;return '已更新共同收藏展示'
    return '未知家园操作'

FURNITURE={'rug':('地毯',3,1),'sofa':('沙发',3,1),'plant':('绿植',3,1),'bed':('床铺',3,1),'table':('餐桌',3,1),'lamp':('台灯',3,1),'hearth':('遗迹壁炉',12,3),'bookshelf':('藏书柜',8,2),'doublebed':('双人床',8,3),'nightstand':('床头柜',3,1),'dresser':('梳妆台',6,2),'sideboard':('餐边柜',6,2)}
RECIPES={'fish_stew':('海鲜汤',{'fish':1,'herbs':1},'hearty'),'herb_salad':('香草沙拉',{'herbs':2},'fresh'),'garden_stew':('田园炖菜',{'tomatoes':1,'herbs':1},'fresh'),'wheat_bread':('麦香面包',{'wheat':2},'hearty')}

def data(w):
    d=w.setdefault('life',{})
    for k,v in {'fish':0,'herbs':0,'meals':{},'pet_affection':0,'pet_name':w.get('pet_name','小橘'),'cooked':0,'pet_visits':0}.items():d.setdefault(k,v)
    return d

def scene(p):return p.get('scene','home')
def close(p,xy,radius=85):return math.hypot(p['x']-xy[0],p['y']-xy[1])<=radius

def walkable(w,x,y):
    return 315<=x<=885 and 225<=y<=525 and all(f['item']=='rug' or not close({'x':x,'y':y},furniture_position(f),30) for f in w.get('interior',[]) if type(f.get('slot')) is int and 0<=f['slot']<len(SLOTS))

def busy(r):return any(r.get(k) for k in ('combat','activity','race','invite','party','date57'))

# Ephemeral presentation only, never stored in the world JSON.
def mark_pose(p,kind,t,duration=None,slot=None,item=None):
    p['lifePose']={'kind':kind,'scene':scene(p),'started':t,'until':t+duration if duration is not None else None,'slot':slot,'item':item}

def clear_stale_pose(r,p,t):
    v=p.get('lifePose')
    if not v:return
    import house60
    pieces=house60.pieces(r['world'],scene(p)) if scene(p) in house60.ROOMS else r['world'].get('interior',[])
    # A pending gentle invitation is not consent to interrupt a resting player.
    invite=r.get('invite') or {}
    gentle_pending=invite.get('kind') in ('pat','cuddle','goodnight') and invite.get('phase')=='pending'
    blocked=any(r.get(k) for k in ('combat','activity','race','party','date57')) if gentle_pending else busy(r)
    if v['scene']!=scene(p) or blocked or r.get('bond') or (v['until'] is not None and t>=v['until']) or (v['slot'] is not None and not any(f['slot']==v['slot'] and f['item']==v['item'] for f in pieces)):p.pop('lifePose',None)

def furniture_pose(r,p,f,t):
    if r.get('bond'):return '请先结束同行'
    slot,item=f['slot'],f['item'];old=p.get('lifePose') or {}
    if old.get('slot')==slot and old.get('item')==item:p.pop('lifePose',None);return '结束家具互动'
    if item in ('sofa','table','hearth','bed','doublebed'):
        import house60
        src=scene(p);x,y=furniture_position(f);people=[q for q in r['players'].values() if q is not p and scene(q)==src];origin=(p['x'],p['y'])
        valid=(lambda x,y:house60.walkable(r['world'],src,x,y)) if src in house60.ROOMS else (lambda x,y:walkable(r['world'],x,y))
        # Feet stay on the walkable front edge, and each player has their own seat.
        candidates=[(x-32,y-22),(x-32,y+22)] if f.get('rotation')==90 else [(x-22,y+32),(x+22,y+32)]
        candidates.sort(key=lambda pt:math.dist(origin,pt))
        def safe(pt):
            n=max(1,math.ceil(math.dist(origin,pt)/5))
            return all(valid(origin[0]+(pt[0]-origin[0])*i/n,origin[1]+(pt[1]-origin[1])*i/n) for i in range(1,n+1)) and all(not close(q,pt,24) for q in people)
        pos=next((pt for pt in candidates if safe(pt)),None)
        if pos is None:return '座位暂时不可到达，请从家具前方靠近'
        p.update(x=pos[0],y=pos[1]);mark_pose(p,{'sofa':'sit','table':'eat','hearth':'warm','bed':'sit','doublebed':'sit'}[item],t,slot=slot,item=item)
        return '坐下休息' if item in ('sofa','bed','doublebed') else '共享晚餐' if item=='table' else '围炉休息'
    mark_pose(p,'read' if item=='bookshelf' else 'tend',t,4,slot,item);return '阅读' if item=='bookshelf' else '照料家具'

def handle(r,p,m,t):
    w=r['world']; d=data(w); a=m.get('action'); inside=scene(p)=='interior' or (scene(p)=='kitchen60' and a in ('cook','meal'))
    if busy(r):return '请先结束挑战或邀请'
    if t<p.get('life_at',0):return None
    p['life_at']=t+.25
    if a in ('layout_place','layout_move','layout_store','layout_theme','layout_material'):return design_action(r,p,m,t)
    if a in ('flower_harvest','flower_cross','flower_craft','flower_show','flower_gift'):return flower_action(r,p,m,t)
    if a in ('tree_plant','tree_water','flower_plant','flower_clear','display'):return home_action(r,p,m,t)
    if a=='enter':
        if inside or not close(p,ENTRANCE,85):return '请先走到小屋门口'
        p.update(scene='interior',x=575+p['id']*50,y=505);r['bond']=None;return '进入共同家园'
    if a=='exit':
        if not inside or not close(p,DOOR,85):return '请走到房门'
        p.update(scene='home',x=330+p['id']*65,y=255);r['bond']=None;return '回到海岸'
    if a=='buy_ingredients':
        if inside or not close(p,SHOP):return '请靠近海滨商人'
        if w['coins']<3:return '需要3金币'
        if d['herbs']>=99:return '香草储物箱已满'
        w['coins']-=3;d['herbs']+=1;return '购买香草 · 3金币'
    if a=='sell_fish':
        if inside or not close(p,SHOP):return '请靠近海滨商人'
        if d['fish']<1:return '没有可出售的鱼'
        d['fish']-=1;w['coins']+=3;return '出售鲜鱼 · +3金币'
    if not inside:return '请先进入共同家园'
    if a in ('place','move','swap','remove','use'):
        slot=m.get('slot')
        if type(slot) is not int or not 0<=slot<len(SLOTS):return '无效家具位置'
        pieces=w['interior']; f=next((v for v in pieces if v['slot']==slot),None)
        if not close(p,furniture_position(f) if f else SLOTS[slot],100):return '请靠近家具位置'
        # Custom placement is managed through the room-wide editor.
        if a in ('place','move','swap') and any('pos' in v for v in pieces):return '请使用新版全屋布置面板'
        if a=='place':
            item=m.get('item')
            if not isinstance(item,str) or item not in FURNITURE or f:return '该位置不可放置'
            if item!='rug' and any(scene(q)=='interior' and close(q,SLOTS[slot],35) for q in r['players'].values()):return '请让开家具位置'
            name,coins,materials=FURNITURE[item]
            if w['coins']<coins or w['materials']<materials:return f'需要{coins}金币、{materials}材料'
            w['coins']-=coins;w['materials']-=materials;pieces.append({'slot':slot,'item':item});return design_change(w,p,'布置了'+name,t)
        if a=='swap':
            source=m.get('source');old=next((v for v in pieces if type(source) is int and v['slot']==source),None)
            if not old or not f or old is f or not close(p,SLOTS[source],100):return '请靠近两件家具'
            for dest,item in ((slot,old['item']),(source,f['item'])):
                if item!='rug' and any(scene(q)=='interior' and close(q,SLOTS[dest],35) for q in r['players'].values()):return '请让开家具位置'
            old['slot'],f['slot']=slot,source;release_furniture(r,slot);release_furniture(r,source);return design_change(w,p,'家具位置已交换',t)
        if a=='move':
            source=m.get('source'); old=next((v for v in pieces if type(source) is int and v['slot']==source),None)
            if not old or f or not close(p,SLOTS[source],100):return '请靠近原家具与空位置'
            if old['item']!='rug' and any(scene(q)=='interior' and close(q,SLOTS[slot],35) for q in r['players'].values()):return '请让开家具位置'
            old['slot']=slot;release_furniture(r,source);return design_change(w,p,'家具已移动',t)
        if not f:return '这里还没有家具'
        if a=='remove':
            if f.get('supper60'):return '请先收拾餐桌上的料理'
            release_furniture(r,slot);return design_change(w,p,'回收'+store_piece(w,pieces,f),t)
        return furniture_pose(r,p,f,t)
    if a=='cook':
        recipe=m.get('recipe')
        import coastfarm
        if not isinstance(recipe,str) or recipe not in RECIPES and recipe not in coastfarm.RECIPES:return '未知食谱'
        if not close(p,(805,240),95):return '请靠近厨房'
        if recipe in coastfarm.RECIPES:
            result=coastfarm.cook(w,recipe)
            if result.startswith('完成'):mark_pose(p,'cook',t,2.5)
            return result
        label,needs,meal=RECIPES[recipe]
        stores={k:(w.setdefault('town',{}) if k in ('tomatoes','wheat') else d) for k in needs}
        if any(stores[k].get(k,0)<v for k,v in needs.items()):return '食材不足'
        if d['meals'].get(meal,0)>=20:return '餐盒已满'
        for k,v in needs.items():stores[k][k]-=v
        d['meals'][meal]=d['meals'].get(meal,0)+1;d['cooked']+=1;mark_pose(p,'cook',t,2.5);return '完成'+label+' · 下次远征可享用'
    if a=='meal':
        meal=m.get('meal')
        if meal not in ('hearty','fresh') or not close(p,(805,240),95):return '请靠近厨房选择餐盒'
        if d.get('next_meal'):return '已有准备好的远征餐盒'
        if d['meals'].get(meal,0)<1:return '没有这份餐盒'
        d['meals'][meal]-=1;d['next_meal']=meal;return '已准备双人远征餐盒'
    if a in ('pet','pet_name'):
        if not close(p,PET,90):return '请靠近小猫'
        if a=='pet_name':
            name=m.get('name')
            if not isinstance(name,str) or not 1<=len(name.strip())<=12:return '名字需要1–12个字符'
            d['pet_name']=name.strip();w['pet_name']=name.strip();return '小猫有了新名字'
        if t<d.get('pet_at',0):return '小猫正在休息'
        d['pet_at']=t+20;d['pet_affection']+=1;d['pet_visits']+=1;p['emote']='♥';p['emoteUntil']=t+3;return '陪伴小猫 · 亲密度 +1'
    return '未知生活操作'

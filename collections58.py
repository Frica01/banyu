"""Permanent shared collection, cosmetics and displays. No economic rewards."""
import copy
import life, exploration, navigation, atmosphere, dates57, homecoming
CATALOG={}
def add(key,category,name,source,art,**extra):
    CATALOG[key]=dict(id=key,category=category,name=name,source=source,art=art,**extra)
for k,n in life.FLOWERS.items():add('flower_'+k,'nature',n,'共同花园首次采摘'+n,'v55-flower-'+k)
for k,n in exploration.PET_FINDS.items():add('petfind_'+k,'nature',n,'宠物小小寻宝','v58-'+k)
for k,(_,_,n,c) in atmosphere.WILDLIFE.items():add('wild_'+k,'nature',n,'原有自然观察点（'+{'always':'全天','day':'白天','night':'夜间','rain':'雨天'}[c]+'）','eco48-'+k)
POINTS={'butterfly':('forest',(530,320),'蓝翅蝶'),'shell':('home',(760,495),'珍珠贝'),'stone':('mountain',(450,440),'星纹石')}
for k,(s,xy,n) in POINTS.items():add(k,'nature',n,'前往'+navigation.NAMES[s]+'观察或拾取','v58-'+k,scene=s,point=xy)
add('lakefish','nature','鱼拓纪念','成功钓鱼（旧存档有鲜鱼也可收录）','v58-fish')
for k,(n,_) in exploration.ISLANDS.items():add('island_'+k,'travel',n+'纪念牌','首次共同登陆'+n,'v58-island-'+k)
for k,s in dates57.SPOTS.items():add('date_'+k,'travel',s['name']+'纪念','在该地点收藏共同约会纪念卡',s.get('coverArt','v57-date-'+s.get('cardArt',k)))
STORIES={'smith':'阿岩小时候会把圆圆的石头送给家人。修补东西，也是把日子慢慢修好。','vendor':'小满把香草分给邻居。她说，小镇的春天是大家一起种出来的。','fisher':'阿潮年轻时总在码头等家人返航。不必走很远，能和想见的人一起看海就很好。','walker':'小岚曾在林间捡到一片叶子，夹在书里好多年。这些小事才是旅行的样子。','guide':'向导最喜欢山路上回头的那一刻。走得慢一点，就能看见同行的人。'}
for s,entries in atmosphere.NPCS.items():
    for k,n,*_ in entries:add('story_'+k,'travel',n+'的故事','走近'+n+'，听一段生活故事','v58-story',npc=k,scene=s,story=STORIES[k])
for k,(n,*_) in life.FURNITURE.items():add('furniture_'+k,'furniture',n,'曾在小屋摆放'+n,'rc1-'+k if k!='plant' else 'life-plant')
add('style_rose','furniture','蔷薇午后 · 家具套装','首次采摘玫瑰','v58-rose-sofa',style='rose')
add('style_ocean','furniture','海盐微风 · 家具套装','听完渔夫阿潮的故事','v58-ocean-sofa',style='ocean')
OUTFITS={6:('蔷薇散步 · 短发','flower_rose'),7:('蔷薇散步 · 长发','flower_rose'),8:('海盐假日 · 短发','story_fisher'),9:('海盐假日 · 长发','story_fisher')}
for i,(n,req) in OUTFITS.items():add('look_'+str(i),'wardrobe',n,'首次采摘玫瑰' if i<8 else '听完渔夫阿潮的故事','rc8-idle-collection'+str(i),look=i)
add('pet_rose','pet','莓果领巾','累计陪伴宠物3次','v58-pet-rose-cat',accessory='rose')
add('pet_ocean','pet','海盐领巾','累计陪伴宠物10次','v58-pet-ocean-cat',accessory='ocean')
add('pet_toy','pet','星星玩具','领取一次宠物寻宝','v58-toy',toy=True)

def data(w):
    d=w.setdefault('collection58',{})
    for k,v in {'owned':{},'display':[None,None,None],'style':'classic','pet':'classic','toy':False,'photo':None,'revision':0}.items():d.setdefault(k,v)
    return d

def grant(w,key,t=None,p=None):
    d=data(w)
    if key not in CATALOG or key in d['owned']:return False
    d['owned'][key]={'at':int(t) if t is not None else None,'by':p['id'] if p is not None else None};d['revision']+=1
    if p is not None and t is not None:homecoming.partner_note(w,p,'collection','收藏了'+CATALOG[key]['name'],t)
    return True

def sync(w,t=None,p=None):
    """Import only evidence still present; never fabricate dates for older saves."""
    d=data(w);old=d['revision'];g=w.get('garden55',{});ex=w.get('exploration',{});eco=w.get('ecology48',{})
    keys=['flower_'+k for k in g.get('discovered',[])]+['petfind_'+k for k,n in ex.get('pet54',{}).get('finds',{}).items() if n>0]+['wild_'+k for k in eco.get('observed',{})]
    keys+=['furniture_'+f['item'] for q in w.get('house60',{}).get('rooms',{}).values() for f in q.get('furniture',[]) if f.get('item') in life.FURNITURE]
    keys+=['island_'+k for k,v in ex.get('islands',{}).items() if v.get('visits',0)>0]+['date_'+e['spot'] for e in w.get('dates57',{}).get('album',[]) if e.get('spot') in dates57.SPOTS]+['furniture_'+f['item'] for f in w.get('interior',[]) if f.get('item') in life.FURNITURE]
    if w.get('life',{}).get('fish',0)>0:keys.append('lakefish')
    for key in keys:grant(w,key,t,p)
    for i,(_,req) in OUTFITS.items():
        if req in d['owned']:grant(w,'look_'+str(i),t,p)
    if 'flower_rose' in d['owned']:grant(w,'style_rose',t,p)
    if 'story_fisher' in d['owned']:grant(w,'style_ocean',t,p)
    n=w.get('life',{}).get('pet_affection',0)
    if n>=3:grant(w,'pet_rose',t,p)
    if n>=10:grant(w,'pet_ocean',t,p)
    if any(k.startswith('petfind_') for k in d['owned']):grant(w,'pet_toy',t,p)
    return old!=d['revision']

def look_allowed(w,i):return type(i) is int and (0<=i<6 or i in OUTFITS and 'look_'+str(i) in data(w)['owned'])

def catalog_item(w,v):
    if w.get('mode')!='solo':return v
    q=dict(v);key=q['id']
    if key.startswith('date_'):
        spot=key[5:];q.update(name=dates57.spot_for(w,spot)['name']+'纪念',source='在该地点收藏个人旅行纪念卡',art=dates57.SPOTS[spot].get('coverArt','v57-base-'+dates57.SPOTS[spot].get('cardArt',spot)),outing=spot)
    elif key.startswith('island_'):q['source']=q['source'].replace('共同登陆','登陆')
    elif key.startswith('flower_'):q['source']=q['source'].replace('共同花园','花园')
    return q

def snapshot(r,t):
    w=r['world'];npcs={n['id']:n for n in atmosphere.npc_positions(t)}
    return {'catalog':[dict({k:x for k,x in v.items() if k!='story' or v['id'] in data(w)['owned']},**({'point':[npcs[v['npc']]['x'],npcs[v['npc']]['y']]} if v.get('npc') in npcs else {}),unlocked=navigation.unlocked(w,v.get('scene','home'))) for v in (catalog_item(w,q) for q in CATALOG.values())]}

def handle(r,p,m,t):
    w=r['world'];d=data(w);a=m.get('action');key=m.get('item')
    if life.busy(r) or r.get('bond'):return False,'请先结束当前同行、挑战或约会'
    if t<p.get('collection58_at',0):return False,'请稍后再试'
    p['collection58_at']=t+.15
    if a in ('discover','story'):
        if not isinstance(key,str) or key not in CATALOG:return False,'未知收藏'
        if a=='discover':
            if key not in POINTS:return False,'不能直接获取这件收藏'
            scene,point,_=POINTS[key]
        else:
            npc=next((n for n in atmosphere.npc_positions(t) if 'story_'+n['id']==key),None)
            if not npc:return False,'未知居民'
            scene,point=npc['scene'],(npc['x'],npc['y'])
        if life.scene(p)!=scene or not navigation.unlocked(w,scene) or not life.close(p,point,85):return False,'请走近对应地点或居民'
        if key in d['owned']:return False,STORIES[key[6:]] if a=='story' else '已经收录，可以随时回来看看'
        grant(w,key,t,p)
        from together59 import complete
        if not life.solo(r):complete(w,p,'discover',t)
        exploration.record(w,'collection','收藏了'+CATALOG[key]['name'],t,player=p['id']);sync(w,t,p)
        return True,STORIES[key[6:]] if a=='story' else '收录了'+CATALOG[key]['name']
    if life.scene(p)!='interior':return False,'请进入共同小屋'
    if type(m.get('revision')) is not int or m['revision']!=d['revision']:return False,'伙伴刚刚更新了收藏，请重新选择'
    if a=='display':
        slot=m.get('slot')
        if type(slot) is not int or not 0<=slot<3:return False,'无效陈列位置'
        if key is not None and (not isinstance(key,str) or key not in d['owned'] or CATALOG[key]['category'] not in ('nature','travel')):return False,'只能展示已获得的自然或旅行收藏'
        if key is not None and key in d['display'] and d['display'][slot]!=key:return False,'此收藏已在另一个格子陈列'
        if d['display'][slot]==key:return False,'陈列没有变化'
        d['display'][slot]=key;title='更新个人收藏柜' if life.solo(r) else '更新共同收藏柜'
    elif a in ('style','pet'):
        if not isinstance(key,str) or key not in ('classic','rose','ocean') or key!='classic' and a+'_'+key not in d['owned']:return False,'尚未解锁该装饰'
        if d[a]==key:return False,'已使用该装饰'
        d[a]=key;title='更换家具套装' if a=='style' else '更换宠物领巾'
    elif a=='toy':
        if 'pet_toy' not in d['owned'] or type(m.get('visible')) is not bool:return False,'尚未获得玩具或操作无效'
        if d['toy']==m['visible']:return False,'玩具状态没有变化'
        d['toy']=m['visible'];title='布置宠物玩具'
    elif a=='photo':
        if key is None:photo=None
        else:
            if not isinstance(key,str):return False,'无效纪念卡'
            photo=next((e for e in w.get('dates57',{}).get('album',[]) if e['id']==key),None)
            if not photo:return False,'找不到这张纪念卡'
        if d['photo']==photo:return False,'照片墙没有变化'
        d['photo']=copy.deepcopy(photo);title='更新个人纪念墙' if life.solo(r) else '更新共同纪念墙'
    else:return False,'未知收藏操作'
    d['revision']+=1;homecoming.partner_note(w,p,'collection',title,t);return True,title

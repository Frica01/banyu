"""Optional paired outings. Server validates locations, consent and keepsake writes."""
import math, secrets
from copy import deepcopy
import atmosphere, companionship, exploration, life, navigation

SPOTS={
 'sunset':dict(name='海边日落码头',scene='town',point=(810,445),action='并肩看海',hint='傍晚的海风与夕阳；其他时间也可以看海。',art='rc5-rc2-town'),
 'garden':dict(name='花园小径',scene='home',point=(565,295),action='并肩赏花',hint='看看共同种下的花，慢慢休息。',art='rc5-court39'),
 'stars':dict(name='山顶观星台',scene='mountain',point=(560,450),action='并肩观景',hint='夜晚看星光，白天看山景。需解锁山脉。',art='rc5-rc2-mountain'),
 'picnic':dict(name='林间野餐地',scene='forest',point=(600,500),action='一起野餐',hint='铺开野餐垫，享受不消耗食材的休闲时光。',art='rc5-rc2-forest'),
 'fireworks':dict(name='海风烟花台',scene='town',point=(740,445),action='一起看烟花',hint='随时点亮一场小小的烟花，不受节日与昼夜限制。',art='rc5-rc2-town',cardArt='sunset'),
 'kite':dict(name='海岸风筝草地',scene='home',point=(460,420),action='一起放风筝',hint='挑一只喜欢的风筝，任海风带它飞起来。',art='rc5-court39',cardArt='garden'),
 'cinema':dict(name='小屋家庭影院',scene='interior',point=(600,415),action='一起看电影',hint='在客厅的休闲区欣赏原创风景短片，随时结束。',art='rc7-rc2-interior',coverArt='rc7-rc2-interior'),
 'dinner':dict(name='小屋烛光晚餐',scene='interior',point=(760,420),action='共进烛光晚餐',hint='挑选一份主题餐点，在烛光下享受相伴；不消耗食材。',art='rc7-rc2-interior',coverArt='rc7-rc2-interior'),
 'fishing':dict(name='湖边双人垂钓点',scene='home',point=(820,480),action='一起垂钓',hint='并排持竿看水面，不计分也不产出鱼。',art='rc5-court39'),
}
SOLO_SPOTS={
 'sunset':dict(action='静静看海',hint='海风与夕阳，不必赶时间。'),
 'garden':dict(action='独自赏花',hint='看看自己种下的花，慢慢休息。'),
 'stars':dict(action='山顶观景',hint='夜晚看星光，白天看山景。需解锁山脉。'),
 'picnic':dict(action='林间野餐',hint='铺开野餐垫，不消耗食材。'),
 'fireworks':dict(action='独自看烟花'),
 'kite':dict(action='自在放风筝'),
 'cinema':dict(action='独自观影'),
 'dinner':dict(action='一个人的烛光晚餐'),
 'fishing':dict(name='湖边垂钓点',action='悠闲垂钓',hint='看水面、听风声，不计分也不产出鱼。'),
}

def spot_for(w,key):
    return dict(SPOTS[key],**(SOLO_SPOTS[key] if w.get('mode')=='solo' else {}))

FIREWORKS={'gold':'金色星雨','rose':'蔷薇爱心','blue':'海蓝星星'}
KITES={'butterfly':'蝴蝶','star':'星星','heart':'爱心','rabbit':'小兔'}
CINEMA={'ocean':'海风物语','forest':'森林漫游','stars':'星河旅人'}
DINNER={'sea':'海味晚餐','garden':'花园蔬食','dessert':'甜蜜茶点'}
EFFECT_STYLES={'fireworks':FIREWORKS,'kite':KITES,'cinema':CINEMA,'dinner':DINNER}
EFFECT_DEFAULTS={'kite':'butterfly','cinema':'ocean','dinner':'sea'}
SHOW_SECONDS=6
SHOW_COOLDOWN=8

def sky_effect(d,m,t):
    key=d['key'];style=m.get('style')
    if not isinstance(style,str) or style not in EFFECT_STYLES.get(key,{}):return '未知天空装饰'
    if key=='fireworks':
        if d.get('effect') and t-d['effect']['at']<SHOW_COOLDOWN:return '烟花正在绽放，请稍后再点亮'
        d['effect']={'style':style,'at':t};return '烟花已点亮'
    if d.get('effect',{}).get('style')==style:return '已经选择此主题'
    if d.get('effect') and t-d['effect']['at']<.5:return '请稍后再换主题'
    d['effect']={'style':style,'at':t};return '换上了'+KITES[style]+'风筝' if key=='kite' else '已选择'+EFFECT_STYLES[key][style]

def sky_ready(d,t):
    if d['key']=='fireworks':return bool(d.get('effect') and t-d['effect']['at']>=1.5)
    return True

RADIUS=66
ALBUM_LIMIT=60

def data(w):return w.setdefault('dates57',{'album':[]})

def blocked(r):return any(r.get(k) for k in ('combat','party','race','activity','bond'))

def seats(r,key,home_valid):
    spot=SPOTS.get(key) if isinstance(key,str) else None
    if not spot or blocked(r) or r.get('date57') or len(r['players'])!=life.required_players(r):return None
    if not navigation.unlocked(r['world'],spot['scene']):return None
    people=sorted(r['players'].values(),key=lambda p:p['id'])
    center=spot['point'];s=spot['scene'];x,y=center
    if life.solo(r):
        p=people[0]
        if r.get('invite') or p['id']!=0 or life.scene(p)!=s or not life.close(p,center,RADIUS):return None
        candidates=[(x+dx,y+dy) for dx in (0,-22,22) for dy in (0,12,-12)]
        valid=[pos for pos in candidates if companionship.segment(r,s,(p['x'],p['y']),pos,home_valid)]
        return [min(valid,key=lambda pos:math.dist((p['x'],p['y']),pos))] if valid else None
    if {p['id'] for p in people}!={0,1} or not all(life.scene(p)==s and life.close(p,center,RADIUS) for p in people):return None
    candidates=[]
    for delta in (0,12,-12):
        for sign in (1,-1):
            pair=[(x-22*sign,y+delta),(x+22*sign,y+delta)]
            if all(companionship.segment(r,s,(p['x'],p['y']),pos,home_valid) for p,pos in zip(people,pair)):
                candidates.append((sum(math.dist((p['x'],p['y']),pos) for p,pos in zip(people,pair)),pair))
    return min(candidates,key=lambda v:v[0])[1] if candidates else None

def start(r,key,t,home_valid):
    pair=seats(r,key,home_valid)
    if not pair:return '请到达赏景点附近，并结束其他互动' if life.solo(r) else '请两人到达约会点附近，并结束其他互动'
    spot=SPOTS[key]
    for p,pos in zip(sorted(r['players'].values(),key=lambda p:p['id']),pair):
        p.update(x=pos[0],y=pos[1],facing=[0,1],fishUntil=0)
        p.pop('scenic',None);p.pop('lifePose',None)
    r['date57']={'id':secrets.token_hex(8),'key':key,'scene':spot['scene'],'point':list(spot['point']),'seats':[list(p) for p in pair],'started':t,'saved':False,'solo':life.solo(r)}
    if key in EFFECT_DEFAULTS:r['date57']['effect']={'style':EFFECT_DEFAULTS[key],'at':t}
    return None

def stop(r):return r.pop('date57',None) is not None

def active(r):
    d=r.get('date57')
    if not d:return None
    people=sorted(r['players'].values(),key=lambda p:p['id'])
    if blocked(r) or r.get('invite') or len(people)!=life.required_players(r) or len(people)!=len(d['seats']) or bool(d.get('solo'))!=life.solo(r) or any(life.scene(p)!=d['scene'] or not life.close(p,pos,5) for p,pos in zip(people,d['seats'])):
        stop(r);return None
    return d

def moment(r,d,t):
    if t-d['started']<8:return None
    c=atmosphere.clock(t);phase=c['phase'];weather=c['weather'];key=d['key']
    if key=='fireworks':return FIREWORKS[d['effect']['style']]+'点亮了天空' if sky_ready(d,t) else '海风轻轻吹过，等一朵烟花'
    if key=='kite':return KITES[d['effect']['style']]+'风筝乘着风飞翔'
    if key in ('cinema','dinner'):return EFFECT_STYLES[key][d['effect']['style']]+(' · 一段安静的观影时光' if key=='cinema' else ' · 暖暖的烛光')
    if key=='sunset':return '夕阳染暖海面' if phase=='dusk' else '海风吹过栈道'
    if key=='stars':return '星光在夜空闪烁' if phase=='night' and weather=='clear' else '山间的风轻轻吹过'
    if key=='garden':return '花瓣上的雨滴' if weather=='rain' else (('我的花儿盛开了' if life.solo(r) else '共同的花儿盛开了') if any(f.get('ready',t+1)<=t for f in r['world'].get('home44',{}).get('flowers',{}).values()) else '花园里有淡淡的香气')
    if key=='picnic':return '听着雨声休息' if weather=='rain' else '林间微风与野餐时光'
    return '水面荡起小小的涟漪'

def snapshot(r,t,home_valid):
    current=r.get('date57')
    return {'spots':[dict(spot_for(r['world'],k),id=k,unlocked=navigation.unlocked(r['world'],v['scene'])) for k,v in SPOTS.items()], 'active':dict(current,moment=moment(r,current,t)) if current else None}

def handle(r,p,m,t):
    d=active(r)
    solo=life.solo(r)
    if not d or m.get('id')!=d['id'] or not any(q is p for q in r['players'].values()):return '没有正在进行的赏景' if solo else '没有正在进行的约会'
    if m.get('action')=='stop':stop(r);return '赏景结束，随时可以再来' if solo else '约会结束，随时可以再来'
    if m.get('action')=='effect':return sky_effect(d,m,t)
    if m.get('action')!='save':return '未知约会操作'
    if d['saved']:return '这一刻已收藏' if solo else '这段约会已收藏'
    if t-d['started']<2:return '先坐一小会儿' if solo else '先一起坐一小会儿'
    if not sky_ready(d,t):return '先点亮烟花，欣赏一会儿再收藏'
    c=atmosphere.clock(t);spot=spot_for(r['world'],d['key'])
    entry={'id':d['id'],'spot':d['key'],'title':spot['name']+' · '+spot['action'],'at':int(t),'phase':c['phase'],'weather':c['weather'],'islandSeason':atmosphere.season_for_day(int(t)//atmosphere.DAY),'moment':moment(r,d,t),'solo':solo,'players':[dict({k:q[k] for k in ('id','name','look')},**({'appearance60':deepcopy(q['appearance60'])} if q.get('appearance60',{}).get('active') else {})) for q in sorted(r['players'].values(),key=lambda q:q['id'])]}
    if d.get('effect'):
        entry['effect']=deepcopy(d['effect']);entry['moment']=EFFECT_STYLES[d['key']][d['effect']['style']]+{'fireworks':'点亮了天空','kite':'风筝乘着风飞翔','cinema':' · 一段安静的观影时光','dinner':' · 暖暖的烛光'}[d['key']]
    album=data(r['world'])['album'];album.append(entry);del album[:-ALBUM_LIMIT];d['saved']=True
    exploration.record(r['world'],'date',entry['title'],t,scene=d['scene'],date_id=d['id'])
    from together59 import complete
    if not solo:complete(r['world'],p,'date',t)
    return '已收藏个人旅行纪念卡' if solo else '已收藏这张共同约会纪念卡'

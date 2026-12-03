"""A shared, freely decorated outdoor annex; all progress is optional."""
import math
import life

SCENE='yard60'
BOUNDS=[225,185,975,525]
ENTRY=(600,505)
ARRIVAL=(600,455)
GRID=[(x,y) for y in (235,315,395) for x in (340,470,730,860)]
ITEMS={'bed':'花坛','path':'石板小径','fence':'花木围栏','bench':'双人长椅','swing':'双人秋千','lamp':'庭院灯','shell':'贝壳纪念摆件','stone':'圆石纪念摆件'}
SEASONS={'spring':'春日花信','summer':'夏日绿荫','autumn':'秋日暖阳','winter':'冬日静雪'}
SOLID={'bed':24,'fence':23,'bench':20,'swing':24,'lamp':12,'shell':12,'stone':12}
START=[('bed',0),('bed',1),('swing',2),('lamp',3),('path',4),('path',5),('bench',6),('lamp',7)]

def data(w):
    return w.setdefault('yard60',{'revision':0,'season':'spring','pieces':[{'id':i+1,'item':k,'cell':c} for i,(k,c) in enumerate(START)],'next_id':len(START)+1})

def geometry(w):
    return {'bounds':BOUNDS,'circles':[[*GRID[f['cell']],SOLID[f['item']]] for f in data(w)['pieces'] if f['item'] in SOLID]}

def walkable(w,x,y):
    l,t,r,b=BOUNDS
    return l<=x<=r and t<=y<=b and all(math.hypot(x-a,y-b)>rad for a,b,rad in geometry(w)['circles'])

def note(w,p,title,t):
    from homecoming import partner_note
    from exploration import record
    partner_note(w,p,'home',title,t);record(w,'home',title,t,scene=SCENE,player=p['id'])
    return True,title

def seated(p):
    pose=p.get('lifePose') or {}
    return pose.get('scene')==SCENE and pose.get('item') in ('yard_swing','yard_bench')

def handle(r,p,m,t):
    w=r['world'];d=data(w);a=m.get('action');fs=d['pieces'];key=m.get('id')
    if life.scene(p)!=SCENE or life.busy(r) or r.get('bond'):return False,'请先进入小院并结束同行或挑战'
    if t<p.get('yard60_at',0):return False,'请稍后操作'
    p['yard60_at']=t+.18
    f=next((f for f in fs if type(key) is int and f['id']==key),None)
    if a=='leave_seat':
        if not seated(p):return False,'还没有坐下'
        p.pop('lifePose',None);return True,'起身走走'
    if type(m.get('revision')) is not int or m['revision']!=d['revision']:return False,'小院已更新，请重新选择'
    if a=='seat':
        if not f or f['item'] not in ('swing','bench'):return False,'请选择秋千或长椅'
        x,y=GRID[f['cell']]
        if not life.close(p,(x,y),85):return False,'请先走近座位'
        if seated(p):return False,'请先起身'
        people=[q for q in r['players'].values() if q is not p and life.scene(q)==SCENE]
        seats=[(x,y+29)] if life.solo(r) else [(x-23,y+29),(x+23,y+29)]
        for sx,sy in sorted(seats,key=lambda q:math.dist(q,(p['x'],p['y']))):
            if any(math.dist((sx,sy),(q['x'],q['y']))<26 for q in people):continue
            if not all(walkable(w,p['x']+(sx-p['x'])*i/20,p['y']+(sy-p['y'])*i/20) for i in range(21)):continue
            p.update(x=sx,y=sy);life.mark_pose(p,'sit',t,item='yard_'+f['item']);p['lifePose']['yardId']=f['id'];return True,'坐下来看看风景'
        return False,'座位已满或请从正面靠近'
    if a=='season':
        season=m.get('season')
        if not isinstance(season,str) or season not in SEASONS or season==d['season']:return False,'请选择不同景观'
        d['season']=season;title='小院换上'+SEASONS[season]
    elif a in ('place','move','remove'):
        cell=m.get('cell');item=m.get('item')
        if a!='place' and not f:return False,'装饰不存在'
        if a!='place' and any(seated(q) and q['lifePose'].get('yardId')==key for q in r['players'].values()):return False,'请等伙伴离开座位'
        if a=='remove':
            if f.get('flower'):return False,'花坛有花，请先采摘或清理'
            fs.remove(f);title='收起'+ITEMS[f['item']]
        else:
            if a=='move':item=f['item']
            if not isinstance(item,str) or item not in ITEMS or type(cell) is not int or not 0<=cell<len(GRID):return False,'请选择有效装饰和网格'
            if any(g['cell']==cell for g in fs):return False,'位置已经有装饰'
            if a=='place' and item in ('shell','stone'):
                owned=w.get('collection58',{}).get('owned',{})
                if not any(k in owned for k in (('shell','petfind_shell') if item=='shell' else ('petfind_stone','stone'))):return False,'先收藏对应纪念物'
            x,y=GRID[cell]
            if item in SOLID and any(life.scene(q)==SCENE and math.dist((x,y),(q['x'],q['y']))<SOLID[item]+12 for q in r['players'].values()):return False,'这里有人，请换一个位置'
            if a=='place':fs.append({'id':d['next_id'],'item':item,'cell':cell});d['next_id']+=1
            else:f['cell']=cell
            title=('摆放' if a=='place' else '移动')+ITEMS[item]
    elif a in ('plant','harvest','clear'):
        if not f or f['item']!='bed' or not life.close(p,GRID[f['cell']],85):return False,'请先走近有效花坛'
        flower=f.get('flower');g=life.flower_data(w)
        if a=='plant':
            kind=m.get('flower')
            if flower or not isinstance(kind,str) or kind not in life.FLOWERS or kind in life.FLOWER_CROSSES and kind not in g['unlocked']:return False,'请选择空花坛和已解锁品种'
            f['flower']={'kind':kind,'ready':t+life.FLOWER_SECONDS[kind]};title='小院种下'+life.FLOWERS[kind]
        elif a=='clear':
            if not flower:return False,'花坛为空'
            del f['flower'];title='清理小院花坛'
        else:
            if not flower or flower['ready']>t:return False,'花朵尚未开放'
            kind=flower['kind']
            if g['stems'].get(kind,0)>97:return False,'花材库存已满'
            del f['flower'];g['stems'][kind]=g['stems'].get(kind,0)+2
            if kind not in g['discovered']:g['discovered'].append(kind)
            from together59 import complete
            complete(w,p,'flower',t);title='小院采摘'+life.FLOWERS[kind]+' · 2枝'
        p.pop('lifePose',None);life.mark_pose(p,'gather',t,1.3)
        life.flower_note(w,p,title,t);d['revision']+=1;return True,title
    else:return False,'未知小院操作'
    d['revision']+=1;return note(w,p,title,t)

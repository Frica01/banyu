"""Independent shared annex rooms; existing living room stays byte-compatible."""
import math
from collections import deque
import life

ROOMS={'bedroom':'卧室','kitchen60':'厨房'}
DOOR=(600,505)
GATES={'bedroom':((330,490),(600,445)), 'kitchen60':((870,490),(600,445))}
RETURN={'bedroom':(355,505),'kitchen60':(845,505)}
START={'bedroom':[('bed',470,300),('rug',600,385),('lamp',690,285)],'kitchen60':[('table',520,350),('plant',400,280),('rug',620,430)]}


def data(w):
    return w.setdefault('house60',{'revision':0,'rooms':{}})


def room(w,key):
    return w.get('house60',{}).get('rooms',{}).get(key) if isinstance(key,str) else None


def open_room(w,key):
    return key in ROOMS and room(w,key) is not None if isinstance(key,str) else False


def pieces(w,key):
    return (room(w,key) or {}).get('furniture',[])


def geometry(w,key):
    return {'bounds':[315,225,885,525],'circles':[[*life.furniture_position(f),30] for f in pieces(w,key) if f['item']!='rug']}


def walkable(w,key,x,y):
    return open_room(w,key) and 315<=x<=885 and 225<=y<=525 and all(math.hypot(x-a,y-b)>rad for a,b,rad in geometry(w,key)['circles'])


def valid_layout(r,key,new,candidate):
    solid=[life.furniture_position(f) for f in new if f['item']!='rug']
    if any(math.dist(a,b)<65 for i,a in enumerate(solid) for b in solid[i+1:]):return False
    rugs=[life.furniture_position(f) for f in new if f['item']=='rug']
    if any(math.dist(a,b)<65 for i,a in enumerate(rugs) for b in rugs[i+1:]):return False
    protected=[DOOR,(600,445),(575,505),(625,505)]+([(805,240)] if key=='kitchen60' else [])
    if any(math.dist(a,b)<55 for a in solid for b in protected):return False
    people=[(p['x'],p['y']) for p in r['players'].values() if life.scene(p)==key]
    if candidate['item']!='rug' and any(math.dist(life.furniture_position(candidate),q)<35 for q in people):return False
    def free(x,y):return 315<=x<=885 and 225<=y<=525 and all(math.hypot(x-a,y-b)>30 for a,b in solid)
    seen={DOOR};queue=deque([DOOR])
    while queue:
        x,y=queue.popleft()
        for dx,dy in ((10,0),(-10,0),(0,10),(0,-10)):
            q=(x+dx,y+dy)
            if q not in seen and free(*q) and free(x+dx/2,y+dy/2):seen.add(q);queue.append(q)
    return all(any(math.dist(pt,q)<=15 and all(free(pt[0]+(q[0]-pt[0])*i/5,pt[1]+(q[1]-pt[1])*i/5) for i in range(6)) for q in seen) for pt in people) and all(any(math.dist(pt,q)<=30 for q in seen) for pt in protected)


def changed(w,p,title,t):
    from homecoming import partner_note
    from exploration import record
    partner_note(w,p,'home',title,t);record(w,'home',title,t,scene=life.scene(p),player=p['id'])
    return True,title


def handle(r,p,m,t):
    w=r['world'];d=data(w);key=m.get('room');a=m.get('action');src=life.scene(p)
    if not isinstance(key,str) or key not in ROOMS:return False,'未知房间'
    if life.busy(r) or r.get('bond'):return False,'请先结束同行或挑战'
    if t<p.get('house60_at',0):return False,'请稍后再操作'
    p['house60_at']=t+.2
    if a=='expand':
        if src!='interior':return False,'请先进入共同客厅'
        if type(m.get('revision')) is not int or m['revision']!=d['revision']:return False,'住宅已更新，请重新选择'
        if open_room(w,key):return False,'房间已经建好'
        if key=='kitchen60' and not open_room(w,'bedroom'):return False,'请先布置我们的卧室（无需付费）'
        d['rooms'][key]={'theme':'rose' if key=='bedroom' else 'sage','revision':0,'starter':[], 'furniture':[{'slot':i,'item':item,'pos':[x,y],'starter':True} for i,(item,x,y) in enumerate(START[key])]}
        d['revision']+=1;return changed(w,p,'扩建了共同'+ROOMS[key],t)
    q=room(w,key)
    if q is None or src!=key:return False,'请先进入对应房间'
    fs=q['furniture'];slot=m.get('slot');f=next((v for v in fs if type(slot) is int and v['slot']==slot),None)
    if a=='use':
        if not f or not life.close(p,life.furniture_position(f),100):return False,'请靠近家具'
        result=life.furniture_pose(r,p,f,t)
        return not result.startswith(('请','座位')),result
    if type(m.get('revision')) is not int or m['revision']!=q['revision']:return False,'房间已更新，请重新选择'
    if a=='theme':
        theme=m.get('theme')
        if not isinstance(theme,str) or theme not in life.THEMES53 or theme==q['theme']:return False,'请选择不同的有效主题'
        q['theme']=theme;title='更换主题 · '+life.THEMES53[theme]
    elif a=='store':
        if not f:return False,'家具不存在'
        if f.get('supper60'):return False,'请先收拾餐桌上的料理'
        fs.remove(f);name,cost,mat=life.FURNITURE[f['item']]
        if f.get('starter'):q['starter'].append(f['item'])
        else:w['coins']+=cost;w['materials']+=mat
        title='收起'+name
    elif a in ('place','move'):
        x,y=m.get('x'),m.get('y')
        if type(x) is not int or type(y) is not int or x%10 or y%10 or not (350<=x<=850 and 260<=y<=450):return False,'请选择有效网格'
        if a=='move':
            if not f or life.furniture_position(f)==(x,y):return False,'请选择家具的新位置'
            candidate={**f,'pos':[x,y]};new=[candidate if v is f else v for v in fs]
        else:
            item=m.get('item');starter=m.get('starter') is True
            if not isinstance(item,str) or item not in life.FURNITURE:return False,'未知家具'
            if len(fs)>=15:return False,'房间最多15件家具'
            name,cost,mat=life.FURNITURE[item]
            if starter and item not in q['starter']:return False,'没有该免费家具'
            if not starter and (w['coins']<cost or w['materials']<mat):return False,f'需要{cost}金币、{mat}材料'
            candidate={'slot':next(i for i in range(15) if not any(v['slot']==i for v in fs)),'item':item,'pos':[x,y]}
            if starter:candidate['starter']=True
            new=fs+[candidate]
        if not valid_layout(r,key,new,candidate):return False,'请留出通道、房门、厨房及伙伴位置'
        if a=='move':f['pos']=[x,y];title='移动'+life.FURNITURE[f['item']][0]
        else:
            if starter:q['starter'].remove(item)
            else:w['coins']-=cost;w['materials']-=mat
            fs.append(candidate);title='布置'+name
    else:return False,'未知住宅操作'
    if a in ('store','move'):
        for other in r['players'].values():
            if life.scene(other)==key and (other.get('lifePose') or {}).get('slot')==slot:other.pop('lifePose',None)
    q['revision']+=1
    return changed(w,p,ROOMS[key]+' · '+title,t)

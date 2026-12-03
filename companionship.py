"""Consent-based, collision-safe social actions. Runtime state is never persisted."""
import math
import atmosphere, exploration, life

MODES={'hand','hug','dance','pat','cuddle','goodnight'}
CLOSE_MODES={'hug','cuddle','goodnight'}
SCENES={'home','interior','town','forest','mountain','island','cave','bedroom','kitchen60','yard60','coastfarm','bamboo','lostruins','hiddenbay'}
NAMES={'hand':'牵手同行','hug':'拥抱','dance':'双人共舞','pat':'摸摸头','cuddle':'温柔依偎','goodnight':'晚安拥抱'}
DURATION={'hug':4.0,'dance':8.0,'pat':4.0,'cuddle':12.0,'goodnight':6.0}

def mode_allowed(mode,scene):
    return mode in MODES and scene in SCENES and (mode!='goodnight' or scene=='bedroom')

def available(r,p,q):
    return (life.scene(p)==life.scene(q) and life.scene(p) in SCENES
            and math.hypot(p['x']-q['x'],p['y']-q['y'])<=85
            and not any(r.get(k) for k in ('combat','party','race','activity')))

def segment(r,scene,a,b,home_valid):
    n=max(1,math.ceil(math.dist(a,b)/5))
    return all((scene=='home' or 175<=x<=1025 and 145<=y<=555) and atmosphere.valid(r,scene,x,y,home_valid) for i in range(n+1) for x,y in [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n)])

def start(r,leader,mode,t,home_valid):
    people=list(r['players'].values());a=next((p for p in people if p['id']==leader),None);b=next((p for p in people if p['id']!=leader),None)
    if not a or not b or not available(r,a,b):return '请两人靠近并结束当前挑战'
    if not mode_allowed(mode,life.scene(a)):return '晚安拥抱请在卧室进行'
    if r.get('bond') or r.get('date57'):return '请先结束当前互动'
    scene=life.scene(a);center=((a['x']+b['x'])/2,(a['y']+b['y'])/2);gap=42 if mode in ('hand','pat') else 36
    # Try both sides and nearby axes, never move through an obstacle.
    choices=[]
    for dx,dy in [(gap,0),(-gap,0),(0,gap),(0,-gap)]:
        pa=(center[0]-dx/2,center[1]-dy/2);pb=(center[0]+dx/2,center[1]+dy/2)
        if segment(r,scene,(a['x'],a['y']),pa,home_valid) and segment(r,scene,(b['x'],b['y']),pb,home_valid):
            if mode=='dance' and not all(atmosphere.valid(r,scene,center[0]+math.cos(i*math.pi/16)*32,center[1]+math.sin(i*math.pi/16)*32,home_valid) for i in range(32)):continue
            if mode in CLOSE_MODES and not all(segment(r,scene,pos,(center[0]+(pos[0]-center[0])*.72,center[1]+(pos[1]-center[1])*.72),home_valid) for pos in (pa,pb)):continue
            choices.append((math.dist((a['x'],a['y']),pa)+math.dist((b['x'],b['y']),pb),pa,pb))
    if not choices:return '这里空间不足，请到开阔处互动'
    _,pa,pb=min(choices,key=lambda x:x[0]);a.update(x=pa[0],y=pa[1]);b.update(x=pb[0],y=pb[1]);a.pop('scenic',None);b.pop('scenic',None);a.pop('lifePose',None);b.pop('lifePose',None)
    r['bond']={'mode':mode,'leader':leader,'scene':scene,'started':t,'until':t+DURATION[mode] if mode in DURATION else None,'offset':[pb[0]-pa[0],pb[1]-pa[1]],'center':list(center),'distance':0,'remembered':False,'poseVersion':1}
    return None

def pair(r):
    bond=r.get('bond') or {};a=next((p for p in r['players'].values() if p['id']==bond.get('leader')),None);b=next((p for p in r['players'].values() if p['id']!=bond.get('leader')),None)
    return bond,a,b

BIKE_SCENES={'home','town','forest','mountain'}
BIKE_COLORS=('mint','rose','cream','ocean')

def bike_start(r,p,t,home_valid):
    solo=life.solo(r);people=list(r['players'].values());scene=life.scene(p)
    if scene not in BIKE_SCENES or len(people)!=(1 if solo else 2) or not any(q is p for q in people) or blocked_bike(r):return '请在开阔的陆地结束其他活动后骑行'
    if not segment(r,scene,(p['x'],p['y']),(p['x'],p['y']),home_valid):return '请到可通行道路骑行'
    q=next((q for q in people if q is not p),None);offset=0
    if q:
        if not available(r,p,q):return '请靠近伙伴'
        choices=[dx for dx in (44,-44) if segment(r,scene,(q['x'],q['y']),(p['x']+dx,p['y']),home_valid) and segment(r,scene,(p['x'],p['y']),(p['x']+dx,p['y']),home_valid)]
        if not choices:return '请在开阔处上车'
        offset=min(choices,key=lambda dx:math.dist((q['x'],q['y']),(p['x']+dx,p['y'])));q.update(x=p['x']+offset,y=p['y'])
    for a in people:a.pop('lifePose',None);a.pop('scenic',None);a['fishUntil']=0
    r['bond']={'mode':'ride','leader':p['id'],'scene':scene,'solo':solo,'offset':offset,'started':t,'distance':0,'remembered':False}
    return None

def blocked_bike(r):return any(r.get(k) for k in ('combat','party','race','activity','date57','bond'))

def bike_people(r):
    b=r.get('bond') or {};people=list(r['players'].values());a=next((q for q in people if q['id']==b.get('leader')),None)
    if b.get('mode')!='ride' or not a or len(people)!=(1 if b.get('solo') else 2) or bool(b.get('solo'))!=life.solo(r) or any(life.scene(q)!=b.get('scene') or q.get('lifePose') or q.get('scenic') for q in people) or any(r.get(k) for k in ('combat','party','race','activity','date57')):return None
    return a,people

def bike_move(r,p,dx,dy,dt,home_valid):
    b=r['bond'];valid=bike_people(r)
    if not valid:r['bond']=None;return True
    a,people=valid
    if p is not a or not (dx or dy):return True
    n=max(1,math.hypot(dx,dy));x,y=dx/n*270*dt,dy/n*270*dt;old=(a['x'],a['y']);scene=b['scene']
    for sx,sy in ((x,0),(0,y)):
        if all(segment(r,scene,(q['x'],q['y']),(q['x']+sx,q['y']+sy),home_valid) for q in people):
            for q in people:q['x']+=sx;q['y']+=sy
    distance=math.dist(old,(a['x'],a['y']));b['distance']+=distance
    if distance>.1:
        for q in people:q['facing']=[(a['x']-old[0])/distance,(a['y']-old[1])/distance]
    return True

def bike_action(r,p,m):
    action=m.get('action');b=r.get('bond') or {}
    if action=='ride_style':
        color=m.get('color');basket=m.get('basket')
        if not isinstance(color,str) or color not in BIKE_COLORS or type(basket) is not bool:return '未知自行车装饰'
        if life.busy(r) or (b and (b.get('mode')!='ride' or b.get('leader')!=p['id'])):return '请结束活动或由骑行者调整外观'
        r['world']['bike64']={'color':color,'basket':basket};return '自行车外观已保存'
    valid=bike_people(r)
    if not valid or b.get('solo') or b['leader']!=p['id']:return '仅当前骑行者可以交接控制权'
    q=next(q for q in valid[1] if q is not p);b['leader']=q['id'];b['offset']=-b['offset'];return '已交给伙伴骑行'

def move(r,p,dx,dy,dt,home_valid):
    """Return True if a hand step was handled atomically; either partner may release."""
    if (r.get('bond') or {}).get('mode')=='ride':return bike_move(r,p,dx,dy,dt,home_valid)
    bond,a,b=pair(r)
    if bond.get('mode') not in MODES or 'scene' not in bond:return False
    if not a or not b or life.scene(a)!=life.scene(b) or life.scene(a)!=bond['scene']:
        r['bond']=None;return False
    if not (dx or dy):return True
    if bond['mode']!='hand' or p is b:
        r['bond']=None;return False
    n=max(1,math.hypot(dx,dy));x,y=dx/n*175*dt,dy/n*175*dt;scene=bond['scene'];old=(a['x'],a['y'])
    for sx,sy in [(x,0),(0,y)]:
        if all(segment(r,scene,(q['x'],q['y']),(q['x']+sx,q['y']+sy),home_valid) for q in (a,b)):
            for q in (a,b):q['x']+=sx;q['y']+=sy
    bond['distance']+=math.dist(old,(a['x'],a['y']))
    if math.dist(old,(a['x'],a['y']))>.1:
        for q in (a,b):q['facing']=[dx/n,dy/n]
    return True

def remember(r,bond,t):
    # A real-time cooldown, independent of the accelerated game day. No resources awarded.
    key=bond['scene']+':'+bond['mode'];last=r['world'].setdefault('companionship_last',{})
    if key in last and t-last[key]<300:return False
    last[key]=t;exploration.record(r['world'],'companion','一起'+NAMES[bond['mode']],t,scene=bond['scene']);return True

def tick(r,t,home_valid):
    bond,a,b=pair(r);mode=bond.get('mode')
    if mode=='ride':
        if not bike_people(r):r['bond']=None;return True
        if not bond['remembered'] and bond['distance']>=180 and t-bond['started']>=5:
            bond['remembered']=True;key=bond['scene']+':ride';last=r['world'].setdefault('companionship_last',{})
            if key in last and t-last[key]<300:return False
            last[key]=t;exploration.record(r['world'],'companion','独自骑行' if bond['solo'] else '一起骑行',t,scene=bond['scene']);return True
        return False
    if mode not in MODES or 'started' not in bond:return False
    if not a or not b or any(life.scene(q)!=bond['scene'] for q in (a,b)) or any(r.get(k) for k in ('combat','party','race','activity')):
        r['bond']=None;return False
    if mode=='hand':
        if not bond['remembered'] and bond['distance']>=100 and t-bond['started']>=3:
            bond['remembered']=True;return remember(r,bond,t)
        return False
    if mode=='pat' and not all(segment(r,bond['scene'],(q['x'],q['y']),(q['x'],q['y']),home_valid) for q in (a,b)):
        r['bond']=None;return False
    if mode in CLOSE_MODES:
        # Shared choreography: approach, hold, release. No client-owned positions.
        phase=max(0,min(1,(t-bond['started'])/DURATION[mode]))
        edge=min(.22,1.1/DURATION[mode]);f=min(1,phase/edge,(1-phase)/edge);f=f*f*(3-2*f)
        cx,cy=bond['center'];ox,oy=bond['offset'];scale=1-.28*f
        dest=[(cx-ox*scale/2,cy-oy*scale/2),(cx+ox*scale/2,cy+oy*scale/2)]
        if not all(segment(r,bond['scene'],(q['x'],q['y']),pos,home_valid) for q,pos in zip((a,b),dest)):
            r['bond']=None;return False
        for q,pos in zip((a,b),dest):q.update(x=pos[0],y=pos[1])
    if t>=bond['until']:
        r['bond']=None;return remember(r,bond,t)
    if mode=='dance':
        cx,cy=bond['center'];ox,oy=bond['offset'];phase=min(1,(t-bond['started'])/DURATION['dance']);theta=math.sin(phase*math.pi*4)*.65
        vx=(ox*math.cos(theta)-oy*math.sin(theta))/2;vy=(ox*math.sin(theta)+oy*math.cos(theta))/2
        dest=[(cx-vx,cy-vy),(cx+vx,cy+vy)]
        if all(segment(r,bond['scene'],(q['x'],q['y']),pos,home_valid) for q,pos in zip((a,b),dest)):
            for q,pos in zip((a,b),dest):q.update(x=pos[0],y=pos[1])
        else:r['bond']=None
    return False

# Durable, symbolic correspondence. Two room slots own the mailbox, not transient sockets.
GIFTS={'flower':'一束花','shell':'海边贝壳','star':'一颗星星'}

def mail(r,p,m,t):
    if life.solo(r):return '个人小岛请使用时光信箱'
    import secrets
    if life.busy(r):return '请先结束当前挑战或邀请'
    w=r['world'];a=m.get('action');slot=p['id'];box=w.setdefault('mail42',[])
    if a=='read':
        key=m.get('id');item=next((v for v in box if v['id']==key and v['to']==slot),None)
        if not item:return '没有这封来信'
        if item['read']:return None
        item['read']=True;return '已阅读来信'
    if a!='send':return '未知信箱操作'
    if t<p.get('mail_at',0):return '请稍后再寄出'
    text=m.get('text','');gift=m.get('gift','')
    if not isinstance(text,str) or not isinstance(gift,str) or (gift and gift not in GIFTS):return '无效信件'
    text=text.strip()
    if len(text)>160 or not (text or gift):return '请输入1–160字留言或选择礼物'
    if len(box)>=60:
        old=next((v for v in box if v['read']),None)
        if not old:return '信箱已满，请伙伴先阅读来信'
        box.remove(old)
    p['mail_at']=t+2;box.append({'id':secrets.token_hex(8),'from':slot,'to':1-slot,'name':p['name'],'text':text,'gift':gift,'at':int(t),'read':False})
    from homecoming import partner_note
    partner_note(w,p,'mail','信箱收到一份来自伙伴的心意',t)
    return '心意已寄出，伙伴离线也可以收到'

# Shared keepsakes are separate from the rolling automatic travel journal.
MEMORY_LIMITS={'notes':60,'dates':12,'wishes':30}
MOODS={'happy':'开心','miss':'想你','tired':'有点累','quiet':'想安静待一会儿','excited':'期待一起玩'}

def memory_data(w):
    d=w.setdefault('memory47',{})
    for key in MEMORY_LIMITS:d.setdefault(key,[])
    d.setdefault('moods',{})
    return d

def memory_text(value,limit,required=True):
    if not isinstance(value,str):return None
    value=value.strip()
    return value if len(value)<=limit and (value or not required) else None

def memory(r,p,m,t):
    """All writes are authorized by room slot; no client-provided author or reward."""
    from datetime import date
    import secrets
    if life.busy(r):return '请先结束当前挑战或邀请'
    slot=p['id'];w=r['world'];d=memory_data(w);a=m.get('action');kind=m.get('kind')
    if a=='mood':
        mood=m.get('mood');text=memory_text(m.get('text',''),80,False)
        if not isinstance(mood,str) or mood not in MOODS or text is None:return '无效心情'
        d['moods'][str(slot)]={'mood':mood,'text':text,'at':int(t)};return '已留下心情'
    if a=='clear_mood':
        d['moods'].pop(str(slot),None);return '已清除自己的心情'
    if not isinstance(kind,str) or kind not in MEMORY_LIMITS:return '未知纪念册分类'
    items=d[kind]
    if a in ('add','pin'):
        if len(items)>=MEMORY_LIMITS[kind]:return '此分类已满，请先整理旧记录'
        if a=='pin':
            if kind!='notes':return '只能收藏旅行记录到纪念册'
            source=m.get('source')
            if not isinstance(source,dict):return '无效旅行记录'
            entry=next((v for v in exploration.data(w)['journal'] if v==source),None)
            if entry is None:return '这条旅行记录已不存在'
            if any(v.get('source')==entry for v in items):return '这段回忆已收藏'
            title=entry['title'];text='';extra={'source':dict(entry)}
        else:
            title=memory_text(m.get('title'),40);text=memory_text(m.get('text',''),160,False);extra={}
            if title is None or text is None:return '标题需要1–40字，内容最多160字'
            if kind=='dates':
                value=m.get('date')
                try:
                    if not isinstance(value,str) or len(value)!=10 or date.fromisoformat(value).isoformat()!=value:raise ValueError
                except ValueError:return '请选择有效的纪念日期'
                extra['date']=value
        items.append(dict(id=secrets.token_hex(8),by=slot,title=title,text=text,at=int(t),hearts=[],**extra,**({'done':[]} if kind=='wishes' else {})))
        return '已收藏这段旅行回忆' if a=='pin' else '已写入共同纪念册'
    key=m.get('id');item=next((v for v in items if v['id']==key),None)
    if item is None:return '这条记录已不存在'
    if a=='heart':
        desired=m.get('value')
        if type(desired) is not bool:return '无效心意操作'
        if desired==(slot in item['hearts']):return None
        if desired:item['hearts'].append(slot)
        else:item['hearts'].remove(slot)
        return '已更新心意'
    if a=='wish':
        if kind!='wishes':return '这不是愿望'
        if item.get('completed'):return '这个愿望已经共同实现'
        desired=m.get('value')
        if type(desired) is not bool:return '无效愿望操作'
        if desired==(slot in item['done']):return None
        if not desired:item['done'].remove(slot);return '已撤回自己的确认'
        item['done'].append(slot)
        if len(item['done'])==2:
            item['completed']=int(t);exploration.record(w,'wish','共同实现愿望：'+item['title'],t)
            return '两人共同实现了愿望！'
        return '已确认，等待伙伴的心意'
    if a not in ('edit','remove'):return '未知纪念册操作'
    if item['by']!=slot:return '只能编辑或删除自己创建的记录'
    if a=='remove':items.remove(item);return '已移除这条记录'
    if item.get('completed'):return '已实现的愿望保留原内容'
    title=memory_text(m.get('title'),40);text=memory_text(m.get('text',''),160,False)
    if title is None or text is None:return '标题需要1–40字，内容最多160字'
    if kind=='dates':
        from datetime import date
        value=m.get('date')
        try:
            if not isinstance(value,str) or len(value)!=10 or date.fromisoformat(value).isoformat()!=value:raise ValueError
        except ValueError:return '请选择有效的纪念日期'
        item['date']=value
    item.update(title=title,text=text,edited=int(t));item['hearts']=[]
    if kind=='wishes':item['done']=[]
    return '已更新纪念册记录'

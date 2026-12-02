"""Opt-in shared intentions and a two-author note board; no rewards or expiry."""
import life, homecoming

PLANS={'flower':'采一朵盛开的花','pet':'陪小伙伴玩一会儿','date':'留下一张约会纪念卡','discover':'发现一个自然小物或居民故事'}
LIMIT=24

def data(w):
    d=w.setdefault('together59',{})
    d.setdefault('cards',{});d.setdefault('history',[])
    for slot in ('0','1'):
        d['cards'].setdefault(slot,{'note':'','plan':None,'revision':0,'name':'','at':None})
    return d

def complete(w,p,kind,t):
    """Called exclusively after a successful server-side action, under room lock."""
    if w.get('mode')=='solo' or 'together59' not in w:return False
    d=data(w);done=False
    for slot,c in d['cards'].items():
        if c['plan']!=kind:continue
        entry={'kind':kind,'by':p['id'],'name':p['name'],'for':int(slot),'at':int(t)}
        d['history'].append(entry);del d['history'][:-LIMIT]
        c['plan']=None;c['revision']+=1;done=True
        if int(slot)!=p['id']:homecoming.note(w,[int(slot)],'together','伙伴完成了你们的小约定：'+PLANS[kind],t)
    return done

def handle(r,p,m,t):
    if life.solo(r):return False,'个人小岛没有双人小约定'
    if life.busy(r) or r.get('bond'):return False,'请先结束当前互动'
    if t<p.get('together59_at',0):return False,'请稍后再试'
    p['together59_at']=t+.25
    d=data(r['world']);c=d['cards'][str(p['id'])];a=m.get('action')
    if type(m.get('revision')) is not int or m['revision']!=c['revision']:return False,'小卡片已更新，请重新确认'
    if a=='note':
        value=m.get('text')
        if not isinstance(value,str) or len(value.strip())>100:return False,'留言最多100字'
        value=value.strip()
        if value==c['note']:return False,'留言没有变化'
        c['note']=value;title='伙伴更新了共同留言' if value else '伙伴收起了共同留言'
    elif a=='plan':
        value=m.get('kind')
        if value is not None and (not isinstance(value,str) or value not in PLANS):return False,'未知小约定'
        if value==c['plan']:return False,'小约定没有变化'
        c['plan']=value;title='伙伴留下了小约定：'+PLANS[value] if value else '伙伴收起了小约定'
    else:return False,'未知陪伴操作'
    c.update(revision=c['revision']+1,name=p['name'],at=int(t));homecoming.partner_note(r['world'],p,'together',title,t)
    return True,title

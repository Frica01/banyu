"""Private, persistent homecoming inbox. No rewards or login streaks."""
import secrets

POINT=(650,505)
LIMIT=80
KEEPSAKES=60


def data(w):
    d=w.setdefault('home56',{})
    for key,value in {'pending':{'0':[],'1':[]},'seen':[], 'gifts':{},'keepsakes':{'0':[],'1':[]}}.items():
        d.setdefault(key,value)
    return d


def note(w,slots,kind,title,t):
    d=data(w)
    item={'id':secrets.token_hex(8),'kind':kind,'title':title,'at':t}
    for slot in slots:
        q=d['pending'].setdefault(str(slot),[])
        q.append(dict(item));del q[:-LIMIT]


def partner_note(w,p,kind,title,t):
    if w.get('mode')!='solo':note(w,[1-p['id']],kind,title,t)


def sync(w,t):
    """Observe actual timer completions once, including after process restart.
    Called before mutations so the other player can see a bloom even after harvest.
    Only active timers need deduplication; no time-based reward is issued.
    """
    import life,exploration
    active=[]
    home=w.get('home44',{})
    for i,f in home.get('flowers',{}).items():
        if f.get('kind') in life.FLOWERS and isinstance(f.get('ready'),(int,float)):
            active.append((f"flower:{i}:{f['kind']}:{f['ready']}",f['ready'],'flower',life.FLOWERS[f['kind']]+'开花了'))
    for piece in w.get('yard60',{}).get('pieces',[]):
        f=piece.get('flower') or {}
        if f.get('kind') in life.FLOWERS and isinstance(f.get('ready'),(int,float)):
            active.append((f"yard:{piece['id']}:{f['kind']}:{f['ready']}",f['ready'],'flower','小院的'+life.FLOWERS[f['kind']]+'开花了'))
    tree=home.get('tree',{})
    if tree.get('planted_at') is not None:
        active.append((f"tree:{tree['planted_at']}",tree['planted_at']+life.TREE_SECONDS-60*len(tree.get('watered_by',[])),'flower','共同纪念树长成了'))
    pet=w.get('exploration',{}).get('pet54',{}).get('search')
    if pet and pet.get('kind') in exploration.PET_FINDS:
        active.append((f"pet:{pet['ready']}:{pet['kind']}",pet['ready'],'pet','小伙伴找到了'+exploration.PET_FINDS[pet['kind']]))
    d=data(w);old=set(d['seen']);seen=set()
    for key,ready,kind,title in active:
        if ready<=t:
            seen.add(key)
            if key not in old:note(w,[0] if w.get('mode')=='solo' else [0,1],kind,title,ready)
    if seen!=old:d['seen']=sorted(seen);return True
    return False


def snapshot(w,slot):
    if slot not in (0,1):return None
    d=w.get('home56',{});key=str(slot);g=d.get('gifts',{}).get(key)
    return {'pending':d.get('pending',{}).get(key,[]),
            'gift':{'id':g['id'],'at':g['at']} if g else None,
            'outgoing':str(1-slot) in d.get('gifts',{}),
            'keepsakes':d.get('keepsakes',{}).get(key,[])}


def handle(r,p,m,t):
    import life
    w=r['world'];slot=p['id'];key=str(slot);other=str(1-slot);d=data(w);action=m.get('action')
    if action=='ack':
        ids=m.get('ids')
        if not isinstance(ids,list) or len(ids)>LIMIT or any(not isinstance(i,str) or len(i)!=16 for i in ids):return False,'无效回顾记录'
        wanted=set(ids);old=d['pending'][key];d['pending'][key]=[v for v in old if v['id'] not in wanted]
        return len(old)!=len(d['pending'][key]),''
    if life.solo(r):return False,'个人小岛没有伙伴心意角，可使用时光信箱'
    if life.busy(r) or r.get('bond'):return False,'请先结束当前互动或挑战'
    if life.scene(p)!='interior' or not life.close(p,POINT,85):return False,'请回到小屋入口附近的心意角'
    if action=='leave':
        if other in d['gifts']:return False,'伙伴还有一份尚未打开的惊喜'
        kind=m.get('kind');text=m.get('text','')
        if not isinstance(kind,str) or not isinstance(text,str) or len(text.strip())>120:return False,'心意卡最多120字'
        text=text.strip()
        if kind=='note':
            if not text:return False,'写下一句想说的话吧'
        elif kind in life.FLOWERS:
            bouquets=life.flower_data(w)['bouquets']
            if bouquets.get(kind,0)<1:return False,'请先制作这种花束'
            bouquets[kind]-=1
        else:return False,'请选择心意卡或花束'
        g={'id':secrets.token_hex(8),'kind':kind,'text':text,'at':t,'from':slot,'name':p['name']}
        d['gifts'][other]=g;partner_note(w,p,'gift','伙伴在小屋留下了一份惊喜',t)
        return True,'心意已经放好，等伙伴回来打开'
    if action=='open':
        g=d['gifts'].get(key)
        if not g or m.get('id')!=g['id']:return False,'这里没有这份待打开的心意'
        del d['gifts'][key];q=d['keepsakes'][key];q.append(g);del q[:-KEEPSAKES]
        partner_note(w,p,'gift','伙伴打开了你留下的心意',t)
        return True,'打开了伙伴留下的心意'
    return False,'未知心意操作'

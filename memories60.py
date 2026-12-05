"""A7 persistent shared memories and private future letters. No rewards or fake events.
Full contents are fetched only on request; never include this object in state broadcasts.
"""
from copy import deepcopy
from datetime import datetime, timezone
import secrets
import life

LIMIT=5000
ALBUM_LIMIT=120
LETTER_LIMIT=100 # per sender, no eviction
PAGE=20
GROUPS={'all':None,'home':{'home','companion','scenic','wish','daily'},'travel':{'date','island','treasure','trail','fish','discovery','wildlife','event','quest','combat','party','collection'},'pet':{'pet'}}
COVERS=('rose','sea','wood')
# SOUL III: explicit evidence at write time; never infer a season for old entries.
ISLAND_SEASONS=('spring','summer','autumn','winter')
SEASON_FILTERS=('all',*ISLAND_SEASONS,'unknown')

def island_season(at):
    from atmosphere import DAY, season_for_day
    return season_for_day(int(at)//DAY)

def memory_season(entry):
    value=entry['source'].get('islandSeason')
    return value if value in ISLAND_SEASONS else 'unknown'

def year(at):return datetime.fromtimestamp(at,timezone.utc).year

def _append(w,d,source,card=None):
    if len(d['timeline'])>=LIMIT:
        d['full']=True;return None
    e={'id':d['next'],'source':deepcopy(source)};d['next']+=1
    if card:e['card']=deepcopy(card)
    d['timeline'].append(e);d['revision']+=1
    return e

def data(w):
    if 'memories60' in w:return w['memories60']
    d=w['memories60']={'revision':0,'next':1,'timeline':[],'album':[],'letters':[],'cover':'rose','full':False}
    cards={c['id']:c for c in w.get('dates57',{}).get('album',[])};seen=set()
    sources=[]
    for v in w.get('exploration',{}).get('journal',[]):
        card=cards.get(v.get('date_id'));sources.append((v,card))
        if card:seen.add(card['id'])
    for k,c in cards.items():
        if k not in seen:sources.append(({'kind':'date','title':c['title'],'at':c['at'],'date_id':k},c))
    for v,c in sorted(sources,key=lambda pair:pair[0]['at']):
        # A date card explicitly stamped when saved is evidence, not a reconstruction.
        if c and c.get('islandSeason') in ISLAND_SEASONS and 'islandSeason' not in v:
            v={**v,'islandSeason':c['islandSeason']}
        _append(w,d,v,c)
    return d

def record(w,source):
    d=data(w);card=next((c for c in w.get('dates57',{}).get('album',[]) if c['id']==source.get('date_id')),None)
    # On the very first write the date card may have already been added before the journal hook.
    if card and any(e['source'].get('date_id')==card['id'] for e in d['timeline']):return
    _append(w,d,{**source,'islandSeason':island_season(source['at'])},card)

def summary(w):
    d=data(w);return {'revision':d['revision'],'count':len(d['timeline']),'albumCount':len(d['album']),'limit':LIMIT,'full':d['full']}

def view(w,slot,m,t):
    d=data(w);tab=m.get('tab','timeline');page=m.get('page',0)
    if type(page) is not int or not 0<=page<=LIMIT//PAGE:return None
    result={'tab':tab,'page':page,'cover':d['cover'],**summary(w)}
    if tab in ('timeline','album'):
        group=m.get('group','all');y=m.get('year',0);season=m.get('season','all')
        if not isinstance(season,str) or season not in SEASON_FILTERS:return None
        if not isinstance(group,str) or group not in GROUPS or type(y) is not int or not (y==0 or 1900<=y<=9999):return None
        entries=d['timeline'] if tab=='timeline' else d['album'];kinds=GROUPS[group]
        result['years']=sorted({year(e['source']['at']) for e in entries},reverse=True)
        filtered=[e for e in reversed(entries) if (not kinds or e['source']['kind'] in kinds) and (not y or year(e['source']['at'])==y) and (season=='all' or memory_season(e)==season)]
        result['season']=season
        result['total']=len(filtered);result['items']=deepcopy(filtered[page*PAGE:(page+1)*PAGE]);result['pinned']=[e['id'] for e in d['album']]
    elif tab=='letters':
        if slot not in (0,1):return None
        entries=[]
        for v in reversed(d['letters']):
            own=v['by']==slot;ready=t>=v['open_at'];item={k:v[k] for k in ('id','by','name','at','open_at','opened')}
            item['ready']=ready
            if (own and w.get('mode')!='solo') or (ready and v['opened']):item.update(title=v['title'],text=v['text'])
            entries.append(item)
        result['total']=len(entries);result['items']=entries[page*PAGE:(page+1)*PAGE]
    elif tab=='review':
        y=m.get('year',year(t))
        if type(y) is not int or not 1900<=y<=9999:return None
        result['years']=sorted({year(e['source']['at']) for e in d['timeline']}|{year(t)},reverse=True)
        entries=[e for e in d['timeline'] if year(e['source']['at'])==y];counts={};season_counts={}
        for e in entries:
            k=e['source']['kind'];counts[k]=counts.get(k,0)+1
            season=memory_season(e);season_counts[season]=season_counts.get(season,0)+1
        result.update(total=len(entries),counts=counts,seasonCounts=season_counts,items=deepcopy(entries[:1]+entries[-1:] if len(entries)>1 else entries),year=y)
    else:return None
    return result

def text(value,n,required=True):
    if not isinstance(value,str):return None
    value=value.strip();return value if len(value)<=n and (value or not required) else None

def handle(r,p,m,t):
    w=r['world'];d=data(w);a=m.get('action');slot=p['id']
    if slot not in (0,1) or life.busy(r) and a!='open':return False,'请先结束当前互动或挑战'
    if a=='moment':
        title=text(m.get('title'),40);body=text(m.get('text',''),500,False)
        if title is None or body is None:return False,'标题1–40字，正文最多500字'
        if len(d['timeline'])>=LIMIT:return False,'时间轴已满，请保留存档并整理自己的手写记录'
        s=life.scene(p);actors=[q for q in r['players'].values() if life.scene(q)==s]
        from atmosphere import clock
        c=clock(t)
        source={'kind':'daily','title':title,'text':body,'at':int(t),'player':slot,'name':p['name'],'scene':s,'phase':c['phase'],'weather':c['weather'],'islandSeason':island_season(t),'present':[{'id':q['id'],'name':q['name']} for q in actors]}
        if s in ('interior','bedroom','kitchen60','yard60'):
            import house60
            source['home']={'living':len(w.get('interior',[])),'rooms':{k:len(v.get('furniture',[])) for k,v in house60.data(w)['rooms'].items()},'yard':len(w.get('yard60',{}).get('pieces',[]))}
        _append(w,d,source);return True,'已留下这一刻'
    if a in ('pin','unpin','remove'):
        key=m.get('id')
        if type(key) is not int:return False,'无效纪念编号'
        entry=next((v for v in d['timeline'] if v['id']==key),None);pinned=next((v for v in d['album'] if v['id']==key),None)
        if a=='pin':
            if not entry or pinned or len(d['album'])>=ALBUM_LIMIT:return False,'记录不存在、已收藏或纪念册已满'
            d['album'].append(deepcopy(entry))
        elif a=='unpin':
            if not pinned:return False,'纪念册没有这条记录'
            d['album'].remove(pinned)
        else:
            if not entry or entry['source'].get('kind')!='daily' or entry['source'].get('player')!=slot or m.get('confirm') is not True:return False,'只能确认删除自己写下的日常'
            d['timeline'].remove(entry)
            if pinned:d['album'].remove(pinned)
            d['full']=False
    elif a=='cover':
        value=m.get('value')
        if value not in COVERS:return False,'请选择封面'
        d['cover']=value
    elif a=='letter':
        title=text(m.get('title'),40);body=text(m.get('text'),500);at=m.get('open_at')
        if title is None or body is None or type(at) is not int or not t<at<=t+3660*86400:return False,'请填写标题、正文和未来十年内的开启时间'
        if sum(v['by']==slot for v in d['letters'])>=LETTER_LIMIT:return False,'自己的时光信箱已满'
        d['letters'].append({'id':secrets.token_hex(12),'by':slot,'name':p['name'],'at':int(t),'open_at':at,'title':title,'text':body,'opened':False})
    elif a=='open':
        v=next((v for v in d['letters'] if v['id']==m.get('id')),None)
        if not v or (v['by']==slot and w.get('mode')!='solo') or (w.get('mode')=='solo' and v['by']!=slot) or t<v['open_at'] or v['opened']:return False,'信件未到开启时间、已打开或不属于你'
        v['opened']=True
    else:return False,'未知纪念操作'
    d['revision']+=1;return True,{'pin':'已收藏到个人纪念册' if life.solo(r) else '已收藏到共同纪念册','unpin':'已移出纪念册，时间轴仍保留','remove':'已删除自己的日常','cover':'已换上新的封面','letter':'已封存，等未来的那一天','open':'打开了来自过去的心意'}[a]


def export_shared(w,t):
    """Portable shared memories only; never include letters, credentials or raw world data."""
    d=data(w)
    return {'format':'banyu-shared-memories','version':1,'exported_at':int(t),
            'revision':d['revision'],'full':d['full'],'cover':d['cover'],
            'timeline':deepcopy(d['timeline']),'album':deepcopy(d['album'])}

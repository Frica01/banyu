"""REBIRTH VI: bounded, fact-based growth and one-time shared milestones."""
import life
import coastfarm
import wildjourney
import region_journey
import story_rebirth

SKILLS={'fish':('垂钓',(1,3,6,12)), 'farm':('养殖',(1,3,6,12)), 'cook':('烹饪',(1,3,6,12)), 'explore':('探索',(1,3,6,12)), 'resident':('居民交流',(1,2,3,5))}
LEVELS=((0,'海风初居'),(3,'温暖小屋'),(6,'生机家园'),(9,'山海庄园'),(12,'岁月繁荣'))
def stored(w):
    return w.get('prosperity',{})
def data(w):
    d=w.setdefault('prosperity',{})
    for k,v in (('skills',{}),('claimed',[])):d.setdefault(k,v)
    return d
def record(w,p,skill):
    """Only called after authoritative successful actions."""
    if skill not in SKILLS or p.get('id') not in (0,1):return False
    slot=str(p['id']);old=stored(w).get('skills',{}).get(slot,{}).get(skill,0)
    if old>=SKILLS[skill][1][-1]:return False
    data(w)['skills'].setdefault(slot,{})[skill]=old+1
    return True
def skill_view(w,slot):
    counts=stored(w).get('skills',{}).get(str(slot),{})
    result=[]
    for key,(name,thresholds) in SKILLS.items():
        n=min(thresholds[-1],counts.get(key,0))
        result.append(dict(id=key,name=name,count=n,level=1+sum(n>=x for x in thresholds),next=next((x for x in thresholds if x>n),None),max=thresholds[-1]))
    return result
def milestones(w,t):
    farm=[coastfarm.view_group(w,k) for k in coastfarm.ANIMALS]
    nature=sum(q['found'] for q in coastfarm.catalogue(w))
    secrets=sum(q['found'] for q in wildjourney.snapshot(w,t)['catalogue'])
    residents=w.get('region_journey',{})
    owned=w.get('collection58',{}).get('owned',{})
    rooms=w.get('house60',{}).get('rooms',{})
    dates=w.get('dates57',{}).get('album',[])
    skills=[skill_view(w,i) for i in (0,1)]
    solo=w.get('mode')=='solo'
    collaboration=(any(c.get('solo') for c in dates) if solo else any(not c.get('solo') and len(c.get('players',[]))==2 for c in dates))
    contributors=sum(any(q['count']>0 for q in items) for items in skills[:1 if solo else 2])
    rows=[
     ('arrival','海风初见','记录第一卷起点',min(1,story_rebirth.progress(w)),1,4),
     ('bridge','连接彼岸','修复彩虹桥',int(bool(w.get('bridge'))),1,5),
     ('first_chapter','山海初见','完成第一卷',story_rebirth.progress(w),len(story_rebirth.STEPS),6),
     ('second_chapter','山海有约','完成第二卷',region_journey.progress(w),len(region_journey.STEPS),8),
     ('farmcare','万物萌生','三类动物各完成一次收获',sum(v['cycles']>0 for v in farm),3,5),
     ('farmexpand','牧场新生','扩容任意一种养殖设施',int(any(v['level']>1 for v in farm)),1,4),
     ('cook','小屋飘香','制作一份远征餐盒',min(1,w.get('life',{}).get('cooked',0)),1,4),
     ('residents','岛上的朋友','听过三位居民的故事',len(set(residents.get('stories',[]))),3,5),
     ('regions','山海足迹','到访六个探索区域',len(set(region_journey.REGIONS)&region_journey.visited(w)),6,6),
     ('nature','自然收藏家','海岸图鉴收集六项',nature,6,5),
     ('secrets','未知旅人','秘密图鉴收集六项',secrets,6,6),
     ('collection','珍藏岁月','原有收藏图鉴收录八项',len(owned),8,5),
     ('rooms','安居之所','解锁卧室或厨房',int(bool(rooms)),1,5),
     ('memory','旅途留影' if solo else '共同留影','收藏个人赏景' if solo else '收藏双人约会纪念卡',int(collaboration),1,5),
     ('contributors','独自成长' if solo else '携手成长','记录自己的生活熟练度' if solo else '两位玩家都完成有效生活操作',contributors,1 if solo else 2,5),
    ]
    claimed=stored(w).get('claimed',[])
    return [dict(id=k,name=n,description=desc,count=total if k in claimed else min(current,total),total=total,done=current>=total or k in claimed,claimed=k in claimed,reward=reward) for k,n,desc,current,total,reward in rows]
def snapshot(w,t):
    ms=milestones(w,t);points=sum(q['done'] for q in ms)
    level=max(i for i,(need,_) in enumerate(LEVELS) if points>=need)
    return dict(level=level+1,title=LEVELS[level][1],points=points,next=LEVELS[level+1][0] if level+1<len(LEVELS) else None,
                milestones=ms,skills=[skill_view(w,i) for i in (0,1)],solo=w.get('mode')=='solo',
                levels=[dict(level=i+1,need=n,title=name) for i,(n,name) in enumerate(LEVELS)])
def handle(r,p,m,t):
    key=m.get('target')
    if m.get('action')!='claim' or not isinstance(key,str) or life.busy(r) or r.get('bond'):return False,'请结束当前互动'
    w=r['world'];q=next((v for v in milestones(w,t) if v['id']==key),None)
    if not q or not q['done'] or q['claimed']:return False,'尚未完成或已经领取'
    data(w)['claimed'].append(key);w['coins']=w.get('coins',0)+q['reward']
    return True,'建设纪念 · '+q['name']+' · +'+str(q['reward'])+'金币'

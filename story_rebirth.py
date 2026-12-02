"""REBIRTH I: optional, persistent, room-shared chapter progress.
All completion predicates are derived from authoritative world state or position.
No reset of legacy saves, no timers, no mandatory unlocks.
"""
import math
import life

STEPS=(
    dict(id='arrival',title='初见伴屿',desc='抵达海岸小屋外，记录旅程的起点。',scene='home',point=[360,310],radius=85,label='海岸小屋',reward=3),
    dict(id='fish',title='海岸的第一份收获',desc='在海边垂钓，等咬钩提示出现后再次收竿，获得一条鲜鱼。',scene='home',point=[850,480],radius=85,label='海岸钓点',reward=3),
    dict(id='fisher',title='码头的晚餐',desc='去海滨小镇找渔夫阿潮，接受并交付他的鲜鱼委托。',scene='town',point=[810,480],radius=55,npc='fisher',label='渔夫阿潮',reward=3),
    dict(id='forest',title='森林的来信',desc='前往神秘森林，调查中央路标，发现古道地图。',scene='forest',point=[600,300],radius=60,label='森林路标',reward=3),
    dict(id='clue',title='古树的秘密',desc='调查森林西北的古树刻痕，找到隐藏洞口。',scene='forest',point=[320,245],radius=55,label='古树刻痕',reward=3),
    dict(id='falls',title='山海之间',desc='沿森林古道前往山脉，发现山涧瀑布。',scene='mountain',point=[270,265],radius=55,label='山涧瀑布',reward=5),
)

def progress(w):
    d=w.get('story_rebirth',{})
    n=d.get('chapter1',0) if isinstance(d,dict) else 0
    return max(0,min(len(STEPS),n)) if type(n) is int else 0

def ready(w,p,index):
    if not 0<=index<len(STEPS):return False
    if index==0:return bool(p and life.scene(p)=='home' and math.hypot(p['x']-360,p['y']-310)<=85)
    ecology=w.get('ecology48',{});quests=ecology.get('quests',{})
    if index==1:return w.get('life',{}).get('fish',0)>=1 or quests.get('fisher')=='done' or 'lakefish' in w.get('collection58',{}).get('owned',{})
    if index==2:return quests.get('fisher')=='done'
    if index==3:return '森林古道地图' in w.get('discoveries',[])
    return ('clue' if index==4 else 'falls') in w.get('secrets41',{}).get('found',[])

def snapshot(r,viewer=None):
    w=r['world'];n=progress(w)
    p=next((q for q in r.get('players',{}).values() if q.get('id')==viewer),None)
    return dict(chapter='第一卷 · 山海初见',done=n,total=len(STEPS),steps=STEPS,
                current=STEPS[n] if n<len(STEPS) else None,ready=ready(w,p,n))

def handle(r,p,m):
    w=r['world'];n=progress(w)
    if life.busy(r):return False,'请先结束当前挑战'
    if n>=len(STEPS):return False,'第一卷已完成'
    if m.get('action')!='claim' or m.get('step')!=STEPS[n]['id']:return False,'任务已更新，请查看当前目标'
    if not ready(w,p,n):return False,'请先完成当前目标'
    w['story_rebirth']={'chapter1':n+1}
    w['coins']=w.get('coins',0)+STEPS[n]['reward']
    return True,'完成旅程：'+STEPS[n]['title']+' · +'+str(STEPS[n]['reward'])+'金币'

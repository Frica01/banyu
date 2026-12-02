"""Server-authoritative activities, with persistent progression and ephemeral rounds."""
import random, time, math

DEFAULTS={'materials':0,'discoveries':[],'album':[],'interior':[],'wins':{},'unlocked':['forest'],'pet_name':'小橘'}
GAMES={'kitchen':('双人餐厅',60),'puzzle':('机关密室',90),'cycling':('骑行竞速',45),'ice':('冰面竞技',45)}
REGIONS={'forest':(490,410,'神秘森林'),'mountain':(690,210,'冒险山脉'),'coast':(690,480,'海岸公路')}

def migrate(w):
    import copy
    for k,v in DEFAULTS.items(): w.setdefault(k,copy.deepcopy(v))
    return w

def finish(r,success,reason):
    g=r['activity']; w=r['world']; reward=12 if success else 0
    if success:
        w['coins']+=reward; w['materials']+=2; w['wins'][g['kind']]=w['wins'].get(g['kind'],0)+1
        if 'mountain' not in w['unlocked']: w['unlocked'].append('mountain')
    r['activity']=None
    return reason+(f' · +{reward} 金币、2 材料' if success else '')

def tick(r,t):
    g=r.get('activity')
    if g and t>=g['end']: return finish(r,False,'挑战时间结束，随时可以再试')

def handle(r,p,m,t):
    w=r['world']; i=p['id']; kind=m.get('type'); g=r.get('activity'); a=m.get('action')
    if kind=='activity_start':
        if g or r['race']: return '已有挑战正在进行'
        if a not in GAMES or len(r['players'])!=2: return '请选择玩法并等待伙伴上线'
        g={'kind':a,'end':t+GAMES[a][1],'scores':[0,0],'last':[0,0],'step':0}
        if a=='kitchen': g.update(orders=[random.choice(['汤','沙拉','烤鱼']) for _ in range(5)],phase='prep')
        elif a=='puzzle': g.update(symbols=[random.randrange(4) for _ in range(6)],pressed=[False,False])
        elif a=='cycling': g.update(lanes=[1,1],obstacles=[random.randrange(3),random.randrange(3)],progress=[0,0])
        elif a=='ice': g.update(pos=[[1,2],[3,2]],target=[2,2],rounds=0)
        r['activity']=g;return '双人挑战开始：'+GAMES[a][0]
    if kind=='activity_leave':
        if g: r['activity']=None;return '已结束本轮挑战'
        return
    if kind=='activity_input':
        if not g or t>=g['end'] or t-g['last'][i]<.22:return
        v=m.get('value'); g['last'][i]=t
        if g['kind']=='kitchen':
            expected=['prep','cook','serve'][g['step']%3]; role=[0,1,0][g['step']%3] if (g['step']//3)%2==0 else [1,0,1][g['step']%3]
            if i==role and v==expected:
                g['step']+=1;g['scores'][i]+=1;g['phase']=['prep','cook','serve'][g['step']%3]
                if g['step']==15:return finish(r,True,'五份订单全部完成！')
        elif g['kind']=='puzzle':
            if i==1 and type(v) is int and v==g['symbols'][g['step']]:
                g['pressed'][1]=True
            elif i==0 and v=='confirm' and g['pressed'][1]:
                g['step']+=1;g['pressed']=[False,False]
                if g['step']==6:return finish(r,True,'密室机关全部解开！')
        elif g['kind']=='cycling':
            if type(v) is int and 0<=v<=2:
                if v!=g['obstacles'][i]:g['progress'][i]+=1
                else:g['progress'][i]=max(0,g['progress'][i]-1)
                g['lanes'][i]=v;g['obstacles'][i]=random.randrange(3)
                if g['progress'][i]>=20:return finish(r,True,p['name']+'率先冲线！')
        elif g['kind']=='ice':
            if v in ('up','down','left','right'):
                dx,dy={'up':(0,-1),'down':(0,1),'left':(-1,0),'right':(1,0)}[v]; x,y=g['pos'][i];other=g['pos'][1-i];nx,ny=x+dx,y+dy
                if 0<=nx<5 and 0<=ny<5:
                    if [nx,ny]==other:
                        ox,oy=nx+dx,ny+dy
                        if not(0<=ox<5 and 0<=oy<5):g['scores'][i]+=1;g['pos']=[[1,2],[3,2]]
                        else:g['pos'][1-i]=[ox,oy];g['pos'][i]=[nx,ny]
                    else:g['pos'][i]=[nx,ny]
                    if g['pos'][i]==g['target']:
                        g['scores'][i]+=1;g['target']=random.choice([[x,y] for x in range(5) for y in range(5) if [x,y] not in g['pos']])
                    if g['scores'][i]>=5:return finish(r,True,p['name']+'赢得冰面挑战！')
        return
    if kind=='explore':
        if a not in REGIONS or a not in w['unlocked']:return '区域尚未解锁'
        x,y,label=REGIONS[a]
        if math.hypot(p['x']-x,p['y']-y)>100:return '请先走到'+label
        if t<p.get('explore_at',0):return '稍等片刻再探索'
        p['explore_at']=t+12
        found=random.choice({'forest':['松果','萤火虫','野花'],'mountain':['水晶','山间羽毛','古老地图'],'coast':['贝壳','漂流瓶','海玻璃']}[a]);w['materials']+=1
        if found not in w['discoveries']:w['discoveries'].append(found);w['coins']+=3
        if len(w['discoveries'])>=4 and 'coast' not in w['unlocked']:w['unlocked'].append('coast')
        return '发现 '+found+' · +1 材料'
    if kind=='interaction':
        q=next((q for q in r['players'].values() if q['id']!=i),None)
        if not q or math.hypot(p['x']-q['x'],p['y']-q['y'])>85:return '请靠近伙伴'
        if a not in ('hug','hand','ride','stop'):return
        if a=='stop':r['bond']=None;return '结束双人同行'
        if r.get('bond') and r['bond'].get('request')==a and r['bond'].get('by')!=i:
            r['bond']={'mode':a,'leader':r['bond']['by']};return '双人互动开始'
        r['bond']={'request':a,'by':i};return '已邀请伙伴，等待对方确认'
    if kind=='album':
        if len(r['players'])!=2:return '需要两人在线才能记录合照'
        if len(w['album'])>=50:return '相册已满（50 张）'
        import copy
        w['album'].append({'time':t,'scene':copy.deepcopy({k:v for k,v in w.items() if k in ('decor','plants','bridge','pet','furniture','unlocked')}),'players':[{k:q[k] for k in ('name','x','y','look','id')} for q in r['players'].values()]});return '共同相册新增一张回忆'
    if kind=='interior':
        if any('pos' in f or f.get('starter') for f in w['interior']):return '请进入小屋使用新版布置面板'
        item=m.get('item');slot=m.get('slot')
        if item not in ('rug','sofa','plant','bed','table','lamp') or type(slot) is not int or not 0<=slot<9:return '无效家具位置'
        if math.hypot(p['x']-360,p['y']-210)>110:return '请靠近家园'
        existing=next((f for f in w['interior'] if f['slot']==slot),None)
        if existing:return '该位置已有家具'
        if w['materials']<1 or w['coins']<3:return '需要 1 材料和 3 金币'
        w['materials']-=1;w['coins']-=3;w['interior'].append({'item':item,'slot':slot});from life import design_change;return design_change(w,p,'新家具已布置',t)
    if kind=='interior_remove':
        slot=m.get('slot');existing=next((f for f in w['interior'] if f['slot']==slot),None)
        if existing and existing.get('supper60'):return '请先收拾餐桌上的料理'
        if existing and not existing.get('starter') and 'pos' not in existing and existing['item'] in ('rug','sofa','plant','bed','table','lamp') and math.hypot(p['x']-360,p['y']-210)<=110:w['interior'].remove(existing);w['coins']+=3;w['materials']+=1;from life import design_change;return design_change(w,p,'家具已回收',t)

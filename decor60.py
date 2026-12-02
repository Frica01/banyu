"""A2: room-local finishes and lossless shared furniture storage."""
import life, house60

FINISHES={'wall':('inherit','cream','sage','rose'),'floor':('inherit','oak','white','walnut'),'curtain':('inherit','linen','ocean','rose'),'light':('inherit','warm','soft','off'),'style':('inherit','classic','rose','ocean','oak')}
ROTATABLE={'rug','bed','sofa','table','doublebed','nightstand','dresser','sideboard'}
CAPACITY=45

def room_data(w,key):
    return life.design_data(w) if key=='interior' else house60.room(w,key)

def pieces(w,key):
    return w['interior'] if key=='interior' else house60.pieces(w,key)

def data(w):
    return w.setdefault('decor60',{'revision':0,'next_id':1,'storage':[]})

def valid(r,key,new,f):
    if key=='interior':
        import math
        if f['item']=='rug' and any(v is not f and v['item']=='rug' and math.dist(life.furniture_position(v),life.furniture_position(f))<65 for v in new):return False
        return life.design_valid(r,new,f)
    return house60.valid_layout(r,key,new,f)

def release(r,key,slot):
    for p in r['players'].values():
        if life.scene(p)==key and (p.get('lifePose') or {}).get('slot')==slot:p.pop('lifePose',None)

def handle(r,p,m,t):
    w=r['world'];key=m.get('room');a=m.get('action')
    if not isinstance(key,str) or key not in ('interior',*house60.ROOMS) or key!=life.scene(p):return False,'请进入需要装修的房间'
    if life.busy(r) or r.get('bond'):return False,'请先结束同行或挑战'
    if t<p.get('decor60_at',0):return False,'请稍后操作'
    p['decor60_at']=t+.2
    q=room_data(w,key)
    if q is None:return False,'房间未建好'
    if type(m.get('revision')) is not int or m['revision']!=q['revision']:return False,'房间已更新，请重新选择'
    fs=pieces(w,key);slot=m.get('slot');f=next((v for v in fs if type(slot) is int and v['slot']==slot),None)
    d=data(w)
    if a=='finish':
        part,value=m.get('part'),m.get('value')
        if not isinstance(part,str) or part not in FINISHES or not isinstance(value,str) or value not in FINISHES[part]:return False,'无效装修选项'
        if part=='style' and value in ('rose','ocean') and 'style_'+value not in w.get('collection58',{}).get('owned',{}):return False,'请先在收藏图鉴解锁该套装'
        old=q.get('finishes',{}).get(part,'inherit')
        if old==value:return False,'已是当前样式'
        q.setdefault('finishes',{})[part]=value;title='调整了房间'+{'wall':'墙纸','floor':'地板','curtain':'窗帘','light':'灯光','style':'家具风格'}[part]
    elif a=='rotate':
        if not f or f['item'] not in ROTATABLE:return False,'此家具不支持旋转'
        if not valid(r,key,fs,f):return False,'请先让开家具与通道'
        f['rotation']=90 if f.get('rotation',0)==0 else 0;release(r,key,slot);title='调整'+life.FURNITURE[f['item']][0]+'朝向'
    elif a in ('pack','unpack'):
        if type(m.get('storageRevision')) is not int or m['storageRevision']!=d['revision']:return False,'储物箱已更新，请重新选择'
        storage=d['storage']
        if a=='pack':
            if not f:return False,'家具不存在'
            if f.get('supper60'):return False,'请先收拾餐桌上的料理'
            if len(storage)>=CAPACITY:return False,'共享储物箱已满'
            saved={k:v for k,v in f.items() if k not in ('pos','slot')};saved['id']=d['next_id'];d['next_id']+=1
            storage.append(saved);fs.remove(f);release(r,key,slot);title='收纳'+life.FURNITURE[f['item']][0]
        else:
            ident=m.get('id');item=next((v for v in storage if type(ident) is int and v['id']==ident),None)
            if item is None or len(fs)>=15:return False,'家具不存在或房间已满'
            x,y=m.get('x'),m.get('y')
            if type(x) is not int or type(y) is not int or x%10 or y%10 or not (350<=x<=850 and 260<=y<=450):return False,'请选择有效布置网格'
            new_slot=next(i for i in range(15) if not any(v['slot']==i for v in fs))
            candidate={k:v for k,v in item.items() if k!='id'};candidate.update(slot=new_slot,pos=[x,y])
            if not valid(r,key,fs+[candidate],candidate):return False,'请留出通道、房门和伙伴位置'
            fs.append(candidate);storage.remove(item);title='取出'+life.FURNITURE[item['item']][0]
        d['revision']+=1
    else:return False,'未知装修操作'
    if key=='interior':
        from exploration import record
        record(w,'home',title,t,scene=key,player=p['id'])
        return True,life.design_change(w,p,title,t)
    q['revision']+=1;return house60.changed(w,p,house60.ROOMS[key]+' · '+title,t)

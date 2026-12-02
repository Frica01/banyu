"""A6 shared home cooking, table portions and voluntary quiet moments.
Only drafts/food are persistent. A player's pose is transient.
"""
import life, house60

ROOMS=('interior','kitchen60','bedroom')
KITCHENS=('interior','kitchen60')
RECIPES={**{k:(v[0],v[1]) for k,v in life.RECIPES.items()},'tea':('暖暖花茶',{}),'toast':('烤麦香吐司',{'wheat':1}),'coffee':('暖香咖啡',{}),'cookie':('麦香小饼干',{'wheat':1})}
STAGES=('wash','cut','cook')

def data(w):return w.setdefault('hearth60',{'revision':0,'drafts':{},'ready':{}})
def pieces(w,scene):return w.get('interior',[]) if scene=='interior' else house60.pieces(w,scene)
def note(w,p,title,t):
    from exploration import record
    from homecoming import partner_note
    record(w,'home',title,t,scene=life.scene(p),player=p['id']);partner_note(w,p,'home',title,t)
def stores(w,needs):return {k:w.setdefault('town',{}) if k in ('tomatoes','wheat') else life.data(w) for k in needs}

def handle(r,p,m,t):
    w=r['world'];s=life.scene(p);a=m.get('action');d=data(w)
    if s not in ROOMS or life.busy(r) or r.get('bond'):return False,'请先回到家中，结束同行或挑战'
    if t<p.get('hearth60_at',0):return False,'请稍后操作'
    p['hearth60_at']=t+.2
    if a=='leave':
        if not p.get('lifePose'):return False,'当前没有生活动作'
        p.pop('lifePose',None);return True,'结束休息'
    if type(m.get('revision')) is not int or m['revision']!=d['revision']:return False,'家中已有新变化，请重新选择'
    slot=m.get('slot');f=next((v for v in pieces(w,s) if type(slot) is int and v['slot']==slot),None)
    if a in ('start','step','cancel','discard'):
        if s not in KITCHENS or not life.close(p,(805,240),95):return False,'请靠近厨房工作台'
        draft=d['drafts'].get(s)
        if a=='start':
            k=m.get('recipe')
            if not isinstance(k,str) or k not in RECIPES or draft or s in d['ready']:return False,'请选择食谱，并先完成或取消当前料理'
            d['drafts'][s]={'recipe':k,'step':0,'by':[]};msg='开始准备'+RECIPES[k][0]
        elif a=='discard':
            if s not in d['ready'] or m.get('confirm') is not True:return False,'请确认收起待端料理（不会返还食材）'
            del d['ready'][s];msg='收起待端料理'
        elif a=='cancel':
            if not draft:return False,'没有正在准备的料理'
            del d['drafts'][s];msg='取消准备（未消耗食材）'
        else:
            if not draft or m.get('step')!=STAGES[draft['step']]:return False,'请按准备顺序操作'
            k=draft['recipe'];label,needs=RECIPES[k];stage=draft['step']
            if stage==2:
                stock=stores(w,needs)
                if any(stock[k].get(k,0)<n for k,n in needs.items()):return False,'食材不足，准备进度保留'
                for k1,n in needs.items():stock[k1][k1]-=n
                d['ready'][s]={'recipe':k,'by':sorted(set(draft['by']+[p['id']])),'at':int(t)};del d['drafts'][s]
                life.mark_pose(p,'cook',t,3);msg='做好了'+label+'，可以端上餐桌';note(w,p,msg,t)
            else:
                draft['step']+=1;draft['by']=sorted(set(draft['by']+[p['id']]))
                life.mark_pose(p,('wash','cut')[stage],t,3);msg=('准备好食材','切配完成')[stage]
    elif a in ('serve','eat','clear','read','rain','sleep'):
        if not f or not life.close(p,life.furniture_position(f),100):return False,'请靠近对应家具'
        if a in ('serve','eat','clear') and f['item']!='table':return False,'请选择餐桌'
        if a=='serve':
            if s not in d['ready'] or f.get('supper60'):return False,'没有待端料理，或餐桌尚有食物'
            f['supper60']={**d['ready'].pop(s),'eaten':[]};life.mark_pose(p,'serve',t,2);msg='端上了'+RECIPES[f['supper60']['recipe']][0];note(w,p,msg,t)
        elif a=='clear':
            if not f.get('supper60') or m.get('confirm') is not True:return False,'请确认收起剩余料理（不会返还食材）'
            f.pop('supper60');msg='收拾了餐桌'
        elif a=='eat':
            meal=f.get('supper60')
            if not meal or p['id'] in meal['eaten']:return False,'你的那份已经享用，或餐桌没有料理'
            # Never toggle off an already occupied valid seat while trying to eat.
            old=p.get('lifePose') or {}
            if old.get('slot')!=slot or old.get('scene')!=s or old.get('kind')!='eat':
                result=life.furniture_pose(r,p,f,t)
                if (p.get('lifePose') or {}).get('kind')!='eat':return False,result
            life.mark_pose(p,'eat',t,6,slot=slot,item=f['item']);p['lifePose']['recipe']=meal['recipe'];meal['eaten'].append(p['id']);msg='享用了'+RECIPES[meal['recipe']][0]
            note(w,p,msg,t)
            if len(meal['eaten'])==(1 if life.solo(r) else 2):
                f.pop('supper60')
                if not life.solo(r):msg='两个人都享用了'+RECIPES[meal['recipe']][0];note(w,p,msg,t)
        else:
            allowed={'read':('sofa','bed','doublebed'),'rain':('sofa','bed','doublebed'),'sleep':('bed','doublebed')}
            if f['item'] not in allowed[a]:return False,'请选择适合的座位或床铺'
            old=p.get('lifePose') or {}
            if old.get('slot')!=slot or old.get('scene')!=s or old.get('kind') not in ('sit','read','rain','sleep'):
                result=life.furniture_pose(r,p,f,t)
                if (p.get('lifePose') or {}).get('kind')!='sit':return False,result
            life.mark_pose(p,a,t,slot=slot,item=f['item']);msg={'read':'坐下来读书','rain':'坐下来听窗外的声音','sleep':'道一声晚安，休息一会儿'}[a]
            if old.get('kind')!=a or old.get('slot')!=slot or old.get('scene')!=s:
                from exploration import record
                record(w,'home',msg,t,scene=s,player=p['id'])
            return True,msg
    else:return False,'未知生活操作'
    d['revision']+=1;return True,msg

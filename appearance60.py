"""Personal wardrobe, authoritative validation and per-slot revisions (6.0 A4)."""
from copy import deepcopy
import homecoming

CHOICES={
 'hair':('short','bob','long','bun'),
 'hairColor':('chestnut','ink','honey','rose','silver'),
 'top':('cardigan','sailor','sweater'),
 'topColor':('rose','cream','mint','ocean','lavender','ochre'),
 'bottom':('pants','skirt','dress'),
 'bottomColor':('denim','cream','rose','sage','walnut'),
 'head':('none','bow','beret','sunhat'),
 'accessory':('none','glasses','scarf'),
}
DEFAULT={'hair':'short','hairColor':'chestnut','top':'cardigan','topColor':'mint','bottom':'pants','bottomColor':'denim','head':'none','accessory':'none'}
BUSY=('combat','party','activity','race','bond','invite','date57')

def valid(config):
    return isinstance(config,dict) and set(config)==set(CHOICES) and all(type(config[k]) is str and config[k] in values for k,values in CHOICES.items())

def profile(w,slot):
    records=w.setdefault('appearance60',{})
    key=str(slot); old=records.get(key)
    if isinstance(old,dict) and valid(old.get('config')) and type(old.get('active')) is bool and type(old.get('revision')) is int and old['revision']>=0:return old
    config=dict(DEFAULT)
    if slot==1:config.update(hair='long',topColor='lavender',bottom='skirt',bottomColor='cream',head='bow')
    records[key]={'active':False,'revision':0,'config':config}
    return records[key]

def attach(w,p):
    p['appearance60']=deepcopy(profile(w,p['id']))

def classic(w,p):
    d=profile(w,p['id'])
    if not d['active']:return False
    d['active']=False;d['revision']+=1;attach(w,p);return True

def handle(r,p,m,t):
    if any(r.get(k) for k in BUSY):return False,'请先结束当前双人互动或挑战'
    if m.get('action')!='apply' or not valid(m.get('config')):return False,'搭配选项无效'
    w=r['world'];d=profile(w,p['id'])
    if type(m.get('revision')) is not int or m['revision']!=d['revision']:return False,'衣橱已变化，请重新打开后再保存'
    config=m['config']
    if d['active'] and d['config']==config:return True,'已经是这套搭配'
    d.update(active=True,revision=d['revision']+1,config=dict(config));attach(w,p)
    homecoming.partner_note(w,p,'wardrobe',p['name']+'换上了一套新的日常穿搭',t)
    return True,'搭配已保存，伙伴也能看到'

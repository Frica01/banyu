"""Real Uvicorn and two independent WebSockets, then restart with same SQLite DB."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
URI='ws://127.0.0.1:8758/ws/KEEP58'
async def read(ws,pred):
    async with asyncio.timeout(12):
        while True:
            m=json.loads(await ws.recv())
            if pred(m):return m
async def wait(ws,pred):return await read(ws,lambda m:m.get('type')=='state' and pred(m))
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
async def login(ws,token):
    await send(ws,'hello',token=token*32,name=token);return json.loads(await ws.recv())['id']
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
def data(s):return s['world']['collection58']
async def drive(ws,i,s,x,y):
    for _ in range(150):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if n<10:return s
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/n,dy=dy/n,autoPortal=False)
        s=await wait(ws,lambda v:math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4)
    raise AssertionError((actor(s,i),x,y))
async def action(ws,a,ok=True,**kw):
    await asyncio.sleep(.18);await send(ws,'collection58',action=a,**kw);m=await read(ws,lambda m:m.get('type')=='collection58_result');assert m['ok']==ok,m;return m
async def first():
    async with websockets.connect(URI,max_queue=None) as a,websockets.connect(URI,max_queue=None) as b:
        assert await login(a,'a')==0;assert await login(b,'b')==1
        s=await wait(a,lambda s:len(s['players'])==2);assert len(s['collections58']['catalog'])==len(__import__('collections58').CATALOG)
        assert data(s)['owned']['pet_rose']['at'] is None
        await action(a,'discover',False,item='shell');await send(a,'look',index=6);s=await wait(a,lambda v:actor(v,0)['look']==0)
        s=await drive(a,0,s,530,270);await send(a,'life',action='flower_harvest',bed=0);s=await wait(a,lambda v:'look_6' in data(v)['owned']);sb=await wait(b,lambda v:'look_7' in data(v)['owned']);assert data(s)==data(sb);assert any('收藏了' in x['title'] for x in sb['homecoming']['pending']);print('PASS harvest unlocks shared pair/style, locked look rejected, partner recap',flush=True)
        await send(a,'look',index=6);s=await wait(a,lambda v:actor(v,0)['look']==6);sb=await wait(b,lambda v:actor(v,0)['look']==6);assert actor(sb,1)['look']==1
        await send(b,'look',index=7);sb=await wait(b,lambda v:actor(v,1)['look']==7);print('PASS independent outfits synchronized',flush=True)
        s=await drive(a,0,s,760,495);await action(a,'discover',item='shell');s=await wait(a,lambda v:'shell' in data(v)['owned']);await action(a,'discover',False,item='shell');assert s['world']['coins']==0;print('PASS proximity-based discovery, no repeated reward',flush=True)
        s=await drive(a,0,s,360,245);await send(a,'life',action='enter');s=await wait(a,lambda v:actor(v,0)['scene']=='interior')
        rev=data(s)['revision'];await action(a,'display',item='shell',slot=0,revision=rev);s=await wait(a,lambda v:data(v)['display'][0]=='shell');await action(a,'style',False,item='rose',revision=rev);await action(a,'style',item='rose',revision=data(s)['revision']);s=await wait(a,lambda v:data(v)['style']=='rose');await action(a,'pet',item='rose',revision=data(s)['revision']);s=await wait(a,lambda v:data(v)['pet']=='rose');sb=await wait(b,lambda v:data(v)['pet']=='rose');assert data(s)==data(sb);print('PASS display, furniture, pet accessory sync and stale write rejection',flush=True)
async def second():
    async with websockets.connect(URI,max_queue=None) as b:
        assert await login(b,'b')==1;s=await wait(b,lambda v:len(v['players'])==1);d=data(s);assert actor(s,1)['look']==7 and d['display'][0]=='shell' and d['style']=='rose' and d['pet']=='rose' and 'flower_rose' in d['owned'];assert any('收藏' in x['title'] for x in s['homecoming']['pending']);print('PASS restart preserves collection, style, outfit, offline recap',flush=True)
def start(db):
    p=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8758','--log-level','warning'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)})
    for _ in range(60):
        try:urllib.request.urlopen('http://127.0.0.1:8758/healthz',timeout=.3);return p
        except Exception:time.sleep(.1)
    p.terminate();raise RuntimeError('server unavailable')
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';main.DB=db;w=main.load('KEEP58');w.update(bridge=1,coins=0,materials=0,life={'pet_affection':3},home44={'flowers':{'0':{'kind':'rose','ready':time.time()-10}}});main.save({'code':'KEEP58','world':w});p=start(db)
        try:asyncio.run(first())
        finally:p.terminate();p.wait(timeout=5)
        p=start(db)
        try:asyncio.run(second())
        finally:p.terminate();p.wait(timeout=5)

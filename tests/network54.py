"""Real sockets: solo and asynchronous pet care, shared gifts and persistence."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
async def wait(ws,pred):
    async with asyncio.timeout(10):
        while True:
            s=json.loads(await ws.recv())
            if s.get('type')=='state' and pred(s):return s
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def drive(ws,i,s,x,y):
    for _ in range(120):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if n<12:return s
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/max(n,1),dy=dy/max(n,1),autoPortal=False)
        s=await wait(ws,lambda v: math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4)
    raise AssertionError((actor(s,i),x,y))
async def inside(ws,i,s):
    s=await drive(ws,i,s,360,245);await send(ws,'life',action='enter');s=await wait(ws,lambda v:actor(v,i)['scene']=='interior');return await drive(ws,i,s,480+i*30,475)
async def pet(ws,action,**kw):
    await asyncio.sleep(.3);await send(ws,'exploration',action=action,**kw)
async def run():
    uri='ws://127.0.0.1:8754/ws/WORLD54'
    async with websockets.connect(uri,max_queue=None) as a:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        sa=await wait(a,lambda s:len(s['players'])==1);sa=await inside(a,0,sa)
        await pet(a,'pet_species',species='dog');sa=await wait(a,lambda s:s['world']['exploration']['pet_species']=='dog')
        await pet(a,'pet_personality',personality='playful');sa=await wait(a,lambda s:s['world']['exploration']['pet54']['personality']=='playful')
        await pet(a,'pet_nest',nest='rose');sa=await wait(a,lambda s:s['world']['exploration']['pet54']['nest']=='rose');print('PASS solo pet appearance, personality and nest',flush=True)
        await pet(a,'pet_play');sa=await wait(a,lambda s:s['world']['life']['pet_affection']==1);assert sa['world']['exploration']['pet54']['plays']==1;print('PASS pet play grows shared affection',flush=True)
        await pet(a,'pet_search');sa=await wait(a,lambda s:s['world']['exploration']['pet54']['search'] is not None);assert sa['world']['exploration']['pet54']['searches']==1;print('PASS starts persistent search',flush=True)
    # Test server only uses a 2-second search duration; production is 600 seconds.
    await asyncio.sleep(2.2)
    async with websockets.connect(uri,max_queue=None) as b:
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sb=await wait(b,lambda s:len(s['players'])==1);assert sb['world']['exploration']['pet_species']=='dog' and sb['world']['exploration']['pet54']['search']['ready']<=sb['now'];print('PASS offline partner finds completed search',flush=True)
        sb=await inside(b,1,sb);await pet(b,'pet_collect');sb=await wait(b,lambda s:s['world']['exploration']['pet54']['finds'].get('shell')==1);assert sb['world']['coins']==0;print('PASS partner collects without currency',flush=True)
        await pet(b,'pet_collect');sb=await wait(b,lambda s:any('还没准备好' in e for e in s['world']['events']));assert sb['world']['exploration']['pet54']['finds']=={'shell':1};print('PASS duplicate claim rejected',flush=True)
        async with websockets.connect(uri,max_queue=None) as a:
            await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
            sa=await wait(a,lambda s:len(s['players'])==2);assert sa['world']['exploration']['pet54']['finds']=={'shell':1};print('PASS shared collection on reconnect',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('WORLD54');w.update(bridge=1,coins=0,materials=0,interior=[]);main.save({'code':'WORLD54','world':w})
    proc=subprocess.Popen([sys.executable,'-c',"import exploration,uvicorn; exploration.PET_SEARCH_SECONDS=2; uvicorn.run('main:app',host='127.0.0.1',port=8754,log_level='warning')"],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8754/healthz',timeout=.3);break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run());w=main.load('WORLD54');assert w['exploration']['pet54']['finds']=={'shell':1} and w['life']['pet_affection']==1;print('PASS SQLite persistence',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

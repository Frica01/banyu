"""Real sockets + actual movement, deterministic rainy test weather (not production)."""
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
async def run():
    uri='ws://127.0.0.1:8752/ws/WORLD52'
    async with websockets.connect(uri,max_queue=None) as a,websockets.connect(uri,max_queue=None) as b:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sa=await wait(a,lambda s:len(s['players'])==2);sb=await wait(b,lambda s:len(s['players'])==2);assert sa['atmosphere']['weather']=='rain'
        await send(a,'atmosphere',action='umbrella');sa=await wait(a,lambda s:actor(s,0).get('umbrella'));sb=await wait(b,lambda s:actor(s,0).get('umbrella'));assert not actor(sb,1).get('umbrella');print('PASS independent umbrella opt-in, partner observes',flush=True)
        await send(b,'atmosphere',action='umbrella');sa=await wait(a,lambda s:all(p.get('umbrella') for p in s['players']));sb=await wait(b,lambda s:all(p.get('umbrella') for p in s['players']));print('PASS both clients observe shared opt-in',flush=True)
        for ws,i,s in ((a,0,sa),(b,1,sb)):
            s=await drive(ws,i,s,360,245);await send(ws,'life',action='enter');s=await wait(ws,lambda v:actor(v,i)['scene']=='interior' and not actor(v,i).get('umbrella'))
            s=await drive(ws,i,s,578+i*44,400);await send(ws,'life',action='use',slot=4);s=await wait(ws,lambda v:actor(v,i).get('lifePose',{}).get('kind')=='sit')
        sa=await wait(a,lambda s:all(p.get('lifePose',{}).get('kind')=='sit' for p in s['players']));sb=await wait(b,lambda s:all(p.get('lifePose',{}).get('kind')=='sit' for p in s['players']));assert not any(p.get('umbrella') for p in sa['players']);print('PASS real scene entry folds umbrellas, both sit',flush=True)
        assert [(p['x'],p['y']) for p in sa['players']]==[(p['x'],p['y']) for p in sb['players']];assert abs(actor(sa,0)['x']-actor(sa,1)['x'])==44;print('PASS synchronized distinct seat coordinates',flush=True)
        await asyncio.sleep(.1);await send(a,'move',dx=0,dy=1,autoPortal=False);sa=await wait(a,lambda s:not actor(s,0).get('lifePose') and actor(s,1).get('lifePose'));print('PASS moving releases only the moving player',flush=True)
        await asyncio.sleep(.3);await send(b,'life',action='use',slot=4);await wait(a,lambda s:not any(p.get('lifePose') for p in s['players']));print('PASS explicit stand-up',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('WORLD52');w.update(bridge=1,coins=20,materials=5,interior=[{'slot':4,'item':'sofa'}]);main.save({'code':'WORLD52','world':w})
    script="import atmosphere, uvicorn; old=atmosphere.clock; atmosphere.clock=lambda t:dict(old(t),weather='rain'); uvicorn.run('main:app',host='127.0.0.1',port=8752,log_level='warning')"
    proc=subprocess.Popen([sys.executable,'-c',script],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8752/healthz',timeout=.3);break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run());w=main.load('WORLD52');assert w['coins']==20 and w['materials']==5 and w['interior']==[{'slot':4,'item':'sofa'}] and 'lifePose' not in w and 'umbrella' not in w;print('PASS unchanged saved economy and transient poses excluded',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

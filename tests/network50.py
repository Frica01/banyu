"""Two real WebSocket clients: private dialogue, distance validation, no quest mutation."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
async def until(ws,pred):
    async with asyncio.timeout(8):
        while True:
            s=json.loads(await ws.recv())
            if pred(s):return s
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def drive(ws,i,s,x,y,dest=None):
    for _ in range(150):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if dest and p['scene']==dest:return s
        if n<12 and not dest:return s
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/max(n,1),dy=dy/max(n,1),autoPortal=True)
        s=await until(ws,lambda v:v.get('type')=='state' and (actor(v,i)['scene']!=p['scene'] or math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4))
    raise AssertionError((actor(s,i),x,y,dest))
async def run():
    uri='ws://127.0.0.1:8790/ws/TALK50'
    async with websockets.connect(uri,max_queue=None) as a,websockets.connect(uri,max_queue=None) as b:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sa=await until(a,lambda s:s.get('type')=='state' and len(s['players'])==2);await until(b,lambda s:s.get('type')=='state' and len(s['players'])==2)
        await send(a,'npc_dialogue',npc='walker',request=1);d=await until(a,lambda s:s.get('type')=='npc_dialogue');assert d['request']==1 and 'error' in d;print('PASS distant dialogue rejected',flush=True)
        sa=await drive(a,0,sa,490,410,'forest');sa=await drive(a,0,sa,360,390)
        await send(a,'npc_dialogue',npc='walker',request=2);d=await until(a,lambda s:s.get('type')=='npc_dialogue');assert d['request']==2 and d['npc']=='walker' and len(d['topics'])==2 and d['quest']['status']=='new';print('PASS actual movement and contextual dialogue',flush=True)
        # Ping is ordered after the private response; no private packet may appear on B.
        await send(b,'ping');received=await until(b,lambda s:s.get('type') in ('pong','npc_dialogue'));assert received['type']=='pong';print('PASS dialogue private to requester',flush=True)
        await asyncio.sleep(.6);await send(a,'atmosphere',action='quest_accept',target='walker');sa=await until(a,lambda s:s.get('type')=='state' and s['world'].get('ecology48',{}).get('quests',{}).get('walker')=='active')
        await send(a,'npc_dialogue',npc='walker',request=3);d=await until(a,lambda s:s.get('type')=='npc_dialogue');assert d['quest']['status']=='active' and '不用着急' in d['line'];print('PASS existing quest and contextual state',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('TALK50');w.update(bridge=1,coins=0,materials=0);main.save({'code':'TALK50','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8790'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8790/healthz',timeout=.3);break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run());w=main.load('TALK50');assert w['coins']==0 and w['materials']==0 and w['ecology48']['quests']['walker']=='active';print('PASS unchanged economy and SQLite quest persistence',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

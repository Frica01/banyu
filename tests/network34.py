"""Real Uvicorn + two WebSocket clients using movement inputs and a temporary save."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
async def wait(ws,pred):
    async with asyncio.timeout(8):
        while True:
            s=json.loads(await ws.recv())
            if s.get('type')=='state' and pred(s):return s
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def drive(ws,i,s,x,y):
    for _ in range(160):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if n<22:return s
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/n,dy=dy/n)
        s=await wait(ws,lambda v:math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>1)
    raise AssertionError('could not reach target')
async def run():
    uri='ws://127.0.0.1:8774/ws/PARTY34'
    async with websockets.connect(uri,max_queue=None) as a:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        async with websockets.connect(uri,max_queue=None) as b:
            await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
            sa=await wait(a,lambda s:len(s['players'])==2);sb=await wait(b,lambda s:len(s['players'])==2)
            for ws,i,st in [(a,0,sa),(b,1,sb)]:
                st=await drive(ws,i,st,850,200);await send(ws,'party',action='enter');st=await wait(ws,lambda s:actor(s,i)['scene']=='park');await drive(ws,i,st,600,365)
            await send(a,'party_invite',mode='puzzle');inv=(await wait(b,lambda s:bool(s.get('invite'))))['invite'];assert inv['kind']=='party_puzzle';await send(b,'invite_accept',id=inv['id']);sa=await wait(a,lambda s:s.get('party',{}).get('phase')=='playing' if s.get('party') else False);sb=await wait(b,lambda s:s.get('party',{}).get('phase')=='playing' if s.get('party') else False);print('PASS live park entrance, invitation, countdown',flush=True)
            sa,sb=await asyncio.gather(drive(a,0,sa,360,300),drive(b,1,sb,840,300))
            sa=await wait(a,lambda s:s['party']['open']);sb=await wait(b,lambda s:s['party']['open']);print('PASS both pressure plates with movement inputs',flush=True)
            sa,sb=await asyncio.gather(drive(a,0,sa,580,300),drive(b,1,sb,620,300));await send(a,'party',action='use');await wait(a,lambda s:len(s['party']['carriers'])==1);await send(b,'party',action='use');sa=await wait(a,lambda s:len(s['party']['carriers'])==2);sb=await wait(b,lambda s:len(s['party']['carriers'])==2)
            sa,sb=await asyncio.gather(drive(a,0,sa,580,490),drive(b,1,sb,620,490));
            if sa['party']['phase']!='done':sa=await wait(a,lambda s:s['party']['phase']=='done')
            if sb['party']['phase']!='done':sb=await wait(b,lambda s:s['party']['phase']=='done')
            assert sa['party']['result']['success'] and sa['world']['coins']==5 and sb['world']['coins']==5;print('PASS cooperative crate delivery, shared rewards',flush=True)
            await send(a,'party',action='return');await wait(a,lambda s:s['party'] is None);await send(a,'party_invite',mode='race');inv=(await wait(b,lambda s:s.get('invite')))['invite'];await send(b,'invite_accept',id=inv['id']);sa=await wait(a,lambda s:bool(s.get('party')) and s['party']['phase']=='playing');x=actor(sa,0)['x'];await send(a,'move',dx=1,dy=0);await wait(a,lambda s:actor(s,0)['x']>x+1);await send(a,'party',action='boost');await wait(b,lambda s:s['party']['cars']['0']['boost']>s['now']);print('PASS live race velocity and boost synchronization',flush=True)
        await wait(a,lambda s:len(s['players'])==1 and s['party'] is None);print('PASS party disconnect cleanup',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('PARTY34');w.update(bridge=1,coins=0,materials=0);main.save({'code':'PARTY34','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8774'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8774/',timeout=.3);break
            except Exception:time.sleep(.1)
        asyncio.run(run());w=main.load('PARTY34');assert w['party']['records']['puzzle']['completed']==1 and w['coins']==5;print('PASS persisted party record and reward',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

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
    uri='ws://127.0.0.1:8773/ws/EXPLR33'
    async with websockets.connect(uri,max_queue=None) as a:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        async with websockets.connect(uri,max_queue=None) as b:
            await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
            sa=await wait(a,lambda s:len(s['players'])==2);sb=await wait(b,lambda s:len(s['players'])==2)
            for ws,i,st in [(a,0,sa),(b,1,sb)]:
                st=await drive(ws,i,st,910,335);await send(ws,'town',action='enter');st=await wait(ws,lambda s:actor(s,i)['scene']=='town');st=await drive(ws,i,st,870,460)
            await send(a,'town_invite');inv=(await wait(b,lambda s:bool(s.get('invite'))))['invite'];await send(b,'invite_accept',id=inv['id']);sa=await wait(a,lambda s:all(p['scene']=='sea' for p in s['players']));print('PASS real invitation and launch',flush=True)
            for x,y in [(620,475),(710,450)]:sa=await drive(a,0,sa,x,y)
            await send(a,'exploration',action='cast');sa=await wait(a,lambda s:'0' in s['exploration']['fishing']);f=sa['exploration']['fishing']['0'];await asyncio.sleep(max(0,f['bite']-time.time())+.15);await send(a,'exploration',action='hook');sa=await wait(a,lambda s:s['exploration']['fishing'].get('0',{}).get('phase')=='reel')
            for action in ['reel','reel','rest','reel','rest','reel']:
                old=sa['exploration']['fishing']['0']['last'];await asyncio.sleep(.85);await send(a,'exploration',action=action);sa=await wait(a,lambda s: '0' not in s['exploration']['fishing'] or s['exploration']['fishing']['0'].get('last',0)>old);print('  ',action,sa['exploration']['fishing'].get('0'),sa['world']['events'][-1],flush=True)
            assert sa['world']['exploration']['fish'];await wait(b,lambda s:bool(s['world']['exploration']['fish']));print('PASS live fishing and shared collection',flush=True)
            for x,y in [(620,475),(540,415)]:sa=await drive(a,0,sa,x,y)
            await send(a,'exploration',action='land');sa=await wait(a,lambda s:all(p['scene']=='island' for p in s['players']));sb=await wait(b,lambda s:all(p['scene']=='island' for p in s['players']));assert sa['world']['exploration']['islands'];print('PASS joint landing and journal',flush=True)
            for ws,i,st in [(a,0,sa),(b,1,sb)]:
                st=await drive(ws,i,st,465,480);st=await drive(ws,i,st,465,365)
            await send(a,'exploration',action='island_herbs');sa=await wait(a,lambda s:s['world']['life']['herbs']==3);await wait(b,lambda s:s['world']['life']['herbs']==3);print('PASS independent island movement and shared herbs',flush=True)
        await wait(a,lambda s:len(s['players'])==1 and actor(s,0)['scene']=='town');print('PASS disconnect safety on island',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('EXPLR33');w.update(coins=40,materials=10,bridge=1);main.save({'code':'EXPLR33','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8773'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8773/',timeout=.3);break
            except Exception:time.sleep(.1)
        asyncio.run(run());w=main.load('EXPLR33');assert w['exploration']['fish'] and w['exploration']['islands'] and len(w['exploration']['journal'])>=2;print('PASS persisted fish and travel journal',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

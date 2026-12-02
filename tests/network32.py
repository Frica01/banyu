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
    uri='ws://127.0.0.1:8770/ws/TOWN32'
    async with websockets.connect(uri) as a:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        async with websockets.connect(uri) as b:
            await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
            sa=await wait(a,lambda s:len(s['players'])==2);sb=await wait(b,lambda s:len(s['players'])==2)
            sa=await drive(a,0,sa,910,335);await send(a,'town',action='enter');sa=await wait(a,lambda s:actor(s,0)['scene']=='town');assert actor(sa,1)['scene']=='home'
            sb=await drive(b,1,sb,910,335);await send(b,'town',action='enter');sb=await wait(b,lambda s:all(p['scene']=='town' for p in s['players']));print('PASS actual independent town entry')
            sa=await drive(a,0,sa,420,400);await send(a,'town',action='plant',plot=0,crop='herb');sa=await wait(a,lambda s:'0' in s['world']['town']['plots']);assert sa['world']['coins']==39;await wait(b,lambda s:'0' in s['world']['town']['plots']);print('PASS shared farm synchronized')
            sa=await drive(a,0,sa,870,460);sb=await drive(b,1,sb,870,460);await send(a,'town_invite');inv=(await wait(b,lambda s:bool(s.get('invite'))))['invite'];await send(b,'invite_accept',id=inv['id']);sa=await wait(a,lambda s:all(p['scene']=='sea' for p in s['players']));assert sa['bond']['leader']==0;print('PASS actual sail invitation & consent')
            for x,y in [(620,475),(710,450),(710,175),(735,175)]:sa=await drive(a,0,sa,x,y)
            assert abs(actor(sa,1)['x']-actor(sa,0)['x']-22)<.01;await send(a,'town',action='cache');sa=await wait(a,lambda s:s['world']['town']['voyages']==1);assert sa['world']['coins']==47;assert sa['world']['materials']==12;print('PASS boat movement & shared cache')
            for x,y in [(710,450),(620,475),(260,475)]:sa=await drive(a,0,sa,x,y)
            await send(a,'town',action='dock');await wait(b,lambda s:all(p['scene']=='town' for p in s['players']));print('PASS return both players to town')
            await send(a,'town_invite');inv=(await wait(b,lambda s:bool(s.get('invite'))))['invite'];await send(b,'invite_accept',id=inv['id']);await wait(a,lambda s:all(p['scene']=='sea' for p in s['players']));
        await wait(a,lambda s:len(s['players'])==1 and actor(s,0)['scene']=='town');print('PASS disconnect returns remaining player safely')
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('TOWN32');w.update(coins=40,materials=10,bridge=1);main.save({'code':'TOWN32','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8770'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8770/',timeout=.3);break
            except Exception:time.sleep(.1)
        asyncio.run(run());w=main.load('TOWN32');assert w['town']['voyages']==1 and w['town']['plots']['0']['crop']=='herb';print('PASS SQLite persisted farm and voyage rewards')
    finally:proc.terminate();proc.wait(timeout=5)

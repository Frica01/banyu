"""Real dual WebSocket idle traffic, malformed move, autonomous challenge settlement."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
async def wait(ws,pred,timeout=8):
    async with asyncio.timeout(timeout):
        while True:
            s=json.loads(await ws.recv())
            if s.get('type')=='state' and pred(s):return s
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def drive(ws,i,s,x,y):
    for _ in range(120):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if n<13:return s
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/n,dy=dy/n,autoPortal=False)
        s=await wait(ws,lambda v:math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4)
    raise AssertionError((actor(s,i),x,y))
async def count_idle(a,b):
    # Drain queued packets from login, then sample B while both clients send idle moves.
    while True:
        try:await asyncio.wait_for(b.recv(),.04)
        except asyncio.TimeoutError:break
    async def idle():
        for _ in range(24):
            await send(a,'move',dx=0,dy=0);await send(b,'move',dx=0,dy=0);await asyncio.sleep(.075)
    task=asyncio.create_task(idle());n=0;end=time.monotonic()+1.9
    while time.monotonic()<end:
        try:
            msg=json.loads(await asyncio.wait_for(b.recv(),end-time.monotonic()));n+=msg.get('type')=='state'
        except asyncio.TimeoutError:break
    await task
    assert 1<=n<=12,n
    print(f'PASS idle snapshots: {n} received over 1.9s for 48 zero-movement packets from both clients',flush=True)
async def run():
    uri='ws://127.0.0.1:8789/ws/PLAY49'
    async with websockets.connect(uri,max_queue=None) as a,websockets.connect(uri,max_queue=None) as b:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sa=await wait(a,lambda s:len(s['players'])==2);sb=await wait(b,lambda s:len(s['players'])==2)
        await count_idle(a,b)
        for dx in ([],None,{},10**400):await send(a,'move',dx=dx,dy=0)
        await send(a,'ping')
        async with asyncio.timeout(5):
            while json.loads(await a.recv()).get('type')!='pong':pass
        print('PASS malformed/overflow movement does not disconnect',flush=True)
        sa=await wait(a,lambda s:len(s['players'])==2);sb=await wait(b,lambda s:len(s['players'])==2)
        for x,y in [(510,310),(760,310),(850,200)]:sa=await drive(a,0,sa,x,y)
        for x,y in [(510,310),(760,310),(850,200)]:sb=await drive(b,1,sb,x,y)
        await send(a,'action',action='park');sa=await wait(a,lambda s:bool(s['race']));sb=await wait(b,lambda s:bool(s['race']));print('PASS both actual movements and legacy star challenge starts',flush=True)
        await asyncio.sleep(max(0,sa['race']['start']-time.time())+.2)
        await send(a,'star',index=sa['race']['target'][0]);sa=await wait(a,lambda s:s['race'] and s['race']['scores'][0]==1)
        # No outgoing app messages from either client until the server settles.
        sa=await wait(a,lambda s:s['race'] is None and s['world']['coins']==1,timeout=25)
        sb=await wait(b,lambda s:s['race'] is None and s['world']['coins']==1,timeout=25)
        print('PASS server ends round and synchronizes single reward with no client gameplay messages',flush=True)
        await send(a,'ping');await wait(a,lambda s:s['world']['coins']==1);print('PASS world stays responsive after autonomous settlement',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('PLAY49');w['bridge']=1;main.save({'code':'PLAY49','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8789'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8789/healthz',timeout=.3);break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run());w=main.load('PLAY49');assert w['coins']==1;assert sum('星星挑战结束' in e for e in w['events'])==1;print('PASS SQLite exactly-once reward',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

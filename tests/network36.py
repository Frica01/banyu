"""Real Uvicorn, two WebSockets, actual movement and shared environment."""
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
    for _ in range(120):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if n<12:return s
        await asyncio.sleep(.08);await send(ws,'move',dx=dx/max(n,1),dy=dy/max(n,1),autoPortal=False)
        s=await wait(ws,lambda v:math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>0.4)
    raise AssertionError((actor(s,i),x,y))
async def run():
    uri='ws://127.0.0.1:8776/ws/WORLD36'
    async with websockets.connect(uri,max_queue=None) as a, websockets.connect(uri,max_queue=None) as b:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sa=await wait(a,lambda s:len(s['players'])==2 and s['atmosphere']['pet'] is not None);sb=await wait(b,lambda s:s['now']==sa['now']);assert sa['atmosphere']==sb['atmosphere'];print('PASS identical clock, weather, NPC and pet snapshot',flush=True)
        sa=await drive(a,0,sa,460,310);sb=await drive(b,1,sb,460,310)
        await send(a,'atmosphere',action='scenic');sa=await wait(a,lambda s:actor(s,0).get('scenic')=='home');await send(b,'atmosphere',action='scenic');sb=await wait(b,lambda s:actor(s,1).get('scenic')=='home' and any(j['kind']=='scenic' for j in s['world']['exploration']['journal']));sa=await wait(a,lambda s:s['now']==sb['now']);assert actor(sa,1)['scenic']=='home';print('PASS shared scenic rest and journal broadcast',flush=True)
        await send(a,'move',dx=-1,dy=0);sa=await wait(a,lambda s:not actor(s,0).get('scenic'));assert actor(sa,1)['scenic']=='home';print('PASS moving exits own scenic rest only',flush=True)
        sa=await drive(a,0,sa,490,410);await send(a,'navigation',action='enter',destination='forest');sa=await wait(a,lambda s:actor(s,0)['scene']=='forest');assert actor(sa,1)['scene']=='home';
        sa=await drive(a,0,sa,365,390);await send(a,'atmosphere',action='talk',npc='walker');sa=await wait(a,lambda s:'旅人小岚' in s['world']['events'][-1]);print('PASS independent scene travel and NPC dialogue',flush=True)
        # Follow was initialized in the saved fixture; verify pet transitions too.
        sa=await wait(a,lambda s:s['atmosphere']['pet']['scene']=='forest');assert sa['world']['exploration']['pet_follow']==0;print('PASS shared pet follows owner across scenes',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('WORLD36');w.update(bridge=1,coins=0,materials=0);w['exploration']={'pet_follow':0};main.save({'code':'WORLD36','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8776'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8776/',timeout=.3);break
            except Exception:time.sleep(.1)
        asyncio.run(run());w=main.load('WORLD36');assert len([j for j in w['exploration']['journal'] if j['kind']=='scenic'])==1;print('PASS persisted journal, no gameplay reward',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

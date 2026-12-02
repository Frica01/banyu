"""Real two-client movement, discovery and persistent rewards."""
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
async def drive(ws,i,s,x,y,dest=None):
    for _ in range(150):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if dest and p['scene']==dest:return s
        if n<12 and not dest:return s
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/max(n,1),dy=dy/max(n,1),autoPortal=False)
        s=await wait(ws,lambda v:actor(v,i)['scene']!=p['scene'] or math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4)
    raise AssertionError((actor(s,i),x,y,dest))
async def run():
 uri='ws://127.0.0.1:8784/ws/HOME44'
 async with websockets.connect(uri,max_queue=None) as a:
  await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
  sa=await wait(a,lambda s:len(s['players'])==1);sa=await drive(a,0,sa,570,200);await send(a,'life',action='tree_plant');sa=await wait(a,lambda s:s['world']['home44']['tree']['contributors']==[0]);assert sa['world']['home44']['tree']['planted_at'] is None;print('PASS first player prepares tree alone',flush=True)
 async with websockets.connect(uri,max_queue=None) as b:
  await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
  sb=await wait(b,lambda s:len(s['players'])==1);assert sb['world']['home44']['tree']['contributors']==[0];sb=await drive(b,1,sb,570,200);await send(b,'life',action='tree_plant');sb=await wait(b,lambda s:s['world']['home44']['tree']['planted_at'] is not None);assert sb['world']['home44']['tree']['contributors']==[0,1];print('PASS partner plants asynchronously',flush=True)
  await asyncio.sleep(.3);await send(b,'life',action='tree_water');sb=await wait(b,lambda s:s['world']['home44']['tree']['watered_by']==[1]);await asyncio.sleep(.3);await send(b,'life',action='tree_water');sb=await wait(b,lambda s:'浇过' in s['world']['events'][-1]);assert sb['world']['home44']['tree']['watered_by']==[1];print('PASS watering duplicate protection',flush=True)
  sb=await drive(b,1,sb,570,270);await asyncio.sleep(.35);await send(b,'life',action='flower_plant',bed=1,flower='rose');sb=await wait(b,lambda s:'1' in s['world']['home44']['flowers']);print('PASS rose planting through movement',flush=True)
  async with websockets.connect(uri,max_queue=None) as a:
   await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
   sa=await wait(a,lambda s:len(s['players'])==2);assert sa['world']['home44']['flowers']['1']['kind']=='rose' and sa['world']['home44']['tree']['watered_by']==[1];sa=await drive(a,0,sa,570,200);await send(a,'life',action='tree_water');sa=await wait(a,lambda s:len(s['world']['home44']['tree']['watered_by'])==2);await wait(b,lambda s:len(s['world']['home44']['tree']['watered_by'])==2);print('PASS shared updates after reconnect',flush=True)
with tempfile.TemporaryDirectory() as tmp:
 db=Path(tmp)/'world.db';main.DB=db;w=main.load('HOME44');w.update(bridge=1,coins=0,materials=0);main.save({'code':'HOME44','world':w})
 proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8784'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for _ in range(60):
   try:urllib.request.urlopen('http://127.0.0.1:8784/',timeout=.3);break
   except Exception:time.sleep(.1)
  asyncio.run(run());w=main.load('HOME44');assert w['home44']['tree']['watered_by']==[1,0] and w['home44']['flowers']['1']['kind']=='rose';assert len([j for j in w['exploration']['journal'] if j['kind']=='home'])==1;print('PASS SQLite persistent tree, rose, journal',flush=True)
 finally:proc.terminate();proc.wait(timeout=5)

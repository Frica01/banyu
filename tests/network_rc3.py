"""Run the actual client A* solver on a server snapshot and send real movement vectors.
Browser touch events are covered separately in render_rc3.py (mock transport)."""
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
def route(s,i,dst):
    p=actor(s,i);g=s['navigation']['geometry'][p['scene']];args=json.dumps([g,[p['x'],p['y']],dst]);js="import {terrainRoute} from './static/world25.js'; const a=JSON.parse(process.argv[1]);console.log(JSON.stringify(terrainRoute(...a)));"
    path=json.loads(subprocess.check_output(['node','--input-type=module','-e',js,args],cwd=ROOT));assert path;return path
async def drive(ws,i,s,dst):
    for x,y in route(s,i,dst)[1:]:
        for _ in range(90):
            p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
            if n<9:break
            await asyncio.sleep(.075);await send(ws,'move',dx=dx/max(22,n),dy=dy/max(22,n),autoPortal=False)
            s=await wait(ws,lambda v:math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4)
            assert actor(s,i)['scene']==p['scene']
        else:raise AssertionError('failed to reach waypoint')
    return s
async def run():
    uri='ws://127.0.0.1:8793/ws/TOUCH3'
    async with websockets.connect(uri,max_queue=None) as a,websockets.connect(uri,max_queue=None) as b:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sa=await wait(a,lambda s:len(s['players'])==2);await wait(b,lambda s:len(s['players'])==2)
        sa=await drive(a,0,sa,[490,410]);assert actor(sa,0)['scene']=='home';assert math.dist([actor(sa,0)['x'],actor(sa,0)['y']],[490,410])<10;print('PASS client route + real movement reaches gate without auto-portal',flush=True)
        await send(a,'navigation',action='enter',destination='forest');sa=await wait(a,lambda s:actor(s,0)['scene']=='forest');sb=await wait(b,lambda s:actor(s,0)['scene']=='forest');assert actor(sb,1)['scene']=='home';print('PASS explicit selected portal and independent partner scene',flush=True)
        sa=await drive(a,0,sa,[520,365]);await send(a,'atmosphere',action='gather',target='forest_herb');sa=await wait(a,lambda s:s['world']['life']['herbs']==2);sb=await wait(b,lambda s:s['world']['life']['herbs']==2);print('PASS explicit ecology interaction after route, shared authoritative reward',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('TOUCH3');w['bridge']=1;main.save({'code':'TOUCH3','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8793'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8793/healthz',timeout=.3);break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run());assert main.load('TOUCH3')['life']['herbs']==2;print('PASS persisted reward',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

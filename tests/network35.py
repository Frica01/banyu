"""Actual Uvicorn and two WebSockets, movement-driven world travel."""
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
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/max(n,1),dy=dy/max(n,1),autoPortal=True)
        s=await wait(ws,lambda v:actor(v,i)['scene']!=p['scene'] or math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>0.4)
    raise AssertionError((actor(s,i),x,y,dest))
async def run():
    uri='ws://127.0.0.1:8775/ws/WORLD35'
    async with websockets.connect(uri,max_queue=None) as a, websockets.connect(uri,max_queue=None) as b:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sa=await wait(a,lambda s:len(s['players'])==2);sb=await wait(b,lambda s:len(s['players'])==2)
        sa=await drive(a,0,sa,490,410,'forest');assert actor(sa,1)['scene']=='home';print('PASS physical home-to-forest gate; partner remains home',flush=True)
        sa=await drive(a,0,sa,480,370);sa=await drive(a,0,sa,600,300);await send(a,'navigation',action='survey');sa=await wait(a,lambda s:'mountain' in s['world']['unlocked']);print('PASS forest survey unlocks mountain',flush=True)
        sa=await drive(a,0,sa,750,300);sa=await drive(a,0,sa,940,265,'mountain');sa=await drive(a,0,sa,480,365);sa=await drive(a,0,sa,600,300);sa=await drive(a,0,sa,750,300);sa=await drive(a,0,sa,940,265,'town');print('PASS physical forest-to-mountain-to-town gates',flush=True)
        await asyncio.sleep(1.3);await send(a,'navigation',action='travel',destination='home');sa=await wait(a,lambda s:actor(s,0)['scene']=='home');assert {'home','forest','mountain','town'}<=set(sa['world']['navigation']['0']);assert 'town' not in sa['world']['navigation']['1'];print('PASS personal visitation and fast travel',flush=True)
        await asyncio.sleep(1.3);await send(a,'navigation',action='travel',destination='town');sa=await wait(a,lambda s:actor(s,0)['scene']=='town');sb=await wait(b,lambda s:actor(s,0)['scene']=='town');sb=await drive(b,1,sb,490,300);sb=await drive(b,1,sb,910,335,'town');print('PASS separate travel to same town',flush=True)
        sa=await drive(a,0,sa,870,460);sb=await drive(b,1,sb,870,460);await send(a,'town_invite',destination='moon');iv=(await wait(b,lambda s:s.get('invite') and s['invite']['kind']=='sail'))['invite'];assert iv['destination']=='moon';await send(b,'invite_accept',id=iv['id']);sa=await wait(a,lambda s:actor(s,0)['scene']=='sea');v=sa['exploration']['voyage'];assert v['destinations'][0]=='moon' and len(set(v['destinations']))==2;print('PASS destination choice and shared two-island voyage',flush=True)
        sa=await drive(a,0,sa,540,395);await send(a,'exploration',action='land');sa=await wait(a,lambda s:actor(s,0)['scene']=='island');assert sa['exploration']['voyage']['island']=='moon';await send(a,'navigation',action='travel',destination='home');await wait(a,lambda s:'不能快速旅行' in s['world']['events'][-1]);await asyncio.sleep(.2);await send(a,'exploration',action='embark');sa=await wait(a,lambda s:actor(s,0)['scene']=='sea');print('PASS land, reject solo teleport, jointly embark',flush=True)
        sa=await drive(a,0,sa,830,445);await send(a,'exploration',action='land');sa=await wait(a,lambda s:actor(s,0)['scene']=='island');assert sa['exploration']['voyage']['island']!= 'moon';await asyncio.sleep(.2);await send(a,'exploration',action='embark');sa=await wait(a,lambda s:actor(s,0)['scene']=='sea');print('PASS second island without returning to town',flush=True)
        sa=await drive(a,0,sa,260,475);await send(a,'town',action='dock');sa=await wait(a,lambda s:actor(s,0)['scene']=='town');assert actor(sa,1)['scene']=='town';print('PASS both safely return to port',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('WORLD35');w.update(bridge=1,coins=0,materials=0);main.save({'code':'WORLD35','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8775'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8775/',timeout=.3);break
            except Exception:time.sleep(.1)
        asyncio.run(run());w=main.load('WORLD35');assert len(w['exploration']['islands'])==2 and 'mountain' in w['navigation']['0'];print('PASS persisted visit and island discoveries',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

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
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/max(n,1),dy=dy/max(n,1),autoPortal=True)
        s=await wait(ws,lambda v:actor(v,i)['scene']!=p['scene'] or math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4)
    raise AssertionError((actor(s,i),x,y,dest))
async def run():
    uri='ws://127.0.0.1:8781/ws/WORLD41'
    async with websockets.connect(uri,max_queue=None) as a,websockets.connect(uri,max_queue=None) as b:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sa=await wait(a,lambda s:len(s['players'])==2);sb=await wait(b,lambda s:len(s['players'])==2)
        assert 'cave' not in sa['navigation']['names']
        sa=await drive(a,0,sa,490,410,'forest');sa=await drive(a,0,sa,320,245);await send(a,'navigation',action='discover',target='clue');sa=await wait(a,lambda s:'clue' in s['secrets']['found']);sb=await wait(b,lambda s:'cave' in s['navigation']['names']);print('PASS clue discovery and shared cave unlock',flush=True)
        sa=await drive(a,0,sa,320,445);sa=await drive(a,0,sa,865,460,'cave');print('PASS actual cave entrance',flush=True)
        sa=await drive(a,0,sa,840,505);sa=await drive(a,0,sa,865,300);await send(a,'navigation',action='discover',target='cache');sa=await wait(a,lambda s:'请伙伴' in s['world']['events'][-1]);assert sa['world']['coins']==0;print('PASS solo cache rejected',flush=True)
        sb=await drive(b,1,sb,490,410,'forest');sb=await drive(b,1,sb,320,460);sb=await drive(b,1,sb,865,460,'cave');sb=await drive(b,1,sb,840,505);sb=await drive(b,1,sb,865,300);await send(b,'navigation',action='discover',target='cache');sb=await wait(b,lambda s:'cache' in s['secrets']['found']);sa=await wait(a,lambda s:'cache' in s['secrets']['found']);assert sa['world']['coins']==12 and sb['world']['coins']==12;await send(a,'navigation',action='discover',target='cache');sa=await wait(a,lambda s:'已经发现' in s['world']['events'][-1]);assert sa['world']['coins']==12;print('PASS cooperative reward and duplicate protection',flush=True)
        await send(a,'navigation',action='travel',destination='home');sa=await wait(a,lambda s:'步行往返' in s['world']['events'][-1]);assert actor(sa,0)['scene']=='cave';sa=await drive(a,0,sa,840,505);sa=await drive(a,0,sa,245,505,'forest');assert actor(sa,1)['scene']=='cave';print('PASS independent safe exit, fast travel blocked',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('WORLD41');w.update(bridge=1,coins=0,materials=0);main.save({'code':'WORLD41','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8781'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8781/',timeout=.3);break
            except Exception:time.sleep(.1)
        asyncio.run(run());w=main.load('WORLD41');assert {'clue','cache'}<=set(w['secrets41']['found']) and w['coins']==12 and w['materials']==3;assert 'cave' in w['navigation']['0'] and 'cave' in w['navigation']['1'];assert len([j for j in w['exploration']['journal'] if j['kind']=='discovery'])==2;print('PASS SQLite shared discoveries and personal visits',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

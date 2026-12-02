"""Actual Uvicorn + two WebSockets: consent, cancellation and persisted postcards."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
URI='ws://127.0.0.1:8757/ws/DATE57'
async def wait(ws,pred):
    async with asyncio.timeout(15):
        while True:
            s=json.loads(await ws.recv())
            if s.get('type')=='state' and pred(s):return s
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def login(ws,token,name):
    await send(ws,'hello',token=token*32,name=name);return json.loads(await ws.recv())['id']
async def drive(ws,i,s,x,y):
    for _ in range(120):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if n<8:return s
        await asyncio.sleep(.07);await send(ws,'move',dx=dx/max(n,1),dy=dy/max(n,1),autoPortal=False)
        s=await wait(ws,lambda v:math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4)
    raise AssertionError((actor(s,i),x,y))
async def invitation(a,b):
    await send(a,'date_invite',spot='garden');s=await wait(b,lambda s:(s['invite'] or {}).get('kind')=='date_garden');assert not s['dates57']['active'];return s['invite']['id']
async def accept(a,b):
    inv=await invitation(a,b);await send(b,'invite_accept',id=inv);sa=await wait(a,lambda s:s['dates57']['active']);sb=await wait(b,lambda s:s['dates57']['active']);assert sa['dates57']['active']['id']==sb['dates57']['active']['id'];return sa
async def run():
    async with websockets.connect(URI,max_queue=None) as a, websockets.connect(URI,max_queue=None) as b:
        assert await login(a,'a','A')==0;assert await login(b,'b','B')==1
        s=await wait(a,lambda s:len(s['players'])==2);assert len(s['dates57']['spots'])==5;await send(a,'date_invite',spot='garden');s=await wait(a,lambda s:any('抵达' in v for v in s['world']['events']));assert not s['invite'];print('PASS remote invite rejected; five locations',flush=True)
        s=await drive(a,0,s,543,295);sb=await wait(b,lambda s:len(s['players'])==2);sb=await drive(b,1,sb,587,295)
        inv=await invitation(a,b);await send(b,'invite_reject',id=inv);await wait(a,lambda s:not s['invite'] and not s['dates57']['active']);print('PASS explicit reject',flush=True)
        s=await accept(a,b);start=s['dates57']['active']['started'];id=s['dates57']['active']['id'];assert abs(actor(s,0)['x']-actor(s,1)['x'])==44;print('PASS shared start and safe separate seats',flush=True)
        await send(a,'date57',action='save',id=id);await wait(a,lambda s:any('坐一小会儿' in v for v in s['world']['events']));s=await wait(b,lambda s:s['dates57']['active'] and s['dates57']['active']['moment']);assert s['now']-start>=8;print('PASS natural moment after elapsed time',flush=True)
        await send(b,'date57',action='save',id=id);s=await wait(a,lambda s:len(s['world'].get('dates57',{}).get('album',[]))==1);await send(a,'date57',action='save',id=id);s=await wait(a,lambda s:any('已收藏' in v for v in s['world']['events']) and s['dates57']['active']['saved']);assert len(s['world']['dates57']['album'])==1 and s['world']['coins']==0;print('PASS shared once-only postcard without rewards',flush=True)
        await send(b,'move',dx=0,dy=1,autoPortal=False);await wait(a,lambda s:not s['dates57']['active']);print('PASS movement cancels for both',flush=True)
        s=await accept(a,b);await b.close();await wait(a,lambda s:len(s['players'])==1 and not s['dates57']['active']);print('PASS disconnect cancels',flush=True)
def start(db):
    p=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8757','--log-level','warning'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for _ in range(60):
        try:urllib.request.urlopen('http://127.0.0.1:8757/healthz',timeout=.3);return p
        except Exception:time.sleep(.1)
    p.terminate();raise RuntimeError('server unavailable')
async def reopen():
    async with websockets.connect(URI,max_queue=None) as b:
        assert await login(b,'b','B')==1;s=await wait(b,lambda s:len(s['players'])==1);assert len(s['world']['dates57']['album'])==1 and not s['dates57']['active'];print('PASS restart retains postcard, not transient session',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('DATE57');w.update(bridge=0,coins=0,materials=0);main.save({'code':'DATE57','world':w});p=start(db)
    try:asyncio.run(run())
    finally:p.terminate();p.wait(timeout=5)
    p=start(db)
    try:asyncio.run(reopen())
    finally:p.terminate();p.wait(timeout=5)

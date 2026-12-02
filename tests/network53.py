"""Real sockets: solo and asynchronous editing, revision and persistence."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
async def wait(ws,pred):
    async with asyncio.timeout(10):
        while True:
            s=json.loads(await ws.recv())
            if s.get('type')=='state' and pred(s):return s
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def drive(ws,i,s,x,y):
    for _ in range(120):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if n<12:return s
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/max(n,1),dy=dy/max(n,1),autoPortal=False)
        s=await wait(ws,lambda v: math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4)
    raise AssertionError((actor(s,i),x,y))
async def run():
    uri='ws://127.0.0.1:8753/ws/WORLD53'
    async with websockets.connect(uri,max_queue=None) as a:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        sa=await wait(a,lambda s:len(s['players'])==1)
        sa=await drive(a,0,sa,360,245);await send(a,'life',action='enter');sa=await wait(a,lambda s:actor(s,0)['scene']=='interior')
        await asyncio.sleep(.3);await send(a,'life',action='layout_place',revision=0,item='sofa',starter=True,x=390,y=320)
        sa=await wait(a,lambda s:s['world']['home53']['revision']==1);assert sa['world']['coins']==0 and sa['world']['materials']==0;print('PASS solo starter placement, no currency cost',flush=True)
    async with websockets.connect(uri,max_queue=None) as b,websockets.connect(uri,max_queue=None) as a:
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sb=await wait(b,lambda s:len(s['players'])==1);assert sb['world']['interior'][0]['pos']==[390,320] and sb['world']['home53']['changes'][0]['by']==0;print('PASS partner later sees persistent gift and change',flush=True)
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        sa=await wait(a,lambda s:len(s['players'])==2);sb=await wait(b,lambda s:len(s['players'])==2)
        sb=await drive(b,1,sb,360,245);await send(b,'life',action='enter');sb=await wait(b,lambda s:actor(s,1)['scene']=='interior')
        await asyncio.sleep(.3);await send(b,'life',action='layout_move',revision=1,slot=0,x=720,y=330);sb=await wait(b,lambda s:s['world']['home53']['revision']==2);sa=await wait(a,lambda s:s['world']['home53']['revision']==2);assert sa['world']['interior']==sb['world']['interior'];assert [720,330,30] in sa['navigation']['geometry']['interior']['circles'];print('PASS partner move and shared collision geometry',flush=True)
        await send(a,'life',action='layout_theme',revision=1,theme='rose');sa=await wait(a,lambda s:any('家园已更新' in e for e in s['world']['events']));assert sa['world']['home53']['theme']=='classic';print('PASS stale edit rejected',flush=True)
        await asyncio.sleep(.35);await send(b,'life',action='layout_theme',revision=2,theme='sage');sa=await wait(a,lambda s:s['world']['home53']['revision']==3);assert sa['world']['home53']['theme']=='sage';print('PASS theme synchronized',flush=True)
        await asyncio.sleep(.3);await send(b,'life',action='layout_store',revision=3,slot=0);sa=await wait(a,lambda s:s['world']['home53']['revision']==4);assert sa['world']['coins']==0 and 'sofa' in sa['world']['home53']['starter'];print('PASS starter returns to stock, not currency',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('WORLD53');w.update(bridge=1,coins=0,materials=0,interior=[]);main.save({'code':'WORLD53','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8753','--log-level','warning'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8753/healthz',timeout=.3);break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run());w=main.load('WORLD53');assert w['home53']['theme']=='sage' and w['home53']['revision']==4 and len(w['home53']['starter'])==3;print('PASS SQLite persistence',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

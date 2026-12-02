"""Real sockets: solo and asynchronous pet care, shared gifts and persistence."""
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
async def inside(ws,i,s):
    s=await drive(ws,i,s,360,245);await send(ws,'life',action='enter');s=await wait(ws,lambda v:actor(v,i)['scene']=='interior');return await drive(ws,i,s,480+i*30,475)
async def pet(ws,action,**kw):
    await asyncio.sleep(.3);await send(ws,'exploration',action=action,**kw)
async def run():
    uri='ws://127.0.0.1:8755/ws/GARDEN55'
    async with websockets.connect(uri,max_queue=None) as a:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        sa=await wait(a,lambda s:len(s['players'])==1);sa=await drive(a,0,sa,570,270)
        await send(a,'life',action='flower_plant',bed=0,flower='rose');sa=await wait(a,lambda s:'0' in s['world']['home44']['flowers']);print('PASS solo planting',flush=True)
    await asyncio.sleep(2.3)
    async with websockets.connect(uri,max_queue=None) as b:
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sb=await wait(b,lambda s:len(s['players'])==1);assert sb['world']['home44']['flowers']['0']['ready']<=sb['now'];print('PASS offline flower maturation',flush=True)
        sb=await drive(b,1,sb,570,270);await send(b,'life',action='flower_harvest',bed=0);sb=await wait(b,lambda s:s['world']['garden55']['stems'].get('rose')==2);print('PASS partner harvest',flush=True)
        await asyncio.sleep(.35);await send(b,'life',action='flower_craft',flower='rose');sb=await wait(b,lambda s:s['world']['garden55']['bouquets'].get('rose')==1);print('PASS craft shared bouquet',flush=True)
        await asyncio.sleep(.35);await send(b,'life',action='flower_gift',flower='rose',text='给你');sb=await wait(b,lambda s:len(s['world'].get('mail42',[]))==1);assert sb['world']['garden55']['bouquets']['rose']==0;print('PASS consumes bouquet and sends offline mail',flush=True)
    async with websockets.connect(uri,max_queue=None) as a:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        sa=await wait(a,lambda s:len(s['players'])==1);assert sa['world']['mail42'][0]['to']==0 and '给你' in sa['world']['mail42'][0]['text'];print('PASS recipient sees gift on reconnect',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('GARDEN55');w.update(bridge=1,coins=0,materials=0,interior=[]);main.save({'code':'GARDEN55','world':w})
    proc=subprocess.Popen([sys.executable,'-c',"import life,uvicorn;life.FLOWER_SECONDS['rose']=2;uvicorn.run('main:app',host='127.0.0.1',port=8755,log_level='warning')"],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8755/healthz',timeout=.3);break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run());w=main.load('GARDEN55');assert w['garden55']['bouquets']['rose']==0 and len(w['mail42'])==1;print('PASS SQLite persistence',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

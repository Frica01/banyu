"""Actual Uvicorn + two WebSockets, not a browser test."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
async def wait(ws,pred):
    async with asyncio.timeout(12):
        while True:
            s=json.loads(await ws.recv())
            if s.get('type')=='state' and pred(s):return s
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def invite(a,b,mode):
    await send(a,'interaction',action=mode);s=await wait(b,lambda s:s.get('invite',{}).get('kind')==mode if s.get('invite') else False);inv=s['invite'];assert not s['bond'];await send(b,'invite_accept',id=inv['id']);return await wait(a,lambda s:(s.get('bond') or {}).get('mode')==mode)
async def run():
    uri='ws://127.0.0.1:8751/ws/WORLD51'
    async with websockets.connect(uri,max_queue=None) as a, websockets.connect(uri,max_queue=None) as b:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        s=await wait(a,lambda s:len(s['players'])==2);assert s['atmosphere']['dayDuration']==300
        s=await invite(a,b,'hug');start=s['bond']['started'];other=await wait(b,lambda v:(v.get('bond') or {}).get('mode')=='hug');assert other['bond']['started']==start and s['bond']['poseVersion']==1
        def gap(s):return math.dist((actor(s,0)['x'],actor(s,0)['y']),(actor(s,1)['x'],actor(s,1)['y']))
        s=await wait(a,lambda s:(s.get('bond') or {}).get('mode')=='hug' and gap(s)<27);q=await wait(b,lambda s:(s.get('bond') or {}).get('mode')=='hug' and gap(s)<27);assert abs(gap(s)-gap(q))<1.1;print('PASS both clients see same hug hold',flush=True)
        s=await wait(a,lambda s:(s.get('bond') or {}).get('mode')=='hug' and s['now']>start+3.2 and gap(s)>28);assert gap(s)<36.1;print('PASS timed separation before completion',flush=True)
        s=await wait(a,lambda s:not s.get('bond') and any(j['kind']=='companion' for j in s['world']['exploration']['journal']));assert abs(gap(s)-36)<.01;print('PASS return to original gap and one memory',flush=True)
        s=await invite(a,b,'hand');initial=actor(s,0)['y'];other_y=actor(s,1)['y']
        for _ in range(7):
            await asyncio.sleep(.09);await send(a,'move',dx=0,dy=1,autoPortal=False)
        s=await wait(a,lambda s:(s.get('bond') or {}).get('distance',0)>40);distance=s['bond']['distance'];q=await wait(b,lambda s:(s.get('bond') or {}).get('distance',0)>=distance);assert s['bond']['started']==q['bond']['started'];assert abs((actor(s,0)['y']-initial)-(actor(s,1)['y']-other_y))<.01;print('PASS shared walking distance and phase',flush=True)
        await send(b,'move',dx=-1,dy=0,autoPortal=False);await wait(a,lambda s:not s.get('bond'));print('PASS either partner cancels',flush=True)
        s=await invite(a,b,'hug');await b.close();await wait(a,lambda s:len(s['players'])==1 and not s.get('bond'));print('PASS disconnect cancels hug',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('WORLD51');w.update(bridge=1,coins=0,materials=0);main.save({'code':'WORLD51','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8751'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8751/',timeout=.3);break
            except Exception:time.sleep(.1)
        asyncio.run(run());w=main.load('WORLD51');assert len([j for j in w['exploration']['journal'] if j['kind']=='companion'])==1;print('PASS persisted completed memory only',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

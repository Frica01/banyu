"""Actual Uvicorn two-client heartbeat, position recovery, duplicate login, online backup."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math,sqlite3
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main,backup
async def wait(ws,pred):
    async with asyncio.timeout(8):
        while True:
            s=json.loads(await ws.recv())
            if pred(s):return s
async def state(ws,pred=lambda s:True):return await wait(ws,lambda s:s.get('type')=='state' and pred(s))
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def login(ws,letter,i):
    await ws.send(json.dumps({'token':letter*32,'name':letter}));assert (await wait(ws,lambda s:s['type']=='welcome'))['id']==i
async def run(db,tmp):
    uri='ws://127.0.0.1:8785/ws/STAB45'
    async with websockets.connect(uri,max_queue=None) as a, websockets.connect(uri,max_queue=None) as b:
        await login(a,'a',0);await login(b,'b',1);sa=await state(a,lambda s:len(s['players'])==2)
        await a.send('[]');await send(a,'ping');await wait(a,lambda s:s.get('type')=='pong');print('PASS ping/pong and invalid non-object packet tolerated',flush=True)
        for _ in range(100):
            p=actor(sa,0);dx=490-p['x'];dy=410-p['y'];n=math.hypot(dx,dy)
            if n<15:break
            await asyncio.sleep(.08);await send(a,'move',dx=dx/n,dy=dy/n,autoPortal=False);sa=await state(a,lambda s:math.dist((actor(s,0)['x'],actor(s,0)['y']),(p['x'],p['y']))>.5)
        await send(a,'navigation',action='enter',destination='forest');sa=await state(a,lambda s:actor(s,0)['scene']=='forest');pos=(actor(sa,0)['x'],actor(sa,0)['y']);await a.close();await state(b,lambda s:len(s['players'])==1)
        async with websockets.connect(uri,max_queue=None) as a2:
            await login(a2,'a',0);sa=await state(a2,lambda s:len(s['players'])==2);assert actor(sa,0)['scene']=='forest' and (actor(sa,0)['x'],actor(sa,0)['y'])==pos;print('PASS disconnect restores actual forest position',flush=True)
            async with websockets.connect(uri,max_queue=None) as a3:
                await login(a3,'a',0);sa=await state(a3,lambda s:len(s['players'])==2);assert actor(sa,0)['scene']=='forest';await a2.wait_closed();assert a2.close_code==4001;print('PASS duplicate login replaces old socket and preserves safe position',flush=True)
                await send(a3,'look');await state(b,lambda s:actor(s,0)['look']==1);snap=backup.backup(db,Path(tmp)/'snapshot.db');
                with sqlite3.connect(snap) as c:assert c.execute('PRAGMA integrity_check').fetchone()==('ok',);w=json.loads(c.execute("SELECT state FROM worlds WHERE code='STAB45'").fetchone()[0]);assert w['profiles']['0']==1
                print('PASS consistent SQLite snapshot while both players online',flush=True)
                await send(a3,'ping');await wait(a3,lambda s:s.get('type')=='pong');print('PASS room remains responsive after backup',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('STAB45');w['bridge']=1;main.save({'code':'STAB45','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8785'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                assert json.load(urllib.request.urlopen('http://127.0.0.1:8785/healthz',timeout=.3))['status']=='ok';break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('health check did not start')
        print('PASS actual HTTP health endpoint',flush=True);asyncio.run(run(db,tmp))
    finally:proc.terminate();proc.wait(timeout=5)

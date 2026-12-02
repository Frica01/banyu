"""Two real Uvicorn WebSockets: wardrobe selection, validation, save, reconnect."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main

async def wait(ws,pred):
    async with asyncio.timeout(6):
        while True:
            m=json.loads(await ws.recv())
            if m.get('type')=='state' and pred(m):return m

def look(m,idx=0):return next(p['look'] for p in m['players'] if p['id']==idx)
async def send(ws,**kw):await ws.send(json.dumps(kw))
async def run(uri):
    async with websockets.connect(uri) as a,websockets.connect(uri) as b:
        await send(a,type='hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        await send(b,type='hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        await wait(a,lambda m:len(m['players'])==2);await wait(b,lambda m:len(m['players'])==2)
        await send(a,type='look',index=5);await wait(a,lambda m:look(m)==5);await wait(b,lambda m:look(m)==5);print('PASS explicit outfit selection and partner synchronization',flush=True)
        await send(a,type='look',index=999);sa=await wait(a,lambda m:len(m['players'])==2);assert look(sa)==5
        await send(a,type='look',index=4);await wait(a,lambda m:look(m)==4);await wait(b,lambda m:look(m)==4);print('PASS invalid index rejected, connection remains usable',flush=True)
        await send(b,type='look',index=5);await wait(a,lambda m:look(m,1)==5);await wait(b,lambda m:look(m,1)==5);print('PASS independent partner choice',flush=True)
    async with websockets.connect(uri) as a:
        await send(a,type='hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        sa=await wait(a,lambda m:len(m['players'])>=1);assert look(sa)==4;print('PASS reconnect preserves outfit',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8799'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(80):
            try:urllib.request.urlopen('http://127.0.0.1:8799/healthz',timeout=.3).close();break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run('ws://127.0.0.1:8799/ws/LOOK99'))
        assert main.load('LOOK99')['profiles']=={'0':4,'1':5};print('PASS SQLite profiles persistence',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

"""Actual Uvicorn + two websocket clients; seed a separate temporary database."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,sqlite3
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
async def wait(ws,pred):
    async with asyncio.timeout(6):
        while True:
            v=json.loads(await ws.recv())
            if v.get('type')=='state' and pred(v):return v
async def send(ws,action,**kw):await ws.send(json.dumps(dict(type='life',action=action,**kw)))
async def run():
    uri='ws://127.0.0.1:8767/ws/LIFE31'
    async with websockets.connect(uri) as a,websockets.connect(uri) as b:
        await a.send(json.dumps({'token':'a'*32,'name':'A'}));assert json.loads(await a.recv())['id']==0
        await b.send(json.dumps({'token':'b'*32,'name':'B'}));assert json.loads(await b.recv())['id']==1
        await wait(a,lambda s:len(s['players'])==2)
        await send(a,'enter');s=await wait(b,lambda s:s['players'][0].get('scene')=='interior');assert s['players'][1]['scene']=='home';print('PASS independent scene entry synced to partner')
        await send(b,'enter');await wait(a,lambda s:all(p['scene']=='interior' for p in s['players']));await asyncio.sleep(.3)
        await send(a,'place',slot=7,item='sofa');s=await wait(b,lambda s:bool(s['world']['interior']));assert s['world']['coins']==17 and s['world']['materials']==4;print('PASS shared furniture placement and costs')
        await send(b,'place',slot=7,item='sofa');s=await wait(a,lambda s:s['world']['events'][-1].endswith('该位置不可放置'));assert s['world']['coins']==17;print('PASS duplicate placement rejected without charging')
        await asyncio.sleep(.3);await send(a,'exit');await wait(b,lambda s:s['players'][0]['scene']=='home');print('PASS exit does not teleport partner')
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db
    w=main.load('LIFE31');w.update(coins=20,materials=5);main.save({'code':'LIFE31','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8767'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8767/',timeout=.3);break
            except Exception:time.sleep(.1)
        asyncio.run(run());assert main.load('LIFE31')['interior']==[{'slot':7,'item':'sofa'}];print('PASS SQLite persisted shared furniture')
    finally:proc.terminate();proc.wait(timeout=5)

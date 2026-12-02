"""Real process restart/upgrade of a saved world. Optional old source dir as argv[1]."""
import asyncio,json,os,subprocess,sys,tempfile,time,urllib.request,sqlite3
from contextlib import contextmanager,closing
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1]
OLD=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT
PORT=8797
URL=f'http://127.0.0.1:{PORT}'
WS=f'ws://127.0.0.1:{PORT}/ws/STABLE49'
@contextmanager
def service(root,db):
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port',str(PORT)],cwd=root,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            if proc.poll() is not None:raise RuntimeError('server exited')
            try:
                with urllib.request.urlopen(URL+'/healthz',timeout=.3) as res:
                    assert json.load(res)['status']=='ok'
                break
            except OSError:time.sleep(.1)
        else:raise RuntimeError('server did not start')
        yield
    finally:proc.terminate();proc.wait(timeout=10)
async def state(ws,pred=lambda s:True):
    async with asyncio.timeout(8):
        while True:
            m=json.loads(await ws.recv())
            if m.get('type')=='state' and pred(m):return m
async def send(ws,**kw):await ws.send(json.dumps(kw))
async def login(ws,token,idx):
    await send(ws,type='hello',token=token*32,name=token.upper());assert json.loads(await ws.recv())['id']==idx
    return await state(ws)
def look(s,i):return next(p['look'] for p in s['players'] if p['id']==i)
async def prepare():
    async with websockets.connect(WS) as a,websockets.connect(WS) as b:
        await login(a,'a',0);await login(b,'b',1)
        await send(a,type='look',index=5);await state(b,lambda s:look(s,0)==5)
        await send(b,type='look',index=4);await state(a,lambda s:len(s['players'])==2 and look(s,1)==4)
        await send(a,type='memory',kind='wishes',action='add',title='一起看海');await state(b,lambda s:s['world'].get('memory47',{}).get('wishes'))
async def verify(change=False):
    async with websockets.connect(WS) as a,websockets.connect(WS) as b:
        sa=await login(a,'a',0);assert look(sa,0)==(5 if change else 2)
        sb=await login(b,'b',1);assert look(sb,1)==4 and sb['world']['memory47']['wishes'][0]['title']=='一起看海'
        if change:
            await send(a,type='look',index=2);await state(b,lambda s:look(s,0)==2)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db'
    with service(OLD,db):asyncio.run(prepare())
    print('PASS old source wrote two owners, outfits and shared wish',flush=True)
    with service(ROOT,db):
        asyncio.run(verify(True))
        with urllib.request.urlopen(URL+'/') as res:assert b'49.stable' in res.read()
        print('PASS upgraded server reads old data, writes new outfit and serves versioned entry',flush=True)
    with service(ROOT,db):asyncio.run(verify())
    with closing(sqlite3.connect(db)) as conn:assert conn.execute('PRAGMA integrity_check').fetchone()==('ok',)
    print('PASS second real process restart preserves update and integrity',flush=True)

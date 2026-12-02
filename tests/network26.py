"""Real localhost HTTP + WebSocket smoke test against Uvicorn (no browser)."""
import asyncio,json,os,sys,tempfile,time,subprocess,urllib.request
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1]
async def wait(ws,predicate):
    async with asyncio.timeout(8):
        while True:
            data=json.loads(await ws.recv())
            if data.get('type')=='state' and predicate(data):return data
async def send(ws,kind,**kw):await ws.send(json.dumps({'type':kind,**kw}))
async def run():
    uri='ws://127.0.0.1:8766/ws/NET026'
    async with websockets.connect(uri) as a:
        await a.send(json.dumps({'token':'a'*32,'name':'A'}));assert json.loads(await a.recv())['id']==0
        async with websockets.connect(uri) as b:
            await b.send(json.dumps({'token':'b'*32,'name':'B'}));assert json.loads(await b.recv())['id']==1
            await wait(a,lambda s:len(s['players'])==2);await send(a,'combat_start',mode='dungeon')
            inv=(await wait(b,lambda s:s.get('invite')))['invite']['id'];await send(b,'invite_accept',id=inv);await wait(a,lambda s:s.get('invite',{}).get('phase')=='ready');await send(a,'invite_role',id=inv,role='ranger');await send(a,'invite_ready',id=inv);await send(b,'invite_ready',id=inv)
            await wait(a,lambda s:bool(s.get('combat')));s=await wait(b,lambda s:bool(s.get('combat')));assert s['combat']['actors']['0']['role']=='ranger';print('PASS actual two WebSockets invite, role, readiness, countdown')
            await send(a,'combat_attack',manual=True,ax=0,ay=-1);await wait(b,lambda s:bool(s['combat']['shots']));await send(b,'combat_skill2');await wait(a,lambda s:s['combat']['actors']['0']['barrier']>0);print('PASS actual projectile and ally shield state broadcast')
        await wait(a,lambda s:s.get('combat') and s['combat'].get('pausedAt'));asyncio.get_running_loop()
        async with websockets.connect(uri) as b2:
            await b2.send(json.dumps({'token':'b'*32,'name':'B'}));assert json.loads(await b2.recv())['id']==1;await wait(a,lambda s:s.get('combat') and not s['combat'].get('pausedAt') and len(s['players'])==2);print('PASS actual disconnect & reconnect preserves combat')
with tempfile.TemporaryDirectory() as tmp:
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8766'],cwd=ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'test.db')},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8766/',timeout=.3);break
            except Exception:time.sleep(.1)
        asyncio.run(run())
    finally:proc.terminate();proc.wait(timeout=5)

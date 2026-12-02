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
    uri='ws://127.0.0.1:8773/ws/NET043'
    async with websockets.connect(uri) as a:
        await a.send(json.dumps({'token':'a'*32,'name':'A'}));assert json.loads(await a.recv())['id']==0
        async with websockets.connect(uri) as b:
            await b.send(json.dumps({'token':'b'*32,'name':'B'}));assert json.loads(await b.recv())['id']==1
            await wait(a,lambda s:len(s['players'])==2)
            await send(a,'combat_talent',role='ranger',talent='marksman')
            await wait(b,lambda s:s['world'].get('adventureProfiles',{}).get('0',{}).get('talents',{}).get('ranger')=='marksman');print('PASS actual talent selection and state sync')
            await send(a,'combat_start',mode='dungeon',difficulty='casual')
            inv=(await wait(b,lambda s:s.get('invite')))['invite'];assert inv['difficulty']=='casual';i=inv['id']
            await send(b,'invite_accept',id=i);await wait(a,lambda s:(s.get('invite') or {}).get('phase')=='ready')
            await send(a,'invite_role',id=i,role='ranger');await send(b,'invite_role',id=i,role='arcanist');await send(a,'invite_ready',id=i);await send(b,'invite_ready',id=i)
            await wait(a,lambda s:bool(s.get('combat')));s=await wait(b,lambda s:bool(s.get('combat')));g=s['combat'];assert g['adventure']['difficulty']=='casual' and g['adventure']['index']==0 and g['actors']['0']['bonus']['attack']==5 and len(g['enemies'])==4;print('PASS actual difficulty invite, ready, countdown, talent applied, room state')
            await send(a,'combat_gate',room=0);await send(b,'combat_gate',room=0);s=await wait(a,lambda s:bool(s.get('combat')));assert s['combat']['adventure']['index']==0 and not s['combat']['adventure']['ready'];print('PASS actual premature gate rejection')
            # Both real clients hold auto-target attacks until the server observes a shared hit chain.
            async def attack_loop():
                for _ in range(65):
                    await send(a,'combat_aim',hold=True);await send(b,'combat_aim',hold=True);await asyncio.sleep(.12)
            task=asyncio.create_task(attack_loop())
            try:
                s=await wait(a,lambda s:(s.get('combat') or {}).get('combos',0)>0);assert s['combat']['combos']>0
                await wait(b,lambda s:(s.get('combat') or {}).get('combos',0)>0);print('PASS actual two-player projectile link shared by both clients',flush=True)
            finally:
                task.cancel();await asyncio.gather(task,return_exceptions=True)
                await send(a,'combat_aim',hold=False);await send(b,'combat_aim',hold=False)
        await wait(a,lambda s:s.get('combat') and s['combat'].get('pausedAt'))
        async with websockets.connect(uri) as b2:
            await b2.send(json.dumps({'token':'b'*32,'name':'B'}));assert json.loads(await b2.recv())['id']==1
            s=await wait(a,lambda s:s.get('combat') and not s['combat'].get('pausedAt'));assert s['combat']['adventure']['index']==0 and s['combat']['adventure']['difficulty']=='casual';print('PASS actual expedition room and difficulty preserved after reconnect')
with tempfile.TemporaryDirectory() as tmp:
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8773'],cwd=ROOT,env={**os.environ,'GAME_DB':str(Path(tmp)/'test.db')},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8773/',timeout=.3);break
            except Exception:time.sleep(.1)
        asyncio.run(run())
    finally:proc.terminate();proc.wait(timeout=5)

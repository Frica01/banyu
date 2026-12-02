"""R13 real Uvicorn/WebSocket regression. Fresh temporary SQLite only."""
import asyncio,json,tempfile,math,sqlite3
from pathlib import Path
import websockets
import network58 as net

URI='ws://127.0.0.1:8758/ws/RECON13'
A='a'*32
B='b'*32
C='c'*32
async def hello(ws,token):
    await net.send(ws,'hello',token=token,name='旅人',mode='duo')
async def welcome(ws,token,slot):
    await hello(ws,token)
    m=await net.read(ws,lambda x:x.get('type') in ('welcome','error'))
    assert m['type']=='welcome' and m['id']==slot and m['token']==token,m.get('type')
async def ping(ws):
    await net.send(ws,'ping')
    await net.read(ws,lambda x:x.get('type')=='pong')
async def run(db):
    # First client deliberately never consumes welcome. The known token is
    # reused, so even a committed owner with a lost reply remains slot 0.
    old=await websockets.connect(URI,max_queue=None)
    try:
        await hello(old,A)
        # Wait for the server's committed owner, without consuming welcome.
        async with asyncio.timeout(5):
            while True:
                with sqlite3.connect(db) as conn:
                    row=conn.execute('SELECT state FROM worlds WHERE code=?',('RECON13',)).fetchone()
                if row and json.loads(row[0])['owners'].get(A)==0:break
                await asyncio.sleep(.02)
        async with websockets.connect(URI,max_queue=None) as partner:
            await welcome(partner,B,1)
            await net.wait(partner,lambda s:len(s['players'])==2)
            async with websockets.connect(URI,max_queue=None) as replacement:
                await welcome(replacement,A,0)
                await asyncio.wait_for(old.wait_closed(),5)
                assert old.close_code==4001,old.close_code
                st=await net.wait(replacement,lambda s:len(s['players'])==2)
                await ping(partner)
                async with websockets.connect(URI) as stranger:
                    await hello(stranger,C)
                    rejected=await net.read(stranger,lambda x:x.get('type')=='error')
                    assert '两位主人' in rejected['message']
                st=await net.drive(replacement,0,st,490,290)
                p=net.actor(st,0);pos=(p['x'],p['y'])
                await net.send(replacement,'combat_start',mode='dungeon')
                # The home invitation is transient and must not survive takeover.
                inv=await net.wait(partner,lambda s:bool(s.get('invite')))
                assert inv['invite']['by']==0
                async with websockets.connect(URI,max_queue=None) as newer:
                    await welcome(newer,A,0)
                    await asyncio.wait_for(replacement.wait_closed(),5)
                    assert replacement.close_code==4001
                    s=await net.wait(newer,lambda v:len(v['players'])==2 and not v.get('invite'))
                    p=net.actor(s,0)
                    assert math.hypot(p['x']-pos[0],p['y']-pos[1])<12,(p['x'],p['y'],pos)
                    await ping(newer);await ping(partner)
                await net.wait(partner,lambda s:len(s['players'])==1)
                async with websockets.connect(URI,max_queue=None) as resumed:
                    await welcome(resumed,A,0)
                    s=await net.wait(resumed,lambda s:len(s['players'])==2)
                    p=net.actor(s,0)
                    assert math.hypot(p['x']-pos[0],p['y']-pos[1])<12
                    await ping(resumed);await ping(partner)
        print('PASS known-token retry, two-seat ownership, duplicate takeover, invite cleanup, position resume, partner connectivity',flush=True)
    finally:await old.close()
async def restart():
    async with websockets.connect(URI) as a:
        await welcome(a,A,0)
        await net.wait(a,lambda s:len(s['players'])==1)
        await ping(a)
    async with websockets.connect(URI) as b:
        await welcome(b,B,1)
        await net.wait(b,lambda s:len(s['players'])==1)
    print('PASS owner identity persists after process restart',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';p=net.start(db)
        try:asyncio.run(run(db))
        finally:p.terminate();p.wait(timeout=5)
        p=net.start(db)
        try:asyncio.run(restart())
        finally:p.terminate();p.wait(timeout=5)

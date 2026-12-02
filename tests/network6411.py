"""Live two-mode room identity, bridge, durable garden and unchanged duo ownership."""
import asyncio,tempfile,json
from pathlib import Path
import network58 as net
import websockets
BASE='ws://127.0.0.1:8758/ws/'
SOLO='S-'+'A'*32;DUO='DUO6411'
async def hello(ws,mode,token):
    await net.send(ws,'hello',mode=mode,token=token*32,name='旅人')
    return json.loads(await ws.recv())
async def first():
    async with websockets.connect(BASE+SOLO) as s:
        w=await hello(s,'solo','a');assert w['type']=='welcome' and w['mode']=='solo' and w['id']==0
        st=await net.wait(s,lambda s:s['world']['mode']=='solo');assert len(st['players'])==1
        async with websockets.connect(BASE+SOLO) as x:
            assert (await hello(x,'solo','b'))['type']=='error'
        async with websockets.connect(BASE+SOLO) as x:
            assert (await hello(x,'duo','a'))['type']=='error'
        async with websockets.connect(BASE+DUO) as x:
            assert (await hello(x,'solo','a'))['type']=='error'
        st=await net.drive(s,0,st,510,340);await net.send(s,'action',action='bridge');st=await net.wait(s,lambda s:s['world']['bridge']==1);coins=st['world']['coins'];assert coins==12
        st=await net.drive(s,0,st,360,420);await asyncio.sleep(.6);await net.send(s,'action',action='garden');st=await net.wait(s,lambda s:len(s['world']['plants'])==1)
        async with websockets.connect(BASE+DUO) as a,websockets.connect(BASE+DUO) as b:
            assert (await hello(a,'duo','a'))['id']==0;assert (await hello(b,'duo','b'))['id']==1
            d=await net.wait(a,lambda s:len(s['players'])==2);assert d['world']['mode']=='duo' and not d['world']['bridge'] and not d['world']['plants']
        print('PASS solo owner, namespace isolation, bridge, planting, two-owner duo',flush=True)
async def restart():
    async with websockets.connect(BASE+SOLO) as s:
        assert (await hello(s,'solo','a'))['id']==0;st=await net.wait(s,lambda s:s['world']['mode']=='solo');assert st['world']['bridge']==1 and len(st['world']['plants'])==1 and st['world']['coins']==12
        print('PASS solo SQLite restart',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';p=net.start(db)
        try:asyncio.run(first())
        finally:p.terminate();p.wait(timeout=5)
        p=net.start(db)
        try:asyncio.run(restart())
        finally:p.terminate();p.wait(timeout=5)

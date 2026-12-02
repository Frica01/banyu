"""Solo outing: real WebSocket, one-person postcard, collection, and restart."""
import asyncio,tempfile
from pathlib import Path
import network58 as net
import websockets
from network6411 import BASE,SOLO,hello

async def run():
    async with websockets.connect(BASE+SOLO) as s:
        assert (await hello(s,'solo','a'))['mode']=='solo'
        st=await net.wait(s,lambda s:s['world']['mode']=='solo');coins=st['world']['coins']
        st=await net.drive(s,0,st,543,295)
        await net.send(s,'date_invite',spot='garden');st=await net.wait(s,lambda s:s['dates57']['active'] is not None)
        d=st['dates57']['active'];assert d['solo'] and len(d['seats'])==1 and not st['invite']
        await asyncio.sleep(2.1);await net.send(s,'date57',action='save',id=d['id'])
        st=await net.wait(s,lambda s:'date_garden' in net.data(s)['owned']);card=st['world']['dates57']['album'][0]
        assert card['solo'] and len(card['players'])==1 and st['world']['coins']==coins
        await net.send(s,'date57',action='save',id=d['id']);await net.send(s,'date57',action='stop',id=d['id']);st=await net.wait(s,lambda s:s['dates57']['active'] is None);assert len(st['world']['dates57']['album'])==1
        print('PASS solo outing, real postcard, collection and no duplicate reward',flush=True)
async def restart():
    async with websockets.connect(BASE+SOLO) as s:
        assert (await hello(s,'solo','a'))['id']==0
        st=await net.wait(s,lambda s:s['world']['mode']=='solo');assert not st['dates57']['active'] and len(st['world']['dates57']['album'])==1 and 'date_garden' in net.data(st)['owned']
        await net.send(s,'memory60',action='list',request=7,tab='timeline');r=await net.read(s,lambda m:m.get('type')=='memory60_page' and m.get('request')==7);assert any(e.get('card',{}).get('solo') for e in r['data']['items'])
        print('PASS SQLite restart retains travel postcard and diary',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';p=net.start(db)
        try:asyncio.run(run())
        finally:p.terminate();p.wait(timeout=5)
        p=net.start(db)
        try:asyncio.run(restart())
        finally:p.terminate();p.wait(timeout=5)

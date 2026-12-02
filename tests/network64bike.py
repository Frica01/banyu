"""Real WebSocket cycling: consent, driver authority, customization and restart."""
import asyncio,tempfile,math
from pathlib import Path
import network58 as net
import websockets
from network6411 import BASE,SOLO,DUO,hello

async def run():
    async with websockets.connect(BASE+SOLO) as s:
        assert (await hello(s,'solo','a'))['mode']=='solo'
        st=await net.wait(s,lambda s:s['world']['mode']=='solo');coins=st['world']['coins']
        await net.send(s,'interaction',action='ride_style',color='rose',basket=True)
        st=await net.wait(s,lambda s:s['world'].get('bike64',{}).get('color')=='rose')
        await net.send(s,'interaction',action='ride');st=await net.wait(s,lambda s:(s.get('bond') or {}).get('mode')=='ride')
        assert st['bond']['solo'] and not st['invite']
        old=net.actor(st,0)['x'];await asyncio.sleep(.12);await net.send(s,'move',dx=1,dy=0)
        st=await net.wait(s,lambda s:net.actor(s,0)['x']>old+1);assert st['bond']['distance']>0
        await net.send(s,'interaction',action='stop');st=await net.wait(s,lambda s:not s.get('bond'));assert st['world']['coins']==coins
        print('PASS solo mount, move, dismount, decoration',flush=True)
    async with websockets.connect(BASE+DUO,max_queue=None) as a,websockets.connect(BASE+DUO,max_queue=None) as b:
        assert (await hello(a,'duo','a'))['id']==0;assert (await hello(b,'duo','b'))['id']==1
        st=await net.wait(a,lambda s:len(s['players'])==2)
        await net.send(a,'interaction',action='ride');st=await net.wait(b,lambda s:(s.get('invite') or {}).get('kind')=='ride');assert not st['bond']
        await net.send(b,'invite_accept',id=st['invite']['id']);st=await net.wait(b,lambda s:(s.get('bond') or {}).get('mode')=='ride')
        old=net.actor(st,1)['x'];await net.send(b,'move',dx=1,dy=0);st=await net.wait(b,lambda s:s.get('bond'));assert net.actor(st,1)['x']==old
        await net.send(a,'interaction',action='ride_swap');st=await net.wait(b,lambda s:(s.get('bond') or {}).get('leader')==1)
        old=net.actor(st,1)['x'];await asyncio.sleep(.12);await net.send(b,'move',dx=0,dy=1)
        st=await net.wait(b,lambda s:(s.get('bond') or {}).get('distance',0)>0)
        assert math.isclose(net.actor(st,0)['x']-net.actor(st,1)['x'],st['bond']['offset'])
        await net.send(a,'interaction',action='stop');await net.wait(b,lambda s:not s.get('bond'))
        print('PASS duo consent, passenger immobility, driver swap and dismount',flush=True)
async def restart():
    async with websockets.connect(BASE+SOLO) as s:
        assert (await hello(s,'solo','a'))['id']==0;st=await net.wait(s,lambda s:s['world']['mode']=='solo');assert st['world']['bike64']=={'color':'rose','basket':True} and not st.get('bond')
        print('PASS persistent decoration, no transient riding after restart',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';p=net.start(db)
        try:asyncio.run(run())
        finally:p.terminate();p.wait(timeout=5)
        p=net.start(db)
        try:asyncio.run(restart())
        finally:p.terminate();p.wait(timeout=5)

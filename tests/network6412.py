"""Real WebSocket: solo defense start/reconnect/leave and park challenge cancellation."""
import asyncio,tempfile
from pathlib import Path
import network58 as net
import websockets
from network6411 import BASE,SOLO,hello

async def run():
    async with websockets.connect(BASE+SOLO) as s:
        assert (await hello(s,'solo','a'))['mode']=='solo'
        st=await net.wait(s,lambda s:s['world']['mode']=='solo')
        await net.send(s,'combat_start',mode='defense',role='ranger')
        st=await net.wait(s,lambda s:s.get('combat') and s['combat']['wave']>=1)
        assert st['combat']['solo'] and list(st['combat']['actors'])==['0'] and len(st['combat']['enemies'])==2
    await asyncio.sleep(.4)
    async with websockets.connect(BASE+SOLO) as s:
        assert (await hello(s,'solo','a'))['id']==0
        st=await net.wait(s,lambda s:s.get('combat') and not s['combat'].get('pausedAt'))
        assert st['combat']['actors']['0']['role']=='ranger'
        await net.send(s,'combat_leave');st=await net.wait(s,lambda s:not s.get('combat'))
        st=await net.drive(s,0,st,850,200);await net.send(s,'party',action='enter');st=await net.wait(s,lambda s:net.actor(s,0)['scene']=='park')
        st=await net.drive(s,0,st,600,365);await net.send(s,'party_invite',mode='puzzle');st=await net.wait(s,lambda s:s.get('party'))
        assert st['party']['solo'] and not st['invite'];await net.send(s,'party',action='cancel');st=await net.wait(s,lambda s:not s.get('party'));assert st['world']['coins']==0
        print('PASS solo defense reconnect/exit and real park start/cancel',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        p=net.start(Path(tmp)/'world.db')
        try:asyncio.run(run())
        finally:p.terminate();p.wait(timeout=5)

"""Two real WebSockets: consent, completion, cancellation, durable memory."""
import asyncio,tempfile
from pathlib import Path
import network58 as net
import websockets

async def invite(a,b,mode):
    await net.send(a,'interaction',action=mode)
    s=await net.wait(b,lambda s:(s.get('invite') or {}).get('kind')==mode)
    assert not s['bond'];await net.send(b,'invite_accept',id=s['invite']['id'])
    return await net.wait(a,lambda s:(s.get('bond') or {}).get('mode')==mode)
async def run():
    async with websockets.connect(net.URI,max_queue=None) as a,websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(a,'a')==0;assert await net.login(b,'b')==1
        s=await net.wait(a,lambda s:len(s['players'])==2);coins=s['world']['coins']
        s=await invite(a,b,'pat');q=await net.wait(b,lambda s:(s.get('bond') or {}).get('mode')=='pat');assert s['bond']==q['bond']
        s=await net.wait(a,lambda s:not s.get('bond') and any(j['title']=='一起摸摸头' for j in s['world']['exploration']['journal']))
        assert s['world']['coins']==coins
        await invite(a,b,'cuddle');await net.send(b,'interaction',action='stop');s=await net.wait(a,lambda s:not s.get('bond'))
        assert not any(j['title']=='一起温柔依偎' for j in s['world']['exploration']['journal'])
        print('PASS consent, matching state, completed pat memory, cancel cuddle without reward',flush=True)
async def restart():
    async with websockets.connect(net.URI,max_queue=None) as a:
        await net.login(a,'a');s=await net.wait(a,lambda s:len(s['players'])==1)
        assert not s['bond'];assert sum(j['title']=='一起摸摸头' for j in s['world']['exploration']['journal'])==1
        print('PASS completed memory survives restart; active interaction does not',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';p=net.start(db)
        try:asyncio.run(run())
        finally:p.terminate();p.wait(timeout=5)
        p=net.start(db)
        try:asyncio.run(restart())
        finally:p.terminate();p.wait(timeout=5)

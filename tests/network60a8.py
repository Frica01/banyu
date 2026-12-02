"""Actual two-client export, rate limit, and private-letter exclusion."""
import asyncio, json, os, tempfile,time
from pathlib import Path
import network58 as net
import websockets

async def run():
    async with websockets.connect(net.URI,max_queue=None) as a,websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(a,'a')==0;assert await net.login(b,'b')==1
        await net.wait(a,lambda s:len(s['players'])==2)
        await net.send(a,'memory60',action='moment',title='共同日常',text='晚餐',request=1)
        assert (await net.read(a,lambda x:x.get('type')=='memory60_result'))['ok']
        await asyncio.sleep(.2);await net.send(a,'memory60',action='letter',title='secret',text='private',open_at=int(time.time())+3600,request=2)
        assert (await net.read(a,lambda x:x.get('type')=='memory60_result'))['ok']
        for ws in (a,b):
            await net.send(ws,'memory60',action='export',request=3)
            result=await net.read(ws,lambda x:x.get('type')=='memory60_export');d=result['data'];assert d['timeline'][-1]['source']['title']=='共同日常';assert 'letters' not in d and 'secret' not in json.dumps(d)
            await net.send(ws,'memory60',action='export',request=4)
            assert (await net.read(ws,lambda x:x.get('type')=='memory60_export'))['data'] is None
        await net.send(b,'ping');await net.read(b,lambda x:x.get('type')=='pong')
        print('PASS shared export, two slots, private letter exclusion, throttling, continued connection')
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        p=net.start(Path(tmp)/'world.db')
        try:asyncio.run(run())
        finally:p.terminate();p.wait(timeout=5)

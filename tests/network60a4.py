"""Real two clients, independent wardrobe saves and old look compatibility."""
import asyncio,tempfile
from pathlib import Path
import network58 as net
import main, appearance60 as a, websockets
async def apply(ws,config,revision,ok=True):
    await net.send(ws,'appearance60',action='apply',config=config,revision=revision)
    result=await net.read(ws,lambda m:m.get('type')=='appearance60_result');assert result['ok']==ok,result
A=dict(a.DEFAULT,hair='bun',bottom='dress',topColor='rose',head='bow',accessory='glasses')
B=dict(a.DEFAULT,hair='bob',hairColor='honey',top='sailor',topColor='ocean',head='sunhat')
async def first():
    async with websockets.connect(net.URI,max_queue=None) as x,websockets.connect(net.URI,max_queue=None) as y:
        assert await net.login(x,'a')==0;assert await net.login(y,'b')==1
        s=await net.wait(x,lambda v:len(v['players'])==2);assert not net.actor(s,0)['appearance60']['active']
        await apply(x,A,0);s=await net.wait(x,lambda v:net.actor(v,0)['appearance60']['active']);sy=await net.wait(y,lambda v:net.actor(v,0)['appearance60']['active']);assert net.actor(sy,0)['appearance60']['config']==A and not net.actor(sy,1)['appearance60']['active'];assert 'appearance60' not in s['world'];assert any('穿搭' in n['title'] for n in sy['homecoming']['pending'])
        await apply(y,B,0);s=await net.wait(x,lambda v:net.actor(v,1)['appearance60']['active']);assert net.actor(s,0)['appearance60']['config']==A and net.actor(s,1)['appearance60']['config']==B
        await apply(x,dict(A,hair='long'),0,False);await apply(x,dict(A,head='unknown'),1,False);assert s['world']['coins']==30
        print('PASS independent free custom looks, synchronized partner, invalid and stale rejected',flush=True)
        await net.send(x,'look',index=6);await net.send(x,'look',index=0);s=await net.wait(x,lambda v:not net.actor(v,0)['appearance60']['active']);assert net.actor(s,0)['look']==0 and net.actor(s,0)['appearance60']['config']==A
        await apply(x,A,2);s=await net.wait(x,lambda v:net.actor(v,0)['appearance60']['active']);assert net.actor(s,0)['appearance60']['revision']==3
        print('PASS locked classic stays locked, classic switch and prior custom restoration',flush=True)
async def second():
    async with websockets.connect(net.URI,max_queue=None) as y:
        assert await net.login(y,'b')==1;s=await net.wait(y,lambda v:len(v['players'])==1);assert net.actor(s,1)['appearance60']['config']==B
        async with websockets.connect(net.URI,max_queue=None) as x:
            assert await net.login(x,'a')==0;s=await net.wait(x,lambda v:len(v['players'])==2);assert net.actor(s,0)['appearance60']['config']==A and net.actor(s,0)['appearance60']['revision']==3;print('PASS SQLite restart restores both independent appearances',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';main.DB=db;w=main.load('KEEP58');w.update(coins=30,materials=15);main.save({'code':'KEEP58','world':w})
        for fn in (first,second):
            p=net.start(db)
            try:asyncio.run(fn())
            finally:p.terminate();p.wait(timeout=5)

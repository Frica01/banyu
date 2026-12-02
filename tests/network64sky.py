"""Live sky outings: solo kite and consensual duo fireworks, durable keepsakes."""
import asyncio,tempfile
from pathlib import Path
import network58 as net
import websockets
from network6411 import BASE,SOLO,DUO,hello

async def run():
    async with websockets.connect(BASE+SOLO) as s:
        assert (await hello(s,'solo','a'))['mode']=='solo'
        st=await net.wait(s,lambda s:s['world']['mode']=='solo');coins=st['world']['coins']
        st=await net.drive(s,0,st,438,420);await net.send(s,'date_invite',spot='kite')
        st=await net.wait(s,lambda s:(s['dates57']['active'] or {}).get('key')=='kite');d=st['dates57']['active'];assert d['solo'] and d['effect']['style']=='butterfly'
        await asyncio.sleep(.6);await net.send(s,'date57',id=d['id'],action='effect',style='rabbit');await net.wait(s,lambda s:s['dates57']['active']['effect']['style']=='rabbit')
        await asyncio.sleep(1.6);await net.send(s,'date57',id=d['id'],action='save');st=await net.wait(s,lambda s:'date_kite' in net.data(s)['owned']);assert st['world']['dates57']['album'][0]['effect']['style']=='rabbit' and st['world']['coins']==coins
        print('PASS solo kite, selection and real keepsake',flush=True)
    async with websockets.connect(BASE+DUO,max_queue=None) as a,websockets.connect(BASE+DUO,max_queue=None) as b:
        assert (await hello(a,'duo','a'))['id']==0;assert (await hello(b,'duo','b'))['id']==1
        st=await net.wait(a,lambda s:len(s['players'])==2);coins=st['world']['coins']
        for ws,i,x in ((a,0,718),(b,1,762)):
            await net.send(ws,'navigation',action='travel',destination='town');st=await net.wait(ws,lambda s:net.actor(s,i)['scene']=='town');await net.drive(ws,i,st,x,445)
        await net.send(a,'date_invite',spot='fireworks');st=await net.wait(b,lambda s:(s.get('invite') or {}).get('kind')=='date_fireworks');assert not st['dates57']['active']
        await net.send(b,'invite_accept',id=st['invite']['id']);st=await net.wait(a,lambda s:(s['dates57']['active'] or {}).get('key')=='fireworks');d=st['dates57']['active'];assert not d['solo'] and 'effect' not in d
        await net.send(a,'date57',id=d['id'],action='effect',style='rose');st=await net.wait(b,lambda s:(s['dates57']['active'] or {}).get('effect',{}).get('style')=='rose');effect=st['dates57']['active']['effect']
        await net.wait(a,lambda s:(s['dates57']['active'] or {}).get('effect')==effect)
        await asyncio.sleep(2.2);await net.send(b,'date57',id=d['id'],action='save');st=await net.wait(a,lambda s:'date_fireworks' in net.data(s)['owned']);card=st['world']['dates57']['album'][0];assert card['effect']==effect and len(card['players'])==2 and st['world']['coins']==coins
        await net.send(a,'date57',id=d['id'],action='save');await net.send(a,'date57',id=d['id'],action='stop');st=await net.wait(b,lambda s:not s['dates57']['active']);assert len(st['world']['dates57']['album'])==1
        print('PASS duo consent, identical sky effects, one shared postcard',flush=True)
async def restart():
    for code,mode,spot,style in ((SOLO,'solo','kite','rabbit'),(DUO,'duo','fireworks','rose')):
        async with websockets.connect(BASE+code) as s:
            assert (await hello(s,mode,'a'))['id']==0;st=await net.wait(s,lambda s:s['world']['mode']==mode);assert not st['dates57']['active'];assert st['world']['dates57']['album'][0]['effect']['style']==style and 'date_'+spot in net.data(st)['owned']
    print('PASS both SQLite keepsakes survive restart, transient effects do not',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';net.main.DB=db;w=net.main.load(DUO);w['navigation']={'0':['home','town'],'1':['home','town']};net.main.save({'code':DUO,'world':w});p=net.start(db)
        try:asyncio.run(run())
        finally:p.terminate();p.wait(timeout=5)
        p=net.start(db)
        try:asyncio.run(restart())
        finally:p.terminate();p.wait(timeout=5)

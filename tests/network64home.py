"""Live WebSocket solo cinema, duo dinner and durable keepsakes."""
import asyncio,tempfile
from pathlib import Path
import network58 as net
import websockets
from network6411 import BASE,SOLO,DUO,hello

async def enter(ws,i,st,x,y):
    st=await net.drive(ws,i,st,360,245);await net.send(ws,'life',action='enter');st=await net.wait(ws,lambda s:net.actor(s,i)['scene']=='interior');return await net.drive(ws,i,st,x,y)
async def run():
    async with websockets.connect(BASE+SOLO) as s:
        assert (await hello(s,'solo','a'))['mode']=='solo';st=await net.wait(s,lambda s:s['world']['mode']=='solo');coins=st['world']['coins']
        await enter(s,0,st,578,415);await net.send(s,'date_invite',spot='cinema');st=await net.wait(s,lambda s:(s['dates57']['active'] or {}).get('key')=='cinema');d=st['dates57']['active'];assert d['solo'] and d['effect']['style']=='ocean'
        await asyncio.sleep(.6);await net.send(s,'date57',id=d['id'],action='effect',style='stars');await net.wait(s,lambda s:s['dates57']['active']['effect']['style']=='stars');await asyncio.sleep(1.6)
        await net.send(s,'date57',id=d['id'],action='save');st=await net.wait(s,lambda s:'date_cinema' in net.data(s)['owned']);assert st['world']['dates57']['album'][0]['effect']['style']=='stars' and st['world']['coins']==coins
        print('PASS solo cinema, selected theme and keepsake',flush=True)
    async with websockets.connect(BASE+DUO,max_queue=None) as a,websockets.connect(BASE+DUO,max_queue=None) as b:
        assert (await hello(a,'duo','a'))['id']==0;assert (await hello(b,'duo','b'))['id']==1;st=await net.wait(a,lambda s:len(s['players'])==2);coins=st['world']['coins']
        for ws,i,x in ((a,0,738),(b,1,782)):
            st=await net.wait(ws,lambda s:len(s['players'])==2);await enter(ws,i,st,x,420)
        await net.send(a,'date_invite',spot='dinner');st=await net.wait(b,lambda s:(s.get('invite') or {}).get('kind')=='date_dinner');assert not st['dates57']['active']
        await net.send(b,'invite_accept',id=st['invite']['id']);st=await net.wait(a,lambda s:(s['dates57']['active'] or {}).get('key')=='dinner');d=st['dates57']['active'];assert not d['solo']
        await asyncio.sleep(.6);await net.send(b,'date57',id=d['id'],action='effect',style='dessert');st=await net.wait(a,lambda s:(s['dates57']['active'] or {}).get('effect',{}).get('style')=='dessert');effect=st['dates57']['active']['effect'];await net.wait(b,lambda s:(s['dates57']['active'] or {}).get('effect')==effect)
        await asyncio.sleep(1.6);await net.send(a,'date57',id=d['id'],action='save');st=await net.wait(b,lambda s:'date_dinner' in net.data(s)['owned']);assert st['world']['dates57']['album'][0]['effect']==effect and len(st['world']['dates57']['album'][0]['players'])==2 and st['world']['coins']==coins
        await net.send(b,'date57',id=d['id'],action='stop');await net.wait(a,lambda s:not s['dates57']['active']);print('PASS duo dinner consent, shared theme, keepsake and stop',flush=True)
async def restart():
    for code,mode,spot,style in ((SOLO,'solo','cinema','stars'),(DUO,'duo','dinner','dessert')):
        async with websockets.connect(BASE+code) as s:
            assert (await hello(s,mode,'a'))['id']==0;st=await net.wait(s,lambda s:s['world']['mode']==mode);assert not st['dates57']['active'];assert st['world']['dates57']['album'][0]['effect']['style']==style and 'date_'+spot in net.data(st)['owned']
    print('PASS both SQLite keepsakes survive restart',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';p=net.start(db)
        try:asyncio.run(run())
        finally:p.terminate();p.wait(timeout=5)
        p=net.start(db)
        try:asyncio.run(restart())
        finally:p.terminate();p.wait(timeout=5)

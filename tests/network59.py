"""Actual dual WebSocket, offline completion and restart, no fixture messages."""
import asyncio,tempfile,time,json
from pathlib import Path
import network58 as net
import main
import websockets
async def edit(ws,action,rev,ok=True,**kw):
    await asyncio.sleep(.3);await ws.send(json.dumps(dict(type='together59',action=action,revision=rev,**kw)))
    m=await net.read(ws,lambda v:v.get('type')=='together59_result');assert m['ok']==ok,m

def cards(s):return s['world']['together59']['cards']
async def first():
    async with websockets.connect(net.URI,max_queue=None) as a:
        assert await net.login(a,'a')==0;s=await net.wait(a,lambda s:len(s['players'])==1)
        await edit(a,'note',0,text='今晚一起去看看花吧');s=await net.wait(a,lambda s:cards(s)['0']['revision']==1)
        await edit(a,'plan',1,kind='flower');s=await net.wait(a,lambda s:cards(s)['0']['plan']=='flower')
        await edit(a,'note',0,False,text='过期写入')
        async with websockets.connect(net.URI,max_queue=None) as b:
            assert await net.login(b,'b')==1;sb=await net.wait(b,lambda s:len(s['players'])==2);assert cards(sb)['0']['note']=='今晚一起去看看花吧'
            await edit(b,'note',0,text='好，我先去花园');sa=await net.wait(a,lambda s:cards(s)['1']['note']=='好，我先去花园');assert cards(sa)['0']['note']=='今晚一起去看看花吧'
            print('PASS independent notes, live sync, stale update rejected',flush=True)
    # Both disconnect; only B returns to finish A's intention while A is offline.
    async with websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(b,'b')==1;s=await net.wait(b,lambda s:len(s['players'])==1)
        s=await net.drive(b,1,s,530,270);await net.send(b,'life',action='flower_harvest',bed=0)
        s=await net.wait(b,lambda s:cards(s)['0']['plan'] is None);assert s['world']['together59']['history'][0]['by']==1;assert s['world']['coins']==0
        print('PASS actual harvest completes offline partner plan, no extra economic reward',flush=True)
async def second():
    async with websockets.connect(net.URI,max_queue=None) as a:
        assert await net.login(a,'a')==0;s=await net.wait(a,lambda s:len(s['players'])==1);assert cards(s)['0']['plan'] is None and cards(s)['0']['note']=='今晚一起去看看花吧' and cards(s)['1']['note']=='好，我先去花园';assert len(s['world']['together59']['history'])==1;assert any('小约定' in q['title'] for q in s['homecoming']['pending']);print('PASS SQLite restart preserves notes, history and offline recap',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';main.DB=db;w=main.load('KEEP58');w.update(bridge=1,coins=0,materials=0,home44={'flowers':{'0':{'kind':'rose','ready':time.time()-10}}});main.save({'code':'KEEP58','world':w});p=net.start(db)
        try:asyncio.run(first())
        finally:p.terminate();p.wait(timeout=5)
        p=net.start(db)
        try:asyncio.run(second())
        finally:p.terminate();p.wait(timeout=5)

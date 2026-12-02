"""Actual two WebSockets, separate rooms, shared edits and SQLite restart."""
import asyncio,tempfile
from pathlib import Path
import network58 as net
import main,websockets

async def edit(ws,room,action,revision=0,ok=True,**kw):
    await asyncio.sleep(.25);await net.send(ws,'house60',room=room,action=action,revision=revision,**kw)
    result=await net.read(ws,lambda m:m.get('type')=='house60_result');assert result['ok']==ok,result
async def move_room(ws,i,s,key,gate):
    s=await net.drive(ws,i,s,*gate);await net.send(ws,'navigation',action='enter',destination=key)
    return await net.wait(ws,lambda v:net.actor(v,i)['scene']==key)
async def first():
    async with websockets.connect(net.URI,max_queue=None) as a,websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(a,'a')==0;assert await net.login(b,'b')==1
        s=await net.wait(a,lambda v:len(v['players'])==2)
        await edit(a,'bedroom','expand',ok=False)
        s=await move_room(a,0,s,'interior',(360,245));await edit(a,'bedroom','expand');s=await net.wait(a,lambda v:'bedroom' in v['world']['house60']['rooms'])
        await edit(a,'kitchen60','expand',revision=0,ok=False);await edit(a,'kitchen60','expand',revision=1);s=await net.wait(a,lambda v:'kitchen60' in v['world']['house60']['rooms'])
        assert s['world']['coins']==12 and s['world']['interior']==[{'slot':4,'item':'sofa'}]
        sb=await net.wait(b,lambda v:'kitchen60' in v['world']['house60']['rooms']);assert sb['world']['house60']==s['world']['house60']
        print('PASS free expansion, stale/remote rejection, original furniture and shared state',flush=True)
        s=await net.drive(a,0,s,600,480);s=await move_room(a,0,s,'bedroom',(330,490));sb=await move_room(b,1,sb,'interior',(360,245));sb=await net.drive(b,1,sb,600,480);sb=await move_room(b,1,sb,'kitchen60',(870,490))
        s=await net.wait(a,lambda v:net.actor(v,0)['scene']=='bedroom' and net.actor(v,1)['scene']=='kitchen60')
        await edit(a,'bedroom','theme',theme='sage');await edit(b,'kitchen60','theme',theme='classic')
        s=await net.wait(a,lambda v:v['world']['house60']['rooms']['kitchen60']['theme']=='classic' and v['world']['house60']['rooms']['bedroom']['theme']=='sage')
        await edit(a,'bedroom','move',revision=1,slot=0,x=440,y=300);s=await net.wait(a,lambda v:v['world']['house60']['rooms']['bedroom']['furniture'][0]['pos']==[440,300])
        await edit(a,'bedroom','theme',revision=1,theme='rose',ok=False)
        sb=await net.wait(b,lambda v:v['world']['house60']['rooms']['bedroom']['revision']==2);assert sb['world']['house60']==s['world']['house60']
        sb=await net.drive(b,1,sb,805,445);sb=await net.drive(b,1,sb,805,240);await net.send(b,'life',action='cook',recipe='fish_stew');sb=await net.wait(b,lambda v:v['world']['life']['meals'].get('hearty')==1)
        print('PASS separate room movement, independent editing, stale write, real cooking',flush=True)
        s=await move_room(a,0,s,'interior',(600,505));assert net.actor(s,0)['scene']=='interior';assert net.actor(s,1)['scene']=='kitchen60'
        print('PASS returning from annex does not teleport partner',flush=True)
async def second():
    async with websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(b,'b')==1;s=await net.wait(b,lambda v:len(v['players'])==1);rooms=s['world']['house60']['rooms'];assert rooms['bedroom']['theme']=='sage' and rooms['bedroom']['furniture'][0]['pos']==[440,300];assert rooms['kitchen60']['theme']=='classic';assert s['world']['life']['meals']['hearty']==1;assert s['world']['interior']==[{'slot':4,'item':'sofa'}];assert any('扩建' in q['title'] for q in s['homecoming']['pending']);print('PASS SQLite restart, old living room, cooking and partner recap',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';main.DB=db;w=main.load('KEEP58');w.update(bridge=1,coins=12,materials=8,life={'fish':1,'herbs':1},interior=[{'slot':4,'item':'sofa'}]);main.save({'code':'KEEP58','world':w});p=net.start(db)
        try:asyncio.run(first())
        finally:p.terminate();p.wait(timeout=5)
        p=net.start(db)
        try:asyncio.run(second())
        finally:p.terminate();p.wait(timeout=5)

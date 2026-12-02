"""Real two WebSockets: cross-room storage, conflicting withdrawal, and restart."""
import asyncio,tempfile
from pathlib import Path
import network58 as net
import network60 as old
import main,house60,life,websockets

async def edit(ws,key,action,rev=0,stash=0,ok=True,**kw):
    await asyncio.sleep(.23);await net.send(ws,'decor60',room=key,action=action,revision=rev,storageRevision=stash,**kw)
    result=await net.read(ws,lambda m:m.get('type')=='decor60_result');assert result['ok']==ok,result
async def first():
    async with websockets.connect(net.URI,max_queue=None) as a,websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(a,'a')==0;assert await net.login(b,'b')==1
        s=await net.wait(a,lambda v:len(v['players'])==2)
        await edit(a,'interior','finish',part='floor',value='white',ok=False)
        s=await old.move_room(a,0,s,'interior',(360,245));sb=await old.move_room(b,1,await net.wait(b,lambda v:len(v['players'])==2),'interior',(360,245))
        await edit(a,'interior','finish',part='floor',value='white');await edit(b,'interior','finish',part='wall',value='rose',ok=False)
        s=await net.wait(a,lambda v:v['world']['home53'].get('finishes',{}).get('floor')=='white')
        await edit(a,'interior','rotate',rev=1,slot=4);await edit(a,'interior','pack',rev=2,slot=4)
        s=await net.wait(a,lambda v:len(v['world']['decor60']['storage'])==1);sb=await net.wait(b,lambda v:len(v['world']['decor60']['storage'])==1);assert s['world']['interior']==[] and sb['world']['decor60']==s['world']['decor60']
        print('PASS room-local finish, stale revision, directional furniture and shared storage',flush=True)
        sb=await net.drive(b,1,sb,600,480);sb=await old.move_room(b,1,sb,'bedroom',(330,490));await edit(b,'bedroom','unpack',stash=1,id=1,x=800,y=350)
        sb=await net.wait(b,lambda v:len(v['world']['house60']['rooms']['bedroom']['furniture'])==4);f=sb['world']['house60']['rooms']['bedroom']['furniture'][-1];assert f['item']=='sofa' and f['rotation']==90
        await edit(a,'interior','unpack',rev=3,stash=1,id=1,x=420,y=350,ok=False)
        await edit(b,'bedroom','finish',rev=1,stash=2,part='style',value='oak')
        s=await net.wait(a,lambda v:v['world']['house60']['rooms']['bedroom'].get('finishes',{}).get('style')=='oak');assert s['world']['coins']==30 and s['world']['materials']==15 and not s['world']['decor60']['storage'];assert net.actor(s,0)['scene']=='interior' and net.actor(s,1)['scene']=='bedroom'
        print('PASS independent rooms, cross-room transfer, duplicate withdrawal blocked, no currency change',flush=True)
async def second():
    async with websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(b,'b')==1;s=await net.wait(b,lambda v:len(v['players'])==1);w=s['world'];assert w['home53']['finishes']['floor']=='white' and w['house60']['rooms']['bedroom']['finishes']['style']=='oak';assert w['house60']['rooms']['bedroom']['furniture'][-1]['rotation']==90 and w['decor60']['revision']==2;assert any('收纳' in v['title'] for v in s['homecoming']['pending']);print('PASS SQLite restart and offline recap',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';main.DB=db;w=main.load('KEEP58');w.update(bridge=1,coins=30,materials=15,interior=[{'slot':4,'item':'sofa'}]);p={'id':0,'scene':'interior','x':600,'y':505};r={'world':w,'players':{'a':p}};house60.handle(r,p,{'room':'bedroom','action':'expand','revision':0},1);main.save({'code':'KEEP58','world':w});server=net.start(db)
        try:asyncio.run(first())
        finally:server.terminate();server.wait(timeout=5)
        server=net.start(db)
        try:asyncio.run(second())
        finally:server.terminate();server.wait(timeout=5)

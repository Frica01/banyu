"""Two real WebSockets; shared yard, independent seats and restart."""
import asyncio,tempfile,time
from pathlib import Path
import network58 as net
import main,yard60,websockets
async def act(ws,action,revision=0,ok=True,**kw):
    await asyncio.sleep(.21);await net.send(ws,'yard60',action=action,revision=revision,**kw)
    result=await net.read(ws,lambda m:m.get('type')=='yard60_result');assert result['ok']==ok,result
async def enter(ws,i,s):
    s=await net.drive(ws,i,s,700,395);await net.send(ws,'navigation',action='enter',destination='yard60');return await net.wait(ws,lambda v:net.actor(v,i)['scene']=='yard60')
async def first():
    async with websockets.connect(net.URI,max_queue=None) as a,websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(a,'a')==0;assert await net.login(b,'b')==1
        s=await net.wait(a,lambda v:len(v['players'])==2);await act(a,'season',season='summer',ok=False)
        s=await enter(a,0,s);assert net.actor(s,1)['scene']=='home';sb=await enter(b,1,await net.wait(b,lambda v:len(v['players'])==2))
        await act(a,'season',season='autumn');await act(b,'season',season='winter',ok=False);await act(a,'place',revision=1,item='fence',cell=8)
        s=await net.wait(a,lambda v:v['world']['yard60']['revision']==2);sb=await net.wait(b,lambda v:v['world']['yard60']['revision']==2);assert s['world']['yard60']==sb['world']['yard60'];print('PASS travel, shared garden, stale revision',flush=True)
        s=await net.drive(a,0,s,340,278);await act(a,'harvest',revision=2,id=1);s=await net.wait(a,lambda v:v['world']['yard60']['revision']==3);assert s['world']['garden55']['stems']['rose']==2 and 'look_6' in s['world']['collection58']['owned']
        await act(a,'plant',revision=3,id=1,flower='lavender');s=await net.wait(a,lambda v:v['world']['yard60']['revision']==4);assert s['world']['coins']==30 and s['world']['materials']==15;print('PASS harvest, collection unlock, free growth',flush=True)
        s=await net.drive(a,0,s,600,280);s=await net.drive(a,0,s,705,275);await act(a,'seat',revision=4,id=3);s=await net.wait(a,lambda v:net.actor(v,0).get('lifePose',{}).get('yardId')==3)
        sb=await net.wait(b,lambda v:v['world']['yard60']['revision']==4);sb=await net.drive(b,1,sb,600,275);sb=await net.drive(b,1,sb,760,275);await act(b,'seat',revision=4,id=3);sb=await net.wait(b,lambda v:net.actor(v,1).get('lifePose',{}).get('yardId')==3);assert net.actor(sb,0)['x']!=net.actor(sb,1)['x'];await act(b,'move',revision=4,id=3,cell=9,ok=False);await act(b,'leave_seat');await net.wait(b,lambda v:not net.actor(v,1).get('lifePose'));print('PASS independent double seats, occupied furniture protected',flush=True)
async def second():
    async with websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(b,'b')==1;s=await net.wait(b,lambda v:len(v['players'])==1);w=s['world'];assert w['yard60']['season']=='autumn' and w['yard60']['revision']==4 and w['yard60']['pieces'][0]['flower']['kind']=='lavender';assert w['garden55']['stems']['rose']==2;assert any('小院' in x['title'] for x in s['homecoming']['pending']);print('PASS restart and offline recap',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';main.DB=db;w=main.load('KEEP58');w.update(bridge=1,coins=30,materials=15);yard60.data(w)['pieces'][0]['flower']={'kind':'rose','ready':time.time()-1};main.save({'code':'KEEP58','world':w});server=net.start(db)
        try:asyncio.run(first())
        finally:server.terminate();server.wait(timeout=5)
        server=net.start(db)
        try:asyncio.run(second())
        finally:server.terminate();server.wait(timeout=5)

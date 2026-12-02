"""Actual dual WebSockets and SQLite restart for dinner."""
import asyncio,tempfile
from pathlib import Path
import network58 as net
import main,websockets

def d(s):return s['world']['hearth60']
async def act(ws,s,action,ok=True,**kw):
    await asyncio.sleep(.22);await net.send(ws,'hearth60',action=action,revision=d(s)['revision'],**kw)
    result=await net.read(ws,lambda m:m.get('type')=='hearth60_result');assert result['ok']==ok,result
    return await net.wait(ws,lambda m:d(m)['revision']>=d(s)['revision']+1) if ok else s
async def enter(ws,i,s):
    s=await net.drive(ws,i,s,360,245);await net.send(ws,'life',action='enter');return await net.wait(ws,lambda m:net.actor(m,i)['scene']=='interior')
async def counter(ws,i,s,x):
    s=await net.drive(ws,i,s,x,445);return await net.drive(ws,i,s,x,280)
async def first():
    async with websockets.connect(net.URI,max_queue=None) as a,websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(a,'a')==0;assert await net.login(b,'b')==1
        s=await net.wait(a,lambda m:len(m['players'])==2);await act(a,s,'start',False,recipe='fish_stew')
        s=await enter(a,0,s);s=await counter(a,0,s,800)
        sb=await net.wait(b,lambda m:net.actor(m,0)['scene']=='interior');sb=await enter(b,1,sb);sb=await counter(b,1,sb,750)
        s=await act(a,s,'start',recipe='fish_stew');s=await act(a,s,'step',step='wash');sb=await net.wait(b,lambda m:d(m)['revision']==2);sb=await act(b,sb,'step',step='cut');s=await net.wait(a,lambda m:d(m)['revision']==3);s=await act(a,s,'step',step='cook');assert d(s)['ready']['interior']['by']==[0,1] and s['world']['life']['fish']==0 and s['world']['life']['herbs']==0
        s=await net.drive(a,0,s,800,440);s=await net.drive(a,0,s,498,390);s=await act(a,s,'serve',slot=0);s=await act(a,s,'eat',slot=0);await act(a,s,'eat',False,slot=0);assert s['world']['interior'][0]['supper60']['eaten']==[0]
        sb=await net.wait(b,lambda m:d(m)['revision']==6);assert sb['world']['interior'][0]['supper60']['eaten']==[0];assert sb['world']['life']['meals']=={}
        print('PASS shared cooking, inventory, actual seating, one portion and sync',flush=True)
async def second():
    async with websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(b,'b')==1;s=await net.wait(b,lambda m:len(m['players'])==1);assert s['world']['interior'][0]['supper60']['eaten']==[0];s=await enter(b,1,s);s=await net.drive(b,1,s,542,390);s=await act(b,s,'eat',slot=0);assert 'supper60' not in s['world']['interior'][0];assert any('都享用' in e['title'] for e in s['world']['exploration']['journal']);print('PASS restart retains partner portion; consumption and journal',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';main.DB=db;w=main.load('KEEP58');w.update(coins=30,materials=15,life={'fish':1,'herbs':1},interior=[{'item':'table','slot':0,'pos':[520,350]},{'item':'sofa','slot':1,'pos':[680,350]}]);main.save({'code':'KEEP58','world':w})
        for fn in (first,second):
            server=net.start(db)
            try:asyncio.run(fn())
            finally:server.terminate();server.wait(timeout=5)

"""Actual dual WebSocket and SQLite restart for new pet family."""
import asyncio,tempfile
from pathlib import Path
import network58 as net
import main,websockets

def data(s):return s['world']['pets60']
async def act(ws,s,action,ok=True,**kw):
    await asyncio.sleep(.21);await net.send(ws,'pets60',action=action,revision=data(s)['revision'],**kw)
    result=await net.read(ws,lambda m:m.get('type')=='pets60_result');assert result['ok']==ok,result
    return await net.wait(ws,lambda m:data(m)['revision']>=data(s)['revision']+int(ok))
async def first():
    async with websockets.connect(net.URI,max_queue=None) as x,websockets.connect(net.URI,max_queue=None) as y:
        assert await net.login(x,'a')==0;assert await net.login(y,'b')==1
        s=await net.wait(x,lambda m:len(m['players'])==2)
        s=await act(x,s,'adopt',False,species='dog')
        s=await net.drive(x,0,s,360,245);await net.send(x,'life',action='enter');s=await net.wait(x,lambda m:net.actor(m,0)['scene']=='interior')
        s=await act(x,s,'adopt',species='dog',name='豆豆');s=await act(x,s,'adopt',species='rabbit',name='棉棉');s=await act(x,s,'adopt',False,species='cat')
        sy=await net.wait(y,lambda m:len(data(m)['pets'])==2);assert data(s)==data(sy);assert any('领养' in n['title'] for n in sy['homecoming']['pending'])
        s=await act(x,s,'accessory',id=1,value='lavender');s=await act(x,s,'name',id=2,value='棉花糖');s=await act(y,s,'touch',False,id=1)
        s=await net.drive(x,0,s,480,475);s=await act(x,s,'play',id=1);s=await act(x,s,'touch',False,id=1);s=await act(x,s,'touch',id=2)
        assert [q['affection'] for q in data(s)['pets']]==[1,1] and s['world']['life']['pet_affection']==12
        s=await act(x,s,'follow',id=1);s=await net.drive(x,0,s,600,505);await net.send(x,'life',action='exit');s=await net.wait(x,lambda m:net.actor(m,0)['scene']=='home' and any(v['id']==1 and v['scene']=='home' for v in m['atmosphere']['pets60']))
        print('PASS shared adoption, capacity, independent growth, distance/cooldown, customization, follow to home, partner recap',flush=True)
async def second():
    async with websockets.connect(net.URI,max_queue=None) as y:
        assert await net.login(y,'b')==1;s=await net.wait(y,lambda m:len(data(m)['pets'])==2);a,b=data(s)['pets'];assert (a['name'],a['accessory'],a['affection'],b['name'],b['affection'])==('豆豆','lavender',1,'棉花糖',1);assert s['world']['life']['pet_affection']==12 and s['world']['coins']==30;assert all(v['follow'] is None for v in s['atmosphere']['pets60']);print('PASS SQLite restart retains independent profiles and legacy progress; transient follow cleared',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';main.DB=db;w=main.load('KEEP58');w.update(coins=30,materials=15,life={'pet_affection':12});main.save({'code':'KEEP58','world':w})
        for fn in (first,second):
            p=net.start(db)
            try:asyncio.run(fn())
            finally:p.terminate();p.wait(timeout=5)

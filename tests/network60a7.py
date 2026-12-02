"""Real server, independent slots, future letter access control and SQLite restart."""
import asyncio,tempfile,time,json
from pathlib import Path
import network58 as net
import main,websockets
async def act(ws,action,ok=True,**kw):
    await asyncio.sleep(.18);await net.send(ws,'memory60',action=action,request=1,**kw);r=await net.read(ws,lambda x:x.get('type')=='memory60_result');assert r['ok']==ok,r;return r
async def page(ws,tab='timeline',**kw):
    await net.send(ws,'memory60',action='list',tab=tab,request=2,**kw);r=await net.read(ws,lambda x:x.get('type')=='memory60_page');assert r['data'] is not None;return r['data']
async def first():
    async with websockets.connect(net.URI,max_queue=None) as a,websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(a,'a')==0;assert await net.login(b,'b')==1
        await net.wait(a,lambda s:len(s['players'])==2);await act(a,'moment',title='今天一起回家',text='很开心');v=await page(b);assert v['items'][0]['source']['title']=='今天一起回家';assert len(v['items'][0]['source']['present'])==2
        key=v['items'][0]['id'];await act(b,'pin',id=key);await act(b,'remove',False,id=key,confirm=True);assert (await page(a,'album'))['items'][0]['id']==key
        await act(a,'letter',title='秘密标题',text='秘密正文',open_at=int(time.time())+5);s=await net.wait(b,lambda s:s['memory60']['revision']>=3);assert 'memories60' not in s['world'] and '秘密标题' not in json.dumps(s,ensure_ascii=False) and '秘密正文' not in json.dumps(s,ensure_ascii=False)
        l=(await page(b,'letters'))['items'][0];assert 'title' not in l and 'text' not in l;await act(b,'open',False,id=l['id']);assert (await page(a,'letters'))['items'][0]['text']=='秘密正文';print('PASS shared diary, album, author permission, sealed letter and broadcast privacy',flush=True)
async def second():
    async with websockets.connect(net.URI,max_queue=None) as b:
        assert await net.login(b,'b')==1;await net.wait(b,lambda s:len(s['players'])==1);v=await page(b,'album');assert v['items'][0]['source']['text']=='很开心';l=(await page(b,'letters'))['items'][0];assert 'text' not in l
        await asyncio.sleep(max(0,l['open_at']-time.time()+.2));await act(b,'open',id=l['id']);assert (await page(b,'letters'))['items'][0]['text']=='秘密正文';await act(b,'open',False,id=l['id']);print('PASS restart, scheduled unlock, explicit recipient opening, no duplicate opening',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db'
        for fn in (first,second):
            p=net.start(db)
            try:asyncio.run(fn())
            finally:p.terminate();p.wait(timeout=5)

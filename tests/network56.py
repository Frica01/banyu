"""Real sockets, persistent private homecoming across server restart."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
async def wait(ws,pred):
    async with asyncio.timeout(10):
        while True:
            s=json.loads(await ws.recv())
            if s.get('type')=='state' and pred(s):return s
async def send(ws,message_type,**kw):await ws.send(json.dumps(dict(type=message_type,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def drive(ws,i,s,x,y):
    for _ in range(120):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if n<12:return s
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/max(n,1),dy=dy/max(n,1),autoPortal=False)
        s=await wait(ws,lambda v: math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4)
    raise AssertionError((actor(s,i),x,y))
async def inside(ws,i,s):
    s=await drive(ws,i,s,360,245);await send(ws,'life',action='enter');s=await wait(ws,lambda v:actor(v,i)['scene']=='interior');return await drive(ws,i,s,480+i*30,475)
async def pet(ws,action,**kw):
    await asyncio.sleep(.3);await send(ws,'exploration',action=action,**kw)

URI='ws://127.0.0.1:8756/ws/HOME56'
async def login(ws,token,name):
    await send(ws,'hello',token=token*32,name=name);return json.loads(await ws.recv())['id']
async def first():
    async with websockets.connect(URI,max_queue=None) as a:
        assert await login(a,'a','A')==0
        s=await wait(a,lambda s:len(s['players'])==1)
        s=await drive(a,0,s,360,245);await send(a,'life',action='enter');s=await wait(a,lambda v:actor(v,0)['scene']=='interior')
        s=await drive(a,0,s,650,505)
        await send(a,'homecoming',action='leave',kind='rose',text='秘密花束')
        s=await wait(a,lambda s:s['homecoming']['outgoing']);assert s['world']['garden55']['bouquets']['rose']==0 and '秘密花束' not in json.dumps(s,ensure_ascii=False);print('PASS physical gift and sender privacy',flush=True)
        await send(a,'homecoming',action='leave',kind='note',text='cannot overwrite');await asyncio.sleep(.1)
        await send(a,'mail',action='send',text='另一封信');s=await wait(a,lambda s:len(s['world']['mail42'])==1);print('PASS separate mail',flush=True)
async def second():
    async with websockets.connect(URI,max_queue=None) as b:
        assert await login(b,'b','B')==1
        sb=await wait(b,lambda s:len(s['players'])==1);hc=sb['homecoming'];assert hc['gift'] and len(hc['pending'])>=3 and '秘密花束' not in json.dumps(sb,ensure_ascii=False);assert any('开花' in v['title'] for v in hc['pending']);print('PASS offline maturation and sealed gift after restart',flush=True)
        await send(b,'homecoming',action='ack',ids=[v['id'] for v in hc['pending']]);sb=await wait(b,lambda s:not s['homecoming']['pending']);assert sb['homecoming']['gift'] and not sb['world']['mail42'][0]['read'];print('PASS ack independent of gift/mail',flush=True)
        gift=hc['gift']['id'];await send(b,'homecoming',action='open',id=gift);await asyncio.sleep(.1)
        sb=await drive(b,1,sb,360,245);await send(b,'life',action='enter');sb=await wait(b,lambda s:actor(s,1)['scene']=='interior');sb=await drive(b,1,sb,650,505);await send(b,'homecoming',action='open',id=gift);sb=await wait(b,lambda s:len(s['homecoming']['keepsakes'])==1);assert sb['homecoming']['keepsakes'][0]['text']=='秘密花束';assert not sb['homecoming']['gift'];await send(b,'homecoming',action='open',id=gift);print('PASS recipient-only opening and archive',flush=True)
        async with websockets.connect(URI,max_queue=None) as a:
            assert await login(a,'a','A')==0;sa=await wait(a,lambda s:len(s['players'])==2);assert not sa['homecoming']['outgoing'] and not sa['homecoming']['keepsakes'] and any('打开了' in v['title'] for v in sa['homecoming']['pending']) and any('开花' in v['title'] for v in sa['homecoming']['pending']);print('PASS independent recap and sender feedback',flush=True)
def start(db):
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8756','--log-level','warning'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for _ in range(60):
        try:urllib.request.urlopen('http://127.0.0.1:8756/healthz',timeout=.3);return proc
        except Exception:time.sleep(.1)
    proc.terminate();raise RuntimeError('server unavailable')
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('HOME56');w.update(bridge=1,coins=0,materials=0,interior=[]);w['garden55']={'bouquets':{'rose':1}};w['home44']={'flowers':{'0':{'kind':'rose','ready':time.time()+8}}};main.save({'code':'HOME56','world':w})
    proc=start(db)
    try:asyncio.run(first())
    finally:proc.terminate();proc.wait(timeout=5)
    w=main.load('HOME56');ready=w['home44']['flowers']['0']['ready'];assert ready>time.time(), 'test needs the flower to mature while stopped';time.sleep(max(0,ready-time.time()+.1));proc=start(db)
    try:asyncio.run(second())
    finally:proc.terminate();proc.wait(timeout=5)
    w=main.load('HOME56');assert len(w['home56']['keepsakes']['1'])==1 and not w['home56']['gifts'] and w['garden55']['bouquets']['rose']==0;print('PASS SQLite final state',flush=True)

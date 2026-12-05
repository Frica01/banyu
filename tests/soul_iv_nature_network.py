"""Real two-client movement, discovery and persistent rewards."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
async def wait(ws,pred):
    async with asyncio.timeout(8):
        while True:
            s=json.loads(await ws.recv())
            if s.get('type')=='state' and pred(s):return s
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def drive(ws,i,s,x,y,dest=None):
    for _ in range(150):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if dest and p['scene']==dest:return s
        if n<12 and not dest:return s
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/max(n,1),dy=dy/max(n,1),autoPortal=True)
        s=await wait(ws,lambda v:actor(v,i)['scene']!=p['scene'] or math.hypot(actor(v,i)['x']-p['x'],actor(v,i)['y']-p['y'])>.4)
    raise AssertionError((actor(s,i),x,y,dest))
def eco(s):return s['world'].get('ecology48',{})
async def act(ws,action,target):
    await asyncio.sleep(.6);await send(ws,'atmosphere',action=action,target=target)
async def run():
    uri='ws://127.0.0.1:8788/ws/ECO048'
    async with websockets.connect(uri,max_queue=None) as a,websockets.connect(uri,max_queue=None) as b:
        await send(a,'hello',token='a'*32,name='A');assert json.loads(await a.recv())['id']==0
        await send(b,'hello',token='b'*32,name='B');assert json.loads(await b.recv())['id']==1
        sa=await wait(a,lambda s:len(s['players'])==2);sb=await wait(b,lambda s:len(s['players'])==2)
        sa=await drive(a,0,sa,490,410,'forest');sa=await drive(a,0,sa,360,390);await act(a,'quest_accept','walker');sa=await wait(a,lambda s:eco(s).get('quests',{}).get('walker')=='active');print('PASS actual forest entry and resident quest acceptance',flush=True)
        sa=await drive(a,0,sa,520,365);await act(a,'gather','forest_herb');sa=await wait(a,lambda s:s['world']['life']['herbs']==2);sb=await wait(b,lambda s:s['world']['life']['herbs']==2);print('PASS real gathering and shared inventory',flush=True)
        await act(a,'gather','forest_herb');sa=await wait(a,lambda s:'自然恢复' in s['world']['events'][-1]);assert sa['world']['life']['herbs']==2;print('PASS gather cooldown',flush=True)
        sb=await drive(b,1,sb,490,410,'forest');sb=await drive(b,1,sb,520,365);sb=await drive(b,1,sb,575,295);sb=await drive(b,1,sb,755,295);await act(b,'observe','rabbit');sb=await wait(b,lambda s:'rabbit' in eco(s).get('observed',{}));print('PASS partner observes rabbit and unlocks shared collection',flush=True)
        before=(sb['world']['coins'],sb['world']['materials'],sb['memory60']['revision'])
        at=sb['now']
        await act(b,'observe','rabbit')
        async with asyncio.timeout(8):
            while True:
                reply=json.loads(await b.recv())
                if reply.get('type')=='atmosphere_repeat':break
        assert '再次观察林兔' in reply['message'] and '无重复奖励' in reply['message']
        sb=await wait(b,lambda s:s['now']>at)
        assert (sb['world']['coins'],sb['world']['materials'],sb['memory60']['revision'])==before
        print('PASS actual private repeat observation and unchanged rewards/history',flush=True)
        sa=await drive(a,0,sa,360,390);await act(a,'quest_complete','walker');sa=await wait(a,lambda s:eco(s).get('quests',{}).get('walker')=='done');sb=await wait(b,lambda s:eco(s).get('quests',{}).get('walker')=='done');assert sa['world']['coins']==4 and sb['world']['materials']==1;await act(a,'quest_complete','walker');sa=await wait(a,lambda s:'已完成' in s['world']['events'][-1]);assert sa['world']['coins']==4;print('PASS shared quest reward once',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('ECO048');w.update(bridge=1,coins=0,materials=0);main.save({'code':'ECO048','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8788'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8788/healthz',timeout=.3);break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run());w=main.load('ECO048');assert w['ecology48']['quests']['walker']=='done' and 'rabbit' in w['ecology48']['observed'] and w['life']['herbs']==2;assert {j['kind'] for j in w['exploration']['journal']} >= {'quest','wildlife'};print('PASS SQLite ecology and journal',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

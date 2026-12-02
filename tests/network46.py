"""Real Uvicorn/WebSocket check using a seeded old-style inventory and new furniture slots."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time,math
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main, adventure
from activities import migrate
async def wait(ws,pred):
    async with asyncio.timeout(10):
        while True:
            s=json.loads(await ws.recv())
            if s.get('type')=='state' and pred(s):return s
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
def actor(s,i):return next(p for p in s['players'] if p['id']==i)
async def drive(ws,i,s,x,y):
    for _ in range(110):
        p=actor(s,i);dx=x-p['x'];dy=y-p['y'];n=math.hypot(dx,dy)
        if n<10:return s
        await asyncio.sleep(.075);await send(ws,'move',dx=dx/n,dy=dy/n,autoPortal=False)
        s=await wait(ws,lambda v:math.dist((actor(v,i)['x'],actor(v,i)['y']),(p['x'],p['y']))>.4)
    raise AssertionError((actor(s,i),x,y))
async def run():
    uri='ws://127.0.0.1:8786/ws/GROW46'
    async with websockets.connect(uri,max_queue=None) as a,websockets.connect(uri,max_queue=None) as b:
        for ws,letter,i in [(a,'a',0),(b,'b',1)]:
            await ws.send(json.dumps({'token':letter*32,'name':letter}));assert json.loads(await ws.recv())['id']==i
        sa=await wait(a,lambda s:len(s['players'])==2)
        for item,slot in [('old-w','weapon'),('old-a','armor'),('old-c','charm')]:
            await send(a,'combat_equip',item=item);sa=await wait(a,lambda s:s['world']['adventureProfiles']['0']['equipped'].get(slot)==item)
        await wait(b,lambda s:len(s['world']['adventureProfiles']['0']['equipped'])==3);print('PASS actual legacy equipment equipped and synchronized',flush=True)
        sa=await drive(a,0,sa,360,245);await send(a,'life',action='enter');sa=await wait(a,lambda s:actor(s,0)['scene']=='interior');sa=await drive(a,0,sa,550,390)
        await asyncio.sleep(.3);await send(a,'life',action='place',slot=13,item='sofa');sa=await wait(a,lambda s:any(f['slot']==13 for f in s['world']['interior']));assert [510,430,30] in sa['navigation']['geometry']['interior']['circles'];await wait(b,lambda s:any(f['slot']==13 for f in s['world']['interior']));print('PASS new furniture placed with actual movement, collision and partner sync',flush=True)
        sa=await drive(a,0,sa,600,505);await send(a,'life',action='exit');sa=await wait(a,lambda s:actor(s,0)['scene']=='home');print('PASS return from furnished interior',flush=True)
        await send(a,'combat_start',mode='dungeon',difficulty='casual',route='random');inv=(await wait(b,lambda s:s.get('invite')))['invite'];assert inv['route']=='random';i=inv['id'];await send(b,'invite_accept',id=i);await wait(a,lambda s:(s.get('invite') or {}).get('phase')=='ready');await send(a,'invite_role',id=i,role='ranger');await send(b,'invite_role',id=i,role='arcanist');await send(a,'invite_ready',id=i);await send(b,'invite_ready',id=i)
        sa=await wait(a,lambda s:s.get('combat'));sb=await wait(b,lambda s:s.get('combat'));g=sa['combat'];assert g['adventure']['route']==sb['combat']['adventure']['route'];assert g['adventure']['route']==[n for n,_ in adventure.ROUTES[g['adventure']['variant']]];assert g['actors']['0']['bonus']=={'attack':9,'hp':24,'heal':4};assert g['actors']['1']['bonus']=={'attack':0,'hp':0,'heal':0};print('PASS random route invitation, server selection, same route and set bonuses for both clients',flush=True)
        await b.close();await wait(a,lambda s:s.get('combat') and s['combat'].get('pausedAt'))
        async with websockets.connect(uri,max_queue=None) as b2:
            await b2.send(json.dumps({'token':'b'*32,'name':'b'}));assert json.loads(await b2.recv())['id']==1;sa=await wait(a,lambda s:s.get('combat') and not s['combat'].get('pausedAt'));assert sa['combat']['adventure']['route']==g['adventure']['route'];assert sa['combat']['actors']['0']['bonus']==g['actors']['0']['bonus'];print('PASS reconnect preserves route and frozen combat build',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=migrate(main.load('GROW46'));w.update(bridge=1,coins=50,materials=10);pr=adventure.profile(w,0);pr['items']=[dict(id='old-'+k,slot=slot,name=name,rarity='rare',stats={stat:v}) for k,slot,name,stat,v in [('w','weapon','遗迹兵器','attack',6),('a','armor','遗迹护甲','hp',12),('c','charm','遗迹护符','heal',4)]];main.save({'code':'GROW46','world':w})
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8786'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8786/healthz',timeout=.3);break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run());w=main.load('GROW46');assert {'slot':13,'item':'sofa'} in w['interior'];assert len(adventure.profile(w,0)['equipped'])==3;assert w['coins']==47 and w['materials']==9;print('PASS SQLite persisted old equipment and new furniture without migration',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

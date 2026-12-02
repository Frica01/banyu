"""Real offline send, later login, read authorization, reconnect and SQLite."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main
async def send(ws,kind,**kw):await ws.send(json.dumps(dict(type=kind,**kw)))
async def wait(ws,pred):
 async with asyncio.timeout(8):
  while True:
   s=json.loads(await ws.recv())
   if s.get('type')=='state' and pred(s):return s
async def login(ws,token,name,slot):
 await send(ws,'hello',token=token*32,name=name);assert json.loads(await ws.recv())['id']==slot
async def run():
 uri='ws://127.0.0.1:8782/ws/WORLD42'
 async with websockets.connect(uri,max_queue=None) as a:
  await login(a,'a','A',0);await wait(a,lambda s:len(s['players'])==1);await send(a,'mail',action='send',text='海边见',gift='shell');sa=await wait(a,lambda s:len(s['world'].get('mail42',[]))==1);item=sa['world']['mail42'][0];assert item['to']==1 and not item['read'];print('PASS offline delivery stored',flush=True)
  await send(a,'mail',action='read',id=item['id']);sa=await wait(a,lambda s:'没有这封' in s['world']['events'][-1]);assert not sa['world']['mail42'][0]['read'];print('PASS sender cannot read on recipient behalf',flush=True)
 async with websockets.connect(uri,max_queue=None) as b:
  await login(b,'b','B',1);sb=await wait(b,lambda s:len(s['world'].get('mail42',[]))==1);assert sb['world']['mail42'][0]['text']=='海边见';await send(b,'mail',action='read',id=item['id']);sb=await wait(b,lambda s:s['world']['mail42'][0]['read']);print('PASS recipient receives and reads after later login',flush=True)
 async with websockets.connect(uri,max_queue=None) as b:
  await login(b,'b','B',1);sb=await wait(b,lambda s:s['world'].get('mail42'));assert sb['world']['mail42'][0]['read'];print('PASS read state survives reconnect',flush=True)
with tempfile.TemporaryDirectory() as tmp:
 db=Path(tmp)/'world.db';main.DB=db;main.save({'code':'WORLD42','world':main.load('WORLD42')});proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8782'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  for _ in range(60):
   try:urllib.request.urlopen('http://127.0.0.1:8782/',timeout=.3);break
   except Exception:time.sleep(.1)
  asyncio.run(run());item=main.load('WORLD42')['mail42'][0];assert item['read'] and item['gift']=='shell';print('PASS SQLite persisted message and read status',flush=True)
 finally:proc.terminate();proc.wait(timeout=5)

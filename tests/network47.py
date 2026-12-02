"""Real WebSocket clients: offline scrapbook, mutual wish, restart-safe SQLite."""
import asyncio,json,os,sys,tempfile,subprocess,urllib.request,time
from pathlib import Path
import websockets
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));import main,exploration
async def send(ws,message_type,**kw):await ws.send(json.dumps(dict(type=message_type,**kw)))
async def wait(ws,pred):
    async with asyncio.timeout(8):
        while True:
            s=json.loads(await ws.recv())
            if s.get('type')=='state' and pred(s):return s
async def login(ws,token,slot):
    await send(ws,'hello',token=token*32,name=token.upper());assert json.loads(await ws.recv())['id']==slot
    return await wait(ws,lambda s:True)
def data(s):return s['world'].get('memory47',{})
async def run():
    uri='ws://127.0.0.1:8787/ws/MEMORY47'
    async with websockets.connect(uri,max_queue=None) as a:
        s=await login(a,'a',0);entry=s['world']['exploration']['journal'][0];await send(a,'memory',kind='notes',action='pin',source=entry);s=await wait(a,lambda s:len(data(s).get('notes',[]))==1);note=data(s)['notes'][0]
        await send(a,'memory',kind='dates',action='add',title='第一次旅行',date='2026-08-01');await wait(a,lambda s:data(s).get('dates'))
        await send(a,'memory',kind='wishes',action='add',title='一起看海');s=await wait(a,lambda s:data(s).get('wishes'));wish=data(s)['wishes'][0]['id'];await send(a,'memory',kind='wishes',action='wish',id=wish,value=True);await wait(a,lambda s:data(s)['wishes'][0]['done']==[0]);await send(a,'memory',kind='moods',action='mood',mood='miss',text='下次一起旅行');await wait(a,lambda s:data(s).get('moods',{}).get('0'));print('PASS offline pin, date, wish and mood',flush=True)
    async with websockets.connect(uri,max_queue=None) as b:
        s=await login(b,'b',1);assert data(s)['notes'][0]['source']==entry and data(s)['moods']['0']['mood']=='miss';print('PASS later login sees all shared keepsakes',flush=True)
        await send(b,'memory',kind='notes',action='remove',id=note['id']);s=await wait(b,lambda s:'只能编辑' in s['world']['events'][-1]);assert len(data(s)['notes'])==1;print('PASS partner cannot delete another author record',flush=True)
        await send(b,'memory',kind='notes',action='heart',id=note['id'],value=True);await wait(b,lambda s:data(s)['notes'][0]['hearts']==[1]);await send(b,'memory',kind='wishes',action='wish',id=wish,value=True);s=await wait(b,lambda s:data(s)['wishes'][0].get('completed'));assert len([v for v in s['world']['exploration']['journal'] if v['kind']=='wish'])==1;print('PASS both slots confirm wish and record exactly once',flush=True)
        async with websockets.connect(uri,max_queue=None) as a:
            s=await login(a,'a',0);assert data(s)['wishes'][0]['completed'] and data(s)['notes'][0]['hearts']==[1];await send(a,'memory',kind='moods',action='clear_mood');s=await wait(b,lambda s:'0' not in data(s).get('moods',{}));assert data(s)['dates'][0]['date']=='2026-08-01';print('PASS reconnect and live cross-client mood clear',flush=True)
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'world.db';main.DB=db;w=main.load('MEMORY47');exploration.record(w,'island','共同远航',100);main.save({'code':'MEMORY47','world':w});proc=subprocess.Popen([sys.executable,'-m','uvicorn','main:app','--host','127.0.0.1','--port','8787'],cwd=ROOT,env={**os.environ,'GAME_DB':str(db)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:urllib.request.urlopen('http://127.0.0.1:8787/healthz',timeout=.3);break
            except Exception:time.sleep(.1)
        else:raise RuntimeError('server unavailable')
        asyncio.run(run());d=main.load('MEMORY47')['memory47'];assert d['wishes'][0]['completed'] and d['notes'][0]['hearts']==[1] and d['dates'][0]['date']=='2026-08-01' and not d['moods'];print('PASS SQLite persisted shared scrapbook',flush=True)
    finally:proc.terminate();proc.wait(timeout=5)

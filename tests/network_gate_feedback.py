"""Exercise automatic first-room passage through the real public WebSocket protocol.
No seeded combat state, damage injection or combat_gate messages.
"""
import asyncio, json, math, tempfile, time
from contextlib import asynccontextmanager, suppress
from pathlib import Path
import network58 as net
import combat
import websockets

BASE='ws://127.0.0.1:8758/ws/'

async def login(ws,mode,token):
    await net.send(ws,'hello',mode=mode,token=token*32,name='旅人'+token)
    welcome=json.loads(await ws.recv())
    assert welcome['type']=='welcome',welcome
    return welcome['id']

def battle(s):
    return s.get('combat') or {}

class LiveState:
    """Continuously drain every client; retain only the newest server snapshot."""
    def __init__(self,ws):
        self.ws=ws;self.latest=None;self.task=asyncio.create_task(self.receive())
    async def receive(self):
        async for raw in self.ws:
            m=json.loads(raw)
            if m.get('type')=='state':self.latest=m
    async def send(self,raw):
        await self.ws.send(raw)
    async def wait(self,pred):
        async with asyncio.timeout(12):
            while True:
                if self.task.done():
                    self.task.result()
                    raise RuntimeError('state stream ended')
                if self.latest and pred(self.latest):return self.latest
                await asyncio.sleep(.02)
    async def close(self):
        self.task.cancel()
        with suppress(asyncio.CancelledError):await self.task

@asynccontextmanager
async def live_connection(code,mode,token,slot):
    async with websockets.connect(BASE+code,max_queue=32) as ws:
        assert await login(ws,mode,token)==slot
        client=LiveState(ws)
        try:yield client
        finally:await client.close()

async def tick(ws,s):
    fresh=await ws.wait(lambda v:v['now']>s['now'])
    assert abs(time.time()-fresh['now'])<3,('stale live snapshot',fresh['now'],time.time())
    return fresh

async def clear_room(ws,clients,s):
    end=time.monotonic()+80
    while time.monotonic()<end:
        g=battle(s);assert g.get('phase')=='playing',g
        assert g['adventure']['index']==0
        if g['adventure']['gateOpen']:
            assert not any(e['hp']>0 for e in g['enemies'])
            for w in clients:
                await net.send(w,'combat_move',dx=0,dy=0)
                await net.send(w,'combat_aim',hold=False)
            return s
        for i,w in enumerate(clients):
            a=g['actors'][str(i)]
            if a['hp']<=0:continue
            enemies=[e for e in g['enemies'] if e['hp']>0]
            if not enemies:continue
            visible=[e for e in enemies if combat.distance(a,e)<=410 and combat.wall_hit(g,a,e['x'],e['y']) is None]
            target=min(visible or enemies,key=lambda e:combat.distance(a,e))
            dx,dy=(0,0) if visible else combat.route_direction(g,a,target)
            if visible and combat.distance(a,target)<80:
                dx,dy=combat.direction(target,a)
            await net.send(w,'combat_move',dx=dx,dy=dy)
            if visible:
                await net.send(w,'combat_lock',target=target['id'])
                await net.send(w,'combat_aim',hold=True)
                if a['skill3']<=s['now']:await net.send(w,'combat_skill3')
                if a['skill']<=s['now']:await net.send(w,'combat_skill')
        await asyncio.sleep(.12)
        s=await tick(ws,s)
    raise AssertionError('live first-room combat timed out')

async def walk_gate(ws,clients,s,i,expect_transition):
    end=time.monotonic()+25
    while time.monotonic()<end:
        g=battle(s);assert g.get('phase')=='playing',g
        adv=g['adventure']
        if adv['index']==1:
            assert expect_transition,'first partner triggered passage alone'
            return s
        assert adv['index']==0 and adv['gateOpen']
        a=g['actors'][str(i)]
        if not expect_transition and i in adv['ready']:
            await net.send(clients[i],'combat_move',dx=0,dy=0)
            return s
        dx,dy=combat.route_direction(g,a,adv['gate'])
        await net.send(clients[i],'combat_move',dx=dx,dy=dy)
        await asyncio.sleep(.12)
        s=await tick(ws,s)
    raise AssertionError(('live gate movement timed out',i,battle(s)))

async def run():
    async with live_connection('S-'+'F'*32,'solo','a',0) as a:
        await net.send(a,'combat_start',mode='dungeon',difficulty='casual',route='standard',role='ranger')
        s=await a.wait(lambda v:bool(v.get('combat')))
        assert not battle(s)['adventure']['gateOpen']
        s=await clear_room(a,[a],s)
        s=await walk_gate(a,[a],s,0,True)
        assert battle(s)['adventure']['index']==1 and not battle(s)['adventure']['gateOpen']
        print('PASS real solo first-room clear and automatic gate',flush=True)
    async with live_connection('GATEIII','duo','b',0) as a,live_connection('GATEIII','duo','c',1) as b:
        await a.wait(lambda v:len(v['players'])==2)
        await net.send(a,'combat_start',mode='dungeon',difficulty='casual',route='standard')
        s=await a.wait(lambda v:bool(v.get('invite')))
        inv=s['invite']['id']
        await net.send(b,'invite_accept',id=inv)
        await a.wait(lambda v:(v.get('invite') or {}).get('phase')=='ready')
        await net.send(a,'invite_role',id=inv,role='ranger')
        await net.send(b,'invite_role',id=inv,role='ranger')
        await a.wait(lambda v:all(x=='ranger' for x in (v.get('invite') or {}).get('roles',{}).values()) and bool(v.get('invite')))
        await net.send(a,'invite_ready',id=inv)
        await net.send(b,'invite_ready',id=inv)
        s=await a.wait(lambda v:bool(v.get('combat')))
        s=await clear_room(a,[a,b],s)
        s=await walk_gate(a,[a,b],s,0,False)
        assert battle(s)['adventure']['ready']==[0]
        until=s['now']+1
        while s['now']<until:
            s=await tick(a,s)
            assert battle(s)['adventure']['index']==0 and battle(s)['adventure']['ready']==[0]
        s=await walk_gate(a,[a,b],s,1,True)
        peer=await b.wait(lambda v:(battle(v).get('adventure') or {}).get('index')==1)
        assert battle(peer)['adventure']['name']==battle(s)['adventure']['name']
        print('PASS real duo first-room clear, first player waits, second arrives, both observe automatic gate',flush=True)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        p=net.start(Path(tmp)/'world.db')
        try:asyncio.run(run())
        finally:p.terminate();p.wait(timeout=5)

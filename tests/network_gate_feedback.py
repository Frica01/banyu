"""Exercise all four expedition rooms and final reward through the real public WebSocket protocol.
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

async def clear_room(ws,clients,s,index):
    end=time.monotonic()+100
    while time.monotonic()<end:
        g=battle(s);assert g['adventure']['index']==index,g
        if index==3 and g.get('phase')=='won':return s
        assert g.get('phase')=='playing',g
        if g['adventure']['gateOpen']:
            assert not any(e['hp']>0 for e in g['enemies'])
            for w in clients:
                await net.send(w,'combat_move',dx=0,dy=0)
                await net.send(w,'combat_aim',hold=False)
            return s
        for i,w in enumerate(clients):
            a=g['actors'][str(i)]
            if a['hp']<=0:continue
            # Handle the existing boss ward through actual movement, not injected state.
            ward=g.get('sigils')
            if ward:
                pad=ward['pads'][i]
                dx,dy=combat.route_direction(g,a,pad) if combat.distance(a,pad)>pad['radius']-12 else (0,0)
                await net.send(w,'combat_aim',hold=False)
                await net.send(w,'combat_move',dx=dx,dy=dy)
                continue
            enemies=[e for e in g['enemies'] if e['hp']>0]
            if not enemies:continue
            visible=[e for e in enemies if combat.distance(a,e)<=410 and combat.wall_hit(g,a,e['x'],e['y']) is None]
            # Clear summoned guards before the shielded boss.
            target=min(visible or enemies,key=lambda e:(bool(e.get('boss') and any(v.get('summonedBy')==e['id'] for v in enemies)),combat.distance(a,e)))
            dx,dy=(0,0) if visible else combat.route_direction(g,a,target)
            # Leave telegraphed circles and keep ranged distance; all vectors still
            # go through the authoritative combat_move protocol.
            danger=next((e['cast'] for e in enemies if e.get('cast') and e['cast'].get('kind','circle')!='volley' and combat.distance(a,e['cast'])<e['cast']['radius']+24),None)
            if danger or visible and combat.distance(a,target)<115:
                threat=danger or target
                vx,vy=combat.direction(threat,a)
                if math.hypot(vx,vy)<.1:vx,vy=1,0
                choices=[(vx,vy),(-vy,vx),(vy,-vx)]
                safe=[(x,y) for x,y in choices if combat.clear_point(g,a['x']+x*35,a['y']+y*35)]
                if safe:dx,dy=safe[0]
            await net.send(w,'combat_move',dx=dx,dy=dy)
            if visible:
                await net.send(w,'combat_lock',target=target['id'])
                await net.send(w,'combat_aim',hold=True)
                ax,ay=combat.direction(a,target)
                # Save burst on the boss until its ward has appeared; avoid
                # bypassing the ward by killing it in one damage burst.
                if not target.get('boss') or target.get('sigilsDone'):
                    if a['skill3']<=s['now']:await net.send(w,'combat_skill3',manual=True,ax=ax,ay=ay)
                    if a['skill']<=s['now']:await net.send(w,'combat_skill',manual=True,ax=ax,ay=ay)
                    if index==3 and a['ultimate']<=s['now']:await net.send(w,'combat_ultimate',manual=True,ax=ax,ay=ay)
        await asyncio.sleep(.12)
        s=await tick(ws,s)
    raise AssertionError(('live room combat timed out',index,battle(s)))

async def walk_gate(ws,clients,s,i,expect_transition,index):
    end=time.monotonic()+25
    while time.monotonic()<end:
        g=battle(s);assert g.get('phase')=='playing',g
        adv=g['adventure']
        if adv['index']==index+1:
            assert expect_transition,'first partner triggered passage alone'
            return s
        assert adv['index']==index and adv['gateOpen']
        a=g['actors'][str(i)]
        if not expect_transition and i in adv['ready']:
            await net.send(clients[i],'combat_move',dx=0,dy=0)
            return s
        dx,dy=combat.route_direction(g,a,adv['gate'])
        await net.send(clients[i],'combat_move',dx=dx,dy=dy)
        await asyncio.sleep(.12)
        s=await tick(ws,s)
    raise AssertionError(('live gate movement timed out',i,battle(s)))

async def finish(ws,clients,s,baseline):
    mode='solo' if len(clients)==1 else 'duo'
    expected=['fight','elite','rest','boss']
    for index,kind in enumerate(expected):
        assert battle(s)['adventure']['index']==index and battle(s)['adventure']['kind']==kind
        s=await clear_room(ws,clients,s,index)
        if index==3:break
        assert s['world'].get('adventureClears',0)==baseline.get('adventureClears',0),'reward before boss'
        if len(clients)==2:
            s=await walk_gate(ws,clients,s,0,False,index)
            assert battle(s)['adventure']['ready']==[0]
            until=s['now']+1
            while s['now']<until:
                s=await tick(ws,s)
                assert battle(s)['adventure']['index']==index and battle(s)['adventure']['ready']==[0]
        s=await walk_gate(ws,clients,s,len(clients)-1,True,index)
        assert battle(s)['adventure']['index']==index+1
        for peer in clients[1:]:
            other=await peer.wait(lambda v:(battle(v).get('adventure') or {}).get('index')==index+1)
            assert battle(other)['adventure']['name']==battle(s)['adventure']['name']
        print(f'PASS real {mode} room {index+1} {kind}: clear and automatic passage',flush=True)
    g=battle(s);assert g['phase']=='won' and g['adventure']['index']==3
    assert g.get('wardsBroken',0)==1 and g.get('wardsMissed',0)==0,('boss ward not solved',g)
    assert s['world']['adventureClears']==baseline.get('adventureClears',0)+1
    reward=g['reward'];assert reward['coins']==35 and reward['materials']==5
    assert set(reward['loot'])=={str(i) for i in range(len(clients))}
    assert s['world']['coins']==baseline['coins']+35
    assert s['world']['materials']==baseline['materials']+5
    for i,item in reward['loot'].items():
        assert not item['overflow']
        assert sum(v['id']==item['id'] for v in s['world']['adventureProfiles'][i]['items'])==1
    for peer in clients[1:]:
        other=await peer.wait(lambda v:battle(v).get('phase')=='won')
        assert battle(other)['reward']==reward
    # Let the authoritative victory timer return both players to life mode.
    async with asyncio.timeout(35):
        while s.get('combat'):
            s=await tick(ws,s)
            assert s['world']['adventureClears']==baseline.get('adventureClears',0)+1
            assert s['world']['coins']==baseline['coins']+35
            assert s['world']['materials']==baseline['materials']+5
    for peer in clients[1:]:await peer.wait(lambda v:not v.get('combat'))
    assert all(p.get('scene','home')=='home' for p in s['players'])
    print(f'PASS real {mode} all four rooms, boss ward, reward exactly once and automatic return home',flush=True)
    return reward

async def run():
    async with live_connection('S-'+'F'*32,'solo','a',0) as a:
        initial=await a.wait(lambda v:not v.get('combat'))
        await net.send(a,'combat_start',mode='dungeon',difficulty='casual',route='standard',role='ranger')
        s=await a.wait(lambda v:bool(v.get('combat')))
        solo_reward=await finish(a,[a],s,initial['world'])
    async with live_connection('GATEIII','duo','b',0) as a,live_connection('GATEIII','duo','c',1) as b:
        initial=await a.wait(lambda v:len(v['players'])==2)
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
        duo_reward=await finish(a,[a,b],s,initial['world'])
    return solo_reward,duo_reward

async def verify_saved(rewards):
    for code,mode,token,slot,reward in [('S-'+'F'*32,'solo','a',0,rewards[0]),('GATEIII','duo','b',0,rewards[1]),('GATEIII','duo','c',1,rewards[1])]:
        async with live_connection(code,mode,token,slot) as client:
            s=await client.wait(lambda v:not v.get('combat'))
            assert s['world']['adventureClears']==1
            item=reward['loot'][str(slot)]
            assert sum(v['id']==item['id'] for v in s['world']['adventureProfiles'][str(slot)]['items'])==1
    print('PASS expedition loot and clear count survive server restart',flush=True)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db'
        p=net.start(db)
        try:rewards=asyncio.run(run())
        finally:p.terminate();p.wait(timeout=5)
        p=net.start(db)
        try:asyncio.run(verify_saved(rewards))
        finally:p.terminate();p.wait(timeout=5)

"""Real public WebSocket input, two clients, reconnect and SQLite restart.
No seeded combat snapshots, teleports, HP edits, forced gate messages or reward calls.
"""
import asyncio, math, tempfile, time
from pathlib import Path
import network58 as net
from network_gate_feedback import live_connection, tick, battle, walk_gate
import combat

CASES=(('endless','GUARDIV'),('trial','TRIALIV'),('treasure','CACHEIV'))

async def start(a,b,mode):
    initial=await a.wait(lambda s:len(s['players'])==2 and not s.get('combat'))
    await net.send(a,'combat_start',mode='dungeon',difficulty='casual',route=mode)
    s=await a.wait(lambda s:(s.get('invite') or {}).get('route')==mode)
    inv=s['invite']['id']
    await b.wait(lambda s:(s.get('invite') or {}).get('id')==inv)
    await net.send(b,'invite_accept',id=inv)
    await a.wait(lambda s:(s.get('invite') or {}).get('phase')=='ready')
    await net.send(a,'invite_role',id=inv,role='ranger')
    await net.send(b,'invite_role',id=inv,role='support')
    await a.wait(lambda s:(s.get('invite') or {}).get('roles')=={'0':'ranger','1':'support'})
    await net.send(a,'invite_ready',id=inv)
    await net.send(b,'invite_ready',id=inv)
    s=await a.wait(lambda s:(battle(s).get('adventure') or {}).get('routeMode')==mode)
    other=await b.wait(lambda s:(battle(s).get('adventure') or {}).get('routeMode')==mode)
    assert battle(other)['actors'].keys()==battle(s)['actors'].keys()
    return initial['world'],s

def signature(g):
    return (g['adventure']['index'],g['wave'],g['base'],[(i,v['x'],v['y'],v['hp']) for i,v in sorted(g['actors'].items())],[(e['id'],e['x'],e['y'],e['hp']) for e in g['enemies']])

async def stop(clients):
    for w in clients:
        await net.send(w,'combat_move',dx=0,dy=0)
        await net.send(w,'combat_aim',hold=False)

async def reconnect_check(a,code,baseline):
    paused=await a.wait(lambda s:len(s['players'])==1 and bool(battle(s).get('pausedAt')))
    g=battle(paused);before=signature(g);deadline=g['end'];assert not g['actors']['1']['online']
    await net.send(a,'combat_move',dx=1,dy=0)
    await net.send(a,'combat_attack')
    await asyncio.sleep(.6)
    still=await tick(a,paused)
    assert signature(battle(still))==before and battle(still)['end']==deadline
    assert still['world']['coins']==baseline['coins']
    return before,deadline

async def drive_combat(a,clients,s,predicate,timeout=110):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        g=battle(s)
        if predicate(g):
            await stop(clients)
            return s
        assert g.get('phase')=='playing' and not g.get('pausedAt'),('unexpected combat state',g)
        for i,w in enumerate(clients):
            actor=g['actors'][str(i)]
            if actor['hp']<=0:continue
            ward=g.get('sigils')
            if ward:
                pad=ward['pads'][i]
                dx,dy=combat.route_direction(g,actor,pad) if combat.distance(actor,pad)>pad['radius']-12 else (0,0)
                await net.send(w,'combat_aim',hold=False)
                await net.send(w,'combat_move',dx=dx,dy=dy)
                continue
            enemies=[e for e in g['enemies'] if e['hp']>0]
            enemies.sort(key=lambda e:(not bool(e.get('summonedBy')),combat.distance(actor,e)))
            target=enemies[0] if enemies else None
            dx=dy=0
            if target:
                reach=combat.ROLES[actor['role']]['range']
                if combat.distance(actor,target)>reach*.78 or combat.wall_hit(g,actor,target['x'],target['y']) is not None:
                    dx,dy=combat.route_direction(g,actor,target)
                danger=next((e['cast'] for e in enemies if e.get('cast') and e['cast'].get('radius',0)>0 and combat.distance(actor,e['cast'])<e['cast']['radius']+24),None)
                if danger:
                    candidates=[]
                    for k in range(12):
                        ang=k*math.tau/12;x=actor['x']+math.cos(ang)*125;y=actor['y']+math.sin(ang)*125
                        if combat.clear_point(g,x,y) and combat.wall_hit(g,actor,x,y,16) is None:candidates.append(dict(x=x,y=y))
                    if candidates:
                        point=max(candidates,key=lambda p:combat.distance(p,danger));dx,dy=combat.direction(actor,point)
                        await net.send(w,'combat_move',dx=dx,dy=dy)
                        await net.send(w,'combat_dash')
            await net.send(w,'combat_move',dx=dx,dy=dy)
            if actor['role']=='support':
                allies=list(g['actors'].values())
                if any(0<v['hp']<v['max']*.8 and combat.distance(actor,v)<=320 for v in allies):await net.send(w,'combat_skill')
                if any(v['hp']<v['max']*.48 and combat.distance(actor,v)<=320 for v in allies):await net.send(w,'combat_ultimate')
            if target:
                ax,ay=combat.direction(actor,target)
                aim=dict(manual=True,ax=ax,ay=ay)
                await net.send(w,'combat_lock',target=target['id'])
                await net.send(w,'combat_aim',hold=True,**aim)
                if actor['role']=='ranger' and combat.distance(actor,target)<380:
                    await net.send(w,'combat_skill',**aim)
                    await net.send(w,'combat_ultimate',**aim)
            else:await net.send(w,'combat_aim',hold=False)
        await asyncio.sleep(.10)
        s=await tick(a,s)
    raise AssertionError(('real expedition combat timeout',battle(s)))

async def walk_point(a,clients,s,i,target,radius=38):
    end=time.monotonic()+25
    while time.monotonic()<end:
        g=battle(s);actor=g['actors'][str(i)]
        if combat.distance(actor,target)<=radius:
            await net.send(clients[i],'combat_move',dx=0,dy=0)
            return await tick(a,s)
        dx,dy=combat.route_direction(g,actor,target)
        await net.send(clients[i],'combat_move',dx=dx,dy=dy)
        await asyncio.sleep(.12)
        s=await tick(a,s)
    raise AssertionError(('real point movement timeout',i,target,battle(s)))

async def leave_request(a,b,accept):
    await net.send(a,'combat_leave')
    s=await a.wait(lambda s:(s.get('invite') or {}).get('kind')=='leave')
    inv=s['invite']['id']
    await b.wait(lambda s:(s.get('invite') or {}).get('id')==inv)
    await net.send(b,'invite_accept' if accept else 'invite_reject',id=inv)
    s=await a.wait(lambda s:not s.get('invite') and bool(s.get('combat'))!=accept)
    await b.wait(lambda s:not s.get('invite') and bool(s.get('combat'))!=accept)
    return s

async def finite(a,b,s,mode,baseline):
    clients=[a,b];rooms=5 if mode=='trial' else 4;verified_single=False
    for index in range(rooms):
        assert battle(s)['adventure']['index']==index
        final=index==rooms-1
        s=await drive_combat(a,clients,s,lambda g:g.get('phase')=='won' if final else g.get('adventure',{}).get('gateOpen',False))
        if final:break
        assert s['world']['coins']==baseline['coins']
        adv=battle(s)['adventure'];cache=adv.get('cache')
        if cache and not cache['taken']:
            # Park B away from the cache, then let A approach alone; the
            # server must not award the cache before B also arrives.
            s=await walk_point(a,clients,s,1,{'x':560,'y':470})
            if not battle(s)['adventure']['cache']['taken']:
                count=battle(s)['adventure']['cachesFound']
                s=await walk_point(a,clients,s,0,cache,cache['radius']-15)
                await asyncio.sleep(.35);s=await tick(a,s)
                assert battle(s)['adventure']['cachesFound']==count,('solo cache collection',battle(s))
                assert not battle(s)['adventure']['cache']['taken']
                s=await walk_point(a,clients,s,1,cache,cache['radius']-15)
                s=await a.wait(lambda v:battle(v)['adventure']['cache']['taken'])
                assert battle(s)['adventure']['cachesFound']==count+1
                await b.wait(lambda v:battle(v)['adventure']['cachesFound']==count+1)
                assert s['world']['coins']==baseline['coins']
                verified_single=True
                print('PASS actual two-player cache proximity and no early reward',index,flush=True)
        s=await walk_gate(a,clients,s,0,False,index)
        assert battle(s)['adventure']['ready']==[0]
        await asyncio.sleep(.35);s=await tick(a,s)
        assert battle(s)['adventure']['index']==index
        s=await walk_gate(a,clients,s,1,True,index)
        await b.wait(lambda v:(battle(v).get('adventure') or {}).get('index')==index+1)
        print('PASS real shared gate',mode,index+1,flush=True)
    g=battle(s);assert g['phase']=='won'
    if mode=='treasure':
        assert verified_single and g['adventure']['cachesFound']==3
    reward=g['reward'];expected=(45,7) if mode=='trial' else (41,8)
    assert (reward['coins'],reward['materials'])==expected
    assert s['world']['coins']==baseline['coins']+expected[0]
    assert s['world']['materials']==baseline['materials']+expected[1]
    assert s['world']['adventureClears']==baseline.get('adventureClears',0)+1
    assert set(reward['loot'])=={'0','1'}
    other=await b.wait(lambda v:battle(v).get('phase')=='won')
    assert battle(other)['reward']==reward
    await net.send(a,'combat_leave')
    s=await a.wait(lambda v:not v.get('combat'));await b.wait(lambda v:not v.get('combat'))
    await net.send(b,'combat_leave');s=await tick(a,s)
    assert s['world']['coins']==baseline['coins']+expected[0]
    assert s['world']['adventureClears']==baseline.get('adventureClears',0)+1
    for slot,item in reward['loot'].items():assert sum(v['id']==item['id'] for v in s['world']['adventureProfiles'][slot]['items'])==1
    print('PASS real duo final reward exactly once',mode,expected,flush=True)
    return s['world']

async def endless(a,b,s,baseline):
    s=await drive_combat(a,[a,b],s,lambda g:g.get('adventure',{}).get('cleared',0)>=3)
    assert s['world']['coins']==baseline['coins']
    cleared=battle(s)['adventure']['cleared']
    s=await leave_request(a,b,False)
    assert battle(s)['phase']=='playing' and s['world']['coins']==baseline['coins']
    s=await leave_request(a,b,True)
    waves=s['world']['expeditionRecords']['endless']['casualDuo']
    assert waves>=cleared>=3
    n=min(3,waves//3)
    assert s['world']['coins']==baseline['coins']+11*n
    assert s['world']['materials']==baseline['materials']+n
    assert s['world']['lastCombat']['result']=='retreated'
    await net.send(a,'combat_leave');await net.send(b,'combat_leave');s=await tick(a,s)
    assert s['world']['coins']==baseline['coins']+11*n
    print('PASS real endless retreat reject/accept and exactly-once wave reward',waves,flush=True)
    return s['world']

async def run():
    result={}
    for mode,code in CASES:
        async with live_connection(code,'duo','a',0) as a:
            async with live_connection(code,'duo','b',1) as b:
                baseline,s=await start(a,b,mode)
                # Real socket closes, not a fake online flag.
            before,deadline=await reconnect_check(a,code,baseline)
            async with live_connection(code,'duo','b',1) as b:
                s=await a.wait(lambda s:len(s['players'])==2 and not battle(s).get('pausedAt') and battle(s).get('actors',{}).get('1',{}).get('online'))
                assert signature(battle(s))==before or (battle(s)['adventure']['index']==before[0] and battle(s)['wave']==before[1] and battle(s)['base']==before[2])
                assert battle(s)['end']>deadline+.3
                await b.wait(lambda s:not battle(s).get('pausedAt') and bool(battle(s)))
                print('PASS real disconnect freeze, same-slot reconnect and timer restore',mode,flush=True)
                result[code]=await (endless(a,b,s,baseline) if mode=='endless' else finite(a,b,s,mode,baseline))
                assert all(p.get('scene','home')=='home' for p in (await a.wait(lambda s:not s.get('combat')))['players'])
    return result

async def verify_saved(result):
    for mode,code in CASES:
        expected=result[code]
        async with live_connection(code,'duo','a',0) as a,live_connection(code,'duo','b',1) as b:
            for client in (a,b):
                s=await client.wait(lambda s:len(s['players'])==2 and not s.get('combat'))
                w=s['world']
                for key in ('coins','materials','lastCombat','adventureClears','adventureProfiles','expeditionRecords'):
                    assert w.get(key)==expected.get(key),(mode,key,w.get(key),expected.get(key))
            print('PASS actual SQLite restart persistence and shared snapshot',mode,flush=True)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'world.db';p=net.start(db)
        try:result=asyncio.run(run())
        finally:p.terminate();p.wait(timeout=10)
        p=net.start(db)
        try:asyncio.run(verify_saved(result))
        finally:p.terminate();p.wait(timeout=10)

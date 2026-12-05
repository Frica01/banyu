import unittest, math
from unittest.mock import patch
import atmosphere as a, life, main
from activities import migrate

class Living52(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':25,'materials':10,'bridge':1,'plants':[],'furniture':[],'interior':[{'slot':4,'item':'sofa'}]})
        self.p={'id':0,'scene':'interior','x':578,'y':400};self.q={'id':1,'scene':'interior','x':622,'y':400};self.r={'world':self.w,'players':{'a':self.p,'b':self.q}};self.t=2400
    def test_schedule_walkable_and_continuous(self):
        states=set();last={}
        for i in range(1201):
            for n in a.npc_positions(i*.25):
                self.assertTrue(a.valid(self.r,n['scene'],n['x'],n['y'],main.walkable));states.add(n['routine']);pos=(n['x'],n['y']);key=n['id']
                if key in last:self.assertLess(math.dist(pos,last[key]),8)
                last[key]=pos
        self.assertEqual(states,{'return','rest','walk','work'})
    def test_resident_personal_days_weather_and_anchors(self):
        anchors={key:route[0] for rows in a.NPCS.values() for key,_,_,route,_ in rows}
        last={};states={key:set() for key in anchors}
        for i in range(1201):
            t=i*.25;rows=a.npc_positions(t)
            self.assertEqual(rows,a.npc_positions(t))
            self.assertEqual(len(rows),5)
            for n in rows:
                key=n['id'];point=(n['x'],n['y']);states[key].add(n['routine'])
                self.assertTrue(a.valid(self.r,n['scene'],*point,main.walkable))
                if n.get('social'):
                    plan=a.SOCIAL_MEETING[key];self.assertLessEqual(math.dist(point,anchors[key]),math.dist(*plan[:2])+1e-8)
                    self.assertEqual(point,a.resident_meeting(key,t)[:2])
                else:self.assertLessEqual(math.dist(point,anchors[key]),42)
                if key in last:self.assertLess(math.dist(point,last[key]),8)
                last[key]=point
                self.assertEqual(n['moving'],n['routine'] in ('walk','return'))
        self.assertTrue(all(x=={'return','rest','walk','work'} for x in states.values()))
        self.assertEqual(len(set(a.NPC_PLANS.values())),5)
        for t in (0,26,63,77,94,120,215,240,299.75):
            base=a.clock(t);variants=[]
            for weather in ('clear','rain','mist'):
                with patch.object(a,'clock',return_value={**base,'weather':weather}):
                    variants.append(a.npc_positions(t))
            for clear,rain,mist in zip(*variants):
                self.assertEqual((clear['x'],clear['y'],clear['routine']),(rain['x'],rain['y'],rain['routine']))
                self.assertEqual((clear['x'],clear['y'],clear['routine']),(mist['x'],mist['y'],mist['routine']))
                self.assertFalse(clear['umbrella']);self.assertTrue(rain['umbrella']);self.assertFalse(mist['umbrella'])
                self.assertEqual(len({clear['routineLabel'],rain['routineLabel'],mist['routineLabel']}),3)
                self.assertEqual(len({clear['routineLine'],rain['routineLine'],mist['routineLine']}),3)

    def test_resident_conversation_readonly_and_always_available(self):
        import copy
        self.w['unlocked']=['forest','mountain'];before=copy.deepcopy(self.w)
        for t in (0,95,145,235,299.75):
            for weather in ('clear','rain','mist'):
                c={**a.clock(t),'weather':weather}
                with patch.object(a,'clock',return_value=c):
                    for n in a.npc_positions(t):
                        for player in (self.p,self.q):player.update(scene=n['scene'],x=n['x'],y=n['y'])
                        first=a.conversation(self.r,self.p,n['id'],t)
                        second=a.conversation(self.r,self.q,n['id'],t)
                        self.assertNotIn('error',first)
                        self.assertEqual(first,second)
                        self.assertIn(n['routineLine'],first['line'])
                        self.assertIn('你们一起来了',first['line'])
                        self.assertEqual(first['routine'],n['routineLabel'])
                        self.assertEqual(len(first['topics']),2)
                        self.p['x']=n['x']+200
                        self.assertIn('error',a.conversation(self.r,self.p,n['id'],t))
        self.assertEqual(self.w,before)
        # life.solo reads the persisted world mode, not a room presentation flag.
        self.w['mode']='solo';self.r['mode']='solo';self.r['players']={'a':self.p}
        before=copy.deepcopy(self.w)
        n=next(n for n in a.npc_positions(120) if n['id']=='fisher')
        self.p.update(scene=n['scene'],x=n['x'],y=n['y'])
        solo=a.conversation(self.r,self.p,'fisher',120)
        self.assertIn('一个人也能出海',solo['topics'][0]['line'])
        self.assertEqual(self.w,before)

    def test_distinct_seats_and_release(self):
        for p in (self.p,self.q):self.assertEqual(life.handle(self.r,p,{'action':'use','slot':4},self.t),'坐下休息');self.assertTrue(life.walkable(self.w,p['x'],p['y']));self.assertEqual(p['lifePose']['kind'],'sit')
        self.assertGreater(math.dist((self.p['x'],self.p['y']),(self.q['x'],self.q['y'])),40)
        self.assertEqual(life.handle(self.r,self.p,{'action':'use','slot':4},self.t+1),'结束家具互动');self.assertNotIn('lifePose',self.p);self.assertIn('lifePose',self.q)
    def test_furniture_removed_or_scene_changed(self):
        life.handle(self.r,self.p,{'action':'use','slot':4},self.t);self.w['interior'].clear();life.clear_stale_pose(self.r,self.p,self.t+1);self.assertNotIn('lifePose',self.p)
        life.mark_pose(self.q,'cook',self.t,2);self.q['scene']='home';life.clear_stale_pose(self.r,self.q,self.t+1);self.assertNotIn('lifePose',self.q)
    def test_no_pose_for_failed_cook(self):
        self.p.update(x=805,y=240);self.assertIn('不足',life.handle(self.r,self.p,{'action':'cook','recipe':'fish_stew'},self.t));self.assertNotIn('lifePose',self.p)
        life.data(self.w).update(fish=1,herbs=1);life.handle(self.r,self.p,{'action':'cook','recipe':'fish_stew'},self.t+1);self.assertEqual(self.p['lifePose']['kind'],'cook');life.clear_stale_pose(self.r,self.p,self.t+4);self.assertNotIn('lifePose',self.p)
    def test_rain_opt_in_and_cleanup(self):
        self.p.update(scene='home',x=460,y=310);self.q.update(scene='home',x=500,y=310)
        with patch.object(a,'clock',return_value={'weather':'rain'}):
            a.handle(self.r,self.p,{'action':'umbrella'},self.t,main.walkable);self.assertTrue(self.p['umbrella']);self.assertNotIn('umbrella',self.q)
            a.handle(self.r,self.q,{'action':'umbrella'},self.t,main.walkable);self.assertTrue(self.q['umbrella']);self.q['scene']='interior';a.step(self.r,self.t+1,main.walkable);self.assertNotIn('umbrella',self.q)
        with patch.object(a,'clock',return_value={'weather':'clear'}):a.step(self.r,self.t+2,main.walkable);self.assertNotIn('umbrella',self.p);self.assertIn('雨天',a.handle(self.r,self.p,{'action':'umbrella'},self.t+3,main.walkable))
        self.assertNotIn('lifePose',self.w);self.assertNotIn('umbrella',self.w)

    def test_resident_shared_meeting_and_return(self):
        import copy
        before=copy.deepcopy(self.w);speakers=set();last={}
        for i in range(1201):
            t=i*.25;rows={n['id']:n for n in a.npc_positions(t)}
            pair=[rows[k] for k in ('smith','vendor')]
            active=125<=t%a.DAY<177
            self.assertEqual([bool(n['social']) for n in pair],[active,active])
            for n in pair:
                point=n['x'],n['y'];key=n['id']
                self.assertTrue(a.valid(self.r,'town',*point,main.walkable))
                if key in last:self.assertLess(math.dist(point,last[key]),8)
                last[key]=point
                if active:
                    self.assertEqual(n['social']['partner'],'vendor' if key=='smith' else 'smith')
                    self.assertEqual(point,a.resident_meeting(key,t)[:2])
            self.assertGreaterEqual(math.dist(*[(n['x'],n['y']) for n in pair]),56-1e-8)
            self.assertTrue(all(not rows[k]['social'] for k in ('fisher','walker','guide')))
            speaking=[n for n in pair if n['social'] and n['social']['speaking']]
            self.assertLessEqual(len(speaking),1)
            if speaking:speakers.add(speaking[0]['id']);self.assertTrue(speaking[0]['social']['line'])
        self.assertEqual(speakers,{'smith','vendor'})
        for t in (125,140.75,141,146,151,156,160.75,161,176.75,177):
            for weather in ('clear','rain','mist'):
                with patch.object(a,'clock',return_value={**a.clock(t),'weather':weather}):
                    ns=a.npc_positions(t)
                    self.assertEqual(ns,a.npc_positions(t))
                    for n in ns:
                        if n['id'] not in a.SOCIAL_MEETING:continue
                        for p in (self.p,self.q):p.update(scene='town',x=n['x'],y=n['y'])
                        self.assertEqual(a.conversation(self.r,self.p,n['id'],t),a.conversation(self.r,self.q,n['id'],t))
                        self.assertNotIn('error',a.conversation(self.r,self.p,n['id'],t))
                        self.assertEqual(n['umbrella'],weather=='rain')
        self.assertEqual(self.w,before)
        self.assertNotEqual(a.resident_meeting('smith',141)[2]['line'],a.resident_meeting('smith',441)[2]['line'])


    def test_season_clock_boundaries_and_repeat(self):
        for cycle in (0,1,100000):
            for i,season in enumerate(a.SEASONS):
                start=(cycle*len(a.SEASONS)+i)*a.SEASON_DAYS*a.DAY
                self.assertEqual(a.clock(start)['season'],season)
                self.assertEqual(a.clock(start+a.SEASON_DAYS*a.DAY-.01)['season'],season)
                self.assertEqual(a.clock(start+a.SEASON_DAYS*a.DAY)['season'],a.SEASONS[(i+1)%4])
                self.assertEqual(a.clock(start)['dayDuration'],300)

    def test_season_conversation_readonly_and_routes_unchanged(self):
        import copy
        before=copy.deepcopy(self.w);seen={k:set() for k in a.SEASON_NPCS}
        base=a.npc_positions(120)
        for i,season in enumerate(a.SEASONS):
            t=i*a.SEASON_DAYS*a.DAY+120
            self.assertEqual(a.clock(t)['season'],season)
            ns=a.npc_positions(t)
            self.assertEqual([(n['id'],n['x'],n['y'],n['routine']) for n in ns],[(n['id'],n['x'],n['y'],n['routine']) for n in base])
            for n in ns:
                for p in (self.p,self.q):p.update(scene=n['scene'],x=n['x'],y=n['y'])
                first=a.conversation(self.r,self.p,n['id'],t)
                self.assertEqual(first,a.conversation(self.r,self.q,n['id'],t))
                self.assertEqual(len(first['topics']),2)
                self.assertIn(a.DIALOGUES[n['id']][3],first['topics'][1]['line'])
                self.assertIn(a.SEASON_LINES[season][a.SEASON_NPCS.index(n['id'])],first['topics'][1]['line'])
                seen[n['id']].add(first['topics'][1]['line'])
        self.assertTrue(all(len(lines)==4 for lines in seen.values()))
        self.assertEqual(self.w,before)

    def test_optional_anecdote_context_read_only_and_repeatable(self):
        from copy import deepcopy
        before=deepcopy(self.w)
        for i,season in enumerate(a.SEASONS):
            for weather in ('clear','rain','mist'):
                for phase in ('dawn','day','dusk','night'):
                    t=i*a.SEASON_DAYS*a.DAY+120
                    c={**a.clock(t),'weather':weather,'phase':phase}
                    with patch.object(a,'clock',return_value=c):
                        for n in a.npc_positions(t):
                            for p in (self.p,self.q):p.update(scene=n['scene'],x=n['x'],y=n['y'])
                            key=n['id'];first=a.conversation(self.r,self.p,key,t);second=a.conversation(self.r,self.q,key,t)
                            self.assertEqual(first,second)
                            self.assertEqual(first['anecdote'],a.resident_anecdote(key,c))
                            self.assertIn(a.SEASON_LINES[season][a.SEASON_NPCS.index(key)],first['anecdote'])
                            self.assertEqual(len(first['topics']),2)
                            self.assertEqual(first,a.conversation(self.r,self.p,key,t))
                            self.p['x']+=200
                            self.assertNotIn('anecdote',a.conversation(self.r,self.p,key,t))
        self.assertEqual(before,self.w)
        self.r['players']={'a':self.p};self.w['mode']='solo'
        before=deepcopy(self.w);n=a.npc_positions(120)[0]
        self.p.update(scene=n['scene'],x=n['x'],y=n['y'])
        self.assertIn('anecdote',a.conversation(self.r,self.p,n['id'],120))
        self.assertEqual(before,self.w)
        self.r['combat']={'mode':'dungeon'}
        self.assertNotIn('anecdote',a.conversation(self.r,self.p,n['id'],120))

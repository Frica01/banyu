import sys, tempfile, unittest, random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import main, combat, adventure
from activities import migrate

class Adventure(unittest.TestCase):
    def setUp(self):
        self.p=[dict(id=i,name=str(i),x=330+i*30,y=310) for i in range(2)]
        self.r={'players':dict(enumerate(self.p)),'world':migrate({'coins':100}),'race':None,'activity':None}
        combat.start(self.r,'dungeon',100,{'0':'ranger','1':'support'},'normal');self.g=self.r['combat'];self.a=self.g['adventure']
    def clear(self,t):
        self.g['enemies']=[];combat.step(self.r,t)
    def gate(self,t):
        for a in self.g['actors'].values():a.update(x=500,y=120)
        i=self.a['index'];self.assertTrue(combat.input_action(self.r,self.p[0],{'type':'combat_gate','room':i},t));self.assertEqual(self.a['index'],i)
        self.assertTrue(combat.input_action(self.r,self.p[1],{'type':'combat_gate','room':i},t));self.assertEqual(self.a['index'],i+1)
    def test_rooms_and_final_reward_once(self):
        self.assertEqual(len(self.g['enemies']),4);self.clear(101);self.assertTrue(self.a['gateOpen']);self.assertEqual(self.r['world']['coins'],100)
        self.gate(102);self.assertEqual(len(self.g['enemies']),5);self.clear(103);self.gate(104);self.assertEqual(self.a['kind'],'rest');self.gate(105);self.assertEqual(self.a['kind'],'boss');self.assertTrue(any(e['boss'] for e in self.g['enemies']));self.clear(106);self.assertEqual(self.g['phase'],'won');self.assertEqual(self.r['world']['coins'],150);self.assertEqual(self.r['world']['materials'],7);self.assertEqual([len(adventure.profile(self.r['world'],i)['items']) for i in (0,1)],[1,1]);combat.step(self.r,107);self.assertEqual(self.r['world']['coins'],150)
    def test_gate_requires_clear_proximity_two_and_fresh_room(self):
        self.assertFalse(adventure.confirm(self.g,0,0,100));self.clear(101);self.assertFalse(adventure.confirm(self.g,0,0,101));self.g['actors']['0'].update(x=500,y=120);self.assertTrue(adventure.confirm(self.g,0,0,102));self.g['actors']['0'].update(x=440,y=470);adventure.update(self.g);self.assertEqual(self.a['ready'],[]);self.gate(103);self.assertFalse(adventure.confirm(self.g,0,0,104))
    def test_automatic_gate_requires_clear_and_both_alive_nearby(self):
        self.g['actors']['0'].update(x=500,y=120)
        self.g['actors']['1'].update(x=500,y=120)
        combat.step(self.r,100.01);self.assertEqual(self.a['index'],0)
        self.g['actors']['1'].update(x=440,y=470)
        self.clear(101);self.assertEqual(self.a['index'],0);self.assertEqual(self.a['ready'],[0])
        self.g['actors']['0'].update(x=440,y=470)
        combat.step(self.r,101.1);self.assertEqual(self.a['ready'],[])
        self.g['actors']['1'].update(x=500,y=120)
        combat.step(self.r,101.2);self.assertEqual(self.a['index'],0)
        self.g['actors']['0'].update(x=500,y=120)
        combat.step(self.r,101.3);self.assertEqual(self.a['index'],1);self.assertEqual(self.a['ready'],[])
        combat.step(self.r,101.4);self.assertEqual(self.a['index'],1)
    def test_automatic_gate_solo_and_paused(self):
        self.g['actors'].pop('1');self.g['solo']=True
        self.clear(101);self.g['actors']['0'].update(x=500,y=120)
        self.g['pausedAt']=101
        combat.step(self.r,102);self.assertEqual(self.a['index'],0)
        self.g.pop('pausedAt')
        combat.step(self.r,102.1);self.assertEqual(self.a['index'],1)
    def test_rest_revive_and_no_infinite_heal(self):
        self.g['actors']['0']['hp']=0;self.clear(101);self.assertEqual(self.g['actors']['0']['hp'],19);self.gate(102);self.clear(103);self.g['actors']['0']['hp']=10;self.gate(104);hp=self.g['actors']['0']['hp'];self.assertGreater(hp,10);combat.step(self.r,105);self.assertEqual(self.g['actors']['0']['hp'],hp)
    def test_failed_run_no_rewards(self):
        self.g['end']=100;combat.step(self.r,101);self.assertEqual(self.g['phase'],'lost');self.assertEqual(self.r['world']['coins'],100);self.assertEqual(adventure.profile(self.r['world'],0)['items'],[])
    def test_equip_ownership_persistence_and_stats(self):
        self.r['combat']=None;w=self.r['world'];item={'id':'owned','slot':'weapon','rarity':'rare','name':'测试武器','stats':{'attack':8}};adventure.profile(w,0)['items'].append(item)
        def send(i,action,**kw):return combat.input_action(self.r,self.p[i],{'type':'combat_'+action,**kw},101)
        self.assertFalse(send(1,'equip',item='owned'));self.assertTrue(send(0,'equip',item='owned'));self.assertFalse(send(0,'salvage',item='owned'));self.assertTrue(send(0,'talent',role='ranger',talent='marksman'));self.assertFalse(send(0,'talent',role='ranger',talent='mercy'));self.assertFalse(send(0,'talent',role=[],talent='mercy'))
        old=main.DB
        try:
            with tempfile.TemporaryDirectory() as tmp:
                main.DB=Path(tmp)/'db';main.load('TEST29');self.r['code']='TEST29';main.save(self.r);self.r['world']=main.load('TEST29')
                combat.start(self.r,'dungeon',102,{'0':'ranger','1':'support'});actor=self.r['combat']['actors']['0'];self.assertEqual(combat.damage(actor,102,19),32);self.assertFalse(send(0,'unequip',item='owned'))
        finally:main.DB=old
        self.r['combat']=None;self.assertTrue(send(0,'unequip',item='owned'));self.assertTrue(send(0,'salvage',item='owned'));self.assertFalse(send(0,'salvage',item='owned'));self.assertEqual(self.r['world']['materials'],2)
    def test_hard_and_full_bag(self):
        self.r['combat']=None;combat.start(self.r,'dungeon',100,difficulty='hard');g=self.r['combat'];self.assertGreater(g['enemies'][0]['hp'],38)
        p=adventure.profile(self.r['world'],0);p['items']=[adventure.roll('normal',random.Random(i)) for i in range(24)];adventure.enter(g,3,101);g['enemies']=[];combat.step(self.r,102);self.assertEqual(len(p['items']),24);self.assertEqual(self.r['world']['coins'],175);self.assertEqual(self.r['world']['materials'],13);self.assertTrue(g['reward']['loot']['0']['overflow'])
    def test_invite_difficulty_validated_and_frozen(self):
        self.r['combat']=None;self.assertEqual(main.invite_action(self.r,self.p[0],dict(type='combat_start',mode='dungeon',difficulty='bad'),100),'未知难度');main.invite_action(self.r,self.p[0],dict(type='combat_start',mode='dungeon',difficulty='hard'),100);i=self.r['invite']['id'];main.invite_action(self.r,self.p[1],dict(type='combat_start',mode='dungeon',difficulty='normal'),100);self.assertEqual(self.r['invite']['difficulty'],'hard');main.invite_action(self.r,self.p[1],dict(type='invite_accept',id=i),101)
        for p in self.p:main.invite_action(self.r,p,dict(type='invite_ready',id=i),102)
        # avoid test-only DB write; advance still exercises actual start logic
        original=main.notify
        try:
            main.notify=lambda r,text:None;main.advance_invite(self.r,105)
        finally:main.notify=original
        self.assertEqual(self.r['combat']['adventure']['difficulty'],'hard')
    def test_layout_spawn_clear(self):
        for layout in range(3):
            self.a['layout']=layout
            for i in range(4):
                adventure.enter(self.g,i,100)
                for e in [*self.g['actors'].values(),*self.g['enemies']]:self.assertTrue(combat.clear_point(self.g,e['x'],e['y'],combat.body_radius(e)),(layout,i,e))

    def test_trial_three_bosses_require_full_route(self):
        self.r['combat']=None;self.assertTrue(combat.start(self.r,'dungeon',100,difficulty='casual',route='trial'))
        self.g=self.r['combat'];self.a=self.g['adventure'];self.assertEqual(len(self.a['route']),5)
        for i in range(5):
            self.assertEqual(self.a['index'],i)
            if i%2==0:
                self.assertTrue(any(e['boss'] for e in self.g['enemies']))
                self.clear(101+i*3)
            if i<4:
                self.assertEqual(self.g['phase'],'playing');self.assertEqual(self.r['world']['coins'],100);self.gate(102+i*3)
        self.assertEqual(self.g['phase'],'won');self.assertEqual(self.r['world']['coins'],145);self.assertEqual(self.r['world']['materials'],7)
        combat.step(self.r,120);self.assertEqual(self.r['world']['coins'],145)
    def test_treasure_cache_requires_both_and_final_clear(self):
        self.r['combat']=None
        self.assertTrue(combat.start(self.r,'dungeon',100,difficulty='casual',route='treasure'))
        self.g=self.r['combat'];self.a=self.g['adventure']
        for i in range(3):
            cache=self.a['cache'];actors=list(self.g['actors'].values());self.assertEqual(self.a['cachesFound'],i)
            actors[0].update(x=cache['x'],y=cache['y'])
            self.assertFalse(adventure.collect_cache(self.g))
            self.clear(101+3*i)
            actors[1].update(x=cache['x'],y=cache['y'])
            self.assertTrue(adventure.collect_cache(self.g));self.assertFalse(adventure.collect_cache(self.g))
            self.assertEqual(self.r['world']['coins'],100);self.gate(102+3*i)
        self.clear(111);self.assertEqual(self.g['phase'],'won');self.assertEqual(self.r['world']['coins'],141);self.assertEqual(self.r['world']['materials'],8)
        self.assertEqual(self.a['cachesFound'],3)
    def test_endless_progress_reward_cap_and_return_consent(self):
        self.r['combat']=None
        self.assertTrue(combat.start(self.r,'dungeon',100,difficulty='casual',route='endless'))
        g=self.r['combat'];a=g['adventure'];self.assertEqual(g['wave'],1);self.assertFalse(a['gateOpen'])
        self.assertFalse(adventure.confirm(g,0,0,100));self.assertFalse(combat.input_action(self.r,self.p[0],{'type':'combat_build'},100))
        for wave in range(1,11):
            self.assertEqual(g['wave'],wave);self.assertLessEqual(len(g['enemies']),7)
            g['enemies']=[];combat.step(self.r,100+wave*4);self.assertEqual(a['cleared'],wave)
            self.assertEqual(g['phase'],'playing');self.assertEqual(self.r['world']['coins'],100)
            combat.step(self.r,103.1+wave*4)
        main.invite_action(self.r,self.p[0],{'type':'combat_leave'},150);inv=self.r['invite']['id']
        main.invite_action(self.r,self.p[1],{'type':'invite_reject','id':inv},151);self.assertIsNotNone(self.r['combat'])
        main.invite_action(self.r,self.p[0],{'type':'combat_leave'},152);inv=self.r['invite']['id']
        main.invite_action(self.r,self.p[1],{'type':'invite_accept','id':inv},153)
        self.assertIsNone(self.r['combat']);self.assertEqual(self.r['world']['coins'],133);self.assertEqual(self.r['world']['materials'],3)
        self.assertEqual(self.r['world']['expeditionRecords']['endless']['casualDuo'],10)
        self.assertEqual(self.r['world']['lastCombat']['result'],'retreated')
    def test_endless_failed_wave_not_counted_and_payout_once(self):
        self.r['combat']=None;combat.start(self.r,'dungeon',100,difficulty='casual',route='endless')
        g=self.r['combat'];g['base']=0;g['enemies']=[];self.assertTrue(combat.step(self.r,101))
        self.assertEqual(g['adventure']['cleared'],0);self.assertEqual(g['phase'],'lost')
        self.assertFalse(adventure.settle_endless(self.r,102,'lost'));self.assertEqual(self.r['world']['coins'],100)
    def test_variant_route_validation_and_invite_freeze(self):
        self.r['combat']=None
        for route in ([],{},'unknown'):
            self.assertEqual(main.invite_action(self.r,self.p[0],dict(type='combat_start',mode='dungeon',difficulty='normal',route=route),100),'未知远征路线')
        main.invite_action(self.r,self.p[0],dict(type='combat_start',mode='dungeon',difficulty='casual',route='trial'),101)
        inv=self.r['invite'];main.invite_action(self.r,self.p[1],dict(type='combat_start',mode='dungeon',difficulty='casual',route='treasure'),102)
        self.assertEqual(inv['route'],'trial')
        main.invite_action(self.r,self.p[1],dict(type='invite_accept',id=inv['id']),103)
        for p in self.p:main.invite_action(self.r,p,dict(type='invite_ready',id=inv['id']),104)
        old=main.notify
        try:
            main.notify=lambda r,text:None;main.advance_invite(self.r,108)
        finally:main.notify=old
        self.assertEqual(self.r['combat']['adventure']['routeMode'],'trial')

    def test_trial_style_actual_telegraphs(self):
        # Narrow fixture isolates attack choice, not a claim of live clear.
        for index,style,stage,cycle,expected,radius in ((0,'iron',1,0,'circle',120),(2,'storm',1,0,'volley',0),(4,'star',3,1,'circle',145)):
            with self.subTest(style=style):
                self.r['combat']=None;combat.start(self.r,'dungeon',100,difficulty='normal',route='trial')
                g=self.r['combat'];adventure.enter(g,index,100)
                boss=next(e for e in g['enemies'] if e['boss']);self.assertEqual(boss['trialStyle'],style)
                g['enemies']=[boss];g['obstacles']=[]
                boss.update(x=500,y=240,cycle=cycle,next=100,sigilsDone=True,summoned=True,hp=boss['max'] if stage==1 else round(boss['max']*.2))
                for a in g['actors'].values():a.update(x=500,y=360)
                combat.step(self.r,100.1)
                self.assertEqual(boss['cast']['kind'],expected)
                self.assertEqual(boss['cast']['radius'],radius)
                self.assertGreaterEqual(boss['cast']['until']-100.1,.8)
    def test_endless_wave_curve_and_economy_all_difficulties(self):
        for difficulty in adventure.DIFFICULTIES:
            for solo in (True,False):
                r={'players':{i:{'id':i} for i in range(1 if solo else 2)},'world':migrate({'coins':0,**({'mode':'solo'} if solo else {})})}
                self.assertTrue(combat.start(r,'dungeon',100,difficulty=difficulty,route='endless'))
                g=r['combat'];a=g['adventure'];previous=0
                for wave in range(1,51):
                    self.assertEqual(g['wave'],wave)
                    mobs=[e for e in g['enemies'] if not e['boss']]
                    self.assertGreaterEqual(mobs[0]['max'],previous)
                    previous=mobs[0]['max']
                    self.assertLessEqual(len(g['enemies']),7)
                    self.assertEqual(sum(e['boss'] for e in g['enemies']),int(wave%5==0))
                    self.assertTrue(all(combat.clear_point(g,e['x'],e['y'],combat.body_radius(e)) for e in g['enemies']))
                    g['enemies']=[];adventure.update_endless(g,100+wave*4)
                    self.assertEqual(a['cleared'],wave);self.assertEqual(r['world']['coins'],0)
                    adventure.update_endless(g,103.1+wave*4)
                self.assertTrue(adventure.settle_endless(r,305,'retreated'))
                _,coins,materials=adventure.DIFFICULTIES[difficulty]
                self.assertEqual(r['world']['coins'],3*(coins//3))
                self.assertEqual(r['world']['materials'],3*max(1,materials//3))
                self.assertFalse(adventure.settle_endless(r,306,'retreated'))
                self.assertEqual(r['world']['expeditionRecords']['endless'][difficulty+('Solo' if solo else 'Duo')],50)

    def test_endless_layout_seeds_and_spawn_clearance(self):
        from unittest.mock import patch
        for solo in (False,True):
            formations=[]
            for layout in range(3):
                r={'players':{i:{'id':i} for i in range(1 if solo else 2)},'world':migrate({'coins':0,**({'mode':'solo'} if solo else {})})}
                with patch('adventure.random.randrange',return_value=layout):
                    self.assertTrue(combat.start(r,'dungeon',100,difficulty='normal',route='endless'))
                g=r['combat'];formations.append(tuple((e['x'],e['y']) for e in g['enemies']))
                for wave in range(1,16):
                    self.assertEqual(g['wave'],wave)
                    self.assertTrue(all(combat.clear_point(g,e['x'],e['y'],combat.body_radius(e)) for e in g['enemies']))
                    for i,e in enumerate(g['enemies']):
                        self.assertTrue(all(combat.distance(e,v)>combat.body_radius(e)+combat.body_radius(v) for v in g['enemies'][i+1:]))
                    g['enemies']=[];adventure.update_endless(g,100+wave*4);adventure.update_endless(g,103.1+wave*4)
            self.assertEqual(len(set(formations)),3)
    def test_treasure_bonus_budget_and_idempotence_all_difficulties(self):
        for difficulty,(_,coins,materials) in adventure.DIFFICULTIES.items():
            for count in range(4):
                r={'players':{0:{'id':0}},'world':migrate({'mode':'solo','coins':0})}
                self.assertTrue(combat.start(r,'dungeon',100,difficulty=difficulty,route='treasure'))
                g=r['combat'];g['adventure']['cachesFound']=count
                # Isolate settlement; normal collection/proximity covered separately.
                reward=adventure.reward(r['world'],g)
                self.assertEqual((reward['coins'],reward['materials']),(coins+2*count,materials+count))
                self.assertEqual(adventure.reward(r['world'],g),reward)
                self.assertEqual((r['world']['coins'],r['world']['materials']),(coins+2*count,materials+count))

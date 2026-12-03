import unittest
import combat, adventure, main
from activities import migrate

class TeamCombat(unittest.TestCase):
    def setUp(self):
        self.r={'players':{i:{'id':i} for i in range(2)},'world':migrate({'coins':100})}
        combat.start(self.r,'dungeon',100,{'0':'ranger','1':'arcanist'},'normal');self.g=self.r['combat'];self.a,self.b=self.g['actors'].values();self.e=self.g['enemies'][0];self.e.update(hp=200,max=200)
    def test_mobile_four_key_role_kit(self):
        # The mobile profile uses the original attack, skill, ultimate and dash
        # messages. No extra power or platform-specific server advantage.
        for role in combat.ROLES:
            with self.subTest(role=role):
                r={'players':{0:{'id':0},1:{'id':1}},'world':migrate({'coins':100})}
                self.assertTrue(combat.start(r,'dungeon',100,{'0':role,'1':'support'},'normal'))
                g=r['combat'];a,b=g['actors'].values()
                for field in ('attack','skill','ultimate','dash'):
                    self.assertTrue(combat.input_action(r,r['players'][0],{'type':'combat_'+field},101))
                    self.assertFalse(combat.input_action(r,r['players'][0],{'type':'combat_'+field},101.01))
                self.assertGreater(a['shield'],101)
                if role=='support':
                    b.update(x=a['x']+20,y=a['y'],hp=0)
                    self.assertTrue(combat.input_action(r,r['players'][0],{'type':'combat_ultimate'},132))
                    self.assertGreater(b['hp'],0)
    def test_four_key_full_expedition(self):
        # Full server simulation with only the four exposed mobile abilities.
        # No direct damage, teleports, forced room advancement or HP edits.
        import math
        from unittest.mock import patch
        cases=[(role,'standard','casual',False,0) for role in ('vanguard','ranger','arcanist')]
        cases += [('ranger',mode,difficulty,solo,layout) for mode in ('trial','treasure','endless') for difficulty in adventure.DIFFICULTIES for solo in (True,False) for layout in range(3)]
        for role,mode,difficulty,solo,layout in cases:
            with self.subTest(role=role,mode=mode,difficulty=difficulty,solo=solo,layout=layout):
                r={'players':{i:{'id':i} for i in range(1 if solo else 2)},'world':migrate({'coins':0,**({'mode':'solo'} if solo else {})})}
                with patch('combat.random.randrange',return_value=layout):
                    self.assertTrue(combat.start(r,'dungeon',100,{'0':role,'1':'support'},difficulty,mode))
                g=r['combat'];rooms=set();casts=set();max_enemies=0
                for tick in range(1,7200):
                    t=100+tick*.1
                    rooms.add(g['adventure']['index'])
                    max_enemies=max(max_enemies,len([e for e in g['enemies'] if e['hp']>0]))
                    casts.update((e.get('trialStyle','boss'),e['cast'].get('kind','circle')) for e in g['enemies'] if e['boss'] and e.get('cast'))
                    for a in g['actors'].values():
                        if a['hp']<=0:continue
                        p=r['players'][a['id']]
                        def act(field,**extra):
                            return combat.input_action(r,p,dict(type='combat_'+field,**extra),t)
                        enemies=[e for e in g['enemies'] if e['hp']>0]
                        # Prioritize spawned guardians to remove the boss damage ward.
                        enemies.sort(key=lambda e:(not bool(e.get('summonedBy')),combat.distance(a,e)))
                        enemy=enemies[0] if enemies else None
                        ward=g.get('sigils')
                        if ward:
                            target=ward['pads'][a['id']]
                            move_to=target if combat.distance(a,target)>target['radius']-10 else None
                        elif g['adventure']['gateOpen']:
                            cache=g['adventure'].get('cache');target=cache if cache and not cache['taken'] else g['adventure']['gate']
                            move_to=target if combat.distance(a,target)>target['radius']-10 else None
                        else:
                            move_to=None
                            if enemy:
                                reach=combat.ROLES[a['role']]['range']
                                if combat.distance(a,enemy)>reach*.78 or combat.wall_hit(g,a,enemy['x'],enemy['y']) is not None:move_to=enemy
                                # Dodge an enemy telegraph instead of tanking it.
                                danger=next((e['cast'] for e in enemies if e.get('cast') and e['cast'].get('radius',0)>0 and combat.distance(a,e['cast'])<e['cast']['radius']+24),None)
                                if danger:
                                    candidates=[]
                                    for k in range(12):
                                        ang=k*math.tau/12
                                        x=a['x']+math.cos(ang)*125;y=a['y']+math.sin(ang)*125
                                        if combat.clear_point(g,x,y) and combat.wall_hit(g,a,x,y,16) is None:candidates.append(dict(x=x,y=y))
                                    if candidates:
                                        move_to=max(candidates,key=lambda v:combat.distance(v,danger))
                                        dx,dy=combat.direction(a,move_to)
                                        act('move',dx=dx,dy=dy);act('dash')
                        if move_to:
                            dx,dy=combat.route_direction(g,a,move_to);act('move',dx=dx,dy=dy)
                        else:act('move',dx=0,dy=0)
                        if a['role']=='support':
                            allies=list(g['actors'].values())
                            if any(v['hp']<v['max']*.8 and v['hp']>0 and combat.distance(a,v)<=320 for v in allies):act('skill')
                            if any(v['hp']<v['max']*.48 and combat.distance(a,v)<=320 for v in allies):act('ultimate')
                        if enemy and not ward:
                            aim=combat.direction(a,enemy);extra=dict(manual=True,ax=aim[0],ay=aim[1])
                            act('lock',target=enemy['id'])
                            act('aim',hold=True,**extra)
                            if a['role']!='support' and combat.distance(a,enemy)<(160 if a['role']=='vanguard' else 380):
                                act('skill',**extra);act('ultimate',**extra)
                        else:act('aim',hold=False)
                    combat.step(r,t)
                    if mode=='endless' and g['adventure']['cleared']>=9:break
                    if g['phase']!='playing':break
                # A benchmark is not an assertion that every hard run must win.
                # Report losses explicitly, while casual must be viable on every layout.
                a=g['adventure'];waves=a.get('cleared',0)
                if mode=='endless' and g['phase']=='playing':
                    self.assertTrue(adventure.settle_endless(r,t,'retreated'))
                print('EXPEDITION_MATRIX',__import__('json').dumps(dict(mode=mode,difficulty=difficulty,solo=solo,layout=layout,role=role,result=('retreated' if mode=='endless' and g['phase']=='playing' else g['phase']),rooms=sorted(rooms),waves=waves,caches=a.get('cachesFound',0),seconds=round(t-100,1),base=g['base'],hp=[v['hp'] for v in g['actors'].values()],casts=sorted(casts),maxEnemies=max_enemies,coins=r['world']['coins'],materials=r['world']['materials'],stats=g['stats'])),flush=True)
                if mode=='endless':
                    self.assertGreaterEqual(waves,3 if difficulty=='casual' else 1,(mode,difficulty,solo,layout,waves))
                    self.assertLessEqual(max_enemies,9)
                    self.assertEqual(r['world']['expeditionRecords']['endless'][difficulty+('Solo' if solo else 'Duo')],waves)
                    self.assertFalse(adventure.settle_endless(r,t+.1,'retreated'))
                    _,coins,materials=adventure.DIFFICULTIES[difficulty];n=min(3,waves//3)
                    self.assertEqual((r['world']['coins'],r['world']['materials']),(n*(coins//3),n*max(1,materials//3)))
                else:
                    if difficulty=='casual':self.assertEqual(g['phase'],'won',(role,mode,solo,layout,g['stats'],sorted(rooms)))
                    if g['phase']=='won':
                        self.assertEqual(rooms,set(range(5 if mode=='trial' else 4)))
                        if mode=='treasure':
                            self.assertEqual(a['cachesFound'],3)
                            _,coins,materials=adventure.DIFFICULTIES[difficulty]
                            self.assertEqual((r['world']['coins'],r['world']['materials']),(coins+6,materials+3))
                    else:
                        self.assertEqual(g['phase'],'lost');self.assertEqual(r['world']['coins'],0)
                self.assertGreater(g['stats']['0']['damage'],0)
                if not solo:self.assertGreater(g['stats']['1']['damage']+g['stats']['1']['healing'],0)
    def test_duo_leave_requires_consent_and_returns_to_home(self):
        r={'players':{0:{'id':0,'name':'甲','scene':'home'},1:{'id':1,'name':'乙','scene':'home'}},'world':migrate({'coins':100})}
        self.assertTrue(combat.start(r,'dungeon',100,difficulty='casual'))
        a,b=r['players'].values()
        main.invite_action(r,a,{'type':'combat_leave'},101)
        invitation=r['invite'];self.assertEqual(invitation['kind'],'leave');self.assertIsNotNone(r['combat'])
        main.invite_action(r,b,{'type':'invite_reject','id':invitation['id']},102);self.assertIsNotNone(r['combat'])
        main.invite_action(r,a,{'type':'combat_leave'},103);invitation=r['invite']
        main.invite_action(r,b,{'type':'invite_accept','id':invitation['id']},104)
        self.assertIsNone(r['combat']);self.assertIsNone(r['invite']);self.assertEqual([a['scene'],b['scene']],['home','home'])
    def test_alternate_and_cooldown(self):
        e=self.e;g=self.g
        combat.hit(g,e,20,100,0);combat.hit(g,e,20,101,0);self.assertEqual(g['combos'],0)
        combat.hit(g,e,20,102,1);self.assertEqual(e['hp'],135);self.assertEqual(g['combos'],1);self.assertEqual(e['slowUntil'],104.5)
        combat.hit(g,e,20,103,0);combat.hit(g,e,20,104,1);self.assertEqual(g['combos'],1)
        combat.hit(g,e,20,105,0);combat.hit(g,e,20,106,1);self.assertEqual(g['combos'],2)
    def test_mark_expires_and_unknown_source(self):
        combat.hit(self.g,self.e,10,100,0);combat.hit(self.g,self.e,10,104,1);combat.hit(self.g,self.e,10,105,99);self.assertEqual(self.g['combos'],0);self.assertEqual(self.e['link']['slot'],1)
        self.a['hp']=0;combat.hit(self.g,self.e,10,105,0);self.assertEqual(self.g['combos'],0)
    def test_guard_interrupt_and_support_heal(self):
        self.a['role']='vanguard';self.b['role']='support';self.a['hp']=50;self.b['hp']=50;self.e['cast']={'until':105};combat.hit(self.g,self.e,10,100,0);combat.hit(self.g,self.e,10,101,1)
        self.assertIsNone(self.e['cast']);self.assertEqual((self.a['hp'],self.b['hp']),(54,54));self.assertEqual(self.g['stats']['1']['healing'],8)
    def boss(self):
        adventure.enter(self.g,3,101);e=self.g['enemies'][0];e['hp']=round(e['max']*.7);return e
    def test_ward_requires_two_living_players(self):
        e=self.boss();combat.update_sigils(self.g,e,102);w=self.g['sigils'];self.assertEqual(w['until'],114)
        for a in (self.a,self.b):a.update(x=340,y=470)
        combat.update_sigils(self.g,e,103);self.assertIn('sigils',self.g);hp=e['hp'];combat.hit(self.g,e,20,103);self.assertEqual(e['hp'],hp-6)
        self.b.update(x=660,y=470,hp=0);combat.update_sigils(self.g,e,104);self.assertIn('sigils',self.g)
        self.b['hp']=20;combat.update_sigils(self.g,e,105);self.assertNotIn('sigils',self.g);self.assertEqual(self.g['wardsBroken'],1);combat.update_sigils(self.g,e,106);self.assertNotIn('sigils',self.g)
    def test_ward_timeout_no_softlock(self):
        e=self.boss();combat.update_sigils(self.g,e,102);hp=self.a['hp'];combat.update_sigils(self.g,e,114);self.assertEqual(self.a['hp'],hp-16);self.assertNotIn('sigils',self.g);self.assertEqual(self.g['wardsMissed'],1)
    def test_casual_and_rewards(self):
        self.r['combat']=None;combat.start(self.r,'dungeon',100,difficulty='casual');self.g=self.r['combat'];self.assertEqual(self.g['end'],640);self.assertLess(self.g['enemies'][0]['hp'],38)
        e=self.boss();combat.update_sigils(self.g,e,102);self.assertEqual(self.g['sigils']['until'],118);self.g['enemies']=[];combat.step(self.r,119);self.assertEqual(self.r['world']['coins'],135);self.assertEqual(self.r['world']['materials'],5);self.assertNotIn('sigils',self.g)
    def test_pause_preserves_new_timers(self):
        e=self.boss();combat.hit(self.g,e,10,102,0);combat.update_sigils(self.g,e,102);self.g['pausedAt']=103;main.resume_combat(self.r,1,110);self.assertEqual(e['link']['until'],112);self.assertEqual(self.g['sigils']['until'],121)
    def test_charge_dodge_and_wall(self):
        self.g['obstacles']=[];e=self.e;e.update(x=300,y=300,breed='runner');self.a.update(x=420,y=300);self.b.update(x=500,y=440);self.g['enemies']=[e];self.g['last']=100;e['next']=100
        combat.step(self.r,100.1);self.assertEqual(e['cast']['kind'],'charge');self.a.update(x=420,y=380);hp=self.a['hp'];combat.step(self.r,101);self.assertEqual(self.a['hp'],hp);self.assertAlmostEqual(e['x'],420)
        e.update(x=300,y=300);self.g['obstacles']=[dict(x=360,y=300,radius=25)];self.a.update(x=420,y=300);combat.resolve_cast(self.g,e,dict(kind='charge',x=420,y=300,radius=48),[self.a],102);self.assertLess(e['x'],360);self.assertEqual(self.a['hp'],hp)
    def test_late_arrival_and_all_layout_pad_clear(self):
        for layout in range(3):
            self.g['adventure']['layout']=layout;e=self.boss();combat.update_sigils(self.g,e,102)
            for p in self.g['sigils']['pads']:self.assertTrue(combat.clear_point(self.g,p['x'],p['y'],16))
            self.a.update(x=340,y=470);self.b.update(x=660,y=470);combat.update_sigils(self.g,e,114)
            self.assertNotIn('sigils',self.g)
        self.assertEqual(self.g['wardsMissed'],3);self.assertEqual(self.g.get('wardsBroken',0),0)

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

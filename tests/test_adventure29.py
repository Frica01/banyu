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

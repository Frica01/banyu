import unittest,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import main,party

class PartyTest(unittest.TestCase):
    def setUp(self):
        self.a={'id':0,'name':'A','scene':'park','x':580,'y':365};self.b={'id':1,'name':'B','scene':'park','x':620,'y':365}
        self.r={'players':{'a':self.a,'b':self.b},'world':{'coins':0,'events':[]}};self.t=1000
    def start(self,mode):
        self.assertTrue(party.start(self.r,mode,self.t));self.t+=3;party.step(self.r,self.t);return self.r['party']
    def act(self,p,action,**kw):
        self.t+=.4;return party.handle(self.r,p,dict(action=action,**kw),self.t)
    def at(self,p,xy):p.update(x=xy[0],y=xy[1])
    def station(self,p,key):self.at(p,party.STATIONS[key]);return self.act(p,'use')
    def test_park_enter_exit_proximity(self):
        self.a.update(scene='home',x=360,y=310);self.assertIn('入口',self.act(self.a,'enter'));self.at(self.a,party.ENTRY);self.act(self.a,'enter');self.assertEqual(self.a['scene'],'park');self.act(self.a,'exit');self.assertEqual(self.a['scene'],'home')
    def test_invite_acceptance_and_countdown(self):
        msg=main.invite_action(self.r,self.a,{'type':'party_invite','mode':'race'},self.t);self.assertIn('发出',msg);inv=self.r['invite'];main.invite_action(self.r,self.a,{'type':'invite_accept','id':inv['id']},self.t);self.assertNotIn('party',self.r);main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},self.t);g=self.r['party'];self.assertEqual(g['phase'],'countdown');pos=(self.a['x'],self.a['y']);party.movement(self.r,self.a,1,0,.15,self.t);self.assertEqual((self.a['x'],self.a['y']),pos);party.step(self.r,self.t+3);self.assertEqual(g['phase'],'playing')
    def test_invite_distance_revalidation(self):
        main.invite_action(self.r,self.a,{'type':'party_invite','mode':'arena'},self.t);inv=self.r['invite'];self.b['x']=1000;main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},self.t);self.assertFalse(self.r.get('party'))
    def test_kitchen_requires_partner_and_cooking_time(self):
        g=self.start('kitchen');g['orders']=['tomato']*4
        for _ in range(4):
            self.station(self.a,'tomato');self.station(self.a,'cut');self.assertIn('伙伴',self.station(self.a,'stove'));self.station(self.a,'counter');self.station(self.b,'counter');self.station(self.b,'stove');self.station(self.b,'stove');self.assertEqual(g['held']['1']['stage'],'cooking');self.t+=3;self.station(self.b,'stove');self.station(self.b,'serve')
        self.assertEqual(g['phase'],'done');self.assertEqual(g['served'],4);self.assertEqual(self.r['world']['coins'],5);self.assertFalse(party.finish(self.r,self.t,True));self.assertEqual(self.r['world']['coins'],5)
    def test_wrong_order_and_remote_interaction(self):
        g=self.start('kitchen');g['orders'][0]='wheat';self.at(self.a,(600,540));self.assertIn('靠近',self.act(self.a,'use'));g['held']['0']={'food':'tomato','stage':'cooked','by':1};self.station(self.a,'serve');self.assertEqual(g['served'],0);self.act(self.a,'discard');self.assertIsNone(g['held']['0'])
    def test_race_acceleration_and_sequential_checkpoints(self):
        g=self.start('race');c=g['cars']['0'];x=self.a['x'];party.movement(self.r,self.a,1,0,.1,self.t);party.step(self.r,self.t+.08);self.assertGreater(self.a['x'],x);self.assertLess(c['vx'],245);self.at(self.a,party.CHECKPOINTS[2]);party.step(self.r,self.t+.16);self.assertEqual(c['checkpoint'],0)
        for _ in range(2):
            for cp in party.CHECKPOINTS:self.at(self.a,cp);self.t+=.1;party.step(self.r,self.t)
        self.assertEqual(g['result']['winner'],0);self.assertEqual(g['scores'][0],2)
    def test_race_boost_cooldown(self):
        g=self.start('race');self.act(self.a,'boost');first=g['cars']['0']['boost'];self.assertIn('冷却',self.act(self.a,'boost'));self.assertEqual(g['cars']['0']['boost'],first)
    def test_arena_collection_push_and_bomb(self):
        g=self.start('arena');self.at(self.a,party.GEMS[0]);party.step(self.r,self.t+.1);self.assertEqual(g['scores'][0],1);g['hazards']=[{'x':self.a['x'],'y':self.a['y'],'at':self.t+.2}];party.step(self.r,self.t+.3);self.assertEqual(g['scores'][0],0);self.t+=2;self.at(self.b,(self.a['x']+30,self.a['y']));x=self.b['x'];self.act(self.a,'push');self.assertGreater(self.b['x'],x)
    def test_puzzle_two_plates_and_carry(self):
        g=self.start('puzzle');self.at(self.a,party.PLATES[0]);party.step(self.r,self.t+.1);self.assertFalse(g['open']);self.at(self.b,party.PLATES[1]);party.step(self.r,self.t+.2);self.assertTrue(g['open']);self.at(self.a,(580,300));self.at(self.b,(620,300));self.act(self.a,'use');self.act(self.b,'use');self.at(self.b,(800,300));party.step(self.r,self.t+.1);self.assertEqual(g['carriers'],[]);self.at(self.b,(620,300));self.act(self.a,'use');self.act(self.b,'use');self.at(self.a,(580,490));self.at(self.b,(620,490));party.step(self.r,self.t+.1);self.assertTrue(g['delivered']);self.assertTrue(g['result']['success'])
    def test_timeout_cancel_and_persist(self):
        g=self.start('kitchen');party.step(self.r,g['end']);self.assertFalse(g['result']['success']);self.assertEqual(self.r['world']['coins'],0);party.lobby(self.r);self.start('arena');party.cancel(self.r,self.t);self.assertFalse(self.r.get('party'));self.assertEqual(party.data(self.r['world'])['records']['arena']['played'],1)
        old=main.DB
        try:
            with tempfile.TemporaryDirectory() as tmp:
                main.DB=Path(tmp)/'world.db';main.load('PARTY34');main.save({'code':'PARTY34','world':self.r['world']});self.assertEqual(party.data(main.load('PARTY34'))['records']['arena']['played'],1)
        finally:main.DB=old

    def test_race_brake_pickup_and_ice_inertia(self):
        g=self.start('race');c=g['cars']['0'];self.act(self.a,'brake');self.assertGreater(c['brake'],self.t);c['boost_at']=self.t+5;self.at(self.a,(950,430));party.step(self.r,self.t+.1);self.assertLess(c['boost_at'],self.t+1)
        party.cancel(self.r,self.t);g=self.start('arena');x=self.a['x'];party.movement(self.r,self.a,1,0,.1,self.t);self.assertGreater(self.a['x'],x);x=self.a['x'];party.movement(self.r,self.a,0,0,.1,self.t);self.assertGreater(self.a['x'],x)

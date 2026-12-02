import unittest, math
from activities import migrate
import main, companionship as c, exploration, navigation, atmosphere

class CompanionshipTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':11,'materials':2,'bridge':0,'furniture':[],'plants':[]});self.a={'id':0,'name':'A','scene':'home','x':460,'y':300};self.b={'id':1,'name':'B','scene':'home','x':500,'y':300};self.r={'world':self.w,'players':{'a':self.a,'b':self.b},'bond':None,'invite':None};self.t=1000
    def begin(self,mode,t=None):
        t=self.t if t is None else t
        self.assertEqual(main.new_invite(self.r,self.a,mode,t),'已发出邀请');inv=self.r['invite'];self.assertIsNone(self.r['bond']);self.assertEqual(main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},t+1),'双方确认成功');return self.r['bond']
    def test_hug_needs_consent_and_finishes_once(self):
        bond=self.begin('hug');self.assertEqual(bond['until'],1005);self.assertEqual(math.dist((self.a['x'],self.a['y']),(self.b['x'],self.b['y'])),36);self.assertFalse(c.tick(self.r,1004,main.walkable));self.assertTrue(c.tick(self.r,1005,main.walkable));self.assertIsNone(self.r['bond']);self.assertFalse(c.tick(self.r,1006,main.walkable));self.assertEqual(len(exploration.data(self.w)['journal']),1);self.assertEqual(self.w['coins'],11)
    def test_dance_moves_both_and_is_cancelable(self):
        bond=self.begin('dance');before=[(q['x'],q['y']) for q in (self.a,self.b)];c.tick(self.r,1002,main.walkable);self.assertNotEqual(before,[(q['x'],q['y']) for q in (self.a,self.b)]);self.assertAlmostEqual(math.dist((self.a['x'],self.a['y']),(self.b['x'],self.b['y'])),36);self.assertFalse(c.move(self.r,self.b,1,0,.08,main.walkable));self.assertIsNone(self.r['bond']);self.assertFalse(exploration.data(self.w)['journal'])
    def test_hand_move_atomic_and_release(self):
        self.a.update(x=515,y=340);self.b.update(x=557,y=340);self.begin('hand');start=(self.a['x'],self.b['x']);c.move(self.r,self.a,1,0,.15,main.walkable);self.assertEqual(start,(self.a['x'],self.b['x']));c.move(self.r,self.a,0,1,.15,main.walkable);self.assertGreater(self.a['y'],340);self.assertEqual(self.a['y'],self.b['y']);self.assertAlmostEqual(self.b['x']-self.a['x'],42);self.assertFalse(c.move(self.r,self.b,-1,0,.08,main.walkable));self.assertIsNone(self.r['bond'])
    def test_hand_memory_requires_distance_and_cooldown(self):
        self.begin('hand');self.assertFalse(c.tick(self.r,1005,main.walkable));
        for _ in range(7):c.move(self.r,self.a,0,1,.1,main.walkable)
        self.assertTrue(c.tick(self.r,1006,main.walkable));self.assertFalse(c.tick(self.r,1007,main.walkable));self.assertEqual(len(exploration.data(self.w)['journal']),1)
    def test_cross_scene_accept_rejected(self):
        main.new_invite(self.r,self.a,'dance',1000);inv=self.r['invite'];self.b['scene']='forest';self.assertIn('靠近',main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},1001));self.assertIsNone(self.r['bond']);self.assertIsNone(self.r['invite'])
    def test_memory_cooldown_and_scene_change(self):
        self.begin('hug');self.assertTrue(c.tick(self.r,1005,main.walkable));self.begin('hug',1010);self.assertFalse(c.tick(self.r,1015,main.walkable));self.assertEqual(len(exploration.data(self.w)['journal']),1);self.begin('dance',1020);self.a['scene']='forest';self.assertFalse(c.tick(self.r,1021,main.walkable));self.assertIsNone(self.r['bond'])
    def test_island_and_sea_restrictions(self):
        self.r['voyage33']={'island':'fern'};self.a.update(scene='island',x=290,y=480);self.b.update(scene='island',x=330,y=480);self.begin('hug');self.r['bond']=None;self.a['scene']=self.b['scene']='sea';self.assertIn('靠近',main.new_invite(self.r,self.a,'hug',1008))
    def test_time_cycle_remains_300(self):self.assertEqual(atmosphere.DAY,300)
    def test_dance_completes_and_records_without_resources(self):
        self.begin('dance');before=(self.w['coins'],self.w['materials'])
        for i in range(1,80):
            self.assertFalse(c.tick(self.r,1001+i*.1,main.walkable))
            self.assertTrue(all(atmosphere.valid(self.r,'home',q['x'],q['y'],main.walkable) for q in (self.a,self.b)))
        self.assertTrue(c.tick(self.r,1009,main.walkable));self.assertIsNone(self.r['bond']);self.assertEqual((self.w['coins'],self.w['materials']),before);self.assertEqual(exploration.data(self.w)['journal'][0]['title'],'一起双人共舞')

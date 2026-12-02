import unittest, math
import main, companionship as c, exploration, life
from activities import migrate

class RomanceTests(unittest.TestCase):
    def setUp(self):
        self.a={'id':0,'name':'A','scene':'home','x':460,'y':300}
        self.b={'id':1,'name':'B','scene':'home','x':500,'y':300}
        self.w=migrate({'coins':11,'materials':2,'bridge':1,'plants':[],'furniture':[]})
        self.r={'world':self.w,'players':{'a':self.a,'b':self.b},'bond':None,'invite':None}
    def begin(self,mode,t=1000):
        self.assertEqual(main.new_invite(self.r,self.a,mode,t),'已发出邀请')
        inv=self.r['invite'];self.assertIsNone(self.r['bond'])
        main.invite_action(self.r,self.a,{'type':'invite_accept','id':inv['id']},t+.1)
        self.assertIsNone(self.r['bond'])
        self.assertEqual(main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},t+1),'双方确认成功')
        return self.r['bond']
    def bedroom(self):
        self.w['house60']={'revision':0,'rooms':{'bedroom':{'furniture':[]}}}
        self.a.update(scene='bedroom',x=460,y=400);self.b.update(scene='bedroom',x=500,y=400)
    def titles(self):return [j['title'] for j in exploration.data(self.w)['journal']]
    def test_pat_consent_roles_completion_and_cooldown(self):
        bond=self.begin('pat');self.assertEqual(bond['leader'],0);self.assertEqual(bond['until'],1005)
        self.assertTrue(c.tick(self.r,1005,main.walkable));self.assertEqual(self.titles(),['一起摸摸头'])
        self.begin('pat',1010);self.assertFalse(c.tick(self.r,1015,main.walkable));self.assertEqual(len(self.titles()),1)
        self.assertEqual((self.w['coins'],self.w['materials']),(11,2))
    def test_cuddle_moves_safely_and_completes(self):
        bond=self.begin('cuddle');self.assertEqual(bond['until'],1013)
        c.tick(self.r,1003,main.walkable);self.assertAlmostEqual(math.dist((self.a['x'],self.a['y']),(self.b['x'],self.b['y'])),25.92)
        self.assertTrue(c.tick(self.r,1013,main.walkable));self.assertEqual(self.titles(),['一起温柔依偎'])
    def test_bedroom_only_and_accept_rechecks_scene(self):
        self.assertIn('卧室',main.new_invite(self.r,self.a,'goodnight',1000));self.assertIsNone(self.r['invite'])
        self.bedroom();main.new_invite(self.r,self.a,'goodnight',1000);inv=self.r['invite']
        self.a.update(scene='home',x=460,y=300);self.b.update(scene='home',x=500,y=300)
        self.assertIn('卧室',main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},1001));self.assertIsNone(self.r['bond'])
    def test_bedroom_hug_is_not_forced_sleep(self):
        self.bedroom();self.b['lifePose']={'kind':'sleep'};bond=self.begin('goodnight')
        self.assertEqual(bond['until'],1007);self.assertNotIn('lifePose',self.b)
        self.assertTrue(c.tick(self.r,1007,main.walkable));self.assertEqual(self.titles(),['一起晚安拥抱']);self.assertNotIn('lifePose',self.a)
    def test_cancel_and_reject_leave_no_memory(self):
        main.new_invite(self.r,self.a,'pat',1000);inv=self.r['invite']
        main.invite_action(self.r,self.b,{'type':'invite_reject','id':inv['id']},1001);self.assertIsNone(self.r['bond'])
        self.begin('cuddle',1002);self.assertFalse(c.move(self.r,self.b,1,0,.1,main.walkable));self.assertIsNone(self.r['bond']);self.assertFalse(self.titles())
    def test_dynamic_block_and_overlap(self):
        self.begin('pat');self.assertIn('结束',c.start(self.r,0,'cuddle',1002,main.walkable))
        self.assertFalse(c.tick(self.r,1002,lambda x,y,w:False));self.assertIsNone(self.r['bond']);self.assertFalse(self.titles())
    def test_malformed_action(self):
        self.assertIsNone(main.invite_action(self.r,self.a,{'type':'interaction','action':[]},1000))
    def test_pending_gentle_invite_does_not_end_rest(self):
        self.bedroom();life.mark_pose(self.b,'sleep',999)
        main.new_invite(self.r,self.a,'goodnight',1000);inv=self.r['invite']
        life.clear_stale_pose(self.r,self.b,1000);self.assertEqual(self.b['lifePose']['kind'],'sleep')
        main.invite_action(self.r,self.b,{'type':'invite_reject','id':inv['id']},1001)
        life.clear_stale_pose(self.r,self.b,1001);self.assertEqual(self.b['lifePose']['kind'],'sleep')
        self.begin('goodnight',1002);self.assertNotIn('lifePose',self.b)

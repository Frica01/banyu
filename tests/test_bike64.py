import unittest
import main, companionship as c, life, navigation, exploration, memories60
from activities import migrate

class CyclingTests(unittest.TestCase):
    def setUp(self):
        self.a={'id':0,'name':'A','scene':'home','x':420,'y':410,'look':0}
        self.b={'id':1,'name':'B','scene':'home','x':465,'y':410,'look':1}
        self.r={'world':migrate({'mode':'solo','bridge':1,'coins':7,'materials':2}),'players':{'a':self.a}}
    def action(self,p,action,t=1000,**kw):return main.invite_action(self.r,p,{'type':'interaction','action':action,**kw},t)
    def pair(self):self.r['world']['mode']='duo';self.r['players']['b']=self.b
    def start_pair(self):
        self.pair();self.assertIn('邀请',self.action(self.a,'ride'));inv=self.r['invite'];self.assertFalse(self.r.get('bond'))
        main.invite_action(self.r,self.a,{'type':'invite_accept','id':inv['id']},1001);self.assertFalse(self.r.get('bond'))
        self.assertIn('确认',main.invite_action(self.r,self.b,{'type':'invite_accept','id':inv['id']},1001));return self.r['bond']
    def test_solo_four_scenes(self):
        for scene,xy in [('home',(420,410)),('town',(500,430)),('forest',(600,450)),('mountain',(560,450))]:
            self.a.update(scene=scene,x=xy[0],y=xy[1]);self.assertIn('独自',self.action(self.a,'ride'));self.assertTrue(self.r['bond']['solo']);self.assertFalse(self.r.get('invite'));self.assertIn('下车',self.action(self.a,'stop'))
    def test_pair_consent_swap_and_passenger(self):
        bond=self.start_pair();self.assertEqual(bond['offset'],44);old=(self.a['x'],self.b['x']);c.move(self.r,self.b,1,0,.1,main.walkable);self.assertEqual(old,(self.a['x'],self.b['x']));self.assertIn('仅',self.action(self.b,'ride_swap'));self.assertIn('交给',self.action(self.a,'ride_swap'));self.assertEqual((bond['leader'],bond['offset']),(1,-44));c.move(self.r,self.b,1,0,.1,main.walkable);self.assertAlmostEqual(self.b['x']-self.a['x'],44);self.assertGreater(self.a['x'],old[0]);self.assertIn('下车',self.action(self.a,'stop'))
    def test_blocked_and_swept_collision(self):
        self.r['world']['bridge']=0;self.a.update(x=565,y=340);self.assertIn('独自',self.action(self.a,'ride'));c.move(self.r,self.a,1,0,.15,main.walkable);self.assertEqual(self.a['x'],565);self.assertEqual(self.r['bond']['distance'],0)
    def test_tandem_checks_both_positions(self):
        bond=self.start_pair();self.r['world']['bridge']=0;self.a.update(x=520,y=340);self.b.update(x=564,y=340);c.move(self.r,self.a,1,0,.15,main.walkable);self.assertEqual((self.a['x'],self.b['x']),(520,564));self.assertEqual(bond['distance'],0)
    def test_ride_memory_once_and_no_reward(self):
        self.action(self.a,'ride');bond=self.r['bond'];bond['distance']=179;self.assertFalse(c.tick(self.r,1006,main.walkable));bond['distance']=180;self.assertTrue(c.tick(self.r,1006,main.walkable));self.assertFalse(c.tick(self.r,1007,main.walkable));self.assertEqual(len(memories60.data(self.r['world'])['timeline']),1);self.assertEqual(self.r['world']['coins'],7);self.action(self.a,'stop');self.action(self.a,'ride',1010);self.r['bond']['distance']=200;self.assertFalse(c.tick(self.r,1016,main.walkable));self.assertEqual(len(exploration.data(self.r['world'])['journal']),1)
    def test_style_validation_and_persistence_data(self):
        self.assertIn('未知',self.action(self.a,'ride_style',color=[],basket=True));self.assertIn('保存',self.action(self.a,'ride_style',color='rose',basket=False));self.assertEqual(self.r['world']['bike64'],{'color':'rose','basket':False});self.assertEqual(self.r['world']['coins'],7)
    def test_duo_offline_and_disallowed_scene(self):
        self.r['world']['mode']='duo';self.assertIn('伙伴',self.action(self.a,'ride'));self.r['world']['mode']='solo';self.a['scene']='interior';self.assertIn('陆地',self.action(self.a,'ride'));self.assertFalse(self.r.get('bond'))
    def test_disconnect_and_pose_cleanup(self):
        self.start_pair();del self.r['players']['b'];self.assertTrue(c.tick(self.r,1002,main.walkable));self.assertIsNone(self.r['bond']);self.r['world']['mode']='solo';self.action(self.a,'ride');self.a['lifePose']={'kind':'sit'};self.assertTrue(c.tick(self.r,1003,main.walkable));self.assertIsNone(self.r['bond'])

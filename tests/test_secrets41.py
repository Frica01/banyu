import unittest
import navigation as n, main, exploration, atmosphere
from activities import migrate

class SecretsTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':0,'materials':0,'bridge':1,'plants':[],'furniture':[]});self.a={'id':0,'scene':'forest','x':320,'y':245};self.b={'id':1,'scene':'home','x':360,'y':310};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.t=1200
    def act(self,key):return n.handle(self.r,self.a,{'action':'discover','target':key},self.t,main.walkable)
    def enter(self,dst):return n.handle(self.r,self.a,{'action':'enter','destination':dst},self.t,main.walkable)
    def test_hidden_gate_and_shared_unlock(self):
        self.assertNotIn('cave',n.snapshot(self.r)['names']);self.a.update(x=865,y=460);self.assertIn('刻痕',self.enter('cave'));self.assertNotIn('cave',n.visited(self.w,self.a));self.a.update(x=320,y=245);self.act('clue');self.assertIn('cave',n.snapshot(self.r)['names']);self.assertIn('clue',n.secret_snapshot(self.r,self.t)['found']);self.a.update(x=865,y=460);self.enter('cave');self.assertEqual(self.a['scene'],'cave');self.assertEqual(self.b['scene'],'home')
    def test_cache_joint_and_once(self):
        self.act('clue');self.a.update(scene='cave',x=865,y=300);self.assertIn('伙伴',self.act('cache'));self.b.update(scene='cave',x=880,y=300);self.act('cache');self.act('cache');self.assertEqual((self.w['coins'],self.w['materials']),(12,3));self.assertEqual(len(exploration.data(self.w)['journal']),2)
    def test_invalid_and_busy(self):
        self.assertIn('未知',self.act([]));self.r['invite']={'id':'x'};self.assertIn('结束',self.act('clue'));self.assertFalse(n.unlocked(self.w,'cave'))
    def test_no_cave_fasttravel_and_exit(self):
        self.act('clue');self.a.update(x=865,y=460);self.enter('cave');self.t+=2;self.assertIn('步行',n.handle(self.r,self.a,{'action':'travel','destination':'home'},self.t,main.walkable));self.a.update(x=245,y=505);self.enter('forest');self.assertEqual(self.a['scene'],'forest');self.assertGreater(__import__('math').dist((self.a['x'],self.a['y']),(865,460)),27)
    def test_event_rotation_shared_once(self):
        self.act('clue');self.w['unlocked'].append('mountain');ev=n.encounter(self.t);self.a.update(scene=ev['scene'],x=ev['point'][0],y=ev['point'][1]);self.assertEqual(n.secret_snapshot(self.r,self.t)['event']['cycle'],ev['cycle']);self.act('encounter');self.act('encounter');self.assertEqual(n.secrets_data(self.w)['events'],1);self.assertTrue(n.secret_snapshot(self.r,self.t)['event']['claimed']);self.assertEqual(self.w['coins'],0);self.assertNotEqual(n.encounter(self.t+600)['cycle'],ev['cycle'])
    def test_falls_once_and_geometry(self):
        self.a.update(scene='mountain',x=270,y=265);self.assertIn('走近',self.act('falls'));self.w['unlocked'].append('mountain');self.act('falls');self.act('falls');self.assertEqual(n.secrets_data(self.w)['found'],['falls']);self.assertTrue(n.walkable('cave',865,300));self.assertFalse(n.walkable('cave',450,260));self.assertTrue(atmosphere.valid(self.r,'cave',865,300,main.walkable))

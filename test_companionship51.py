import unittest, math
import main, companionship as c, exploration
from activities import migrate

class PairedPoseTests(unittest.TestCase):
    def setUp(self):
        self.a={'id':0,'name':'A','scene':'home','x':460,'y':300};self.b={'id':1,'name':'B','scene':'home','x':500,'y':300}
        self.r={'world':migrate({'coins':0,'materials':0,'bridge':1,'plants':[],'furniture':[]}),'players':{'a':self.a,'b':self.b},'bond':None}
    def distance(self):return math.dist((self.a['x'],self.a['y']),(self.b['x'],self.b['y']))
    def test_approach_hold_release(self):
        self.assertIsNone(c.start(self.r,0,'hug',1000,main.walkable));self.assertEqual(self.r['bond']['poseVersion'],1);self.assertAlmostEqual(self.distance(),36)
        c.tick(self.r,1000.45,main.walkable);self.assertGreater(self.distance(),25.92);self.assertLess(self.distance(),36)
        c.tick(self.r,1002,main.walkable);self.assertAlmostEqual(self.distance(),25.92)
        c.tick(self.r,1003.8,main.walkable);self.assertGreater(self.distance(),25.92)
        self.assertTrue(c.tick(self.r,1004,main.walkable));self.assertAlmostEqual(self.distance(),36);self.assertIsNone(self.r['bond']);self.assertEqual(len(exploration.data(self.r['world'])['journal']),1)
    def test_cancel_during_hold(self):
        c.start(self.r,0,'hug',1000,main.walkable);c.tick(self.r,1001,main.walkable)
        self.assertFalse(c.move(self.r,self.b,1,0,.08,main.walkable));self.assertIsNone(self.r['bond']);self.assertFalse(c.tick(self.r,1004,main.walkable));self.assertFalse(exploration.data(self.r['world'])['journal'])
    def test_dynamic_obstruction_cancels(self):
        c.start(self.r,0,'hug',1000,main.walkable)
        c.tick(self.r,1001,lambda x,y,w:False);self.assertIsNone(self.r['bond']);self.assertFalse(exploration.data(self.r['world'])['journal'])
    def test_shared_walk_distance(self):
        c.start(self.r,0,'hand',1000,main.walkable);c.move(self.r,self.a,0,1,.1,main.walkable)
        self.assertAlmostEqual(self.r['bond']['distance'],17.5);self.assertAlmostEqual(self.distance(),42)

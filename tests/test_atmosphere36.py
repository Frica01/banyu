import unittest, math
import atmosphere as a, main, navigation, town, life, exploration
from activities import migrate

class AmbientTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':0,'materials':0,'bridge':1,'plants':[],'furniture':[]});self.p={'id':0,'scene':'home','x':460,'y':310};self.q={'id':1,'scene':'home','x':460,'y':310};self.r={'world':self.w,'players':{'a':self.p,'b':self.q}};self.t=2400
    def handle(self,p,action,**kwargs):
        self.t+=1;return a.handle(self.r,p,dict(action=action,**kwargs),self.t,main.walkable)
    def test_clock(self):
        for h,phase in [(0,'night'),(6,'dawn'),(12,'day'),(18,'dusk'),(23,'night')]:
            self.assertEqual(a.clock(2400+h*a.DAY/24)['phase'],phase)
        self.assertEqual(a.clock(2410)['weather'],a.clock(2500)['weather']);self.assertEqual(a.clock(2410)['weatherUntil'],2640)
    def test_npc_routes_are_walkable(self):
        for t in range(0,160):
            for n in a.npc_positions(t):
                self.assertTrue(a.valid(self.r,n['scene'],n['x'],n['y'],main.walkable),(n,t))
        self.assertNotEqual(a.npc_positions(6),a.npc_positions(12))
    def test_talk_validates_scene_and_distance(self):
        self.assertIn('走近',self.handle(self.p,'talk',npc='smith'));self.p.update(scene='town',x=350,y=300);self.assertIn('铁匠',self.handle(self.p,'talk',npc='smith'));self.p.update(x=950,y=500);self.assertIn('走近',self.handle(self.p,'talk',npc='smith'))
    def test_scenic_once_and_no_rewards(self):
        self.assertIn('等待',self.handle(self.p,'scenic'));self.assertIn('共同回忆',self.handle(self.q,'scenic'));self.assertEqual(len(exploration.data(self.w)['journal']),1);self.assertEqual((self.p['x'],self.q['x']),(439,481));self.assertEqual((self.p['y'],self.q['y']),(310,310));self.handle(self.p,'scenic');self.handle(self.p,'scenic');self.assertEqual(len(exploration.data(self.w)['journal']),1);self.assertEqual(self.w['coins'],0)
        self.p.update(scene='town');a.step(self.r,self.t+1,main.walkable);self.assertNotIn('scenic',self.p)
    def test_feedback_solo_seat_and_extended_coast(self):
        self.r['mode']='solo';self.w['mode']='solo';self.r['players']={'a':self.p}
        self.assertIn('静静休息',self.handle(self.p,'scenic'))
        self.assertEqual((self.p['x'],self.p['y']),a.SCENIC['home'][:2])
        for x,y in ((65,338),(1135,338),(600,55),(600,620)):
            self.assertTrue(main.walkable(x,y,self.w),(x,y))
        self.assertFalse(main.walkable(35,40,self.w))
        self.assertFalse(main.walkable(360,180,self.w))
        self.assertFalse(main.walkable(902,480,self.w))
        self.assertEqual(navigation.geometry(self.r)['home']['bounds'],list(navigation.HOME_BOUNDS))
    def test_scenic_requires_proximity_and_no_busy(self):
        self.p.update(x=320,y=310);self.assertIn('靠近',self.handle(self.p,'scenic'));self.p.update(x=460,y=310);self.r['invite']={'id':'test'};self.assertIn('结束',self.handle(self.p,'scenic'))
        for scene,(x,y,_) in a.SCENIC.items():
            self.assertTrue(all(a.valid(self.r,scene,x+off,y,main.walkable) for off in (-21,21)))
    def test_single_pet_follow_and_collision(self):
        ex=exploration.data(self.w);ex['pet_follow']=0;self.p.update(scene='forest',x=600,y=450);a.step(self.r,self.t,main.walkable);pet=self.r['ambient_pet'];self.assertEqual(pet['scene'],'forest');self.p.update(x=780,y=450)
        for i in range(1,50):
            a.step(self.r,self.t+i*.3,main.walkable);self.assertTrue(a.valid(self.r,'forest',pet['x'],pet['y'],main.walkable))
        self.assertLess(math.hypot(pet['x']-780,pet['y']-450),65);self.p.update(scene='sea');a.step(self.r,self.t+20,main.walkable);self.assertEqual(self.r['ambient_pet']['scene'],'interior')
    def test_no_ambient_update_empty_room(self):
        self.r['players'].clear();self.assertFalse(a.step(self.r,self.t,main.walkable))

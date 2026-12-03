import unittest
from activities import migrate
import navigation as n, main, exploration as e, town, life

class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.w=migrate({'coins':0,'materials':0,'bridge':1,'plants':[],'furniture':[]});self.a={'id':0,'scene':'home','x':360,'y':310};self.b={'id':1,'scene':'home','x':390,'y':310};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.t=1000
    def at(self,p,point):p.update(x=point[0],y=point[1]);self.t+=2
    def go(self,dst,action='enter'):return n.handle(self.r,self.a,{'action':action,'destination':dst},self.t,main.walkable)
    def test_expanded_home_keeps_existing_geometry_and_accepts_new_verges(self):
        g=n.geometry(self.r)['home'];self.assertEqual(tuple(g['bounds']),n.HOME_BOUNDS)
        for x,y in ((140,338),(1060,338),(600,120),(600,575),(360,310),(910,335),(119,338),(1081,338),(600,114),(600,586),(65,338),(1135,338),(600,55),(600,620)):
            self.assertTrue(main.walkable(x,y,self.w),(x,y))
        for x,y in ((34,338),(1166,338),(600,39),(600,636),(35,40),(902,480),(360,200)):
            self.assertFalse(main.walkable(x,y,self.w),(x,y))
        import companionship
        self.assertTrue(companionship.segment(self.r,'home',(140,338),(160,338),main.walkable))
        self.assertTrue(companionship.segment(self.r,'home',(140,338),(65,338),main.walkable))
        self.assertFalse(companionship.segment(self.r,'home',(65,338),(25,338),main.walkable))
    def test_entry_requires_location_and_unlock(self):
        self.assertIn('入口',self.go('forest'));self.at(self.a,(490,410));self.assertIn('抵达',self.go('forest'));self.assertEqual(self.a['scene'],'forest');self.assertEqual(self.b['scene'],'home');self.at(self.a,(940,265));self.assertIn('解锁',self.go('mountain'));self.at(self.a,(600,300));self.go(None,'survey');self.assertIn('mountain',self.w['unlocked']);self.at(self.a,(940,265));self.go('mountain');self.assertEqual(self.a['scene'],'mountain');self.at(self.a,(940,265));self.go('town');self.assertEqual(self.a['scene'],'town')
    def test_auto_crossing_and_no_bounce(self):
        self.at(self.a,(490,410));self.assertIsNone(n.auto(self.r,self.a,self.t,main.walkable,(490,411)));self.assertIn('抵达',n.auto(self.r,self.a,self.t,main.walkable,(490,440)));self.assertIsNone(n.auto(self.r,self.a,self.t,main.walkable,(245,505)));self.assertEqual(self.a['scene'],'forest')
    def test_fast_travel_only_visited_and_safe(self):
        self.assertIn('到访',self.go('town','travel'));self.at(self.a,(910,335));self.go('town');self.t+=2;self.go('home','travel');self.assertEqual(self.a['scene'],'home');self.t+=2;self.go('town','travel');self.assertEqual(self.a['scene'],'town');self.b.update(scene='home');self.assertNotIn('town',n.visited(self.w,self.b));self.a['scene']='island';self.t+=2;self.assertIn('返航',self.go('home','travel'));self.assertEqual(self.a['scene'],'island')
    def test_busy_blocks_travel_and_portals(self):
        self.r['invite']={'id':'a'};self.at(self.a,(490,410));self.assertIsNone(n.auto(self.r,self.a,self.t,main.walkable,(490,440)));self.assertIn('结束',self.go('forest'));self.assertEqual(self.a['scene'],'home')
    def test_gate_spawns_and_obstacles(self):
        for src,targets in n.GATES.items():
            for dst,(gate,spawn) in targets.items():
                for scene,point in ((src,gate),(dst,spawn)):
                    valid=main.walkable(*point,self.w) if scene=='home' else life.walkable(self.w,*point) if scene=='interior' else town.walkable(*point) if scene=='town' else n.walkable(scene,*point) if scene in n.OBSTACLES else True
                    self.assertTrue(valid,(scene,point))
        for scene,obs in n.OBSTACLES.items():
            for x,y,_ in obs:self.assertFalse(n.walkable(scene,x,y))
    def test_island_hopping_and_no_duplicate_herbs(self):
        for p in (self.a,self.b):p.update(scene='town',x=870,y=460)
        self.assertTrue(town.launch(self.r,0));e.begin(self.r,'moon');v=e.voyage(self.r);self.assertEqual(v['destinations'][0],'moon');self.assertNotEqual(*v['destinations'])
        def together(scene,xy):
            for i,p in enumerate((self.a,self.b)):p.update(scene=scene,x=xy[0]+i*22,y=xy[1])
        def act(action):self.t+=1;return e.handle(self.r,self.a,{'action':action},self.t)
        for shore in (0,1,0):
            together('sea',e.LANDINGS[shore]);act('land');self.assertEqual(v['island'],v['destinations'][shore]);together('island',e.ISLAND_HERBS);act('island_herbs');together('island',e.ISLAND_EXIT);act('embark')
        self.assertEqual(life.data(self.w)['herbs'],6);self.assertEqual(len(e.data(self.w)['islands']),2);self.assertEqual(sum(i['visits'] for i in e.data(self.w)['islands'].values()),2)
    def test_survey_once(self):
        self.a.update(scene='forest',x=600,y=300);self.go(None,'survey');self.t+=20;self.go(None,'survey');self.assertEqual(self.w['coins'],3);self.assertEqual(self.w['materials'],1)

import copy,json,unittest
import activities, yard60, life, navigation, homecoming, collections58

class Yard60Test(unittest.TestCase):
    def setUp(self):
        self.w=activities.migrate({'coins':30,'materials':15});self.a={'id':0,'name':'A','scene':'yard60','x':600,'y':455};self.b={'id':1,'name':'B','scene':'yard60','x':600,'y':480};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.t=100;yard60.data(self.w)
    def act(self,action,p=None,**kw):
        self.t+=1
        return yard60.handle(self.r,p or self.a,{'action':action,'revision':yard60.data(self.w)['revision'],**kw},self.t)
    def test_free_layout_and_stale(self):
        self.assertTrue(self.act('place',item='fence',cell=8)[0]);self.assertFalse(self.act('place',item='lamp',cell=9,revision=0)[0]);self.assertFalse(self.act('place',item='lamp',cell=True)[0]);self.assertTrue(self.act('move',id=9,cell=10)[0]);self.assertTrue(self.act('remove',id=9)[0]);self.assertEqual((self.w['coins'],self.w['materials']),(30,15))
    def test_scene_and_collision(self):
        self.a.update(scene='home');self.assertFalse(self.act('season',season='summer')[0]);self.a.update(scene='yard60',x=340,y=395);self.assertFalse(self.act('place',cell=8,item='lamp')[0]);self.assertTrue(self.act('place',cell=8,item='path')[0]);self.assertTrue(yard60.walkable(self.w,340,395));self.assertFalse(yard60.walkable(self.w,340,235));self.assertFalse(yard60.walkable(self.w,200,455))
    def test_season_persistence(self):
        self.assertTrue(self.act('season',season='winter')[0]);self.assertFalse(self.act('season',season=[])[0]);self.assertEqual(json.loads(json.dumps(self.w))['yard60']['season'],'winter');self.assertTrue(any('冬日' in n['title'] for n in homecoming.snapshot(self.w,1)['pending']))
    def test_flower_shared_lifecycle(self):
        self.a.update(x=340,y=275);self.assertFalse(self.act('plant',id=1,flower='moon')[0]);self.assertTrue(self.act('plant',id=1,flower='rose')[0]);ready=yard60.data(self.w)['pieces'][0]['flower']['ready'];self.assertFalse(self.act('harvest',id=1)[0]);self.assertFalse(self.act('remove',id=1)[0]);self.t=ready+1;self.assertTrue(homecoming.sync(self.w,self.t));self.assertFalse(homecoming.sync(self.w,self.t));self.assertTrue(self.act('harvest',id=1)[0]);self.assertEqual(life.flower_data(self.w)['stems']['rose'],2);collections58.sync(self.w,self.t,self.a);self.assertIn('look_6',self.w['collection58']['owned']);self.assertFalse(self.act('harvest',id=1)[0])
    def test_moving_planted_bed(self):
        self.a.update(x=340,y=275);self.assertTrue(self.act('plant',id=1,flower='daisy')[0]);old=copy.deepcopy(yard60.data(self.w)['pieces'][0]['flower']);self.assertTrue(self.act('move',id=1,cell=8)[0]);self.assertEqual(yard60.data(self.w)['pieces'][0]['flower'],old)
    def test_double_seats(self):
        self.a.update(x=705,y=280);self.b.update(x=760,y=280);self.assertTrue(self.act('seat',id=3)[0]);self.assertTrue(self.act('seat',self.b,id=3)[0]);self.assertNotEqual(self.a['x'],self.b['x']);self.assertFalse(self.act('move',id=3,cell=8)[0]);self.assertTrue(self.act('leave_seat')[0]);self.assertTrue(self.act('leave_seat',self.b)[0]);self.assertFalse(yard60.seated(self.a));self.assertTrue(self.act('move',id=3,cell=8)[0])
    def test_feedback_solo_seat(self):
        self.w['mode']='solo';self.r['players']={'a':self.a}
        self.a.update(x=705,y=280)
        self.assertTrue(self.act('seat',id=3)[0])
        piece=next(f for f in yard60.data(self.w)['pieces'] if f['id']==3)
        x,y=yard60.GRID[piece['cell']]
        self.assertEqual((self.a['x'],self.a['y']),(x,y+29))
    def test_collection_gate(self):
        self.assertFalse(self.act('place',item='shell',cell=8)[0]);collections58.grant(self.w,'shell');self.assertTrue(self.act('place',item='shell',cell=8)[0]);self.assertIn('shell',self.w['collection58']['owned'])
    def test_navigation_and_geometry(self):
        self.a.update(scene='home',x=700,y=395);self.assertIn('抵达',navigation.change(self.r,self.a,'yard60',self.t,lambda *_:True));self.assertEqual(self.a['scene'],'yard60');self.assertEqual((self.a['x'],self.a['y']),yard60.ARRIVAL);self.assertIn('yard60',navigation.snapshot(self.r)['geometry']);self.a.update(x=600,y=505);self.assertIn('抵达',navigation.change(self.r,self.a,'home',self.t,lambda *_:True));self.assertEqual(self.a['scene'],'home')

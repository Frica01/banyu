import unittest,copy,json
import activities,house60,life,navigation,main,homecoming,companionship,collections58

class House60(unittest.TestCase):
 def setUp(self):
  self.w=activities.migrate({'coins':12,'materials':8,'interior':[{'slot':4,'item':'sofa'}]});self.a={'id':0,'name':'A','scene':'interior','x':355,'y':505};self.b={'id':1,'name':'B','scene':'interior','x':845,'y':505};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.t=100
 def act(self,key,action,p=None,**kw):
  self.t+=1;d=house60.data(self.w);q=house60.room(self.w,key);rev=d['revision'] if action=='expand' else (q or {}).get('revision',0);return house60.handle(self.r,p or self.a,dict(room=key,action=action,revision=kw.pop('revision',rev),**kw),self.t)
 def expand(self):
  self.assertTrue(self.act('bedroom','expand')[0]);self.assertTrue(self.act('kitchen60','expand')[0])
 def enter(self):
  self.expand();self.a.update(scene='bedroom',x=600,y=445)
 def test_migration_and_free_expansion(self):
  old=copy.deepcopy(self.w['interior']);self.assertFalse(self.act('kitchen60','expand')[0]);self.expand();self.assertEqual(self.w['interior'],old);self.assertEqual((self.w['coins'],self.w['materials']),(12,8));self.assertEqual(len(house60.pieces(self.w,'bedroom')),3);self.assertFalse(self.act('bedroom','expand')[0]);self.assertTrue(any('扩建' in x['title'] for x in homecoming.snapshot(self.w,1)['pending']))
 def test_locked_and_independent_travel(self):
  self.assertFalse(navigation.unlocked(self.w,'bedroom'));self.assertNotIn('bedroom',navigation.snapshot(self.r)['geometry']);self.expand();self.assertIn('bedroom',navigation.snapshot(self.r)['geometry']);self.assertIn('抵达',navigation.change(self.r,self.a,'bedroom',101,main.walkable));self.assertEqual(self.a['scene'],'bedroom');self.assertEqual(self.b['scene'],'interior');self.a.update(x=600,y=505);self.assertIn('抵达',navigation.change(self.r,self.a,'interior',103,main.walkable));self.assertEqual((self.a['x'],self.a['y']),house60.RETURN['bedroom'])
 def test_far_gate_and_conflict(self):
  self.expand();self.a.update(x=600,y=400);self.assertIn('入口',navigation.change(self.r,self.a,'bedroom',101,main.walkable));self.r['combat']={'x':1};self.assertFalse(self.act('bedroom','theme',theme='sage')[0]);self.assertEqual(self.a['scene'],'interior')
 def test_independent_theme_and_stale(self):
  self.enter();self.assertTrue(self.act('bedroom','theme',theme='classic')[0]);self.assertFalse(self.act('bedroom','theme',theme='sage',revision=0)[0]);self.assertEqual(house60.room(self.w,'kitchen60')['theme'],'sage');self.assertFalse(self.act('kitchen60','theme',theme='rose')[0]);self.assertEqual(life.design_data(self.w)['theme'],'classic')
 def test_inventory_and_currency(self):
  self.enter();self.assertTrue(self.act('bedroom','store',slot=0)[0]);self.assertIn('bed',house60.room(self.w,'bedroom')['starter']);self.assertTrue(self.act('bedroom','place',item='bed',starter=True,x=440,y=300)[0]);self.assertEqual((self.w['coins'],self.w['materials']),(12,8));self.assertTrue(self.act('bedroom','place',item='plant',x=800,y=350)[0]);self.assertEqual((self.w['coins'],self.w['materials']),(9,7));slot=next(f['slot'] for f in house60.pieces(self.w,'bedroom') if f['item']=='plant');self.assertTrue(self.act('bedroom','store',slot=slot)[0]);self.assertEqual((self.w['coins'],self.w['materials']),(12,8))
 def test_geometry_and_room_scope(self):
  self.enter();self.assertFalse(house60.walkable(self.w,'bedroom',470,300));self.assertTrue(house60.walkable(self.w,'kitchen60',470,300));self.assertIn([470,300,30],navigation.geometry(self.r)['bedroom']['circles']);self.assertFalse(self.act('bedroom','move',slot=0,x=600,y=450)[0]);self.b.update(scene='bedroom',x=800,y=350);self.assertFalse(self.act('bedroom','move',slot=0,x=800,y=350)[0]);self.b.update(scene='kitchen60');self.assertTrue(self.act('bedroom','move',slot=0,x=800,y=350)[0]);self.assertTrue(house60.walkable(self.w,'bedroom',470,300))
 def test_room_furniture_pose(self):
  self.enter();self.a.update(x=448,y=350);self.assertTrue(self.act('bedroom','use',slot=0)[0]);self.assertEqual(self.a['lifePose']['scene'],'bedroom');life.clear_stale_pose(self.r,self.a,self.t+1);self.assertIn('lifePose',self.a);self.b.update(scene='bedroom',x=600,y=445);self.assertTrue(self.act('bedroom','store',p=self.b,slot=0)[0]);self.assertNotIn('lifePose',self.a)
 def test_kitchen_cook_and_collection(self):
  self.expand();self.a.update(scene='kitchen60',x=805,y=240);d=life.data(self.w);d.update(fish=1,herbs=1);self.assertIn('完成',life.handle(self.r,self.a,{'action':'cook','recipe':'fish_stew'},110));self.assertEqual(d['meals']['hearty'],1);self.assertEqual(d['fish'],0);collections58.sync(self.w);self.assertIn('furniture_bed',self.w['collection58']['owned'])
 def test_reload_and_validation(self):
  self.enter();self.assertFalse(self.act('bedroom','move',slot=0,x=True,y=300)[0]);self.assertFalse(self.act('bedroom','place',item=[],x=800,y=350)[0]);self.assertFalse(self.act('bedroom','theme',theme=[])[0]);self.assertTrue(self.act('bedroom','theme',theme='sage')[0]);w=json.loads(json.dumps(self.w));self.assertEqual(w['house60'],self.w['house60']);self.assertTrue(house60.open_room(w,'kitchen60'))
 def test_social_same_room(self):
  self.enter();self.a.update(x=570,y=445);self.b.update(scene='kitchen60',x=620,y=445);self.assertFalse(companionship.available(self.r,self.a,self.b));self.b['scene']='bedroom';self.assertTrue(companionship.available(self.r,self.a,self.b));self.assertIsNone(companionship.start(self.r,0,'hand',110,main.walkable))

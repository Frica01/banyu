import unittest,copy
import life,navigation,activities

class Home53(unittest.TestCase):
 def setUp(self):
  self.w=activities.migrate({'coins':0,'materials':0,'interior':[]}); self.a={'id':0,'scene':'interior','x':575,'y':505}; self.b={'id':1,'scene':'interior','x':625,'y':505};self.r={'world':self.w,'players':{0:self.a,1:self.b}};self.t=100;self.d=life.design_data(self.w)
 def act(self,action,p=None,**kw):
  self.t+=1;return life.handle(self.r,p or self.a,dict(action=action,revision=self.d['revision'],**kw),self.t)
 def test_free_place_store_no_currency(self):
  self.assertIn('布置',self.act('layout_place',item='sofa',starter=True,x=390,y=320));f=self.w['interior'][0];self.assertTrue(f['starter']);self.assertEqual(life.furniture_position(f),(390,320));self.assertNotIn('sofa',self.d['starter']);self.assertEqual((self.w['coins'],self.w['materials']),(0,0));self.assertIn('已使用',self.act('layout_place',item='sofa',starter=True,x=720,y=320));self.assertIn('收起',self.act('layout_store',slot=f['slot']));self.assertEqual(self.d['starter'].count('sofa'),1);self.assertEqual((self.w['coins'],self.w['materials']),(0,0))
 def test_move_collision_and_legacy_slot_identity(self):
  self.w['interior']=[{'slot':4,'item':'sofa'}];self.assertEqual(life.furniture_position(self.w['interior'][0]),(600,350));self.assertIn('移动',self.act('layout_move',slot=4,x=420,y=330));self.assertTrue(life.walkable(self.w,600,350));self.assertFalse(life.walkable(self.w,420,330));self.assertIn((420,330,30),navigation.geometry(self.r)['interior']['circles']);self.assertEqual(self.w['interior'][0]['slot'],4)
 def test_invalid_position_occupied_reserved_and_stale(self):
  self.act('layout_place',item='sofa',starter=True,x=390,y=320);before=copy.deepcopy(self.w);self.assertIn('通道',self.act('layout_move',slot=0,x=600,y=450));self.assertEqual(self.w,before);self.b.update(x=720,y=340);self.assertIn('伙伴',self.act('layout_move',slot=0,x=720,y=340));self.assertIn('网格',self.act('layout_move',slot=0,x=True,y=320));self.assertIn('网格',self.act('layout_move',slot=0,x=391,y=320));self.assertIn('更新',life.handle(self.r,self.b,{'action':'layout_theme','theme':'sage','revision':0},self.t+2));self.assertEqual(self.d['theme'],'classic')
 def test_theme_and_log_and_scope(self):
  self.assertIn('薄荷',self.act('layout_theme',self.b,theme='sage'));self.assertEqual(self.d['changes'][-1]['by'],1);self.assertEqual(self.d['theme'],'sage');self.a['scene']='home';self.assertIn('进入',self.act('layout_theme',theme='rose'));self.a['scene']='interior';self.r['combat']={'x':1};self.assertIn('结束',self.act('layout_theme',theme='rose'));self.r.pop('combat');self.assertIn('无效',self.act('layout_theme',theme=[]));self.assertEqual(self.d['revision'],1)
 def test_free_legacy_remove_never_mints_currency(self):
  self.act('layout_place',item='plant',starter=True,x=390,y=320);self.a.update(x=390,y=360);self.assertIn('回收',self.act('remove',slot=0));self.assertEqual(self.w['coins'],0);self.assertEqual(self.d['starter'].count('plant'),1)
 def test_paid_place_and_store(self):
  self.assertIn('需要',self.act('layout_place',item='lamp',x=720,y=320));self.w.update(coins=3,materials=1);self.assertIn('布置',self.act('layout_place',item='lamp',x=720,y=320));self.assertEqual((self.w['coins'],self.w['materials']),(0,0));self.act('layout_store',slot=0);self.assertEqual((self.w['coins'],self.w['materials']),(3,1))
 def test_move_clears_seated_pose_and_new_seat(self):
  self.w['interior']=[{'slot':4,'item':'sofa'}];self.a.update(x=578,y=400);self.assertEqual(self.act('use',slot=4),'坐下休息');self.assertIn('lifePose',self.a);self.assertIn('移动',self.act('layout_move',self.b,slot=4,x=390,y=320));self.assertNotIn('lifePose',self.a);self.a.update(x=368,y=370);self.assertEqual(self.act('use',slot=4),'坐下休息');self.assertEqual((self.a['x'],self.a['y']),(368,352))
 def test_legacy_save_with_reserved_old_slot(self):
  self.w['interior']=[{'slot':2,'item':'bed'}];self.assertIn('布置',self.act('layout_place',item='plant',starter=True,x=390,y=320));self.assertEqual(self.w['interior'][0],{'slot':2,'item':'bed'});self.assertEqual(len(life.SLOTS),15)
 def test_materials_from_life_coins(self):
  self.assertIn('需要',self.act('layout_material'));self.w['coins']=5;self.assertIn('兑换',self.act('layout_material'));self.assertEqual((self.w['coins'],self.w['materials']),(0,1));self.assertEqual(self.d['revision'],1)

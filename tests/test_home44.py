import unittest
import life, main
from activities import migrate
class Home44(unittest.TestCase):
 def setUp(self):
  self.w=migrate({'coins':30,'materials':10,'bridge':1}); self.a={'id':0,'scene':'home','x':570,'y':200};self.b={'id':1,'scene':'home','x':570,'y':200};self.r={'world':self.w,'players':{'a':self.a,'b':self.b}};self.t=100
 def act(self,p,action,**kw):
  self.t+=1;return life.handle(self.r,p,{'action':action,**kw},self.t)
 def test_async_tree(self):
  self.r['players'].pop('b');self.act(self.a,'tree_plant');self.act(self.a,'tree_plant');tree=life.home_data(self.w)['tree'];self.assertEqual(tree['contributors'],[0]);self.assertIsNone(tree['planted_at']);self.r['players']['b']=self.b;self.act(self.b,'tree_plant');self.assertEqual(tree['planted_at'],self.t);self.act(self.a,'tree_plant');self.assertEqual(len(self.w['exploration']['journal']),1)
 def test_tree_water(self):
  self.act(self.a,'tree_plant');self.act(self.b,'tree_plant');tree=life.home_data(self.w)['tree'];planted=tree['planted_at'];self.act(self.a,'tree_water');self.act(self.a,'tree_water');self.act(self.b,'tree_water');self.assertEqual(tree['watered_by'],[0,1]);self.assertEqual(tree['planted_at'],planted);self.t=planted+480;self.assertIn('长成',self.act(self.b,'tree_water'))
 def test_location_and_busy(self):
  self.a.update(scene='town');self.assertIn('靠近',self.act(self.a,'tree_plant'));self.a.update(scene='home',x=300);self.assertIn('靠近',self.act(self.a,'tree_plant'));self.a.update(x=570);self.r['combat']={1:1};self.assertIn('结束',self.act(self.a,'tree_plant'));self.assertFalse(life.home_data(self.w)['tree']['contributors'])
 def test_flowers(self):
  self.a.update(x=530,y=270);self.act(self.a,'flower_plant',bed=0,flower='rose');f=life.home_data(self.w)['flowers'];self.assertEqual(f['0'],{'kind':'rose','ready':self.t+120});self.act(self.a,'flower_plant',bed=0,flower='daisy');self.assertEqual(f['0']['kind'],'rose');self.act(self.a,'flower_plant',bed=True,flower='rose');self.act(self.a,'flower_plant',bed=1,flower=[]);self.assertEqual(len(f),1);self.act(self.a,'flower_clear',bed=0);self.assertFalse(f);self.assertEqual(self.w['coins'],30)
 def test_display_unlock_and_location(self):
  self.a.update(scene='interior',x=600,y=385);self.w['interior']=[{'slot':4,'item':'bookshelf'}];self.assertIn('尚未',self.act(self.a,'display',item='fish'));self.w['exploration']={'fish':{'silver':1}};self.act(self.a,'display',item='fish');self.assertEqual(life.home_data(self.w)['display'],'fish');self.a.update(x=320,y=500);self.assertIn('靠近',self.act(self.a,'display',item=None));self.a.update(x=600,y=385);self.act(self.a,'display',item=None);self.assertIsNone(life.home_data(self.w)['display'])
 def test_swap_safety(self):
  self.a.update(scene='interior',x=650,y=310);self.b.update(scene='interior',x=600,y=270);self.w['interior']=[{'slot':1,'item':'rug'},{'slot':4,'item':'sofa'}];self.assertIn('让开',self.act(self.a,'swap',source=1,slot=4));self.b.update(x=850,y=500);self.act(self.a,'swap',source=1,slot=4);self.assertEqual([f['slot'] for f in self.w['interior']],[4,1]);self.assertFalse(life.walkable(self.w,600,270));self.assertTrue(life.walkable(self.w,600,350));self.assertEqual(self.w['coins'],30)
 def test_migration_and_home_positions(self):
  self.w['home44']={'flowers':{'0':{'kind':'rose','ready':1}}};d=life.home_data(self.w);self.assertEqual(d['flowers']['0']['kind'],'rose');self.assertIsNone(d['tree']['planted_at']);self.assertTrue(all(main.walkable(*q,self.w) for q in (life.MEMORY_TREE,*life.FLOWER_BEDS)))
